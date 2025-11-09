"""
Script de test pour vérifier que le ScoreFetcher fonctionne correctement.
Utilisez ce script pour tester la récupération des scores avant de l'utiliser dans l'application.
"""

import sys
import io

# Fix pour l'encodage Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from score_fetcher import ScoreFetcher

def main():
    print("=" * 70)
    print("TEST DU SYSTEME DE RECUPERATION DES SCORES")
    print("=" * 70)
    
    fetcher = ScoreFetcher()
    
    print("\nEtape 1: Verification des sources disponibles")
    print("-" * 70)
    sources_status = fetcher.test_sources()
    
    available_sources = 0
    for source, status in sources_status.items():
        if status['available']:
            print(f"[OK] {source:20} : DISPONIBLE")
            available_sources += 1
        else:
            print(f"[X]  {source:20} : INDISPONIBLE")
            print(f"     Erreur: {status['error']}")
    
    print(f"\nSources disponibles: {available_sources}/{len(sources_status)}")
    
    if available_sources == 0:
        print("\nATTENTION: Aucune source n'est disponible!")
        print("Verifiez votre connexion Internet.")
        return
    
    print("\n\nEtape 2: Recuperation des scores (3 derniers jours)")
    print("-" * 70)
    
    results = fetcher.get_all_scores(days_back=3)
    
    if not results:
        print("[X] Aucun match trouve")
        print("\nCela peut signifier:")
        print("- Les APIs ne retournent pas de donnees recentes")
        print("- Il n'y a pas eu de matchs ces derniers jours")
        print("- Les APIs ont change leur format")
        return
    
    print(f"\n[OK] {len(results)} matchs trouves!\n")
    
    # Grouper par source
    by_source = {}
    for match in results:
        source = match.get('source', 'unknown')
        if source not in by_source:
            by_source[source] = []
        by_source[source].append(match)
    
    print("Repartition par source:")
    for source, matches in by_source.items():
        print(f"   - {source:25} : {len(matches)} matchs")
    
    # Grouper par compétition
    by_competition = {}
    for match in results:
        comp = match.get('competition', 'Unknown')
        if comp not in by_competition:
            by_competition[comp] = []
        by_competition[comp].append(match)
    
    print("\nRepartition par competition:")
    for comp, matches in sorted(by_competition.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"   - {comp:40} : {len(matches)} matchs")
    
    print("\n\nEtape 3: Exemples de matchs recuperes")
    print("-" * 70)
    
    for i, match in enumerate(results[:10], 1):
        resultat_text = 'Domicile' if match['resultat'] == 'D' else 'Nul' if match['resultat'] == 'N' else 'Exterieur'
        print(f"\n{i}. {match['equipe_domicile']} vs {match['equipe_exterieur']}")
        print(f"   Score: {match['score_domicile']}-{match['score_exterieur']}")
        print(f"   Resultat: {match['resultat']} ({resultat_text})")
        print(f"   Competition: {match['competition']}")
        print(f"   Date: {match['date'][:10]}")
        print(f"   Source: {match['source']}")
    
    if len(results) > 10:
        print(f"\n   ... et {len(results) - 10} autres matchs")
    
    print("\n\nRESUME")
    print("=" * 70)
    print(f"Sources disponibles: {available_sources}/{len(sources_status)}")
    print(f"Matchs recuperes: {len(results)}")
    print(f"Competitions: {len(by_competition)}")
    print("\nLe systeme fonctionne correctement!")
    print("\nVous pouvez maintenant utiliser le bouton 'Mettre a jour les resultats'")
    print("dans le Dashboard pour recuperer automatiquement les scores.")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n\nErreur lors du test: {str(e)}")
        import traceback
        traceback.print_exc()

