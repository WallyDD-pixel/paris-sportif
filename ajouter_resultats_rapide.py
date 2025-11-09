"""
Script rapide pour ajouter des résultats de matchs.
Plus simple que l'interface graphique.
"""

import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from data_manager import DataManager

def main():
    dm = DataManager()
    
    print("=" * 70)
    print("AJOUT RAPIDE DES RESULTATS")
    print("=" * 70)
    
    # Afficher les matchs sans résultat
    pending = dm.get_pending_matches()
    
    if not pending:
        print("\nAucun match en attente de resultat!")
        return
    
    print(f"\nVous avez {len(pending)} match(s) en attente de resultat:\n")
    
    for i, match in enumerate(pending, 1):
        print(f"{i}. [{match['id']}] {match['equipe_domicile']} vs {match['equipe_exterieur']}")
        print(f"   Competition: {match.get('competition', 'N/A')}")
        print(f"   Date: {match.get('date', 'N/A')[:10]}")
        print()
    
    print("=" * 70)
    print("INSTRUCTIONS:")
    print("1. Trouvez les scores sur Google ou un site de scores")
    print("2. Entrez l'ID du match, puis les scores")
    print("3. Tapez 'q' pour quitter")
    print("=" * 70)
    
    while True:
        print("\n" + "-" * 70)
        
        # Demander l'ID du match
        match_id_input = input("\nID du match (ou 'q' pour quitter): ").strip()
        
        if match_id_input.lower() == 'q':
            print("\nFini! Relancez l'application pour voir les resultats.")
            break
        
        try:
            match_id = int(match_id_input)
        except ValueError:
            print("[ERREUR] ID invalide. Entrez un nombre.")
            continue
        
        # Vérifier que le match existe
        match = next((m for m in pending if m['id'] == match_id), None)
        if not match:
            print(f"[ERREUR] Match ID {match_id} non trouve.")
            continue
        
        print(f"\nMatch: {match['equipe_domicile']} vs {match['equipe_exterieur']}")
        
        # Demander les scores
        try:
            score_d = int(input(f"Score {match['equipe_domicile']}: ").strip())
            score_e = int(input(f"Score {match['equipe_exterieur']}: ").strip())
        except ValueError:
            print("[ERREUR] Scores invalides. Entrez des nombres.")
            continue
        
        # Déterminer le résultat
        if score_d > score_e:
            result = 'D'
            result_text = "Domicile"
        elif score_d < score_e:
            result = 'E'
            result_text = "Exterieur"
        else:
            result = 'N'
            result_text = "Nul"
        
        # Confirmer
        print(f"\nResultat: {match['equipe_domicile']} {score_d}-{score_e} {match['equipe_exterieur']} ({result_text})")
        confirm = input("Confirmer? (o/n): ").strip().lower()
        
        if confirm == 'o':
            try:
                dm.add_result(match_id, result, score_d, score_e)
                print("[OK] Resultat ajoute!")
                
                # Retirer ce match de la liste
                pending = [m for m in pending if m['id'] != match_id]
                
                if not pending:
                    print("\n[OK] Tous les matchs ont un resultat!")
                    print("Relancez l'application pour voir les resultats.")
                    break
                else:
                    print(f"\nIl reste {len(pending)} match(s) sans resultat.")
            except Exception as e:
                print(f"[ERREUR] {str(e)}")
        else:
            print("Annule.")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrompu par l'utilisateur.")
    except Exception as e:
        print(f"\n[ERREUR] {str(e)}")
        import traceback
        traceback.print_exc()

