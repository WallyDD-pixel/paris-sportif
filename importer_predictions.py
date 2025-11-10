"""
Script pour importer les prédictions sauvegardées depuis message.txt
"""
import json
import sys
import io

# Fixer l'encodage pour Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Lire le fichier de prédictions
predictions_file = r"c:\Users\lespcdewarren\Downloads\message.txt"
matches_file = "data/matches.json"

print(">> Lecture des predictions...")
with open(predictions_file, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Parser les prédictions
predictions_data = {}
for line in lines[1:]:  # Skip header
    parts = line.strip().split('\t')
    if len(parts) >= 4:
        match_name = parts[0]
        competition = parts[1]
        prediction = parts[3]  # D, N ou E
        confidence = parts[4].replace('%', '').strip()
        
        # Extraire les noms d'équipes
        if ' vs ' in match_name:
            home, away = match_name.split(' vs ')
            predictions_data[match_name] = {
                'home': home.strip(),
                'away': away.strip(),
                'competition': competition,
                'prediction': prediction,
                'confidence': float(confidence) if confidence else 0.0
            }

print(f">> {len(predictions_data)} predictions trouvees dans le fichier")

# Charger matches.json
print(">> Chargement de matches.json...")
with open(matches_file, 'r', encoding='utf-8') as f:
    matches = json.load(f)

print(f">> {len(matches)} matchs dans la base")

# Matcher et ajouter les prédictions
updated_count = 0
for match in matches:
    home = match.get('equipe_domicile', '')
    away = match.get('equipe_exterieur', '')
    match_name = f"{home} vs {away}"
    
    # Chercher une correspondance
    for pred_name, pred_data in predictions_data.items():
        if (pred_data['home'] in home or home in pred_data['home']) and \
           (pred_data['away'] in away or away in pred_data['away']):
            
            # Ajouter la prédiction au match
            match['best_bet'] = {
                'pari': pred_data['prediction'],
                'cote': match.get(f"cote_{'domicile' if pred_data['prediction'] == 'D' else 'nul' if pred_data['prediction'] == 'N' else 'exterieur'}", 0),
                'probabilite': pred_data['confidence'] / 100.0,
                'valeur_attendue': 0.10,  # Valeur par défaut
                'confiance': pred_data['confidence'] / 100.0
            }
            
            # Vérifier si la prédiction est correcte (pour TOUS les matchs avec résultat, même si completed n'existe pas)
            if match.get('resultat'):
                match['prediction_correcte'] = (
                    pred_data['prediction'] == match['resultat']
                )
                print(f"   -> Prediction: {pred_data['prediction']}, Resultat: {match['resultat']}, Correct: {match['prediction_correcte']}")
            
            updated_count += 1
            print(f">> Match trouve: {match_name} -> Prediction: {pred_data['prediction']}")
            break

print(f"\n>> {updated_count} matchs mis a jour avec les predictions")

# Sauvegarder
print(">> Sauvegarde de matches.json...")
with open(matches_file, 'w', encoding='utf-8') as f:
    json.dump(matches, f, indent=2, ensure_ascii=False)

print(">> TERMINE ! Les predictions ont ete importees.")
print(">> Tu peux maintenant archiver la journee dans l'application.")

