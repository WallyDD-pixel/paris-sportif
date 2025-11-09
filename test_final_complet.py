"""
Test final avec TOUTES les APIs intégrées.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from auto_score_fetcher import AutoScoreFetcher

print("=" * 80)
print("TEST FINAL - TOUTES LES APIS INTEGREES")
print("=" * 80)

fetcher = AutoScoreFetcher()
scores = fetcher.get_all_scores_auto(days_back=7)

print("\n" + "=" * 80)
print("RESULTATS")
print("=" * 80)

if scores:
    # Grouper par compétition
    by_comp = {}
    for match in scores:
        comp = match.get('competition', 'Unknown')
        if comp not in by_comp:
            by_comp[comp] = []
        by_comp[comp].append(match)
    
    print(f"\n[OK] {len(scores)} matchs recuperes automatiquement!")
    print(f"[OK] {len(by_comp)} competitions couvertes\n")
    
    print("TOP 20 des competitions:")
    for i, (comp, matches) in enumerate(sorted(by_comp.items(), key=lambda x: len(x[1]), reverse=True)[:20], 1):
        print(f"{i:2}. {comp:45} : {len(matches):3} matchs")
    
    print("\n" + "=" * 80)
    print("EXEMPLES DE MATCHS PAR COMPETITION")
    print("=" * 80)
    
    # Montrer 1 exemple par compétition clé
    key_comps = [
        'Eredivisie',
        'Primera',
        'Brasilei',
        'Ligue 1',
        'Serie A',
        'Super League',
        'Allsvenskan',
        'Superliga',
        'NCAAB'
    ]
    
    for key in key_comps:
        for comp, matches in by_comp.items():
            if key.lower() in comp.lower() and matches:
                match = matches[0]
                resultat_text = 'Domicile' if match['resultat'] == 'D' else 'Nul' if match['resultat'] == 'N' else 'Exterieur'
                print(f"\n[{comp}]")
                print(f"  {match['equipe_domicile']} {match['score_domicile']}-{match['score_exterieur']} {match['equipe_exterieur']}")
                print(f"  Resultat: {resultat_text} | Source: {match['source']}")
                break
else:
    print("\n[X] Aucun match trouve")

print("\n" + "=" * 80)

