"""
Chercher des APIs pour les compétitions manquantes.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import requests

print("=" * 80)
print("RECHERCHE D'APIS POUR COMPETITIONS MANQUANTES")
print("=" * 80)

# Compétitions à couvrir
print("\nCompetitions manquantes:")
print("  - Ekstraklasa (Pologne)")
print("  - Brazil Serie B")
print("  - Swiss Superleague")
print("  - Veikkausliiga (Finlande)")

# Test d'APIs alternatives
apis = [
    {
        'name': 'API-FOOTBALL-BETA (gratuit)',
        'url': 'https://apiv3.apifootball.com/',
        'params': {'action': 'get_events', 'from': '2025-11-09', 'to': '2025-11-09', 'APIkey': 'demo'}
    },
    {
        'name': 'Football-Data.org Swiss',
        'url': 'https://api.football-data.org/v4/competitions/BSA/matches',
        'params': {'dateFrom': '2025-11-08', 'dateTo': '2025-11-09'}
    },
    {
        'name': 'Footystats (gratuit)',
        'url': 'https://api.footystats.org/matches',
        'params': {}
    },
]

for api in apis:
    print(f"\n{api['name']}")
    print("-" * 80)
    
    try:
        resp = requests.get(api['url'], params=api['params'], timeout=10)
        print(f"Status: {resp.status_code}")
        
        if resp.status_code == 200:
            try:
                data = resp.json()
                if isinstance(data, list):
                    print(f"[OK] {len(data)} elements")
                elif isinstance(data, dict):
                    if 'matches' in data:
                        print(f"[OK] {len(data['matches'])} matchs")
                    else:
                        print(f"[OK] Cles: {list(data.keys())[:5]}")
            except:
                print("[OK] Reponse recue (pas JSON)")
        else:
            print(f"[X] Erreur {resp.status_code}")
    except Exception as e:
        print(f"[X] Erreur: {str(e)}")

print("\n" + "=" * 80)
print("SOLUTION PROPOSEE")
print("=" * 80)
print("\nPour les 25 matchs restants (competitions non couvertes):")
print("\n1. RAPIDE : Ajout manuel (2 min pour 25 matchs)")
print("   python ajouter_resultats_rapide.py")
print("\n2. AUTOMATIQUE : API-Football (gratuit avec inscription)")
print("   https://rapidapi.com/api-sports/api/api-football")
print("   Couvre TOUTES les competitions mondiales")
print("\n" + "=" * 80)

