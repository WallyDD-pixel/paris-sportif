"""
Test de mise à jour complète avec tous les matchs.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from data_manager import DataManager
from auto_score_fetcher import AutoScoreFetcher
from score_fetcher import ScoreFetcher

print("=" * 80)
print("TEST DE MISE A JOUR COMPLETE")
print("=" * 80)

dm = DataManager()
fetcher = AutoScoreFetcher()

# Charger la clé RapidAPI
import json
rapidapi_key = None
try:
    with open('config.json', 'r') as f:
        config = json.load(f)
        rapidapi_key = config.get('rapidapi_key')
except:
    pass

score_fetcher = ScoreFetcher(rapidapi_key=rapidapi_key)

# Récupérer les matchs sans résultat
pending = dm.get_pending_matches()
print(f"\n{len(pending)} matchs sans resultat dans votre base\n")

# Afficher les matchs importants
print("Vos matchs principaux:")
for match in pending:
    if any(team in match['equipe_domicile'] or team in match['equipe_exterieur'] 
           for team in ['PSG', 'Lyon', 'Inter', 'Lazio', 'Barcelona', 'Braga', 'Feyenoord']):
        print(f"  - {match['equipe_domicile']} vs {match['equipe_exterieur']}")
        print(f"    Competition: {match.get('competition', 'N/A')}")
        print(f"    Date: {match.get('date', '')[:16]}")
        print()

# Récupérer les scores
print("\nRecuperation des scores...")
print("-" * 80)

# ESPN + OpenLigaDB
espn_scores = fetcher.get_all_scores_auto(days_back=3)
print(f"ESPN + OpenLigaDB: {len(espn_scores)} matchs")

# SportAPI7 (live)
live_scores = score_fetcher.get_scores_sportapi7(days_back=1)
print(f"SportAPI7 (live): {len(live_scores)} matchs")

# Combiner
all_scores = espn_scores + live_scores
print(f"TOTAL: {len(all_scores)} scores disponibles")

# Mettre à jour
print("\nMise a jour de la base de donnees...")
results = dm.update_match_results(all_scores)

print("\n" + "=" * 80)
print("RESULTAT")
print("=" * 80)
print(f"Matchs mis a jour: {results['updated_count']}/{len(pending)}")
print(f"Correspondances par nom: {results.get('matched_by_name', 0)}")
print(f"Taux de succes: {results['updated_count']/len(pending)*100:.1f}%")

# Montrer les matchs mis à jour
if results['updated_count'] > 0:
    print("\nMatchs mis a jour:")
    all_matches = dm.get_all_matches()
    for match in all_matches:
        if match.get('resultat') and match.get('date_resultat'):
            # C'est un match qui vient d'être mis à jour
            from datetime import datetime, timedelta
            try:
                date_result = datetime.fromisoformat(match['date_resultat'].replace('Z', '+00:00'))
                if (datetime.now() - date_result).seconds < 60:  # Mis à jour il y a moins d'une minute
                    print(f"  ✅ {match['equipe_domicile']} vs {match['equipe_exterieur']}")
                    print(f"     Score: {match['score_domicile']}-{match['score_exterieur']}")
                    print(f"     Resultat: {match['resultat']}")
            except:
                pass

print("\n" + "=" * 80)

