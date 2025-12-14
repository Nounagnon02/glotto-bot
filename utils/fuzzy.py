"""
Utilitaires pour le fuzzy matching et la recherche de mots.
"""

from fuzzywuzzy import process, fuzz
from unidecode import unidecode


def clean_text(text):
    """Nettoie le texte pour la recherche."""
    if not text:
        return ""
    return unidecode(text.strip().lower())


def find_best_match(query, words, threshold=75):
    """
    Trouve le meilleur match pour une requête dans une liste de mots.
    
    Args:
        query: Le mot recherché
        words: Liste de mots dans lesquels chercher
        threshold: Seuil minimum de similarité (0-100)
    
    Returns:
        Le mot correspondant ou None
    """
    if not query or not words:
        return None
    
    clean_query = clean_text(query)
    match = process.extractOne(clean_query, words, scorer=fuzz.ratio)
    
    if match and match[1] >= threshold:
        return match[0]
    return None


def find_similar_words(query, words, limit=5, min_score=40):
    """
    Trouve des mots similaires pour les suggestions.
    
    Args:
        query: Le mot recherché
        words: Liste de mots dans lesquels chercher
        limit: Nombre maximum de suggestions
        min_score: Score minimum de similarité
    
    Returns:
        Liste de tuples (mot, score)
    """
    if not query or not words:
        return []
    
    clean_query = clean_text(query)
    matches = process.extract(clean_query, words, limit=limit)
    return [(m[0], m[1]) for m in matches if m[1] >= min_score]


def levenshtein_distance(s1, s2):
    """
    Calcule la distance de Levenshtein entre deux chaînes.
    Plus la distance est petite, plus les mots sont similaires.
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]
