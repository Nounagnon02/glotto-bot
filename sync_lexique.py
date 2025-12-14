#!/usr/bin/env python3
"""
Script pour synchroniser le lexique depuis Google Sheets.
Télécharge le lexique et génère les fichiers audio.

Usage:
    python sync_lexique.py
"""

import pandas as pd
import json
import os
from gtts import gTTS
from pathlib import Path
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# ID du Google Sheet (depuis .env ou valeur par défaut)
SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "1-CBaU1y1DXM2JPBZrYet1X__Rz8lQJUCF1HLS1bP3Zc")
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"


def download_lexique():
    """Télécharge le lexique depuis Google Sheets."""
    print("📥 Téléchargement du lexique depuis Google Sheets...")
    try:
        df = pd.read_csv(CSV_URL)
        print(f"✅ {len(df)} termes téléchargés")
        return df.to_dict(orient="records")
    except Exception as e:
        print(f"❌ Erreur lors du téléchargement: {e}")
        return None


def save_lexique(lexique):
    """Sauvegarde le lexique en JSON."""
    with open("lexique.json", "w", encoding="utf-8") as f:
        json.dump(lexique, f, ensure_ascii=False, indent=2)
    print("✅ lexique.json généré")


def generate_audios(lexique):
    """Génère les fichiers audio pour chaque terme."""
    os.makedirs("audios", exist_ok=True)
    
    for item in lexique:
        mot = item.get("mot", "")
        if not mot:
            continue
            
        def_fr = item.get("definition_fr", "")
        exp_lo = item.get("explication_locale", "")
        
        texte = f"{def_fr}. {exp_lo}"
        fichier = f"audios/{mot}.mp3"
        
        if not Path(fichier).exists():
            try:
                tts = gTTS(text=texte, lang="fr")
                tts.save(fichier)
                print(f"🔊 Audio généré : {fichier}")
            except Exception as e:
                print(f"❌ Erreur audio pour '{mot}': {e}")
        else:
            print(f"⏭️  Audio existant : {fichier}")
    
    print("✅ Tous les audios sont prêts")


def main():
    """Point d'entrée principal."""
    print("=" * 50)
    print("🔄 SYNCHRONISATION DU LEXIQUE GLOTTO-BOT")
    print("=" * 50)
    
    # 1. Télécharger le lexique
    lexique = download_lexique()
    
    if lexique:
        # 2. Sauvegarder en JSON
        save_lexique(lexique)
        
        # 3. Générer les audios
        generate_audios(lexique)
        
        print("\n✅ Synchronisation terminée avec succès!")
    else:
        print("\n❌ Synchronisation échouée. Vérifiez votre connexion internet.")


if __name__ == "__main__":
    main()
