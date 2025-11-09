"""
Test d'APIs spécifiques pour les compétitions manquantes.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import requests
import json
from datetime import datetime, timedelta

print("=" * 80)
print("TEST D'APIS POUR COMPETITIONS SPECIFIQUES")
print("=" * 80)

apis = [
    {
        'name': 'ESPN Soccer ALL (tous championnats)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer UEFA (Champions League, Europa)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Spain (La Liga)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Italy (Serie A)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/ita.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer France (Ligue 1)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/fra.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Portugal (Primeira Liga)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/por.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Argentina (Primera)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/arg.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Brazil (Brasileirao)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/bra.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Mexico (Liga MX)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/mex.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Soccer Netherlands (Eredivisie)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/ned.1/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Basketball NBA',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'ESPN Basketball NCAAB',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard',
        'test': lambda d: len(d.get('events', [])) if 'events' in d else 0
    },
    {
        'name': 'Football-Data.org Championship (sans cle)',
        'url': 'https://api.football-data.org/v4/competitions/ELC/matches',
        'test': lambda d: len(d.get('matches', [])) if 'matches' in d else 0
    },
]

results_summary = {}

for api in apis:
    print(f"\n{api['name']}")
    print("-" * 80)
    
    try:
        response = requests.get(api['url'], timeout=10)
        
        if response.status_code == 200:
            try:
                data = response.json()
                count = api['test'](data)
                
                if count > 0:
                    print(f"[OK] {count} matchs trouves")
                    results_summary[api['name']] = count
                    
                    # Montrer un exemple
                    if 'events' in data and data['events']:
                        event = data['events'][0]
                        comps = event.get('competitions', [])
                        if comps:
                            competitors = comps[0].get('competitors', [])
                            if len(competitors) >= 2:
                                home = next((c for c in competitors if c.get('homeAway') == 'home'), {})
                                away = next((c for c in competitors if c.get('homeAway') == 'away'), {})
                                print(f"    Exemple: {home.get('team', {}).get('displayName', '?')} vs {away.get('team', {}).get('displayName', '?')}")
                else:
                    print("[OK] API fonctionnelle, mais 0 matchs aujourd'hui")
            except:
                print("[X] Erreur parsing JSON")
        else:
            print(f"[X] Status {response.status_code}")
    
    except Exception as e:
        print(f"[X] Erreur: {str(e)}")

print("\n\n" + "=" * 80)
print("RESUME DES APIS FONCTIONNELLES")
print("=" * 80)

if results_summary:
    total_matches = sum(results_summary.values())
    print(f"\n{len(results_summary)} API(s) avec des matchs : {total_matches} matchs au total\n")
    
    for api_name, count in sorted(results_summary.items(), key=lambda x: x[1], reverse=True):
        print(f"  [OK] {api_name:50} : {count} matchs")
    
    print("\n" + "=" * 80)
    print("COMPETITIONS COUVERTES:")
    print("=" * 80)
    
    covered = []
    if any('Netherlands' in k for k in results_summary.keys()):
        covered.append("Eredivisie (Pays-Bas)")
    if any('Argentina' in k for k in results_summary.keys()):
        covered.append("Primera Division (Argentine)")
    if any('Brazil' in k for k in results_summary.keys()):
        covered.append("Brasileirao (Bresil)")
    if any('Portugal' in k for k in results_summary.keys()):
        covered.append("Primeira Liga (Portugal)")
    if any('France' in k for k in results_summary.keys()):
        covered.append("Ligue 1 (France)")
    if any('Mexico' in k for k in results_summary.keys()):
        covered.append("Liga MX (Mexique)")
    if any('Italy' in k for k in results_summary.keys()):
        covered.append("Serie A (Italie)")
    if any('Spain' in k for k in results_summary.keys()):
        covered.append("La Liga (Espagne)")
    if any('NCAAB' in k for k in results_summary.keys()):
        covered.append("NCAAB (Basketball universitaire)")
    if any('NBA' in k for k in results_summary.keys()):
        covered.append("NBA (Basketball)")
    
    for comp in covered:
        print(f"  - {comp}")
else:
    print("\nAucune API fonctionnelle trouvee")

print("\n" + "=" * 80)

