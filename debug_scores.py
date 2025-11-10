"""
Script de debug pour voir pourquoi les scores ne matchent pas
"""
import json
import sys
import io
from auto_score_fetcher import AutoScoreFetcher
from cache_manager import CacheManager
from datetime import datetime

# Fixer l'encodage pour Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("="*70)
print("DEBUG : Pourquoi les scores ne matchent pas ?")
print("="*70)

# Charger les matchs de la base
with open('data/matches.json', 'r', encoding='utf-8') as f:
    matches = json.load(f)

print(f"\n>> {len(matches)} matchs dans la base")

# Filtrer les matchs d'aujourd'hui sans résultat
today = datetime.now().strftime('%Y-%m-%d')
today_matches = [m for m in matches if m.get('date', '')[:10] == today and not m.get('resultat')]

print(f">> {len(today_matches)} matchs d'aujourd'hui sans resultat:\n")
for m in today_matches:
    print(f"   - {m.get('equipe_domicile')} vs {m.get('equipe_exterieur')}")
    print(f"     Competition: {m.get('competition', 'N/A')}")
    print(f"     Date: {m.get('date', 'N/A')}")
    print()

# Récupérer les scores depuis les APIs
print("\n" + "="*70)
print("Recuperation des scores depuis ESPN + OpenLigaDB...")
print("="*70 + "\n")

cache_manager = CacheManager()
fetcher = AutoScoreFetcher(cache_manager=cache_manager)

all_scores = fetcher.get_all_scores_auto(days_back=1, force_refresh=True)

print(f"\n>> {len(all_scores)} scores trouves dans les APIs\n")

# Afficher les 20 premiers scores pour comparaison
print("="*70)
print("Premiers scores trouves (pour comparaison):")
print("="*70 + "\n")

for i, score in enumerate(all_scores[:20], 1):
    home = score.get('equipe_domicile', 'N/A')
    away = score.get('equipe_exterieur', 'N/A')
    competition = score.get('competition', 'N/A')
    date = score.get('date', 'N/A')[:10] if score.get('date') else 'N/A'
    
    print(f"{i}. {home} vs {away}")
    print(f"   Competition: {competition}")
    print(f"   Date: {date}")
    print()

# Essayer de trouver des correspondances manuellement
print("\n" + "="*70)
print("Recherche de correspondances possibles...")
print("="*70 + "\n")

for match in today_matches:
    home = match.get('equipe_domicile', '').lower()
    away = match.get('equipe_exterieur', '').lower()
    
    print(f"\nCherche: {match.get('equipe_domicile')} vs {match.get('equipe_exterieur')}")
    
    found = []
    for score in all_scores:
        score_home = score.get('equipe_domicile', '').lower()
        score_away = score.get('equipe_exterieur', '').lower()
        
        # Recherche flexible
        if (home in score_home or score_home in home) and \
           (away in score_away or score_away in away):
            found.append(score)
    
    if found:
        print(f"  >> CORRESPONDANCES POSSIBLES ({len(found)}):")
        for f in found[:3]:  # Max 3
            print(f"     - {f.get('equipe_domicile')} vs {f.get('equipe_exterieur')}")
            print(f"       Score: {f.get('score_domicile', '?')}-{f.get('score_exterieur', '?')}")
    else:
        print(f"  >> AUCUNE CORRESPONDANCE TROUVEE")

print("\n" + "="*70)
print("FIN DU DEBUG")
print("="*70)

