"""
Test de l'algorithme de correspondance des noms d'équipes.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from data_manager import DataManager
from auto_score_fetcher import AutoScoreFetcher

print("=" * 80)
print("TEST DE CORRESPONDANCE DES NOMS D'EQUIPES")
print("=" * 80)

# Charger les matchs sans résultat
dm = DataManager()
pending = dm.get_pending_matches()

print(f"\nVous avez {len(pending)} matchs sans resultat dans votre base.\n")

# Récupérer les scores disponibles
print("Recuperation des scores depuis les APIs...")
fetcher = AutoScoreFetcher()
api_scores = fetcher.get_all_scores_auto(days_back=3)

print(f"\n{len(api_scores)} scores trouves dans les APIs\n")

# Tester les correspondances
print("=" * 80)
print("TEST DE CORRESPONDANCES")
print("=" * 80)

matches_found = 0
matches_not_found = 0

for match in pending[:10]:  # Tester les 10 premiers
    home = match['equipe_domicile']
    away = match['equipe_exterieur']
    match_date = match.get('date', '')[:10]
    
    print(f"\nRecherche: {home} vs {away} ({match_date})")
    
    found = False
    for api_match in api_scores:
        api_home = api_match['equipe_domicile']
        api_away = api_match['equipe_exterieur']
        api_date = api_match.get('date', '')[:10]
        
        if (dm._teams_match(home, api_home) and 
            dm._teams_match(away, api_away) and 
            match_date == api_date):
            
            print(f"  [OK] Trouve dans API:")
            print(f"       {api_home} vs {api_away}")
            print(f"       Score: {api_match['score_domicile']}-{api_match['score_exterieur']}")
            print(f"       Source: {api_match['source']}")
            found = True
            matches_found += 1
            break
    
    if not found:
        print(f"  [X] NON TROUVE dans les APIs")
        print(f"      Competition: {match.get('competition', 'N/A')}")
        matches_not_found += 1

print("\n" + "=" * 80)
print("RESUME")
print("=" * 80)
print(f"Correspondances trouvees: {matches_found}/10")
print(f"Non trouvees: {matches_not_found}/10")
print(f"\nTaux de correspondance: {matches_found*10}%")
print("=" * 80)

