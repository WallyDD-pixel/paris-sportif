"""
Script pour voir les statistiques quotidiennes sauvegardées.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from stats_manager import StatsManager
from data_manager import DataManager

print("=" * 80)
print("STATISTIQUES QUOTIDIENNES")
print("=" * 80)

dm = DataManager()
sm = StatsManager()

# Stats d'aujourd'hui
print("\nSTATISTIQUES DU JOUR:")
print("-" * 80)

today_stats = sm.get_today_stats(dm)

print(f"\n📅 Date: {today_stats['date']}")
print(f"📊 Matchs selectionnes: {today_stats['total_matchs']}")
print(f"✅ Resultats finaux: {today_stats['avec_resultat']}")
print(f"🔴 En cours: {today_stats['en_cours']}")
print(f"⏳ En attente: {today_stats['en_attente']}")
print(f"\n🎯 Predictions correctes: {today_stats['predictions_correctes']}")
print(f"❌ Predictions incorrectes: {today_stats['predictions_incorrectes']}")
print(f"📈 Taux de reussite: {today_stats['precision']:.1f}%")

if today_stats['tous_termines']:
    print(f"\n✅ TOUS LES MATCHS DU JOUR SONT TERMINES!")
    print(f"   Les statistiques seront sauvegardees automatiquement.")
else:
    print(f"\n⏳ {today_stats['en_attente']} match(s) en attente")
    if today_stats['en_cours'] > 0:
        print(f"🔴 {today_stats['en_cours']} match(s) EN COURS")

# Historique
print("\n\nHISTORIQUE (7 derniers jours):")
print("-" * 80)

history = sm.get_stats_history(days=7)

if history:
    for stat in history:
        print(f"\n{stat['date']}: {stat['avec_resultat']}/{stat['total_matchs']} matchs")
        if stat.get('precision'):
            print(f"  Precision: {stat['precision']:.1f}%")
            print(f"  Correct: {stat.get('predictions_correctes', 0)} | Incorrect: {stat.get('predictions_incorrectes', 0)}")
else:
    print("\nAucun historique sauvegarde pour le moment.")
    print("Les stats seront sauvegardees automatiquement quand tous les matchs du jour seront termines.")

print("\n" + "=" * 80)

