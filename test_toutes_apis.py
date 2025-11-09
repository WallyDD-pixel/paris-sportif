"""
Test de TOUTES les APIs gratuites pour récupérer les scores.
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
print("TEST DE TOUTES LES APIS GRATUITES POUR SCORES")
print("=" * 80)

# Configuration
yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
today = datetime.now().strftime('%Y-%m-%d')

apis_to_test = [
    {
        'name': 'Football-Data.org (sans cle)',
        'url': 'https://api.football-data.org/v4/matches',
        'params': {'dateFrom': yesterday, 'dateTo': today},
        'headers': {}
    },
    {
        'name': 'API-Sports (Basketball)',
        'url': 'https://v1.basketball.api-sports.io/games',
        'params': {'date': yesterday, 'league': '12'},
        'headers': {'x-apisports-key': 'demo'}
    },
    {
        'name': 'OpenLigaDB (gratuit)',
        'url': 'https://api.openligadb.de/getmatchdata/bl1/2024',
        'params': {},
        'headers': {}
    },
    {
        'name': 'ESPN API (public)',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard',
        'params': {},
        'headers': {}
    },
    {
        'name': 'SofaScore (scheduled)',
        'url': f'https://api.sofascore.com/api/v1/sport/football/scheduled-events/{yesterday}',
        'params': {},
        'headers': {}
    },
    {
        'name': 'FlashScore (public)',
        'url': 'https://www.flashscore.com/football/',
        'params': {},
        'headers': {}
    }
]

results = {}

for api in apis_to_test:
    print(f"\n{api['name']}")
    print("-" * 80)
    print(f"URL: {api['url']}")
    
    try:
        response = requests.get(
            api['url'],
            params=api['params'],
            headers=api['headers'],
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"[OK] Reponse JSON valide")
                
                # Essayer de compter les matchs
                if isinstance(data, dict):
                    if 'matches' in data:
                        print(f"Matchs trouves: {len(data.get('matches', []))}")
                    elif 'events' in data:
                        print(f"Events trouves: {len(data.get('events', []))}")
                    elif 'scoreboard' in data:
                        events = data.get('scoreboard', {}).get('events', [])
                        print(f"Events trouves: {len(events)}")
                    elif 'response' in data:
                        print(f"Resultats trouves: {len(data.get('response', []))}")
                    else:
                        print(f"Cles dans la reponse: {list(data.keys())[:5]}")
                elif isinstance(data, list):
                    print(f"Liste de {len(data)} elements")
                
                results[api['name']] = {
                    'status': 'OK',
                    'code': 200,
                    'data_preview': str(data)[:200]
                }
            except json.JSONDecodeError:
                print("[X] Pas de JSON valide")
                results[api['name']] = {'status': 'NO_JSON', 'code': 200}
        else:
            print(f"[X] Erreur {response.status_code}")
            if response.status_code in [403, 401]:
                print("    Raison: Acces refuse")
            elif response.status_code == 429:
                print("    Raison: Trop de requetes")
            elif response.status_code == 404:
                print("    Raison: Endpoint inexistant")
            
            results[api['name']] = {
                'status': 'ERROR',
                'code': response.status_code,
                'error': response.text[:200]
            }
    
    except Exception as e:
        print(f"[X] Exception: {str(e)}")
        results[api['name']] = {'status': 'EXCEPTION', 'error': str(e)}

print("\n\n" + "=" * 80)
print("RESUME")
print("=" * 80)

working_apis = []
for name, result in results.items():
    if result.get('status') == 'OK':
        print(f"[OK] {name}")
        working_apis.append(name)
    else:
        print(f"[X]  {name} - {result.get('status')}")

if working_apis:
    print(f"\n{len(working_apis)} API(s) fonctionnelle(s) trouvee(s)!")
    print("\nAPIs utilisables:")
    for api_name in working_apis:
        print(f"  - {api_name}")
else:
    print("\nAucune API gratuite fonctionnelle trouvee.")
    print("\nRECOMMANDATION: Utilisez API-Football (gratuit avec inscription)")

print("=" * 80)

