"""
Utilitaires pour la synthèse vocale (Text-to-Speech).
"""

import os
from pathlib import Path
from gtts import gTTS


def generate_audio(text, filename, lang="fr", output_dir="audios"):
    """
    Génère un fichier audio à partir d'un texte.
    
    Args:
        text: Texte à convertir en audio
        filename: Nom du fichier de sortie (sans extension)
        lang: Code de langue ('fr' par défaut)
        output_dir: Répertoire de sortie
    
    Returns:
        Chemin du fichier généré ou None en cas d'erreur
    """
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"{filename}.mp3")
    
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(filepath)
        return filepath
    except Exception as e:
        print(f"Erreur lors de la génération audio: {e}")
        return None


def generate_audio_for_term(term_data, output_dir="audios"):
    """
    Génère l'audio pour un terme du lexique.
    
    Args:
        term_data: Dictionnaire contenant les données du terme
        output_dir: Répertoire de sortie
    
    Returns:
        Chemin du fichier généré ou None
    """
    mot = term_data.get("mot", "")
    if not mot:
        return None
    
    definition = term_data.get("definition_fr", "")
    explication = term_data.get("explication_locale", "")
    
    # Combiner définition et explication pour l'audio
    texte = f"{definition}. {explication}"
    
    return generate_audio(texte, mot, lang="fr", output_dir=output_dir)


def audio_exists(mot, output_dir="audios"):
    """
    Vérifie si l'audio existe déjà pour un mot.
    """
    filepath = os.path.join(output_dir, f"{mot}.mp3")
    return Path(filepath).exists()


def batch_generate_audios(lexique, output_dir="audios", overwrite=False):
    """
    Génère les audios pour tous les termes du lexique.
    
    Args:
        lexique: Liste de termes
        output_dir: Répertoire de sortie
        overwrite: Si True, régénère même si le fichier existe
    
    Returns:
        Dictionnaire avec le statut de chaque terme
    """
    results = {"success": [], "skipped": [], "failed": []}
    
    for term in lexique:
        mot = term.get("mot", "")
        if not mot:
            continue
        
        if not overwrite and audio_exists(mot, output_dir):
            results["skipped"].append(mot)
            continue
        
        filepath = generate_audio_for_term(term, output_dir)
        if filepath:
            results["success"].append(mot)
            print(f"🔊 Audio généré: {mot}")
        else:
            results["failed"].append(mot)
            print(f"❌ Échec audio: {mot}")
    
    return results
