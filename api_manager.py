"""
Module de gestion des APIs pour récupérer les matchs et cotes des bookmakers.
Supporte The Odds API et peut être étendu pour d'autres APIs.
"""

import requests
import json
import os
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import time


class APIManager:
    """Gère les appels API pour récupérer les données de paris sportifs."""
    
    def __init__(self, api_key: Optional[str] = None, config_file: str = "config.json"):
        """Initialise le gestionnaire API.
        
        Args:
            api_key: Clé API (si None, sera chargée depuis config.json)
            config_file: Fichier de configuration
        """
        self.config_file = config_file
        self.api_key = api_key or self._load_api_key()
        self.base_url = "https://api.the-odds-api.com/v4"
        self.rate_limit_delay = 1  # Délai entre les requêtes (secondes)
        self.last_request_time = 0
        
        # Sports supportés
        self.supported_sports = {
            'soccer': 'Football',
            'basketball': 'Basketball',
            'baseball': 'Baseball',
            'hockey': 'Hockey',
            'americanfootball': 'Football Américain',
            'rugby': 'Rugby',
            'tennis': 'Tennis'
        }
        
        # Régions supportées (bookmakers)
        self.regions = ['us', 'uk', 'eu', 'au']  # US, UK, Europe, Australia
        
        # Marchés supportés
        self.markets = ['h2h']  # Head to Head (1X2)
    
    def _load_api_key(self) -> Optional[str]:
        """Charge la clé API depuis le fichier de configuration."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('api_key')
            except Exception:
                pass
        return None
    
    def save_api_key(self, api_key: str):
        """Sauvegarde la clé API dans le fichier de configuration.
        
        Args:
            api_key: Clé API à sauvegarder
        """
        config = {}
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            except Exception:
                pass
        
        config['api_key'] = api_key
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        self.api_key = api_key
    
    def _rate_limit(self):
        """Applique un délai pour respecter les limites de taux."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Effectue une requête API avec gestion d'erreurs.
        
        Args:
            endpoint: Point de terminaison de l'API
            params: Paramètres de la requête
            
        Returns:
            Réponse JSON ou None en cas d'erreur
        """
        if not self.api_key:
            raise ValueError("Clé API non configurée. Veuillez configurer votre clé API.")
        
        self._rate_limit()
        
        url = f"{self.base_url}/{endpoint}"
        if params is None:
            params = {}
        
        params['apiKey'] = self.api_key
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erreur API: {e}")
            if hasattr(e.response, 'status_code'):
                if e.response.status_code == 401:
                    raise ValueError("Clé API invalide. Vérifiez votre clé API.")
                elif e.response.status_code == 429:
                    raise ValueError("Limite de requêtes atteinte. Attendez un peu.")
            return None
    
    def get_sports(self) -> List[Dict]:
        """Récupère la liste des sports disponibles.
        
        Returns:
            Liste des sports disponibles
        """
        response = self._make_request('sports')
        if response:
            return response
        return []
    
    def get_odds(self, sport: str = 'soccer', regions: List[str] = None, 
                 markets: List[str] = None, date_format: str = 'iso',
                 bookmakers: List[str] = None) -> List[Dict]:
        """Récupère les cotes pour un sport donné.
        
        Args:
            sport: Sport (ex: 'soccer', 'basketball')
            regions: Régions des bookmakers (défaut: ['us', 'uk', 'eu'])
            markets: Marchés (défaut: ['h2h'] pour 1X2)
            date_format: Format de date ('iso' ou 'unix')
            bookmakers: Liste de bookmakers spécifiques (ex: ['unibet', 'betclic', 'winamax'])
                       Si None, récupère tous les bookmakers de la région
            
        Returns:
            Liste des événements avec leurs cotes
        """
        if regions is None:
            regions = ['us', 'uk', 'eu']
        if markets is None:
            markets = ['h2h']
        
        params = {
            'regions': ','.join(regions),
            'markets': ','.join(markets),
            'dateFormat': date_format
        }
        
        # Ajouter les bookmakers spécifiques si fournis
        if bookmakers:
            params['bookmakers'] = ','.join(bookmakers)
        
        endpoint = f'sports/{sport}/odds'
        response = self._make_request(endpoint, params)
        
        if response:
            return self._format_odds_response(response)
        return []
    
    def _format_odds_response(self, response: List[Dict]) -> List[Dict]:
        """Formate la réponse de l'API en format standardisé.
        
        Args:
            response: Réponse brute de l'API
            
        Returns:
            Liste de matchs formatés
        """
        formatted_matches = []
        
        for event in response:
            # Extraire les équipes
            home_team = event.get('home_team', '')
            away_team = event.get('away_team', '')
            
            # Extraire la date
            commence_time = event.get('commence_time', '')
            
            # Extraire les meilleures cotes de tous les bookmakers
            best_odds = self._extract_best_odds(event.get('bookmakers', []), home_team, away_team)
            
            if best_odds:
                match_data = {
                    'api_id': event.get('id', ''),
                    'sport': event.get('sport_key', ''),
                    'competition': event.get('sport_title', ''),
                    'equipe_domicile': home_team,
                    'equipe_exterieur': away_team,
                    'date': commence_time,
                    'cote_domicile': best_odds.get('home', 2.0),
                    'cote_nul': best_odds.get('draw', 3.0),
                    'cote_exterieur': best_odds.get('away', 2.0),
                    'bookmakers': best_odds.get('bookmakers', {}),
                    'source': 'api'
                }
                formatted_matches.append(match_data)
        
        return formatted_matches
    
    def _extract_best_odds(self, bookmakers: List[Dict], home_team: str, away_team: str) -> Optional[Dict]:
        """Extrait les meilleures cotes de tous les bookmakers.
        
        Args:
            bookmakers: Liste des bookmakers avec leurs cotes
            home_team: Nom de l'équipe à domicile
            away_team: Nom de l'équipe à l'extérieur
            
        Returns:
            Dictionnaire avec les meilleures cotes
        """
        if not bookmakers:
            return None
        
        best_home = 0
        best_draw = 0
        best_away = 0
        best_bookmakers = {'home': [], 'draw': [], 'away': []}
        
        for bookmaker in bookmakers:
            markets = bookmaker.get('markets', [])
            bookmaker_name = bookmaker.get('title', 'Unknown')
            
            for market in markets:
                if market.get('key') == 'h2h':
                    outcomes = market.get('outcomes', [])
                    
                    for outcome in outcomes:
                        name = outcome.get('name', '')
                        price = outcome.get('price', 0)
                        
                        # Identifier le type de résultat
                        if name == home_team or (home_team.lower() in name.lower() and len(name) < len(home_team) + 5):
                            if price > best_home:
                                best_home = price
                                best_bookmakers['home'] = [bookmaker_name]
                            elif price == best_home and bookmaker_name not in best_bookmakers['home']:
                                best_bookmakers['home'].append(bookmaker_name)
                        
                        elif name == away_team or (away_team.lower() in name.lower() and len(name) < len(away_team) + 5):
                            if price > best_away:
                                best_away = price
                                best_bookmakers['away'] = [bookmaker_name]
                            elif price == best_away and bookmaker_name not in best_bookmakers['away']:
                                best_bookmakers['away'].append(bookmaker_name)
                        
                        elif 'draw' in name.lower() or 'tie' in name.lower() or name.lower() == 'draw':
                            if price > best_draw:
                                best_draw = price
                                best_bookmakers['draw'] = [bookmaker_name]
                            elif price == best_draw and bookmaker_name not in best_bookmakers['draw']:
                                best_bookmakers['draw'].append(bookmaker_name)
        
        # Si pas de cote trouvée, retourner None
        if best_home == 0 or best_away == 0:
            return None
        
        # Si pas de cote nul, estimer
        if best_draw == 0:
            best_draw = (best_home + best_away) / 2
        
        return {
            'home': best_home,
            'draw': best_draw,
            'away': best_away,
            'bookmakers': best_bookmakers
        }
    
    def test_api_key(self) -> Dict:
        """Teste si la clé API est valide.
        
        Returns:
            Dictionnaire avec le statut et les informations
        """
        if not self.api_key:
            return {
                'valid': False,
                'message': 'Aucune clé API configurée'
            }
        
        try:
            response = self._make_request('sports')
            if response:
                return {
                    'valid': True,
                    'message': 'Clé API valide',
                    'sports_count': len(response) if isinstance(response, list) else 0
                }
            else:
                return {
                    'valid': False,
                    'message': 'Erreur lors de la connexion à l\'API'
                }
        except ValueError as e:
            return {
                'valid': False,
                'message': str(e)
            }
        except Exception as e:
            return {
                'valid': False,
                'message': f'Erreur: {str(e)}'
            }
    
    def get_upcoming_matches(self, sport: str = 'soccer', hours: int = 48) -> List[Dict]:
        """Récupère les matchs à venir dans les prochaines heures.
        
        Args:
            sport: Sport à récupérer
            hours: Nombre d'heures à l'avance
            
        Returns:
            Liste des matchs à venir
        """
        return self.get_odds(sport=sport)
    
    def get_match_scores(self, sport: str = 'soccer', days_back: int = 3) -> List[Dict]:
        """Récupère les scores des matchs terminés récemment.
        
        Args:
            sport: Sport à récupérer
            days_back: Nombre de jours en arrière pour récupérer les scores
            
        Returns:
            Liste des matchs terminés avec leurs scores
        """
        params = {
            'daysFrom': days_back,
            'dateFormat': 'iso'
        }
        
        endpoint = f'sports/{sport}/scores'
        response = self._make_request(endpoint, params)
        
        if response:
            return self._format_scores_response(response)
        return []
    
    def _format_scores_response(self, response: List[Dict]) -> List[Dict]:
        """Formate la réponse des scores de l'API.
        
        Args:
            response: Réponse brute de l'API
            
        Returns:
            Liste de matchs avec leurs scores
        """
        formatted_results = []
        
        for event in response:
            # Vérifier que le match est terminé
            if not event.get('completed', False):
                continue
            
            home_team = event.get('home_team', '')
            away_team = event.get('away_team', '')
            
            # Récupérer les scores
            scores = event.get('scores', None)
            if not scores:
                continue
            
            home_score = None
            away_score = None
            
            # Parcourir les scores pour trouver home et away
            for score in scores:
                if score.get('name') == home_team:
                    home_score = score.get('score')
                elif score.get('name') == away_team:
                    away_score = score.get('score')
            
            # Si on n'a pas les deux scores, passer
            if home_score is None or away_score is None:
                continue
            
            # Déterminer le résultat (D/N/E)
            try:
                home_score = int(home_score)
                away_score = int(away_score)
                
                if home_score > away_score:
                    result = 'D'  # Domicile
                elif home_score < away_score:
                    result = 'E'  # Extérieur
                else:
                    result = 'N'  # Nul
                
                match_data = {
                    'api_id': event.get('id', ''),
                    'sport': event.get('sport_key', ''),
                    'competition': event.get('sport_title', ''),
                    'equipe_domicile': home_team,
                    'equipe_exterieur': away_team,
                    'date': event.get('commence_time', ''),
                    'completed': True,
                    'score_domicile': home_score,
                    'score_exterieur': away_score,
                    'resultat': result
                }
                formatted_results.append(match_data)
            except (ValueError, TypeError):
                # Si les scores ne sont pas des nombres, passer
                continue
        
        return formatted_results

