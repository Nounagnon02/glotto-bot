import csv
import os

# Liste des termes à ajouter par matière
# Format: (mot, traduction_fon_suggeree, explication_suggeree)
TERMES = {
    "Physique": [
        ("énergie cinétique", "Hlɔnhlɔn wezun tɔn", "L'énergie qu'a un objet quand il bouge."),
        ("énergie potentielle", "Hlɔnhlɔn e ɖo te", "L'énergie stockée prête à être utilisée (comme un ressort)."),
        ("optique", "Nǔ kpɔnkpɔn", "Science de la lumière et de la vision."),
        ("lumière", "Weziza", "Ce qui nous permet de voir."),
        ("réflexion", "Nǔ kpɔ́n ɖo mɛ", "Quand la lumière rebondit sur un miroir."),
        ("réfraction", "Weziza gbigbá", "Quand la lumière change de direction dans l'eau."),
        ("spectre", "Sinmɛ weziza tɔn", "L'arc-en-ciel des couleurs de la lumière."),
        ("lentille", "Awunmɛ kpnɔnu", "Verre courbe pour mieux voir (lunettes)."),
        ("interférence", "Nǔ xixa", "Quand deux ondes se mélangent."),
        ("diffraction", "Weziza fífá", "Quand la lumière contourne un obstacle."),
        ("thermodynamique", "Zogbɛ́ kplɔnkplɔn", "Étude de la chaleur et du travail."),
        ("entropie", "Nǔ gblégblé", "Mesure du désordre."),
        ("cycle", "Nǔ lílɛ́", "Série d'événements qui se répètent."),
        ("moteur", "Mɔ", "Machine qui crée du mouvement."),
        ("rendement", "Sinsɛn", "Efficacité d'une machine."),
        ("électromagnétisme", "Myɔ́ kpo gankwɛ kpo", "Relation entre électricité et aimants."),
        ("champ magnétique", "Fí e gankwɛ nɔ wazɔ ɖe", "Zone d'influence d'un aimant."),
        ("induction", "Myɔ́ dindɔn", "Créer du courant avec un aimant."),
        ("flux", "Nǔ sisa", "Quantité de champ qui traverse une surface."),
        ("bobine", "Kàn kplé", "Fil enroulé pour faire un aimant."),
        ("mécanique", "Mɔ zɔ́", "Étude du mouvement des objets."),
        ("trajectoire", "Ali", "Le chemin suivi par un objet."),
        ("rotation", "Lilɛ", "Tourner sur soi-même."),
        ("translation", "Yiyi", "Glisser sans tourner."),
        ("équilibre", "Nǔ jlɛjlɛ", "Quand rien ne bouge, tout est stable."),
        ("levier", "Kpo", "Bâton pour soulever du lourd."),
        ("poulie", "Kɛkɛ", "Roue pour tirer une corde."),
        ("inertie", "Nǔ nɔnɔ", "Résistance à bouger ou s'arrêter."),
        ("quantité de mouvement", "Wezun hlɔnhlɔn", "Masse fois vitesse."),
        ("choc", "Kiké", "Quand deux objets se cognent.")
    ],
    "Chimie": [
        ("tableau périodique", "Atɔmu lɛ sín wema", "La carte de tous les éléments chimiques."),
        ("élément", "Nǔ taji", "Une sorte d'atome pur (Or, Fer, Oxygène)."),
        ("composé", "Nǔ zɛnzɛn", "Plusieurs éléments collés ensemble (Eau, Sel)."),
        ("mélange", "Nǔ kplékplé", "Choses mises ensemble sans coller (Sable et eau)."),
        ("distillation", "Sin yiyà", "Séparer l'alcool de l'eau en chauffant."),
        ("filtration", "Nǔ yiyà", "Passer à travers un filtre."),
        ("oxydation", "Gàn dudu", "Quand le fer rouille à cause de l'air."),
        ("réduction", "Nǔ ɖíɖè", "Contraire de l'oxydation."),
        ("pH", "Jlɛjlɛ ácídù", "Mesure si c'est acide ou basique."),
        ("sel", "Jɛ", "Produit d'un acide et d'une base."),
        ("catalyseur", "Nǔ yiya nǔ", "Ce qui accélère une réaction sans s'user."),
        ("enzyme", "Nǔ vɛ́", "Catalyseur dans le corps vivant."),
        ("polymère", "Plastiki", "Longue chaîne de molécules (plastique)."),
        ("monomère", "Nǔ kpɛvi", "Un seul maillon de la chaîne."),
        ("solvant", "Nǔ sinsi", "Liquide qui dissout (eau, acétone)."),
        ("soluté", "Nǔ sinsi", "Ce qui est dissous (sucre, sel)."),
        ("concentration", "Nǔ sín syɛnsyɛn", "Combien de sucre il y a dans l'eau."),
        ("saturation", "Nǔ gɔ́", "Quand on ne peut plus dissoudre de sucre."),
        ("précipité", "Nǔ jɛ dò", "Solide qui apparaît dans un liquide."),
        ("liaison ionique", "Kan gbigbó", "Lien fort par électricité."),
        ("liaison covalente", "Kan mámá", "Lien fort par partage."),
        ("métal", "Gàn", "Matière dure et brillante qui conduit l'électricité."),
        ("alliage", "Gàn zɛnzɛn", "Mélange de métaux (Bronze, Laiton)."),
        ("gaz", "Jǐ", "État de la matière comme l'air."),
        ("liquide", "Sin", "État de la matière comme l'eau."),
        ("solide", "Nǔ syɛnsyɛn", "État de la matière dur."),
        ("plasma", "Myɔ́ jǐ", "Gaz électrisé (Soleil, éclairs)."),
        ("radioactivité", "Weziza hlɔnhlɔn", "Rayonnement dangereux du noyau."),
        ("isotope", "Nɔví atɔmu", "Atome jumeau mais poids différent."),
        ("demi-vie", "Hwenu", "Temps pour que la moitié disparaisse.")
    ],
    "SVT": [
        ("microscope", "Nǔ kpɔ́n mɔ", "Lunette pour voir le tout petit."),
        ("virus", "Nǔ kwiji", "Plus petit qu'une cellule, rend malade."),
        ("bactérie", "Nǔ kwiji", "Petit être vivant microscopique."),
        ("vaccin", "Gbehwin", "Piqûre pour apprendre au corps à se défendre."),
        ("immunité", "Wǔ cyɔncyɔn", "Quand le corps sait se défendre."),
        ("anticorps", "Wǔ cyɔncyɔn nǔ", "Soldats du corps contre les maladies."),
        ("hormone", "Wěma wǔ tɔn", "Message chimique dans le sang."),
        ("neurone", "Tamɛ kàn", "Cellule du cerveau."),
        ("synapse", "Kàn kplé", "Connexion entre deux neurones."),
        ("cerveau", "Tamɛ", "Chef du corps dans la tête."),
        ("coeur", "Dwi", "Pompe du sang."),
        ("poumon", "Fɔn", "Sac pour respirer."),
        ("estomac", "Xo", "Sac pour digérer."),
        ("foie", "Funnɔ", "Usine chimique du corps."),
        ("rein", "Ayr", "Filtre du sang (pipi)."),
        ("muscle", "Lǎn", "Moteur pour bouger les os."),
        ("squelette", "Xú", "Charpente d'os."),
        ("évolution", "Hhuzu", "Changement des espèces sur longtemps."),
        ("sélection naturelle", "Nǔ ɖagbe sísɔ́", "Les meilleurs survivent."),
        ("fossile", "Xú xóxó", "Os transformé en pierre."),
        ("génétique", "Kún kplɔnkplɔn", "Science de l'hérédité."),
        ("mutation", "Hhuzu gblégblé", "Changement accidentel dans l'ADN."),
        ("clonage", "Mɛ ɖiɖe", "Copier un être vivant à l'identique."),
        ("écologie", "Ayikúngban kplɔnkplɔn", "Étude de la nature."),
        ("pollinisation", "Sɛ́xwɛ́", "Quand les abeilles mettent du pollen."),
        ("germination", "Kún wu", "Quand la graine pousse."),
        ("reproduction", "Kún sísɔ́", "Faire des bébés."),
        ("sexuée", "Asú kpo asì kpo", "Avec papa et maman."),
        ("asexuée", "Mɛɖokpo", "Tout seul (comme les bactéries)."),
        ("chaine alimentaire", "Nǔ ɖuɖu", "Qui mange qui dans la nature.")
    ],
    "Mathématiques": [
        ("théorème", "Nǔ dɔdó", "Règle prouvée vraie."),
        ("axiome", "Nǔ dɔdó", "Règle de base acceptée sans preuve."),
        ("géométrie", "Ayikúngban jlɛjlɛ", "Étude des formes."),
        ("triangle", "To tɛnwe", "Forme à 3 côtés."),
        ("cercle", "Nǔ gbigbá", "Rond parfait."),
        ("carré", "To tɛnwe", "Boîte parfaite à 4 côtés."),
        ("angle", "Kɔ́ji", "Coin entre deux lignes."),
        ("droite", "Ali tlɔlɔ", "Ligne sans fin."),
        ("segment", "Ali", "Morceau de ligne."),
        ("point", "Dot", "Position précise."),
        ("coordonnées", "Fí", "Adresse (x, y) d'un point."),
        ("graphe", "Nǔ kíkɛ́", "Dessin d'une fonction."),
        ("axe", "Kpo", "Ligne de référence."),
        ("origine", "Bǐbɛ́", "Le point zéro."),
        ("infini", "Nǔ ma ɖó fó", "Qui ne s'arrête jamais."),
        ("limite", "Dogbó", "Mur invisible qu'on approche."),
        ("suite", "Nǔ kplé", "Liste de nombres qui se suivent."),
        ("matrice", "Wěma", "Tableau de nombres."),
        ("logarithme", "Nǔ jlɛjlɛ", "Fonction inverse de l'exponentielle."),
        ("exponentielle", "Nǔ jíji", "Fonction qui grandit très vite."),
        ("trigonométrie", "Triangle kplɔnkplɔn", "Étude des triangles (sinus, cosinus)."),
        ("sinus", "Sín", "Rapport côté opposé / hypoténuse."),
        ("cosinus", "Kɔ́s", "Rapport côté adjacent / hypoténuse."),
        ("tangente", "Tàn", "Pente d'une droite."),
        ("statistique", "Nǔ xixa", "Étude des données."),
        ("moyenne", "Tɛntin", "Valeur centrale."),
        ("médiane", "Tɛntin", "Valeur du milieu."),
        ("écart-type", "Vo", "Dispersion des notes."),
        ("numérateur", "Nǔ ɖo aga", "Nombre du haut dans une fraction."),
        ("dénominateur", "Nǔ ɖo dò", "Nombre du bas dans une fraction.")
    ]
}

def generate_csv():
    filename = "lexique_expansion.csv"
    headers = [
        "mot", "matiere", "definition_fr", "traduction_fon", 
        "explication_locale", "confiance", "traduction_yoruba", 
        "exemple_fr", "exemple_fon", "exemple_yoruba"
    ]
    
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        count = 0
        for matiere, liste in TERMES.items():
            for mot, trad_fon, explication in liste:
                row = [
                    mot,                        # mot
                    matiere,                    # matiere
                    f"Définition de {mot}...",  # definition_fr (à affiner)
                    trad_fon,                   # traduction_fon (suggestion)
                    explication,                # explication_locale
                    "à vérifier",               # confiance
                    f"Traduction Yoruba de {mot}", # traduction_yoruba
                    f"Phrase avec {mot}.",      # exemple_fr
                    f"Exemple Fon {mot}...",    # exemple_fon
                    f"Exemple Yoruba {mot}..."  # exemple_yoruba
                ]
                writer.writerow(row)
                count += 1
                
    print(f"✅ Fichier '{filename}' généré avec {count} termes.")
    print("👉 Importez ce fichier dans votre Google Sheet.")

if __name__ == "__main__":
    generate_csv()
