"""
Module pour récupérer les scores de matchs depuis plusieurs sources.
Utilise plusieurs APIs gratuites comme alternatives.
"""

import requests
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import time


class ScoreFetcher:
    """Récupère les scores depuis plusieurs sources gratuites."""
    
    def __init__(self, rapidapi_key: Optional[str] = None):
        """Initialise le récupérateur de scores.
        
        Args:
            rapidapi_key: Clé API RapidAPI (optionnel, pour SportAPI7 ou API-Football)
        """
        self.rate_limit_delay = 1
        self.last_request_time = 0
        self.rapidapi_key = rapidapi_key
        
        # Sources disponibles
        self.sources = {
            'sportapi7': 'https://sportapi7.p.rapidapi.com/api/v1',
            'api-football': 'https://api-football-v1.p.rapidapi.com/v3',
            'football-data': 'https://api.football-data.org/v4',
            'thesportsdb': 'https://www.thesportsdb.com/api/v1/json/3',
        }
    
    def _rate_limit(self):
        """Applique un délai pour respecter les limites de taux."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    def get_scores_sportapi7(self, days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis SportAPI7 (RapidAPI).
        
        ATTENTION: SportAPI7 ne fournit que les matchs EN DIRECT et à venir.
        Les matchs terminés ne sont PAS disponibles dans l'historique.
        
        Cette API est utile pour consulter les scores PENDANT les matchs.
        Pour l'historique, utilisez API-Football ou l'ajout manuel.
        
        Args:
            days_back: Non utilisé (conservé pour compatibilité)
            
        Returns:
            Liste des matchs EN DIRECT avec scores
        """
        if not self.rapidapi_key:
            print("   ⚠️  Clé RapidAPI non configurée pour SportAPI7")
            return []
        
        results = []
        
        try:
            self._rate_limit()
            
            # SportAPI7 : récupérer les matchs EN DIRECT
            url = f"{self.sources['sportapi7']}/sport/football/events/live"
            headers = {
                'X-RapidAPI-Key': self.rapidapi_key,
                'X-RapidAPI-Host': 'sportapi7.p.rapidapi.com'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                events = data.get('events', [])
                
                print(f"   Info: {len(events)} matchs en direct trouvés")
                
                for event in events:
                    try:
                        # Récupérer TOUS les matchs (en cours et terminés récemment)
                        status = event.get('status', {})
                        status_type = status.get('type', '')
                        
                        home_team = event.get('homeTeam', {}).get('name', '')
                        away_team = event.get('awayTeam', {}).get('name', '')
                        
                        home_score = event.get('homeScore', {}).get('current')
                        away_score = event.get('awayScore', {}).get('current')
                        
                        # Ne garder que les matchs avec des scores
                        if home_score is not None and away_score is not None and home_score != 0 or away_score != 0:
                            # Déterminer le résultat
                            if home_score > away_score:
                                result = 'D'
                            elif home_score < away_score:
                                result = 'E'
                            else:
                                result = 'N'
                            
                            is_finished = status_type == 'finished'
                            
                            results.append({
                                'api_id': str(event.get('id', '')),
                                'equipe_domicile': home_team,
                                'equipe_exterieur': away_team,
                                'score_domicile': int(home_score),
                                'score_exterieur': int(away_score),
                                'resultat': result,
                                'date': str(event.get('startTimestamp', '')),
                                'competition': event.get('tournament', {}).get('name', ''),
                                'completed': is_finished,
                                'source': 'sportapi7.com (live)'
                            })
                    except Exception as e:
                        continue
                
                if results:
                    finished_count = sum(1 for r in results if r.get('completed'))
                    print(f"   Info: {finished_count} matchs terminés, {len(results) - finished_count} en cours")
                else:
                    print("   ⚠️  Aucun match avec score (pas de matchs en cours actuellement)")
            
            elif response.status_code == 403:
                print("   ⚠️  SportAPI7: Accès refusé (vérifiez votre abonnement)")
            else:
                print(f"   ⚠️  SportAPI7 status: {response.status_code}")
        
        except Exception as e:
            print(f"   Erreur SportAPI7: {str(e)}")
        
        return results
    
    def get_scores_api_football(self, days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis API-Football (RapidAPI) - RECOMMANDÉ.
        
        Cette API est gratuite (100 requêtes/jour) et très complète.
        Inscription: https://rapidapi.com/api-sports/api/api-football
        
        Args:
            days_back: Nombre de jours en arrière
            
        Returns:
            Liste des matchs avec scores
        """
        if not self.rapidapi_key:
            print("   ⚠️  Clé RapidAPI non configurée pour API-Football")
            return []
        
        results = []
        
        try:
            # Calculer les dates
            date_from = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            date_to = datetime.now().strftime('%Y-%m-%d')
            
            # Récupérer les matchs terminés
            self._rate_limit()
            
            url = f"{self.sources['api-football']}/fixtures"
            headers = {
                'X-RapidAPI-Key': self.rapidapi_key,
                'X-RapidAPI-Host': 'api-football-v1.p.rapidapi.com'
            }
            params = {
                'from': date_from,
                'to': date_to,
                'status': 'FT'  # Full Time (matchs terminés)
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                fixtures = data.get('response', [])
                
                for fixture in fixtures:
                    try:
                        home_team = fixture.get('teams', {}).get('home', {}).get('name', '')
                        away_team = fixture.get('teams', {}).get('away', {}).get('name', '')
                        
                        score_data = fixture.get('score', {}).get('fulltime', {})
                        home_score = score_data.get('home')
                        away_score = score_data.get('away')
                        
                        if home_score is not None and away_score is not None:
                            # Déterminer le résultat
                            if home_score > away_score:
                                result = 'D'
                            elif home_score < away_score:
                                result = 'E'
                            else:
                                result = 'N'
                            
                            results.append({
                                'api_id': str(fixture.get('fixture', {}).get('id', '')),
                                'equipe_domicile': home_team,
                                'equipe_exterieur': away_team,
                                'score_domicile': int(home_score),
                                'score_exterieur': int(away_score),
                                'resultat': result,
                                'date': fixture.get('fixture', {}).get('date', ''),
                                'competition': fixture.get('league', {}).get('name', ''),
                                'completed': True,
                                'source': 'api-football.com'
                            })
                    except Exception as e:
                        print(f"   Erreur traitement match: {str(e)}")
                        continue
            elif response.status_code == 429:
                print("   ⚠️  Limite de requêtes API-Football atteinte (100/jour)")
            else:
                print(f"   ⚠️  API-Football status: {response.status_code}")
        
        except Exception as e:
            print(f"   Erreur API-Football: {str(e)}")
        
        return results
    
    def get_scores_football_data(self, days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis Football-Data.org (gratuit).
        
        Args:
            days_back: Nombre de jours en arrière
            
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            self._rate_limit()
            
            # Calculer les dates
            date_from = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            date_to = datetime.now().strftime('%Y-%m-%d')
            
            # Compétitions principales (codes de Football-Data.org)
            competitions = ['PL', 'PD', 'SA', 'BL1', 'FL1', 'CL', 'ELC']  # Premier League, La Liga, Serie A, etc.
            
            for comp_code in competitions:
                try:
                    url = f"{self.sources['football-data']}/competitions/{comp_code}/matches"
                    params = {
                        'dateFrom': date_from,
                        'dateTo': date_to,
                        'status': 'FINISHED'
                    }
                    
                    response = requests.get(url, params=params, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        matches = data.get('matches', [])
                        
                        for match in matches:
                            if match.get('status') == 'FINISHED':
                                score = match.get('score', {}).get('fullTime', {})
                                home_score = score.get('home')
                                away_score = score.get('away')
                                
                                if home_score is not None and away_score is not None:
                                    # Déterminer le résultat
                                    if home_score > away_score:
                                        result = 'D'
                                    elif home_score < away_score:
                                        result = 'E'
                                    else:
                                        result = 'N'
                                    
                                    home_team = match.get('homeTeam', {}).get('name', '')
                                    away_team = match.get('awayTeam', {}).get('name', '')
                                    
                                    results.append({
                                        'api_id': str(match.get('id', '')),
                                        'equipe_domicile': home_team,
                                        'equipe_exterieur': away_team,
                                        'score_domicile': home_score,
                                        'score_exterieur': away_score,
                                        'resultat': result,
                                        'date': match.get('utcDate', ''),
                                        'competition': match.get('competition', {}).get('name', ''),
                                        'completed': True,
                                        'source': 'football-data.org'
                                    })
                    
                    time.sleep(0.5)  # Respecter les limites de l'API gratuite
                
                except Exception as e:
                    print(f"Erreur pour la compétition {comp_code}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"Erreur Football-Data.org: {str(e)}")
        
        return results
    
    def get_scores_thesportsdb(self, sport: str = 'Soccer', days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis TheSportsDB (gratuit).
        
        Args:
            sport: Sport à récupérer
            days_back: Nombre de jours en arrière
            
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            self._rate_limit()
            
            # Récupérer les événements récents
            # Note: TheSportsDB gratuit a des limitations, mais fonctionne pour les principales ligues
            
            # Ligues principales
            leagues = {
                'Soccer': ['4328', '4335', '4332', '4331', '4334'],  # Premier League, La Liga, Serie A, Bundesliga, Ligue 1
                'Basketball': ['4387'],  # NBA
            }
            
            for league_id in leagues.get(sport, []):
                try:
                    url = f"{self.sources['thesportsdb']}/eventsseason.php"
                    params = {
                        'id': league_id,
                        's': '2024-2025'  # Saison actuelle
                    }
                    
                    response = requests.get(url, params=params, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        events = data.get('events', [])
                        
                        # Filtrer les événements des derniers jours
                        cutoff_date = datetime.now() - timedelta(days=days_back)
                        
                        for event in events:
                            if event.get('strStatus') == 'Match Finished':
                                try:
                                    event_date = datetime.strptime(event.get('dateEvent', ''), '%Y-%m-%d')
                                    
                                    if event_date >= cutoff_date:
                                        home_score = event.get('intHomeScore')
                                        away_score = event.get('intAwayScore')
                                        
                                        if home_score is not None and away_score is not None:
                                            home_score = int(home_score)
                                            away_score = int(away_score)
                                            
                                            # Déterminer le résultat
                                            if home_score > away_score:
                                                result = 'D'
                                            elif home_score < away_score:
                                                result = 'E'
                                            else:
                                                result = 'N'
                                            
                                            results.append({
                                                'api_id': event.get('idEvent', ''),
                                                'equipe_domicile': event.get('strHomeTeam', ''),
                                                'equipe_exterieur': event.get('strAwayTeam', ''),
                                                'score_domicile': home_score,
                                                'score_exterieur': away_score,
                                                'resultat': result,
                                                'date': event.get('dateEvent', '') + 'T' + event.get('strTime', '00:00:00'),
                                                'competition': event.get('strLeague', ''),
                                                'completed': True,
                                                'source': 'thesportsdb.com'
                                            })
                                
                                except ValueError:
                                    continue
                    
                    time.sleep(1)  # Respecter les limites
                
                except Exception as e:
                    print(f"Erreur pour la ligue {league_id}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"Erreur TheSportsDB: {str(e)}")
        
        return results
    
    def get_scores_flashscore_scraping(self) -> List[Dict]:
        """Alternative : scraping de sites publics (à utiliser en dernier recours).
        Note: Cette méthode est désactivée par défaut car le scraping peut être bloqué.
        """
        # Cette méthode peut être implémentée si nécessaire
        return []
    
    def get_all_scores(self, days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis toutes les sources disponibles.
        
        Args:
            days_back: Nombre de jours en arrière
            
        Returns:
            Liste combinée de tous les matchs avec scores
        """
        all_results = []
        
        # PRIORITÉ 1: SportAPI7 (RapidAPI) - La plus fiable
        if self.rapidapi_key:
            print("🔍 Récupération depuis SportAPI7 (RapidAPI)...")
            try:
                sportapi7_results = self.get_scores_sportapi7(days_back)
                all_results.extend(sportapi7_results)
                print(f"   ✅ {len(sportapi7_results)} matchs trouvés")
            except Exception as e:
                print(f"   ❌ Erreur: {str(e)}")
        else:
            print("⚠️  SportAPI7 non configurée (clé RapidAPI manquante)")
        
        # PRIORITÉ 2: API-Football (si pas assez de résultats)
        if self.rapidapi_key and len(all_results) < 10:
            print("🔍 Récupération depuis API-Football (RapidAPI)...")
            try:
                api_football_results = self.get_scores_api_football(days_back)
                all_results.extend(api_football_results)
                print(f"   ✅ {len(api_football_results)} matchs trouvés")
            except Exception as e:
                print(f"   ❌ Erreur: {str(e)}")
        
        # PRIORITÉ 3: Football-Data.org
        print("🔍 Récupération depuis Football-Data.org...")
        try:
            football_data_results = self.get_scores_football_data(days_back)
            all_results.extend(football_data_results)
            print(f"   ✅ {len(football_data_results)} matchs trouvés")
        except Exception as e:
            print(f"   ❌ Erreur: {str(e)}")
        
        # PRIORITÉ 4: TheSportsDB
        print("🔍 Récupération depuis TheSportsDB...")
        try:
            thesportsdb_results = self.get_scores_thesportsdb('Soccer', days_back)
            all_results.extend(thesportsdb_results)
            print(f"   ✅ {len(thesportsdb_results)} matchs trouvés")
        except Exception as e:
            print(f"   ❌ Erreur: {str(e)}")
        
        # Dédupliquer les résultats
        unique_results = self._deduplicate_results(all_results)
        
        print(f"\n📊 Total: {len(unique_results)} matchs uniques avec scores")
        
        return unique_results
    
    def _deduplicate_results(self, results: List[Dict]) -> List[Dict]:
        """Élimine les doublons basés sur les équipes et la date.
        
        Args:
            results: Liste de résultats potentiellement dupliqués
            
        Returns:
            Liste de résultats uniques
        """
        seen = set()
        unique_results = []
        
        for result in results:
            # Créer une clé unique basée sur les équipes et la date
            key = (
                result.get('equipe_domicile', '').lower().strip(),
                result.get('equipe_exterieur', '').lower().strip(),
                result.get('date', '')[:10]  # Juste la date, pas l'heure
            )
            
            if key not in seen and key[0] and key[1]:
                seen.add(key)
                unique_results.append(result)
        
        return unique_results
    
    def test_sources(self) -> Dict:
        """Teste toutes les sources disponibles.
        
        Returns:
            Dictionnaire avec le statut de chaque source
        """
        results = {
            'football-data': {'available': False, 'error': None},
            'thesportsdb': {'available': False, 'error': None}
        }
        
        # Tester Football-Data.org
        try:
            url = f"{self.sources['football-data']}/competitions"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                results['football-data']['available'] = True
            else:
                results['football-data']['error'] = f"Status code: {response.status_code}"
        except Exception as e:
            results['football-data']['error'] = str(e)
        
        # Tester TheSportsDB
        try:
            url = f"{self.sources['thesportsdb']}/all_leagues.php"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                results['thesportsdb']['available'] = True
            else:
                results['thesportsdb']['error'] = f"Status code: {response.status_code}"
        except Exception as e:
            results['thesportsdb']['error'] = str(e)
        
        return results


# Fonction d'aide pour tester
def test_score_fetcher():
    """Fonction de test pour vérifier que le ScoreFetcher fonctionne."""
    print("🧪 Test du ScoreFetcher\n")
    
    fetcher = ScoreFetcher()
    
    print("1️⃣ Test des sources disponibles:")
    print("=" * 50)
    sources_status = fetcher.test_sources()
    for source, status in sources_status.items():
        if status['available']:
            print(f"✅ {source}: Disponible")
        else:
            print(f"❌ {source}: Indisponible - {status['error']}")
    
    print("\n2️⃣ Récupération des scores des 3 derniers jours:")
    print("=" * 50)
    results = fetcher.get_all_scores(days_back=3)
    
    if results:
        print(f"\n✅ {len(results)} matchs trouvés!\n")
        print("Exemples:")
        for i, match in enumerate(results[:5], 1):
            print(f"\n{i}. {match['equipe_domicile']} vs {match['equipe_exterieur']}")
            print(f"   Score: {match['score_domicile']}-{match['score_exterieur']}")
            print(f"   Résultat: {match['resultat']}")
            print(f"   Compétition: {match['competition']}")
            print(f"   Source: {match['source']}")
    else:
        print("❌ Aucun match trouvé")


if __name__ == "__main__":
    test_score_fetcher()

