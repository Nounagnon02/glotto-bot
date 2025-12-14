"""
Module de gestion de la base de données SQLite pour GLOTTO-BOT.
Stocke les feedbacks, suggestions et statistiques d'utilisation.
"""

import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

# Chemin de la base de données
DB_PATH = os.getenv("DATABASE_PATH", "glotto_bot.db")


@contextmanager
def get_db_connection():
    """Gestionnaire de contexte pour les connexions à la base de données."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_database():
    """Initialise la base de données avec les tables nécessaires."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Table des feedbacks
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedbacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT NOT NULL,
                mot TEXT NOT NULL,
                is_helpful INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table des suggestions de traduction
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT NOT NULL,
                mot TEXT NOT NULL,
                suggestion_type TEXT NOT NULL,
                suggestion_text TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table des statistiques d'utilisation
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT NOT NULL,
                action TEXT NOT NULL,
                mot TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table des mots manquants recherchés
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS missing_words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                search_count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(word)
            )
        ''')
        
        conn.commit()
        print("✅ Base de données initialisée")


# =============================================================================
# FEEDBACKS
# =============================================================================

def save_feedback(phone_number, mot, is_helpful):
    """Enregistre un feedback utilisateur."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO feedbacks (phone_number, mot, is_helpful) VALUES (?, ?, ?)',
            (phone_number, mot, 1 if is_helpful else 0)
        )
        conn.commit()
        return cursor.lastrowid


def get_feedback_stats():
    """Récupère les statistiques de feedback."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                mot,
                SUM(CASE WHEN is_helpful = 1 THEN 1 ELSE 0 END) as helpful,
                SUM(CASE WHEN is_helpful = 0 THEN 1 ELSE 0 END) as not_helpful,
                COUNT(*) as total
            FROM feedbacks
            GROUP BY mot
            ORDER BY total DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]


def get_word_feedback_score(mot):
    """Récupère le score de feedback pour un mot spécifique."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                SUM(CASE WHEN is_helpful = 1 THEN 1 ELSE 0 END) as helpful,
                SUM(CASE WHEN is_helpful = 0 THEN 1 ELSE 0 END) as not_helpful
            FROM feedbacks
            WHERE mot = ?
        ''', (mot,))
        row = cursor.fetchone()
        if row and row['helpful'] is not None:
            total = row['helpful'] + row['not_helpful']
            if total > 0:
                return {'helpful': row['helpful'], 'not_helpful': row['not_helpful'], 
                        'score': round(row['helpful'] / total * 100)}
        return None


# =============================================================================
# SUGGESTIONS
# =============================================================================

def save_suggestion(phone_number, mot, suggestion_type, suggestion_text):
    """
    Enregistre une suggestion de traduction.
    
    Args:
        phone_number: Numéro de l'utilisateur
        mot: Mot concerné (ou mot manquant)
        suggestion_type: 'new_word', 'better_translation', 'correction'
        suggestion_text: La suggestion de l'utilisateur
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO suggestions 
               (phone_number, mot, suggestion_type, suggestion_text) 
               VALUES (?, ?, ?, ?)''',
            (phone_number, mot, suggestion_type, suggestion_text)
        )
        conn.commit()
        return cursor.lastrowid


def get_pending_suggestions():
    """Récupère toutes les suggestions en attente de validation."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM suggestions 
            WHERE status = 'pending'
            ORDER BY created_at DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]


def update_suggestion_status(suggestion_id, status):
    """Met à jour le statut d'une suggestion (approved, rejected)."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE suggestions SET status = ? WHERE id = ?',
            (status, suggestion_id)
        )
        conn.commit()


# =============================================================================
# STATISTIQUES D'UTILISATION
# =============================================================================

def log_usage(phone_number, action, mot=None):
    """
    Enregistre une action utilisateur.
    
    Args:
        phone_number: Numéro de l'utilisateur
        action: Type d'action ('search', 'quiz', 'menu', 'feedback', 'suggestion')
        mot: Mot concerné (optionnel)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO usage_stats (phone_number, action, mot) VALUES (?, ?, ?)',
            (phone_number, action, mot)
        )
        conn.commit()


def get_popular_words(limit=10):
    """Récupère les mots les plus recherchés."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT mot, COUNT(*) as count
            FROM usage_stats
            WHERE action = 'search' AND mot IS NOT NULL
            GROUP BY mot
            ORDER BY count DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]


def get_daily_stats():
    """Récupère les statistiques quotidiennes."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                DATE(created_at) as date,
                COUNT(DISTINCT phone_number) as unique_users,
                COUNT(*) as total_actions,
                SUM(CASE WHEN action = 'search' THEN 1 ELSE 0 END) as searches,
                SUM(CASE WHEN action = 'quiz' THEN 1 ELSE 0 END) as quizzes
            FROM usage_stats
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 7
        ''')
        return [dict(row) for row in cursor.fetchall()]


# =============================================================================
# MOTS MANQUANTS
# =============================================================================

def log_missing_word(word, phone_number):
    """Enregistre un mot recherché mais non trouvé."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Essayer d'incrémenter le compteur si le mot existe
        cursor.execute('''
            INSERT INTO missing_words (word, phone_number, search_count)
            VALUES (?, ?, 1)
            ON CONFLICT(word) DO UPDATE SET 
                search_count = search_count + 1
        ''', (word, phone_number))
        conn.commit()


def get_most_requested_missing_words(limit=20):
    """Récupère les mots manquants les plus demandés."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT word, search_count, created_at
            FROM missing_words
            ORDER BY search_count DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]


# Initialiser la base de données au chargement du module
if __name__ == "__main__":
    init_database()
    print("Base de données prête!")
