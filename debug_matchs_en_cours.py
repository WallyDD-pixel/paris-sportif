"""
Debug pour voir pourquoi les matchs en cours ne s'affichent pas en orange.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from data_manager import DataManager

dm = DataManager()
all_matches = dm.get_all_matches()

print("=" * 80)
print("DEBUG MATCHS EN COURS")
print("=" * 80)

# Chercher les matchs avec score mais pas terminés
matchs_en_cours = []
matchs_termines = []
matchs_a_venir = []

for match in all_matches:
    has_score = match.get('score_domicile') is not None and match.get('score_exterieur') is not None
    completed = match.get('completed')
    has_result = match.get('resultat') is not None
    
    if has_score and completed == False:
        matchs_en_cours.append(match)
    elif has_score or has_result:
        matchs_termines.append(match)
    else:
        matchs_a_venir.append(match)

print(f"\nRESUME:")
print(f"  Matchs EN COURS (score + completed=False): {len(matchs_en_cours)}")
print(f"  Matchs TERMINES (score ou resultat): {len(matchs_termines)}")
print(f"  Matchs A VENIR (pas de score): {len(matchs_a_venir)}")

if matchs_en_cours:
    print(f"\nMATCHS EN COURS DETECTES:")
    for match in matchs_en_cours:
        print(f"\n  {match['equipe_domicile']} vs {match['equipe_exterieur']}")
        print(f"    Score: {match.get('score_domicile')}-{match.get('score_exterieur')}")
        print(f"    completed: {match.get('completed')}")
        print(f"    resultat: {match.get('resultat')}")
        print(f"    source: {match.get('source', 'N/A')}")
else:
    print("\n[!] AUCUN match en cours detecte dans la base !")
    print("\nCela signifie que:")
    print("  1. Les matchs en cours n'ont pas ete recuperes")
    print("  2. Ou ils ont completed=True au lieu de False")
    print("  3. Ou ils n'ont pas de score_domicile/score_exterieur")

# Vérifier quelques matchs avec score
print(f"\nEXEMPLES DE MATCHS AVEC SCORE:")
for match in all_matches:
    if match.get('score_domicile') is not None:
        print(f"\n  {match['equipe_domicile']} vs {match['equipe_exterieur']}")
        print(f"    Score: {match.get('score_domicile')}-{match.get('score_exterieur')}")
        print(f"    completed: {match.get('completed', 'NON DEFINI')}")
        print(f"    resultat: {match.get('resultat', 'NON DEFINI')}")
        break

print("\n" + "=" * 80)

