# 🇧🇯 GLOTTO-BOT

> **Assistant Pédagogique WhatsApp pour les Sciences en Langues Locales Béninoises**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3-green.svg)](https://flask.palletsprojects.com)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-Bot-25D366.svg)](https://www.twilio.com/whatsapp)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📖 Description

**GLOTTO-BOT** est un chatbot WhatsApp qui brise la barrière linguistique dans l'enseignement scientifique au Bénin. Il permet aux élèves de comprendre les concepts scientifiques (Physique, Chimie, SVT, Mathématiques) grâce à des traductions et explications en **langues locales** (Fon, Yoruba, Bariba).

### 🎯 Problème résolu

- Les élèves béninois apprennent les sciences en français, une langue qu'ils ne maîtrisent pas toujours
- Ils mémorisent sans comprendre le sens profond des concepts
- Résultat : taux d'échec élevé et désintérêt pour les STEM

### 💡 Solution

Un assistant accessible via **WhatsApp** (l'app la plus utilisée au Bénin) qui :
- Traduit les termes scientifiques en langues locales
- Fournit des explications avec des analogies culturelles
- Propose des quiz pour vérifier la compréhension

---

## 🚀 Fonctionnalités

| Fonctionnalité | Description |
|----------------|-------------|
| 📚 **Lexique scientifique** | 49+ termes avec définitions et traductions en Fon |
| 🎯 **Quiz interactif** | 10 mots avec 3 questions chacun, score et progression |
| 📖 **Menu par matière** | Navigation par Physique, Chimie, SVT, Mathématiques |
| 🔍 **Recherche intelligente** | Fuzzy matching tolérant aux fautes de frappe |
| 💬 **Feedback utilisateur** | Les élèves peuvent évaluer les réponses |
| 📝 **Mode suggestion** | Proposer de nouveaux mots ou meilleures traductions |
| 📊 **Statistiques** | Mots populaires et mots manquants |
| 🔊 **Audio** | Synthèse vocale des définitions (gTTS) |

---

## 🛠️ Installation

### Prérequis

- Python 3.9+
- Compte Twilio (pour WhatsApp)
- ngrok (pour le développement local)

### Installation locale

```bash
# Cloner le projet
git clone https://github.com/votre-username/glotto-bot.git
cd glotto-bot

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos clés

# Lancer l'application
python app.py
```

### Configuration Twilio

1. Créer un compte sur [Twilio](https://www.twilio.com)
2. Activer le sandbox WhatsApp
3. Configurer le webhook vers `https://votre-url.ngrok.io/bot`

---

## 📱 Utilisation

Envoyez un message WhatsApp au numéro Twilio configuré :

| Commande | Action |
|----------|--------|
| `bonjour` | Affiche le menu d'accueil |
| `atome` | Définition et traduction de "atome" |
| `menu` | Choisir une matière |
| `quiz` | Lancer un quiz |
| `suggérer` | Proposer un nouveau mot |
| `stats` | Voir les statistiques |
| `aide` | Afficher l'aide |

### Exemple de conversation

```
👤 Utilisateur: atome

🤖 GLOTTO-BOT:
✅ ATOME (Chimie)
━━━━━━━━━━━━━━━━━━━━
🇫🇷 Définition:
La plus petite partie d'un corps simple pouvant se combiner chimiquement.

🇧🇯 Fon: Nu kpɛvi kpɛvi

💡 Explication:
C'est comme le plus petit grain de sable qu'on ne peut pas diviser.
```

---

## 📁 Structure du projet

```
glotto-bot/
├── app.py              # Application Flask principale
├── database.py         # Gestion SQLite
├── lexique.json        # 49 termes scientifiques
├── requirements.txt    # Dépendances Python
├── sync_lexique.py     # Sync Google Sheets
├── Procfile            # Déploiement Heroku/Render
├── render.yaml         # Configuration Render
├── .env.example        # Template variables d'environnement
├── static/
│   ├── quiz.json       # Questions quiz
│   └── admin/          # Dashboard admin
├── tests/              # Tests automatisés
└── utils/
    ├── fuzzy.py        # Fuzzy matching
    ├── langdetect.py   # Détection de langue
    └── tts.py          # Synthèse vocale
```

---

## 🌐 Déploiement

### Render (recommandé)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

```bash
# Le fichier render.yaml est déjà configuré
git push origin main
# Render déploie automatiquement
```

### Heroku

```bash
heroku create glotto-bot
git push heroku main
```

---

## 🧪 Tests

```bash
# Lancer les tests
python -m pytest tests/ -v

# Avec couverture
python -m pytest tests/ --cov=. --cov-report=html
```

---

## 🎯 Impact (ODD 4 - Éducation de Qualité)

- ✅ Amélioration de la compréhension des concepts scientifiques
- ✅ Valorisation du patrimoine linguistique béninois
- ✅ Réduction des inégalités d'apprentissage liées à la langue
- ✅ Accessibilité via WhatsApp (pas d'app à installer)

---

## 🤝 Contribution

Les contributions sont bienvenues ! Vous pouvez :

1. **Ajouter des termes** au lexique via Google Sheets
2. **Améliorer les traductions** en Fon, Yoruba, Bariba
3. **Proposer des quiz** pour de nouveaux mots
4. **Signaler des bugs** via les Issues GitHub

---

## 👥 Équipe

| Rôle | Nom |
|------|-----|
| Porteur du projet | KANGBODE Prince |

---

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 🙏 Remerciements

- **SDSN Bénin** - Organisation du Hackathon 2025
- **Twilio** - API WhatsApp gratuite pour le développement
- Les **enseignants et élèves** qui ont contribué aux traductions

---

<p align="center">
  <strong>🇧🇯 Ta solution locale, un modèle national 🇧🇯</strong><br>
  <em>Hackathon SDSN Bénin 2025</em>
</p>
