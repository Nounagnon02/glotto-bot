#!/usr/bin/env python3
"""
Script pour générer les fichiers audio pour tous les termes du lexique.
Génère 3 fichiers par terme :
- {mot}_fr.mp3 : Définition + Exemple FR (gTTS)
- {mot}_fon.mp3 : Traduction Fon + Explication + Exemple Fon (Facebook MMS Fon)
- {mot}_yo.mp3 : Traduction Yoruba + Exemple Yoruba (Facebook MMS Yoruba)

Optimisation RAM : Les modèles sont chargés séquentiellement (Fon -> Yoruba -> FR).

Usage:
    python scripts/generate_audios.py [--force]
"""

import json
import os
import sys
import argparse
from pathlib import Path
import gc

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gtts import gTTS

HAS_MMS = False
try:
    import torch
    import soundfile as sf
    from transformers import VitsModel, AutoTokenizer
    HAS_MMS = True
except ImportError:
    print("⚠️ Bibliothèques IA manquantes (transformers, torch). Seul gTTS fonctionnera.")


def load_lexique():
    lexique_path = Path(__file__).parent.parent / "lexique.json"
    with open(lexique_path, "r", encoding="utf-8") as f:
        return json.load(f)

def clean_mot_filename(mot):
    return mot.replace(" ", "_")

def generate_gtts_audio(filepath, text, lang="fr"):
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(str(filepath))
        return True
    except Exception as e:
        print(f"❌ Erreur gTTS ({lang}): {e}")
        return False

try:
    from pydub import AudioSegment
except ImportError:
    print("⚠️ pydub manquant. Install: pip install pydub")

def generate_mms_audio(model, tokenizer, filepath, text):
    if not HAS_MMS or model is None:
        return False
    try:
        inputs = tokenizer(text, return_tensors="pt")
        with torch.no_grad():
            output = model(**inputs).waveform
        
        # 1. Générer WAV temporaire
        wav_path = str(filepath).replace(".mp3", ".wav")
        sf.write(wav_path, output.numpy().T, model.config.sampling_rate)
        
        # 2. Convertir en MP3 pour WhatsApp
        # WhatsApp préfère MP3/OGG. WAV passe mal via Twilio MediaUrl parfois.
        audio = AudioSegment.from_wav(wav_path)
        audio.export(str(filepath), format="mp3")
        
        # 3. Supprimer le WAV temporaire
        os.remove(wav_path)
        return True
    except Exception as e:
        print(f"❌ Erreur MMS/Conversion: {e}")
        return False

def run_pass_fon(lexique, output_dir, force):
    """Passe 1 : Génération Fon (MMS)"""
    print("\n🟣 [PASSE 1/3] Génération Fon (MMS)...")
    if not HAS_MMS:
        print("⏩ Ignoré (libs manquantes)")
        return

    try:
        print("⏳ Chargement modèle Fon (facebook/mms-tts-fon)...")
        tokenizer = AutoTokenizer.from_pretrained("facebook/mms-tts-fon")
        model = VitsModel.from_pretrained("facebook/mms-tts-fon")
        print("✅ Modèle Fon chargé !")
    except Exception as e:
        print(f"❌ Echec chargement modèle Fon: {e}")
        return

    count = 0
    for item in lexique:
        mot = item["mot"]
        # On refait du .mp3 (mais VRAI mp3 cette fois)
        path = output_dir / f"{clean_mot_filename(mot)}_fon.mp3"
        
        if force or not path.exists():
            text = f"{item.get('traduction_fon', '')}. {item.get('exemple_fon', '')}"
            if generate_mms_audio(model, tokenizer, path, text):
                print(f"🇧🇯 Généré (MP3): {mot}")
                count += 1
            else:
                print(f"❌ Echec Fon: {mot}")
    
    print(f"Terminé : {count} fichiers Fon générés.")
    # Nettoyage mémoire
    del model
    del tokenizer
    gc.collect()

def run_pass_yoruba(lexique, output_dir, force):
    """Passe 2 : Génération Yoruba (MMS)"""
    print("\n🟢 [PASSE 2/3] Génération Yoruba (MMS)...")
    if not HAS_MMS:
        print("⏩ Ignoré (libs manquantes)")
        return

    try:
        print("⏳ Chargement modèle Yoruba (facebook/mms-tts-yor)...")
        tokenizer = AutoTokenizer.from_pretrained("facebook/mms-tts-yor")
        model = VitsModel.from_pretrained("facebook/mms-tts-yor")
        print("✅ Modèle Yoruba chargé !")
    except Exception as e:
        print(f"❌ Echec chargement modèle Yoruba: {e}")
        return

    count = 0
    for item in lexique:
        mot = item["mot"]
        path = output_dir / f"{clean_mot_filename(mot)}_yo.mp3"
        
        if force or not path.exists():
            text = f"{item.get('traduction_yoruba', '')}. {item.get('exemple_yoruba', '')}"
            if generate_mms_audio(model, tokenizer, path, text):
                print(f"🇳🇬 Généré (MP3): {mot}")
                count += 1
            else:
                # Fallback FR pour Yoruba si échec MMS
                print(f"⚠️ Echec MMS Yoruba pour {mot}, fallback FR")
                generate_gtts_audio(path, text, lang="fr")
        else:
             print(f"⏭️ Existant: {mot} (Yoruba)")
    
    print(f"Terminé : {count} fichiers Yoruba générés.")
    del model
    del tokenizer
    gc.collect()

def run_pass_fr(lexique, output_dir, force):
    """Passe 3 : Génération Français (gTTS)"""
    print("\n🔵 [PASSE 3/3] Génération Français (gTTS)...")
    count = 0
    for item in lexique:
        mot = item["mot"]
        path_fr = output_dir / f"{clean_mot_filename(mot)}_fr.mp3"
        
        # FR
        if force or not path_fr.exists():
            text = f"{mot}. {item.get('definition_fr', '')}. Par exemple : {item.get('exemple_fr', '')}"
            if generate_gtts_audio(path_fr, text, lang="fr"):
                print(f"🇫🇷 Généré: {mot}")
                count += 1
        
        # Fallback Fon si manquant (si passe 1 a échoué ou libs manquantes)
        # Fallback Fon si manquant (si passe 1 a échoué ou libs manquantes)
        # On vérifie d'abord si le fichier WAV (MMS) existe
        path_fon_wav = output_dir / f"{clean_mot_filename(mot)}_fon.wav"
        path_fon_mp3 = output_dir / f"{clean_mot_filename(mot)}_fon.mp3"
        
        if not path_fon_wav.exists() and not path_fon_mp3.exists():
            text = f"En Fon : {item.get('traduction_fon', '')}. Explication : {item.get('explication_locale', '')}"
            generate_gtts_audio(path_fon_mp3, text, lang="fr")
            print(f"🇧🇯 Fallback FR pour Fon: {mot}")

    print(f"Terminé : {count} fichiers FR générés.")

def main():
    parser = argparse.ArgumentParser(description="Générateur audio multi-langues optimisé")
    parser.add_argument("--force", "-f", action="store_true", help="Forcer régénération")
    parser.add_argument("--output", "-o", default="audios", help="Dossier de sortie")
    args = parser.parse_args()
    
    output_dir = Path(__file__).parent.parent / args.output
    output_dir.mkdir(exist_ok=True)
    lexique = load_lexique()
    
    print(f"🎧 Démarrage génération optimisée ({len(lexique)} mots)...")
    
    # Exécution séquentielle
    run_pass_fon(lexique, output_dir, args.force)
    run_pass_yoruba(lexique, output_dir, args.force)
    run_pass_fr(lexique, output_dir, args.force)
    
    print("\n✅ Génération globale terminée !")

if __name__ == "__main__":
    main()
