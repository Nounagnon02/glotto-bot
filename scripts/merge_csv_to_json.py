import csv
import json
import os
from pathlib import Path

def merge_lexique():
    # Chemins des fichiers
    base_dir = Path(__file__).parent.parent
    csv_path = base_dir / "lexique_expansion.csv"
    json_path = base_dir / "lexique.json"
    
    if not csv_path.exists():
        print("❌ Erreur: Le fichier CSV n'existe pas.")
        return
    
    # Charger le lexique existant
    print("📖 Lecture du lexique actuel...")
    current_lexique = []
    if json_path.exists():
        with open(json_path, "r", encoding="utf-8") as f:
            current_lexique = json.load(f)
            
    # Créer un set des mots existants pour éviter les doublons (insensible à la casse)
    existing_words = {item["mot"].lower().strip() for item in current_lexique}
    
    # Lire le CSV et ajouter les nouveaux mots
    print("📥 Lecture du fichier CSV d'expansion...")
    new_items = []
    count_added = 0
    count_skipped = 0
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mot = row["mot"].strip()
            if not mot:
                continue
                
            if mot.lower() in existing_words:
                count_skipped += 1
                continue
            
            # Nettoyer et structurer les données
            new_item = {
                "mot": mot,
                "matiere": row.get("matiere", "Autre"),
                "definition_fr": row.get("definition_fr", ""),
                "traduction_fon": row.get("traduction_fon", ""),
                "explication_locale": row.get("explication_locale", ""),
                "confiance": row.get("confiance", "à vérifier"),
                "traduction_yoruba": row.get("traduction_yoruba", ""),
                "exemple_fr": row.get("exemple_fr", ""),
                "exemple_fon": row.get("exemple_fon", ""),
                "exemple_yoruba": row.get("exemple_yoruba", "")
            }
            new_items.append(new_item)
            count_added += 1
    
    # Fusionner
    final_lexique = current_lexique + new_items
    
    # Sauvegarder
    print(f"💾 Sauvegarde de {len(final_lexique)} termes dans lexique.json...")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(final_lexique, f, ensure_ascii=False, indent=4)
        
    print("-" * 40)
    print(f"✅ Fusion terminée !")
    print(f"📊 Mots initiaux : {len(current_lexique)}")
    print(f"➕ Mots ajoutés  : {count_added}")
    print(f"⏩ Doublons ignorés : {count_skipped}")
    print(f"📊 Total final   : {len(final_lexique)}")
    print("-" * 40)

if __name__ == "__main__":
    merge_lexique()
