"""
GLOTTO-BOT - Assistant Pédagogique WhatsApp pour les Sciences
Chatbot éducatif en langues locales béninoises (Fon, Yoruba, etc.)

Version 2.0 - Avec fonctionnalités bonus (Phase 3)
"""

import json
import os
import random
from flask import Flask, request, send_from_directory
from twilio.twiml.messaging_response import MessagingResponse
from fuzzywuzzy import process
from langdetect import detect, LangDetectException
from unidecode import unidecode
from dotenv import load_dotenv

# Import du module de base de données
import database as db

# Charger les variables d'environnement
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "supersecret_change_me")

# URL du serveur pour les fichiers audio
SERVER_URL = os.getenv("SERVER_URL", "https://415cc2b76f23.ngrok-free.app")

# =============================================================================
# ROUTES ADMIN
# =============================================================================

@app.route("/admin")
def admin_dashboard():
    """Affiche le dashboard administrateur."""
    return send_from_directory('static/admin', 'index.html')

@app.route("/api/stats")
def api_stats():
    """API pour les statistiques du dashboard."""
    # Simulation de données pour l'instant (à connecter avec database.py)
    return {
        "searches": len(db.get_popular_words(100)),
        "quizzes": 42,  # À implémenter dans db
        "satisfaction": 85
    }

@app.route('/audios/<path:filename>')
def serve_audio(filename):
    """Sert les fichiers audio générés."""
    return send_from_directory('audios', filename)

# =============================================================================
# CHARGEMENT DES DONNÉES
# =============================================================================

with open("lexique.json", "r", encoding="utf-8") as f:
    lexique = json.load(f)

with open("static/quiz.json", "r", encoding="utf-8") as f:
    quiz_db = json.load(f)

# Index des matières pour le menu
MATIERES = {
    "1": "Physique",
    "2": "Chimie",
    "3": "SVT",
    "4": "Mathématiques"
}

# Stockage des sessions utilisateur (en mémoire)
user_sessions = {}

# =============================================================================
# FONCTIONS UTILITAIRES
# =============================================================================

def get_user_session(phone_number):
    """Récupère ou crée une session utilisateur."""
    if phone_number not in user_sessions:
        user_sessions[phone_number] = {
            "last_mot": None,
            "mode": None,  # None, "quiz", "menu", "suggestion", "feedback_negative"
            "quiz_data": None,
            "awaiting_suggestion": False,
            "suggestion_mot": None
        }
    return user_sessions[phone_number]


def clean_input(text):
    """Nettoie l'entrée utilisateur."""
    if not text:
        return ""
    return unidecode(text.strip().lower())


def detect_language(text):
    """Détecte la langue de l'entrée."""
    # Marqueurs Fon
    FON_MARKERS = ["ɖé", "ɖò", "ɔ", "ǎ", "kpɛvi", "nɔ", "mɛ", "nǔ", "gbɛ", "wǔ", "lɛ"]
    text_lower = text.lower()
    
    for marker in FON_MARKERS:
        if marker in text_lower:
            return "fon"
    
    try:
        return detect(text)
    except LangDetectException:
        return "fr"


def clean_filename(mot):
    """Retourne le nom de fichier nettoyé (espaces -> _)"""
    return mot.replace(" ", "_")

def get_audio_urls(mot):
    """Retourne un dictionnaire des URLs audio {lang: url}."""
    urls = {}
    clean_mot = clean_filename(mot)
    
    suffixes = {"fr": "fr", "fon": "fon", "yo": "yo"}
    
    for lang, suffix in suffixes.items():
        filename = f"{clean_mot}_{suffix}.mp3"
        path = f"audios/{filename}"
        if os.path.exists(path):
            urls[lang] = f"{SERVER_URL}/{path}"
    
    return urls
    
    return urls

def find_mot(raw, seuil=75):
    """Trouve un mot avec fuzzy matching."""
    if not raw:
        return None
    clean = clean_input(raw)
    all_mots = [item["mot"] for item in lexique]
    match = process.extractOne(clean, all_mots)
    return match[0] if match and match[1] > seuil else None


def get_mots_by_matiere(matiere):
    """Retourne tous les mots d'une matière."""
    return [item for item in lexique if item["matiere"] == matiere]


def get_confiance_badge(confiance):
    """Retourne un badge selon le niveau de confiance."""
    if confiance == "validé":
        return "✅"
    elif confiance == "vérifié":
        return "🔵"
    else:
        return "⚠️"


def format_definition(item, show_confiance=True):
    """Formate la réponse pour un terme du lexique."""
    confiance = item.get("confiance", "non-validé")
    badge = get_confiance_badge(confiance)
    
    reponse = (
        f"{badge} *{item['mot'].upper()}* ({item['matiere']})\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🇫🇷 *Définition:*\n{item['definition_fr']}\n\n"
        f"🇧🇯 *Fon:* {item['traduction_fon']}\n\n"
        f"💡 *Explication:*\n{item['explication_locale']}"
    )
    
    # Afficher le statut de confiance
    if show_confiance:
        if confiance == "validé":
            reponse += "\n\n✅ _Traduction validée par un expert_"
        elif confiance == "vérifié":
            reponse += "\n\n🔵 _Traduction vérifiée_"
        else:
            reponse += "\n\n⚠️ _Traduction automatique - Proposez une amélioration!_"
    
    # Ajouter score de satisfaction si disponible
    feedback_score = db.get_word_feedback_score(item['mot'])
    if feedback_score and feedback_score.get('score'):
        reponse += f"\n📊 Satisfaction: {feedback_score['score']}%"
    
    return reponse


# =============================================================================
# GESTIONNAIRES DE COMMANDES
# =============================================================================

def handle_greeting(user_session):
    """Gère les salutations."""
    return (
        "🇧🇯 *GLOTTO-BOT* 🇧🇯\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Ton assistant pédagogique en langues locales!\n\n"
        "📚 *Commandes:*\n"
        "• Envoie un *mot scientifique* pour sa définition\n"
        "• Tape *menu* pour choisir une matière\n"
        "• Tape *quiz* pour tester tes connaissances\n"
        "• Tape *suggérer* pour proposer un nouveau mot\n"
        "• Tape *stats* pour voir les mots populaires\n"
        "• Tape *aide* pour plus d'infos"
    )


def handle_menu(user_session):
    """Affiche le menu des matières."""
    user_session["mode"] = "menu"
    return (
        "📚 *CHOISIR UNE MATIÈRE*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "1️⃣ Physique\n"
        "2️⃣ Chimie\n"
        "3️⃣ SVT (Sciences de la Vie et de la Terre)\n"
        "4️⃣ Mathématiques\n\n"
        "👉 Réponds avec le *numéro* de ton choix"
    )


def handle_menu_choice(user_session, choice):
    """Gère le choix d'une matière dans le menu."""
    user_session["mode"] = None
    if choice in MATIERES:
        matiere = MATIERES[choice]
        mots = get_mots_by_matiere(matiere)
        if not mots:
            return f"❌ Aucun terme trouvé pour {matiere}"
        
        liste = "\n".join([f"• {item['mot']}" for item in mots[:15]])
        return (
            f"📖 *{matiere.upper()}* ({len(mots)} termes)\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"{liste}\n\n"
            f"👉 Envoie un mot pour sa définition"
        )
    return "❌ Choix invalide. Tape *menu* pour voir les options."


def handle_quiz_start(user_session, from_number):
    """Démarre un quiz."""
    mots_quiz = list(quiz_db.keys())
    if not mots_quiz:
        return "❌ Aucun quiz disponible pour le moment."
    
    mot = random.choice(mots_quiz)
    questions = quiz_db[mot]
    
    user_session["mode"] = "quiz"
    user_session["quiz_data"] = {
        "mot": mot,
        "index": 0,
        "score": 0,
        "total": len(questions)
    }
    
    # Logger l'action
    db.log_usage(from_number, "quiz", mot)
    
    return (
        f"🎯 *QUIZ: {mot.upper()}*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"Question 1/{len(questions)}\n\n"
        f"{questions[0]['question']}\n\n"
        f"👉 Réponds par *a*, *b* ou *c*"
    )


def handle_quiz_answer(user_session, answer):
    """Gère une réponse au quiz."""
    quiz_data = user_session.get("quiz_data")
    if not quiz_data:
        user_session["mode"] = None
        return "❌ Pas de quiz en cours. Tape *quiz* pour commencer."
    
    mot = quiz_data["mot"]
    index = quiz_data["index"]
    questions = quiz_db.get(mot, [])
    
    if index >= len(questions):
        user_session["mode"] = None
        return "❌ Quiz terminé. Tape *quiz* pour recommencer."
    
    current_q = questions[index]
    is_correct = answer.lower() == current_q["reponse"].lower()
    
    if is_correct:
        quiz_data["score"] += 1
        result_msg = "✅ *Bravo, bonne réponse!*"
    else:
        result_msg = f"❌ *Mauvaise réponse.* La bonne réponse était: *{current_q['reponse']}*"
    
    quiz_data["index"] += 1
    
    if quiz_data["index"] >= len(questions):
        score = quiz_data["score"]
        total = quiz_data["total"]
        percentage = int((score / total) * 100)
        
        user_session["mode"] = None
        user_session["quiz_data"] = None
        
        if percentage >= 80:
            emoji = "🏆"
        elif percentage >= 50:
            emoji = "👍"
        else:
            emoji = "📚"
        
        return (
            f"{result_msg}\n\n"
            f"{emoji} *RÉSULTAT FINAL*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Score: *{score}/{total}* ({percentage}%)\n\n"
            f"Tape *quiz* pour rejouer!"
        )
    else:
        next_q = questions[quiz_data["index"]]
        return (
            f"{result_msg}\n\n"
            f"Question {quiz_data['index']+1}/{quiz_data['total']}\n"
            f"{next_q['question']}\n\n"
            f"👉 Réponds par *a*, *b* ou *c*"
        )


def handle_feedback(user_session, response, from_number):
    """Gère le feedback utilisateur avec stockage en base."""
    last_mot = user_session.get("last_mot")
    
    if response in ["oui", "yes", "o"]:
        user_session["mode"] = None
        user_session["awaiting_suggestion"] = False
        
        # Sauvegarder en base de données
        if last_mot:
            db.save_feedback(from_number, last_mot, True)
            db.log_usage(from_number, "feedback_positive", last_mot)
        
        return (
            "🙏 *Merci pour ton retour!*\n"
            "Continue à explorer d'autres termes scientifiques."
        )
    
    elif response in ["non", "no", "n"]:
        user_session["mode"] = "feedback_negative"
        user_session["awaiting_suggestion"] = True
        user_session["suggestion_mot"] = last_mot
        
        # Sauvegarder en base de données
        if last_mot:
            db.save_feedback(from_number, last_mot, False)
            db.log_usage(from_number, "feedback_negative", last_mot)
        
        return (
            "😔 *Désolé que ça n'ait pas aidé.*\n\n"
            "📝 Tu peux proposer une meilleure explication ou traduction!\n"
            "Envoie ta suggestion maintenant, ou tape *annuler* pour quitter."
        )
    
    return None


def handle_suggestion_mode(user_session, from_number):
    """Active le mode suggestion pour proposer un nouveau mot."""
    user_session["mode"] = "suggestion"
    user_session["awaiting_suggestion"] = True
    user_session["suggestion_mot"] = None
    
    return (
        "📝 *MODE SUGGESTION*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Tu peux proposer:\n"
        "• Un *nouveau mot* scientifique à ajouter\n"
        "• Une *meilleure traduction* en Fon/Yoruba\n\n"
        "Envoie ta suggestion maintenant!\n"
        "Format: *mot - traduction/explication*\n\n"
        "Tape *annuler* pour quitter."
    )


def handle_suggestion_submit(user_session, from_number, suggestion_text):
    """Traite une suggestion soumise."""
    suggestion_mot = user_session.get("suggestion_mot")
    
    if suggestion_mot:
        # Suggestion d'amélioration pour un mot existant
        suggestion_type = "better_translation"
    else:
        # Nouveau mot suggéré
        suggestion_type = "new_word"
    
    # Sauvegarder en base
    db.save_suggestion(
        phone_number=from_number,
        mot=suggestion_mot or "nouveau",
        suggestion_type=suggestion_type,
        suggestion_text=suggestion_text
    )
    db.log_usage(from_number, "suggestion", suggestion_mot)
    
    # Réinitialiser le mode
    user_session["mode"] = None
    user_session["awaiting_suggestion"] = False
    user_session["suggestion_mot"] = None
    
    return (
        "🙏 *Merci pour ta contribution!*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Ta suggestion sera examinée par notre équipe.\n"
        "Ensemble, enrichissons le lexique scientifique en langues locales! 🇧🇯"
    )


def handle_stats(from_number):
    """Affiche les statistiques populaires."""
    db.log_usage(from_number, "stats")
    
    # Mots populaires
    popular = db.get_popular_words(5)
    popular_list = ""
    for i, word in enumerate(popular, 1):
        popular_list += f"{i}. *{word['mot']}* ({word['count']} recherches)\n"
    
    if not popular_list:
        popular_list = "_Pas encore de données_"
    
    # Mots manquants les plus demandés
    missing = db.get_most_requested_missing_words(3)
    missing_list = ""
    for word in missing:
        missing_list += f"• {word['word']} ({word['search_count']}x)\n"
    
    response = (
        "📊 *STATISTIQUES*\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "🔥 *Mots les plus recherchés:*\n"
        f"{popular_list}\n"
    )
    
    if missing_list:
        response += (
            "❓ *Mots les plus demandés (non trouvés):*\n"
            f"{missing_list}\n"
            "👉 Tu peux suggérer ces mots avec *suggérer*!"
        )
    
    return response


def handle_help():
    """Affiche l'aide."""
    return (
        "❓ *AIDE GLOTTO-BOT*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔹 *Chercher un mot:* Envoie directement le mot\n"
        "   Ex: _atome_, _vitesse_, _cellule_\n\n"
        "🔹 *Menu matières:* Tape *menu*\n"
        "🔹 *Jouer au quiz:* Tape *quiz*\n"
        "🔹 *Suggérer un mot:* Tape *suggérer*\n"
        "🔹 *Voir les stats:* Tape *stats*\n"
        "🔹 *Voir cette aide:* Tape *aide*\n\n"
        "📌 *Légende des badges:*\n"
        "✅ Traduction validée par expert\n"
        "🔵 Traduction vérifiée\n"
        "⚠️ Traduction automatique\n\n"
        "💡 Aide-nous à améliorer les traductions!"
    )


# =============================================================================
# ROUTE PRINCIPALE
# =============================================================================

@app.route("/bot", methods=["POST"])
def bot():
    """Point d'entrée principal du bot WhatsApp."""
    incoming_raw = request.values.get("Body", "")
    incoming = clean_input(incoming_raw)
    from_number = request.values.get("From", "unknown")
    
    resp = MessagingResponse()
    msg = resp.message()
    
    # Récupérer la session utilisateur
    user_session = get_user_session(from_number)
    current_mode = user_session.get("mode")
    
    # Détecter la langue
    detected_lang = detect_language(incoming_raw)
    
    # ==========================================================================
    # Gestion des modes spéciaux
    # ==========================================================================
    
    # Mode annulation
    if incoming == "annuler" and current_mode in ["suggestion", "feedback_negative"]:
        user_session["mode"] = None
        user_session["awaiting_suggestion"] = False
        msg.body("❌ Action annulée. Tape *aide* pour voir les commandes.")
        return str(resp)
    
    # Mode suggestion actif - traiter la suggestion
    if user_session.get("awaiting_suggestion") and current_mode in ["suggestion", "feedback_negative"]:
        if len(incoming_raw.strip()) > 3:
            response = handle_suggestion_submit(user_session, from_number, incoming_raw.strip())
            msg.body(response)
            return str(resp)
    
    # Mode quiz
    if current_mode == "quiz" and incoming in ["a", "b", "c"]:
        response = handle_quiz_answer(user_session, incoming)
        msg.body(response)
        return str(resp)
    
    # Mode menu
    if current_mode == "menu" and incoming in ["1", "2", "3", "4"]:
        response = handle_menu_choice(user_session, incoming)
        msg.body(response)
        return str(resp)
    
    # Feedback
    if user_session.get("last_mot") and incoming in ["oui", "non", "yes", "no", "o", "n"]:
        response = handle_feedback(user_session, incoming, from_number)
        if response:
            msg.body(response)
            return str(resp)
    
    # ==========================================================================
    # Commandes générales
    # ==========================================================================
    
    if incoming in ["bonjour", "salut", "yo", "hi", "hello", "bonsoir"]:
        msg.body(handle_greeting(user_session))
        return str(resp)
    
    if incoming == "menu":
        msg.body(handle_menu(user_session))
        return str(resp)
    
    if incoming == "quiz":
        msg.body(handle_quiz_start(user_session, from_number))
        return str(resp)
    
    if incoming in ["suggerer", "suggérer", "suggestion"]:
        msg.body(handle_suggestion_mode(user_session, from_number))
        return str(resp)
    
    if incoming == "stats":
        msg.body(handle_stats(from_number))
        return str(resp)
    
    if incoming in ["aide", "help", "?"]:
        msg.body(handle_help())
        return str(resp)
    
    # ==========================================================================
    # Recherche de mot
    # ==========================================================================
    
    mot = find_mot(incoming)
    
    if not mot:
        # Logger le mot manquant
        if len(incoming) > 2:
            db.log_missing_word(incoming, from_number)
        
        # Suggérer des mots similaires
        all_mots = [item["mot"] for item in lexique]
        suggestions = process.extract(incoming, all_mots, limit=3)
        
        if suggestions and suggestions[0][1] > 50:
            sugg_list = ", ".join([f"*{s[0]}*" for s in suggestions if s[1] > 50])
            msg.body(
                f"❌ *Mot non trouvé*\n\n"
                f"Tu voulais peut-être dire: {sugg_list}?\n\n"
                f"💡 Tape *suggérer* pour proposer ce mot!"
            )
        else:
            msg.body(
                "❌ *Mot non trouvé*\n\n"
                "Tape *menu* pour explorer ou *suggérer* pour proposer ce mot!"
            )
        return str(resp)
    
    # Mot trouvé - logger et afficher
    db.log_usage(from_number, "search", mot)
    
    item = next(i for i in lexique if i["mot"] == mot)
    
    # 1. Message principal (Définition FR)
    response = format_definition(item, show_confiance=True)
    msg.body(response)
    
    # Récupérer les audios
    audios = get_audio_urls(mot)
    
    # Attacher l'audio FR au message principal si disponible
    if "fr" in audios:
        msg.media(audios["fr"])
    
    # 2. Message FON (si dispo)
    if "fon" in audios:
        msg_fon = resp.message(f"🇧🇯 *Fongbe* : {item.get('traduction_fon', '')}")
        msg_fon.media(audios["fon"])
        
    # 3. Message YORUBA (si dispo)
    if "yo" in audios:
        msg_yo = resp.message(f"🇳🇬 *Yoruba* : {item.get('traduction_yoruba', '')}")
        msg_yo.media(audios["yo"])
        
    # Demander feedback (dans un dernier message ou attaché au dernier)
    # On ajoute un petit message de fin
    msg_end = resp.message("💬 Cette réponse t'a aidé? Réponds *oui* ou *non*")
    user_session["last_mot"] = mot
    
    return str(resp)


# =============================================================================
# INITIALISATION ET POINT D'ENTRÉE
# =============================================================================

# Initialiser la base de données au démarrage
db.init_database()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    print(f"🚀 GLOTTO-BOT démarre sur le port {port}")
    app.run(host="0.0.0.0", port=port, debug=debug)