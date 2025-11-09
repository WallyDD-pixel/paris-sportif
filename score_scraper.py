"""
Module de scraping pour récupérer les scores des matchs terminés.
Utilise des sources publiques gratuites.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import time
import re


class ScoreScraper:
    """Récupère les scores depuis des sites publics."""
    
    def __init__(self):
        """Initialise le scraper."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_scores_from_google(self, team1: str, team2: str) -> Optional[Dict]:
        """Récupère le score via Google Search.
        
        Args:
            team1: Première équipe
            team2: Deuxième équipe
            
        Returns:
            Dictionnaire avec le score ou None
        """
        try:
            query = f"{team1} vs {team2} score"
            url = f"https://www.google.com/search?q={query}"
            
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Chercher les spans de score (Google affiche les scores dans des spans)
                score_divs = soup.find_all('div', {'class': 'imso_mh__l-tm-sc'})
                
                if len(score_divs) >= 2:
                    score1 = score_divs[0].text.strip()
                    score2 = score_divs[1].text.strip()
                    
                    try:
                        score1 = int(score1)
                        score2 = int(score2)
                        
                        if score1 > score2:
                            result = 'D'
                        elif score1 < score2:
                            result = 'E'
                        else:
                            result = 'N'
                        
                        return {
                            'equipe_domicile': team1,
                            'equipe_exterieur': team2,
                            'score_domicile': score1,
                            'score_exterieur': score2,
                            'resultat': result,
                            'source': 'google'
                        }
                    except ValueError:
                        pass
            
            time.sleep(2)  # Respecter Google
        except Exception as e:
            print(f"   Erreur Google scraping: {str(e)}")
        
        return None
    
    def get_scores_for_matches(self, matches: List[Dict]) -> List[Dict]:
        """Récupère les scores pour une liste de matchs.
        
        Args:
            matches: Liste de matchs à rechercher
            
        Returns:
            Liste de matchs avec scores
        """
        results = []
        
        print(f"\nRecherche des scores pour {len(matches)} matchs...")
        
        for i, match in enumerate(matches[:10], 1):  # Limiter à 10 pour ne pas spammer
            home = match.get('equipe_domicile', '')
            away = match.get('equipe_exterieur', '')
            
            print(f"{i}/{min(len(matches), 10)}: {home} vs {away}...", end=' ')
            
            score_data = self.get_scores_from_google(home, away)
            
            if score_data:
                print(f"✓ {score_data['score_domicile']}-{score_data['score_exterieur']}")
                
                # Combiner avec les données du match original
                result = {**match, **score_data, 'completed': True}
                results.append(result)
            else:
                print("✗")
            
            time.sleep(2)  # Respecter les limites
        
        return results
    
    def search_match_score_simple(self, team1: str, team2: str, date: str = None) -> Optional[Dict]:
        """Recherche simple d'un score de match.
        
        Cette méthode utilise plusieurs sources pour trouver le score.
        
        Args:
            team1: Première équipe
            team2: Deuxième équipe
            date: Date du match (optionnel)
            
        Returns:
            Dictionnaire avec le score ou None
        """
        # Essayer Google en premier
        result = self.get_scores_from_google(team1, team2)
        
        if result:
            return result
        
        # Autres sources peuvent être ajoutées ici
        return None


class LiveScoreUpdater:
    """Met à jour automatiquement les scores des matchs en cours."""
    
    def __init__(self, data_manager, score_fetcher):
        """Initialise l'updater.
        
        Args:
            data_manager: Instance de DataManager
            score_fetcher: Instance de ScoreFetcher
        """
        self.data_manager = data_manager
        self.score_fetcher = score_fetcher
    
    def update_live_scores(self) -> Dict:
        """Met à jour les scores des matchs en cours depuis SportAPI7.
        
        Returns:
            Statistiques de mise à jour
        """
        print("\n🔴 Mise à jour des scores EN DIRECT...")
        
        # Récupérer les matchs en direct
        live_matches = self.score_fetcher.get_scores_sportapi7(days_back=1)
        
        if not live_matches:
            return {'live_updated': 0, 'message': 'Aucun match en direct'}
        
        print(f"   {len(live_matches)} matchs en direct trouvés")
        
        # Mettre à jour dans la base de données
        update_stats = self.data_manager.update_match_results(live_matches)
        
        return {
            'live_updated': update_stats.get('updated_count', 0),
            'live_found': len(live_matches),
            'message': f"{update_stats.get('updated_count', 0)} matchs mis à jour"
        }
    
    def auto_scrape_missing_scores(self, max_matches: int = 10) -> Dict:
        """Récupère automatiquement les scores manquants via scraping.
        
        Args:
            max_matches: Nombre maximum de matchs à scraper
            
        Returns:
            Statistiques de mise à jour
        """
        print(f"\n🕷️  Scraping des scores manquants (max {max_matches})...")
        
        # Récupérer les matchs sans résultat
        pending_matches = self.data_manager.get_pending_matches()
        
        if not pending_matches:
            return {'scraped': 0, 'message': 'Aucun match en attente'}
        
        print(f"   {len(pending_matches)} matchs en attente")
        
        # Limiter le nombre
        matches_to_scrape = pending_matches[:max_matches]
        
        scraper = ScoreScraper()
        results = scraper.get_scores_for_matches(matches_to_scrape)
        
        if results:
            # Mettre à jour dans la base
            for result in results:
                try:
                    match_id = result.get('id')
                    if match_id:
                        self.data_manager.add_result(
                            match_id,
                            result['resultat'],
                            result['score_domicile'],
                            result['score_exterieur']
                        )
                except Exception as e:
                    print(f"   Erreur mise à jour match {match_id}: {str(e)}")
        
        return {
            'scraped': len(results),
            'total_pending': len(pending_matches),
            'message': f"{len(results)} scores récupérés par scraping"
        }


def test_scraper():
    """Teste le scraper."""
    import sys
    import io
    
    # Fix encodage Windows
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 70)
    print("TEST DU SCRAPER DE SCORES")
    print("=" * 70)
    
    scraper = ScoreScraper()
    
    # Tests avec des matchs connus
    tests = [
        ("Inter Milan", "Lazio"),
        ("Barcelona", "Celta Vigo"),
        ("Lyon", "PSG"),
    ]
    
    for team1, team2 in tests:
        print(f"\nRecherche: {team1} vs {team2}")
        result = scraper.search_match_score_simple(team1, team2)
        
        if result:
            print(f"   [OK] Score: {result['score_domicile']}-{result['score_exterieur']}")
            print(f"   Resultat: {result['resultat']}")
        else:
            print("   [X] Score non trouve")
        
        time.sleep(2)
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    test_scraper()

