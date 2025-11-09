"""
Vérifier si les matchs spécifiques sont trouvés dans ESPN.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from auto_score_fetcher import AutoScoreFetcher
from data_manager import DataManager

print("=" * 80)
print("VERIFICATION DES MATCHS SPECIFIQUES")
print("=" * 80)

# Matchs à vérifier (ceux visibles dans l'image)
matchs_a_verifier = [
    ("Legia Warszawa", "Nieciecza", "Ekstraklasa"),
    ("Paysandu", "Coritiba", "Brazil Série B"),
    ("FC Basel", "FC Lugano", "Swiss Superleague"),
]

# Récupérer les scores ESPN
print("\nRecuperation des scores ESPN...")
fetcher = AutoScoreFetcher()
espn_scores = fetcher.get_scores_espn()

print(f"ESPN a {len(espn_scores)} matchs\n")

# Chercher chaque match
print("=" * 80)
print("RECHERCHE DES MATCHS")
print("=" * 80)

for home, away, comp in matchs_a_verifier:
    print(f"\nRecherche: {home} vs {away} ({comp})")
    print("-" * 80)
    
    found = False
    
    # Chercher dans ESPN
    for espn_match in espn_scores:
        espn_home = espn_match['equipe_domicile'].lower()
        espn_away = espn_match['equipe_exterieur'].lower()
        
        if home.lower() in espn_home or espn_home in home.lower():
            if away.lower() in espn_away or espn_away in away.lower():
                print(f"  [OK] Trouve dans ESPN:")
                print(f"       {espn_match['equipe_domicile']} vs {espn_match['equipe_exterieur']}")
                print(f"       Score: {espn_match['score_domicile']}-{espn_match['score_exterieur']}")
                print(f"       Competition: {espn_match.get('competition', 'N/A')}")
                found = True
                break
    
    if not found:
        print(f"  [X] PAS trouve dans ESPN")
        print(f"      Raison: Competition '{comp}' pas couverte par ESPN")

# Afficher les compétitions ESPN disponibles
print("\n\n" + "=" * 80)
print("COMPETITIONS ESPN DISPONIBLES AUJOURD'HUI")
print("=" * 80)

competitions = {}
for match in espn_scores:
    comp = match.get('competition', 'Inconnu')
    if comp not in competitions:
        competitions[comp] = []
    competitions[comp].append(match)

print(f"\nESPN couvre {len(competitions)} competitions:\n")

# Chercher les compétitions pertinentes
for comp_name in sorted(competitions.keys()):
    if any(keyword in comp_name.lower() for keyword in ['brazil', 'bresil', 'swiss', 'suisse', 'poland', 'pologne']):
        print(f"  {comp_name}: {len(competitions[comp_name])} matchs")

print("\n" + "=" * 80)

