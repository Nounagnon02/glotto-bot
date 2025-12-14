"""
Tests automatisés pour GLOTTO-BOT
Exécuter avec: python -m pytest tests/ -v
"""

import pytest
import json
import sys
import os

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestLexique:
    """Tests pour le fichier lexique.json"""
    
    @pytest.fixture
    def lexique(self):
        with open("lexique.json", "r", encoding="utf-8") as f:
            return json.load(f)
    
    def test_lexique_not_empty(self, lexique):
        """Le lexique ne doit pas être vide"""
        assert len(lexique) > 0
        
    def test_lexique_minimum_terms(self, lexique):
        """Le lexique doit avoir au moins 40 termes"""
        assert len(lexique) >= 40
    
    def test_lexique_structure(self, lexique):
        """Chaque terme doit avoir les champs requis"""
        required_fields = ["mot", "matiere", "definition_fr", "traduction_fon", "explication_locale"]
        for item in lexique:
            for field in required_fields:
                assert field in item, f"Champ '{field}' manquant pour {item.get('mot', 'unknown')}"
    
    def test_lexique_matieres(self, lexique):
        """Les matières doivent être valides"""
        valid_matieres = ["Physique", "Chimie", "SVT", "Mathématiques"]
        for item in lexique:
            assert item["matiere"] in valid_matieres, f"Matière invalide: {item['matiere']}"
    
    def test_lexique_no_empty_fields(self, lexique):
        """Aucun champ ne doit être vide"""
        for item in lexique:
            assert item["mot"].strip(), "Mot vide détecté"
            assert item["definition_fr"].strip(), f"Définition vide pour {item['mot']}"
            assert item["traduction_fon"].strip(), f"Traduction vide pour {item['mot']}"


class TestQuiz:
    """Tests pour le fichier quiz.json"""
    
    @pytest.fixture
    def quiz(self):
        with open("static/quiz.json", "r", encoding="utf-8") as f:
            return json.load(f)
    
    def test_quiz_not_empty(self, quiz):
        """Le quiz ne doit pas être vide"""
        assert len(quiz) > 0
    
    def test_quiz_structure(self, quiz):
        """Chaque mot doit avoir des questions avec 'question' et 'reponse'"""
        for mot, questions in quiz.items():
            assert len(questions) > 0, f"Pas de questions pour {mot}"
            for q in questions:
                assert "question" in q, f"Champ 'question' manquant pour {mot}"
                assert "reponse" in q, f"Champ 'reponse' manquant pour {mot}"
    
    def test_quiz_valid_answers(self, quiz):
        """Les réponses doivent être a, b ou c"""
        valid_answers = ["a", "b", "c"]
        for mot, questions in quiz.items():
            for q in questions:
                assert q["reponse"].lower() in valid_answers, \
                    f"Réponse invalide '{q['reponse']}' pour {mot}"


class TestFuzzyMatching:
    """Tests pour le fuzzy matching"""
    
    @pytest.fixture
    def lexique_mots(self):
        with open("lexique.json", "r", encoding="utf-8") as f:
            lexique = json.load(f)
        return [item["mot"] for item in lexique]
    
    def test_fuzzy_exact_match(self, lexique_mots):
        """Le fuzzy matching doit trouver les mots exacts"""
        from fuzzywuzzy import process
        
        for mot in lexique_mots[:5]:  # Tester les 5 premiers
            match = process.extractOne(mot, lexique_mots)
            assert match[0] == mot
            assert match[1] == 100
    
    def test_fuzzy_case_insensitive(self, lexique_mots):
        """Le fuzzy matching doit être insensible à la casse"""
        from fuzzywuzzy import process
        from unidecode import unidecode
        
        test_cases = ["ATOME", "Cellule", "VITESSE"]
        for test in test_cases:
            clean = unidecode(test.strip().lower())
            match = process.extractOne(clean, lexique_mots)
            assert match is not None
            assert match[1] > 80


class TestDatabase:
    """Tests pour le module database"""
    
    @pytest.fixture
    def temp_db(self, tmp_path):
        """Créer une base de données temporaire pour les tests"""
        import database as db
        old_path = db.DB_PATH
        db.DB_PATH = str(tmp_path / "test.db")
        db.init_database()
        yield db
        db.DB_PATH = old_path
    
    def test_save_feedback(self, temp_db):
        """Test de sauvegarde de feedback"""
        feedback_id = temp_db.save_feedback("+22912345678", "atome", True)
        assert feedback_id is not None
        assert feedback_id > 0
    
    def test_save_suggestion(self, temp_db):
        """Test de sauvegarde de suggestion"""
        suggestion_id = temp_db.save_suggestion(
            "+22912345678", "test", "new_word", "Une suggestion"
        )
        assert suggestion_id is not None
        assert suggestion_id > 0
    
    def test_log_usage(self, temp_db):
        """Test de logging d'utilisation"""
        # Ne doit pas lever d'exception
        temp_db.log_usage("+22912345678", "search", "atome")
    
    def test_log_missing_word(self, temp_db):
        """Test de logging de mot manquant"""
        # Ne doit pas lever d'exception
        temp_db.log_missing_word("photon", "+22912345678")


class TestAppImport:
    """Tests d'import de l'application"""
    
    def test_app_import(self):
        """L'application doit s'importer sans erreur"""
        try:
            from app import app
            assert app is not None
        except ImportError as e:
            pytest.fail(f"Erreur d'import: {e}")
    
    def test_lexique_loaded(self):
        """Le lexique doit être chargé"""
        from app import lexique
        assert len(lexique) > 0
    
    def test_quiz_loaded(self):
        """Le quiz doit être chargé"""
        from app import quiz_db
        assert len(quiz_db) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
