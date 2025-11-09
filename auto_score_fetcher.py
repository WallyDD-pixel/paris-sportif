"""
Récupération AUTOMATIQUE des scores sans intervention.
Utilise des APIs gratuites sans clé.
"""

import requests
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import time


class AutoScoreFetcher:
    """Récupère automatiquement les scores depuis des sources gratuites."""
    
    def __init__(self, cache_manager=None):
        """Initialise le récupérateur automatique.
        
        Args:
            cache_manager: Gestionnaire de cache (optionnel)
        """
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.cache_manager = cache_manager
    
    def get_scores_livescore_api(self, days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis LiveScore API (gratuit, sans clé).
        
        Args:
            days_back: Nombre de jours en arrière
            
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            # LiveScore Biz API - gratuit, pas de clé requise
            base_url = "https://livescore-api.com/api-client/scores/live.json"
            
            response = self.session.get(base_url, params={'key': 'demo', 'secret': 'demo'}, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                matches = data.get('data', {}).get('match', [])
                
                for match in matches:
                    try:
                        if match.get('status') == 'finished':
                            home_team = match.get('home', {}).get('name', '')
                            away_team = match.get('away', {}).get('name', '')
                            home_score = match.get('scores', {}).get('home_score')
                            away_score = match.get('scores', {}).get('away_score')
                            
                            if home_score is not None and away_score is not None:
                                home_score = int(home_score)
                                away_score = int(away_score)
                                
                                if home_score > away_score:
                                    result = 'D'
                                elif home_score < away_score:
                                    result = 'E'
                                else:
                                    result = 'N'
                                
                                results.append({
                                    'api_id': str(match.get('id', '')),
                                    'equipe_domicile': home_team,
                                    'equipe_exterieur': away_team,
                                    'score_domicile': home_score,
                                    'score_exterieur': away_score,
                                    'resultat': result,
                                    'date': match.get('time', ''),
                                    'competition': match.get('competition', {}).get('name', ''),
                                    'completed': True,
                                    'source': 'livescore-api.com'
                                })
                    except Exception as e:
                        continue
        
        except Exception as e:
            print(f"   Erreur LiveScore API: {str(e)}")
        
        return results
    
    def get_scores_sofascore(self, days_back: int = 7) -> List[Dict]:
        """Récupère les scores depuis SofaScore (API publique gratuite).
        
        Args:
            days_back: Nombre de jours en arrière
            
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            # SofaScore API - publique, pas de clé requise
            for days_ago in range(days_back):
                target_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # Récupérer les matchs du jour
                url = f"https://api.sofascore.com/api/v1/sport/football/scheduled-events/{target_date}"
                
                try:
                    response = self.session.get(url, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        events = data.get('events', [])
                        
                        for event in events:
                            try:
                                status = event.get('status', {})
                                
                                # Vérifier si le match est terminé
                                if status.get('type') == 'finished':
                                    home_team = event.get('homeTeam', {}).get('name', '')
                                    away_team = event.get('awayTeam', {}).get('name', '')
                                    
                                    home_score = event.get('homeScore', {}).get('current')
                                    away_score = event.get('awayScore', {}).get('current')
                                    
                                    if home_score is not None and away_score is not None:
                                        home_score = int(home_score)
                                        away_score = int(away_score)
                                        
                                        if home_score > away_score:
                                            result = 'D'
                                        elif home_score < away_score:
                                            result = 'E'
                                        else:
                                            result = 'N'
                                        
                                        # Convertir timestamp Unix en date ISO
                                        timestamp = event.get('startTimestamp', 0)
                                        date_iso = datetime.fromtimestamp(timestamp).isoformat() if timestamp else target_date
                                        
                                        results.append({
                                            'api_id': str(event.get('id', '')),
                                            'equipe_domicile': home_team,
                                            'equipe_exterieur': away_team,
                                            'score_domicile': home_score,
                                            'score_exterieur': away_score,
                                            'resultat': result,
                                            'date': date_iso,
                                            'competition': event.get('tournament', {}).get('name', ''),
                                            'completed': True,
                                            'source': 'sofascore.com'
                                        })
                            except Exception as e:
                                continue
                    
                    time.sleep(0.5)  # Respecter les limites
                    
                except Exception as e:
                    print(f"   Erreur pour {target_date}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"   Erreur SofaScore: {str(e)}")
        
        return results
    
    def get_scores_footapi(self) -> List[Dict]:
        """Récupère les scores depuis FootAPI (gratuit).
        
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            # FootAPI - API publique gratuite
            url = "https://www.fotmob.com/api/matches"
            params = {
                'date': datetime.now().strftime('%Y%m%d')
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                leagues = data.get('leagues', [])
                
                for league in leagues:
                    matches = league.get('matches', [])
                    league_name = league.get('name', '')
                    
                    for match in matches:
                        try:
                            status = match.get('status', {})
                            if status.get('finished'):
                                home = match.get('home', {})
                                away = match.get('away', {})
                                
                                home_score = home.get('score')
                                away_score = away.get('score')
                                
                                if home_score is not None and away_score is not None:
                                    home_score = int(home_score)
                                    away_score = int(away_score)
                                    
                                    if home_score > away_score:
                                        result = 'D'
                                    elif home_score < away_score:
                                        result = 'E'
                                    else:
                                        result = 'N'
                                    
                                    results.append({
                                        'api_id': str(match.get('id', '')),
                                        'equipe_domicile': home.get('name', ''),
                                        'equipe_exterieur': away.get('name', ''),
                                        'score_domicile': home_score,
                                        'score_exterieur': away_score,
                                        'resultat': result,
                                        'date': status.get('utcTime', ''),
                                        'competition': league_name,
                                        'completed': True,
                                        'source': 'fotmob.com'
                                    })
                        except Exception as e:
                            continue
            
            # Récupérer aussi les jours précédents
            for days_ago in range(1, 4):
                date_str = (datetime.now() - timedelta(days=days_ago)).strftime('%Y%m%d')
                params = {'date': date_str}
                
                try:
                    response = self.session.get(url, params=params, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        leagues = data.get('leagues', [])
                        
                        for league in leagues:
                            matches = league.get('matches', [])
                            league_name = league.get('name', '')
                            
                            for match in matches:
                                try:
                                    status = match.get('status', {})
                                    if status.get('finished'):
                                        home = match.get('home', {})
                                        away = match.get('away', {})
                                        
                                        home_score = home.get('score')
                                        away_score = away.get('score')
                                        
                                        if home_score is not None and away_score is not None:
                                            home_score = int(home_score)
                                            away_score = int(away_score)
                                            
                                            if home_score > away_score:
                                                result = 'D'
                                            elif home_score < away_score:
                                                result = 'E'
                                            else:
                                                result = 'N'
                                            
                                            results.append({
                                                'api_id': str(match.get('id', '')),
                                                'equipe_domicile': home.get('name', ''),
                                                'equipe_exterieur': away.get('name', ''),
                                                'score_domicile': home_score,
                                                'score_exterieur': away_score,
                                                'resultat': result,
                                                'date': status.get('utcTime', ''),
                                                'competition': league_name,
                                                'completed': True,
                                                'source': 'fotmob.com'
                                            })
                                except Exception as e:
                                    continue
                    
                    time.sleep(1)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"   Erreur FotMob: {str(e)}")
        
        return results
    
    def get_scores_espn(self) -> List[Dict]:
        """Récupère les scores depuis ESPN API (gratuit, public).
        
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            # ESPN API - OPTIMISÉ : Seulement 3 requêtes au lieu de 20+
            # "all" récupère TOUS les championnats de football en une seule requête
            sports = [
                # Football - UNE SEULE requête pour TOUS les championnats
                ('soccer', 'all'),                          # ✅ Tous les championnats (200+ matchs)
                
                # Basketball - 2 requêtes seulement
                ('basketball', 'nba'),                      # NBA
                ('basketball', 'mens-college-basketball'),  # NCAAB
            ]
            
            # TOTAL : Seulement 3 requêtes au lieu de 20+ !
            
            for sport, league in sports:
                url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard"
                
                try:
                    response = self.session.get(url, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        events = data.get('events', [])
                        
                        for event in events:
                            try:
                                competitions = event.get('competitions', [])
                                
                                for competition in competitions:
                                    # Vérifier si le match est terminé
                                    status = competition.get('status', {})
                                    if status.get('type', {}).get('completed'):
                                        competitors = competition.get('competitors', [])
                                        
                                        if len(competitors) >= 2:
                                            home = next((c for c in competitors if c.get('homeAway') == 'home'), None)
                                            away = next((c for c in competitors if c.get('homeAway') == 'away'), None)
                                            
                                            if home and away:
                                                home_score = home.get('score')
                                                away_score = away.get('score')
                                                
                                                if home_score is not None and away_score is not None:
                                                    try:
                                                        home_score = int(home_score)
                                                        away_score = int(away_score)
                                                        
                                                        if home_score > away_score:
                                                            result = 'D'
                                                        elif home_score < away_score:
                                                            result = 'E'
                                                        else:
                                                            result = 'N'
                                                        
                                                        results.append({
                                                            'api_id': str(event.get('id', '')),
                                                            'equipe_domicile': home.get('team', {}).get('displayName', ''),
                                                            'equipe_exterieur': away.get('team', {}).get('displayName', ''),
                                                            'score_domicile': home_score,
                                                            'score_exterieur': away_score,
                                                            'resultat': result,
                                                            'date': event.get('date', ''),
                                                            'competition': competition.get('league', {}).get('name', ''),
                                                            'completed': True,
                                                            'source': 'espn.com'
                                                        })
                                                    except ValueError:
                                                        continue
                            except Exception as e:
                                continue
                    
                    time.sleep(0.5)
                    
                except Exception as e:
                    print(f"   Erreur {sport}/{league}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"   Erreur ESPN: {str(e)}")
        
        return results
    
    def get_scores_openligadb(self) -> List[Dict]:
        """Récupère les scores depuis OpenLigaDB (gratuit, Bundesliga & co).
        
        Returns:
            Liste des matchs avec scores
        """
        results = []
        
        try:
            # OpenLigaDB - OPTIMISÉ : Seulement Bundesliga 1 (le plus important)
            # Les autres ligues allemandes peuvent être ajoutées si nécessaire
            leagues = [
                ('bl1', '2024'),  # Bundesliga (306 matchs)
                # Commenté pour optimiser : ('bl2', '2024'), ('bl3', '2024')
            ]
            
            # TOTAL : 1 requête au lieu de 3
            
            for league_code, season in leagues:
                url = f"https://api.openligadb.de/getmatchdata/{league_code}/{season}"
                
                try:
                    response = self.session.get(url, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # OpenLigaDB retourne une liste de matchs
                        for match in data:
                            try:
                                # Vérifier si le match est terminé
                                if match.get('matchIsFinished'):
                                    match_results = match.get('matchResults', [])
                                    
                                    # Prendre le score final
                                    final_score = next((r for r in match_results if r.get('resultTypeID') == 2), None)
                                    
                                    if final_score:
                                        home_score = final_score.get('pointsTeam1')
                                        away_score = final_score.get('pointsTeam2')
                                        
                                        if home_score is not None and away_score is not None:
                                            home_score = int(home_score)
                                            away_score = int(away_score)
                                            
                                            if home_score > away_score:
                                                result = 'D'
                                            elif home_score < away_score:
                                                result = 'E'
                                            else:
                                                result = 'N'
                                            
                                            team1 = match.get('team1', {}).get('teamName', '')
                                            team2 = match.get('team2', {}).get('teamName', '')
                                            
                                            results.append({
                                                'api_id': str(match.get('matchID', '')),
                                                'equipe_domicile': team1,
                                                'equipe_exterieur': team2,
                                                'score_domicile': home_score,
                                                'score_exterieur': away_score,
                                                'resultat': result,
                                                'date': match.get('matchDateTime', ''),
                                                'competition': match.get('leagueName', 'Bundesliga'),
                                                'completed': True,
                                                'source': 'openligadb.de'
                                            })
                            except Exception as e:
                                continue
                    
                    time.sleep(0.5)
                    
                except Exception as e:
                    print(f"   Erreur {league_code}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"   Erreur OpenLigaDB: {str(e)}")
        
        return results
    
    def get_all_scores_auto(self, days_back: int = 7, force_refresh: bool = False) -> List[Dict]:
        """Récupère TOUS les scores automatiquement depuis toutes les sources gratuites.
        
        OPTIMISÉ : Utilise le cache et réduit les requêtes à 2-3 au lieu de 20+.
        
        Args:
            days_back: Nombre de jours en arrière
            force_refresh: Force le rafraîchissement même si cache valide
            
        Returns:
            Liste combinée de tous les matchs avec scores
        """
        # OPTIMISATION : Vérifier le cache d'abord
        if not force_refresh and self.cache_manager:
            cached_scores = self.cache_manager.get_cached_scores('scores')
            if cached_scores:
                print("📦 Utilisation du CACHE (valide)")
                print(f"   ✅ {len(cached_scores)} matchs en cache (économie de 2 requêtes)")
                return cached_scores
        
        all_results = []
        
        print("🔄 Récupération OPTIMISÉE...")
        print("=" * 70)
        
        # OPTIMISÉ : Seulement 2 requêtes au lieu de 20+
        # Source 1: ESPN API - UNE SEULE requête "all"
        print("\n🏈 ESPN (1 req pour TOUS les championnats)...")
        try:
            espn_results = self.get_scores_espn()
            all_results.extend(espn_results)
            print(f"   ✅ {len(espn_results)} matchs")
        except Exception as e:
            print(f"   ❌ Erreur: {str(e)}")
        
        # Source 2: OpenLigaDB - UNE requête
        print("\n🇩🇪 OpenLigaDB (1 req Bundesliga)...")
        try:
            openliga_results = self.get_scores_openligadb()
            all_results.extend(openliga_results)
            print(f"   ✅ {len(openliga_results)} matchs")
        except Exception as e:
            print(f"   ❌ Erreur: {str(e)}")
        
        # Dédupliquer
        unique_results = self._deduplicate_results(all_results)
        
        # Sauvegarder dans le cache
        if self.cache_manager:
            self.cache_manager.save_scores(unique_results, 'scores')
        
        print(f"\n📊 TOTAL: {len(unique_results)} matchs")
        print(f"💾 Cache (valide 5 min)")
        print("=" * 70)
        
        return unique_results
    
    def _deduplicate_results(self, results: List[Dict]) -> List[Dict]:
        """Élimine les doublons."""
        seen = set()
        unique_results = []
        
        for result in results:
            key = (
                result.get('equipe_domicile', '').lower().strip(),
                result.get('equipe_exterieur', '').lower().strip(),
                result.get('date', '')[:10]
            )
            
            if key not in seen and key[0] and key[1]:
                seen.add(key)
                unique_results.append(result)
        
        return unique_results


def test_auto_fetcher():
    """Teste le récupérateur automatique."""
    import sys
    import io
    
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    print("\n" + "=" * 70)
    print("TEST AUTOMATIQUE DE RECUPERATION DES SCORES")
    print("=" * 70)
    
    fetcher = AutoScoreFetcher()
    scores = fetcher.get_all_scores_auto(days_back=3)
    
    if scores:
        print(f"\n[OK] {len(scores)} matchs recuperes automatiquement!\n")
        
        # Grouper par compétition
        by_comp = {}
        for match in scores:
            comp = match.get('competition', 'Unknown')
            if comp not in by_comp:
                by_comp[comp] = []
            by_comp[comp].append(match)
        
        print("Repartition par competition:")
        for comp, matches in sorted(by_comp.items(), key=lambda x: len(x[1]), reverse=True)[:10]:
            print(f"  {comp:40} : {len(matches)} matchs")
        
        print("\nExemples de matchs:")
        for i, match in enumerate(scores[:10], 1):
            resultat_text = 'Domicile' if match['resultat'] == 'D' else 'Nul' if match['resultat'] == 'N' else 'Exterieur'
            print(f"\n{i}. {match['equipe_domicile']} vs {match['equipe_exterieur']}")
            print(f"   Score: {match['score_domicile']}-{match['score_exterieur']}")
            print(f"   Resultat: {match['resultat']} ({resultat_text})")
            print(f"   Competition: {match['competition']}")
    else:
        print("\n[X] Aucun match trouve")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    test_auto_fetcher()

