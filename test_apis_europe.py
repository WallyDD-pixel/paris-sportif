"""
Test d'APIs pour les ligues européennes moins populaires.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import requests
import json

print("=" * 80)
print("TEST APIS LIGUES EUROPEENNES")
print("=" * 80)

# APIs à tester pour les ligues moins populaires
apis = [
    {
        'name': 'OpenLigaDB - Autriche (gratuit)',
        'url': 'https://api.openligadb.de/getmatchdata/oe1/2024',
    },
    {
        'name': 'OpenLigaDB - 3. Liga Allemagne (gratuit)',
        'url': 'https://api.openligadb.de/getmatchdata/bl3/2024',
    },
    {
        'name': 'ESPN Soccer Greece',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/gre.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Poland',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/pol.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Sweden',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/swe.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Denmark',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/den.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Switzerland',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/sui.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Finland',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/fin.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Norway',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/nor.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Austria',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/aut.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Belgium',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/bel.1/scoreboard',
    },
    {
        'name': 'ESPN Soccer Chile',
        'url': 'https://site.api.espn.com/apis/site/v2/sports/soccer/chi.1/scoreboard',
    },
]

found_apis = []

for api in apis:
    print(f"\n{api['name']}")
    print("-" * 80)
    
    try:
        response = requests.get(api['url'], timeout=10)
        
        if response.status_code == 200:
            try:
                data = response.json()
                
                # Compter les matchs
                if 'events' in data:
                    count = len(data['events'])
                    if count > 0:
                        print(f"[OK] {count} matchs")
                        found_apis.append((api['name'], count))
                        
                        # Exemple
                        if data['events']:
                            event = data['events'][0]
                            comps = event.get('competitions', [])
                            if comps and comps[0].get('competitors'):
                                competitors = comps[0]['competitors']
                                home = next((c for c in competitors if c.get('homeAway') == 'home'), {})
                                away = next((c for c in competitors if c.get('homeAway') == 'away'), {})
                                print(f"    Ex: {home.get('team', {}).get('displayName', '')} vs {away.get('team', {}).get('displayName', '')}")
                    else:
                        print("[OK] API OK mais 0 matchs aujourd'hui")
                elif isinstance(data, list):
                    count = len(data)
                    if count > 0:
                        print(f"[OK] {count} matchs (OpenLigaDB)")
                        found_apis.append((api['name'], count))
                        
                        # Exemple OpenLigaDB
                        if data[0].get('team1'):
                            print(f"    Ex: {data[0]['team1']['teamName']} vs {data[0]['team2']['teamName']}")
                    else:
                        print("[OK] API OK mais 0 matchs")
                else:
                    print("[OK] API OK, format inconnu")
            except:
                print("[X] Erreur parsing")
        else:
            print(f"[X] Status {response.status_code}")
    
    except Exception as e:
        print(f"[X] Erreur: {str(e)}")

print("\n\n" + "=" * 80)
print("APIS FONCTIONNELLES TROUVEES")
print("=" * 80)

if found_apis:
    total = sum(count for _, count in found_apis)
    print(f"\n{len(found_apis)} APIs avec matchs : {total} matchs au total\n")
    
    for name, count in found_apis:
        print(f"  [OK] {name:45} : {count} matchs")
    
    print("\n" + "=" * 80)
    print("COMPETITIONS SUPPLEMENTAIRES COUVERTES:")
    print("=" * 80)
    
    competitions = []
    for name, _ in found_apis:
        if 'Greece' in name:
            competitions.append("Super League (Grece)")
        if 'Poland' in name:
            competitions.append("Ekstraklasa (Pologne)")
        if 'Sweden' in name:
            competitions.append("Allsvenskan (Suede)")
        if 'Denmark' in name:
            competitions.append("Superliga (Danemark)")
        if 'Switzerland' in name:
            competitions.append("Super League (Suisse)")
        if 'Finland' in name:
            competitions.append("Veikkausliiga (Finlande)")
        if '3. Liga' in name:
            competitions.append("3. Liga (Allemagne)")
        if 'Norway' in name:
            competitions.append("Eliteserien (Norvege)")
        if 'Austria' in name:
            competitions.append("Bundesliga (Autriche)")
        if 'Belgium' in name:
            competitions.append("Pro League (Belgique)")
        if 'Chile' in name:
            competitions.append("Primera Division (Chili)")
    
    for comp in set(competitions):
        print(f"  - {comp}")
else:
    print("\nAucune nouvelle API trouvee")

print("\n" + "=" * 80)

