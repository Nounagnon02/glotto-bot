import json

# Charger l'ancien lexique
with open("lexique.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Enrichir chaque entrée
for item in data:
    mot = item["mot"]
    
    # Ajouter Yoruba générique
    if "traduction_yoruba" not in item:
        item["traduction_yoruba"] = f"Traduction de {mot} (à compléter)"
        
    # Ajouter Exemples
    if "exemple_fr" not in item:
        item["exemple_fr"] = f"Exemple d'utilisation de {mot} en contexte scientifique."
    
    if "exemple_fon" not in item:
        item["exemple_fon"] = f"Kpɔnd'ewu {mot} tɔn."
        
    if "exemple_yoruba" not in item:
        item["exemple_yoruba"] = f"Apeere fun {mot}."

# Sauvegarder
with open("lexique.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

print(f"✅ {len(data)} termes mis à jour avec champs Yoruba/Exemples.")
