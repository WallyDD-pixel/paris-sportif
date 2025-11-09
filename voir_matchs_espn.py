"""
Voir les matchs ESPN disponibles aujourd'hui.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from auto_score_fetcher import AutoScoreFetcher

fetcher = AutoScoreFetcher()
scores = fetcher.get_scores_espn()

print(f"\nTOTAL: {len(scores)} matchs ESPN\n")
print("=" * 80)
print("MATCHS ESPN DISPONIBLES AUJOURD'HUI:")
print("=" * 80)

for i, match in enumerate(scores[:30], 1):
    print(f"\n{i}. {match['equipe_domicile']} vs {match['equipe_exterieur']}")
    print(f"   Score: {match['score_domicile']}-{match['score_exterieur']}")
    print(f"   Date: {match.get('date', '')[:16]}")
    print(f"   Competition: {match.get('competition', 'N/A')}")

print("\n" + "=" * 80)

