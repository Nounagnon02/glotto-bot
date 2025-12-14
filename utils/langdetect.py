"""
Utilitaires pour la détection de langue.
Supporte le Français, Fon et Yoruba.
"""

from langdetect import detect, LangDetectException

# Mots courants en Fon pour aider à la détection
FON_MARKERS = [
    "ɖé", "ɖò", "ɔ", "ǎ", "kpɛvi", "nɔ", "mɛ", "nǔ", 
    "gbɛ", "wǔ", "lɛ", "kpo", "kplé", "ɖó", "xlɛ"
]

# Mots courants en Yoruba
YORUBA_MARKERS = [
    "ọ", "ẹ", "ṣ", "gb", "kò", "ní", "àti", "náà"
]


def detect_language_enhanced(text):
    """
    Détecte la langue avec support étendu pour les langues locales.
    
    Args:
        text: Texte à analyser
    
    Returns:
        Code de langue: 'fr', 'fon', 'yo' ou 'unknown'
    """
    if not text:
        return "unknown"
    
    text_lower = text.lower()
    
    # Vérifier d'abord les marqueurs Fon
    for marker in FON_MARKERS:
        if marker in text_lower:
            return "fon"
    
    # Vérifier les marqueurs Yoruba
    for marker in YORUBA_MARKERS:
        if marker in text_lower:
            return "yo"
    
    # Utiliser langdetect pour le français et autres
    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        return "fr"  # Par défaut français


def is_local_language(text):
    """
    Vérifie si le texte est en langue locale (Fon ou Yoruba).
    
    Returns:
        True si le texte semble être en langue locale
    """
    lang = detect_language_enhanced(text)
    return lang in ["fon", "yo"]


def get_language_name(code):
    """
    Retourne le nom complet de la langue à partir du code.
    """
    languages = {
        "fr": "Français",
        "fon": "Fon",
        "yo": "Yoruba",
        "en": "Anglais",
        "unknown": "Inconnu"
    }
    return languages.get(code, code)
