"""
Module de gestion des données pour le bot de paris sportifs.
Gère le stockage, le chargement et la mise à jour des données de matchs.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import pandas as pd


class DataManager:
    """Gère le stockage et la récupération des données de matchs."""
    
    def __init__(self, data_dir: str = "data"):
        """Initialise le gestionnaire de données.
        
        Args:
            data_dir: Répertoire pour stocker les données
        """
        self.data_dir = data_dir
        self.matches_file = os.path.join(data_dir, "matches.json")
        self.results_file = os.path.join(data_dir, "results.json")
        self.api_cache_file = os.path.join(data_dir, "api_cache.json")  # Cache des données API
        
        # Créer le répertoire s'il n'existe pas
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialiser les fichiers s'ils n'existent pas
        if not os.path.exists(self.matches_file):
            self._save_json(self.matches_file, [])
        if not os.path.exists(self.results_file):
            self._save_json(self.results_file, [])
        if not os.path.exists(self.api_cache_file):
            self._save_json(self.api_cache_file, [])
    
    def _save_json(self, filepath: str, data: any):
        """Sauvegarde des données en JSON."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _load_json(self, filepath: str) -> any:
        """Charge des données depuis un fichier JSON."""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def add_match(self, match_data: Dict):
        """Ajoute un nouveau match à la base de données.
        
        Args:
            match_data: Dictionnaire contenant les informations du match
                - date: Date du match
                - equipe_domicile: Nom de l'équipe à domicile
                - equipe_exterieur: Nom de l'équipe à l'extérieur
                - competition: Nom de la compétition
                - cote_domicile: Cote pour la victoire à domicile
                - cote_nul: Cote pour le match nul
                - cote_exterieur: Cote pour la victoire à l'extérieur
        """
        matches = self._load_json(self.matches_file)
        
        match_data['id'] = len(matches) + 1
        match_data['date_ajout'] = datetime.now().isoformat()
        match_data['resultat'] = None  # Sera mis à jour après le match
        
        matches.append(match_data)
        self._save_json(self.matches_file, matches)
    
    def add_result(self, match_id: int, result: str, score_domicile: int, score_exterieur: int):
        """Ajoute le résultat d'un match.
        
        Args:
            match_id: ID du match
            result: 'D' (domicile), 'N' (nul), 'E' (extérieur)
            score_domicile: Score de l'équipe à domicile
            score_exterieur: Score de l'équipe à l'extérieur
        """
        matches = self._load_json(self.matches_file)
        results = self._load_json(self.results_file)
        
        # Mettre à jour le match
        for match in matches:
            if match['id'] == match_id:
                match['resultat'] = result
                match['score_domicile'] = score_domicile
                match['score_exterieur'] = score_exterieur
                break
        
        # Ajouter au fichier de résultats
        result_data = {
            'match_id': match_id,
            'resultat': result,
            'score_domicile': score_domicile,
            'score_exterieur': score_exterieur,
            'date': datetime.now().isoformat()
        }
        results.append(result_data)
        
        self._save_json(self.matches_file, matches)
        self._save_json(self.results_file, results)
    
    def get_all_matches(self) -> List[Dict]:
        """Récupère tous les matchs."""
        return self._load_json(self.matches_file)
    
    def get_matches_with_results(self) -> List[Dict]:
        """Récupère tous les matchs avec leurs résultats."""
        matches = self._load_json(self.matches_file)
        return [m for m in matches if m.get('resultat') is not None]
    
    def get_pending_matches(self) -> List[Dict]:
        """Récupère les matchs sans résultat (à venir)."""
        matches = self._load_json(self.matches_file)
        return [m for m in matches if m.get('resultat') is None]
    
    def get_dataframe(self) -> pd.DataFrame:
        """Convertit les données en DataFrame pandas pour le ML.
        
        Returns:
            DataFrame avec les colonnes nécessaires pour l'entraînement
        """
        matches = self.get_matches_with_results()
        
        if not matches:
            return pd.DataFrame()
        
        data = []
        for match in matches:
            data.append({
                'cote_domicile': match.get('cote_domicile', 0),
                'cote_nul': match.get('cote_nul', 0),
                'cote_exterieur': match.get('cote_exterieur', 0),
                'resultat': match.get('resultat', 'N'),
                'competition': match.get('competition', '')
            })
        
        return pd.DataFrame(data)
    
    def save_api_matches(self, matches: List[Dict], auto_add: bool = True):
        """Sauvegarde automatiquement les matchs récupérés de l'API.
        
        Args:
            matches: Liste des matchs récupérés de l'API
            auto_add: Si True, ajoute automatiquement les nouveaux matchs à la base principale
        """
        cache = self._load_json(self.api_cache_file)
        existing_matches = self._load_json(self.matches_file)
        
        # Créer un set des api_id existants pour éviter les doublons
        existing_api_ids = {m.get('api_id') for m in existing_matches if m.get('api_id')}
        existing_cache_ids = {m.get('api_id') for m in cache if m.get('api_id')}
        
        new_matches_count = 0
        updated_matches_count = 0
        
        for match in matches:
            api_id = match.get('api_id')
            if not api_id:
                continue
            
            # Ajouter au cache avec timestamp
            match_cache_entry = {
                **match,
                'date_recuperation': datetime.now().isoformat(),
                'source': 'api_auto'
            }
            
            # Vérifier si c'est un nouveau match dans le cache
            if api_id not in existing_cache_ids:
                cache.append(match_cache_entry)
                existing_cache_ids.add(api_id)
                new_matches_count += 1
            
            # Si auto_add est activé et que le match n'existe pas dans la base principale
            if auto_add and api_id not in existing_api_ids:
                # Ajouter à la base principale sans résultat
                match_to_add = match.copy()
                match_to_add['id'] = len(existing_matches) + 1
                match_to_add['date_ajout'] = datetime.now().isoformat()
                match_to_add['resultat'] = None
                existing_matches.append(match_to_add)
                existing_api_ids.add(api_id)
                updated_matches_count += 1
        
        # Sauvegarder
        self._save_json(self.api_cache_file, cache)
        if auto_add and updated_matches_count > 0:
            self._save_json(self.matches_file, existing_matches)
        
        return {
            'new_in_cache': new_matches_count,
            'added_to_main': updated_matches_count,
            'total_cached': len(cache)
        }
    
    def save_predictions(self, predictions: List[Dict]):
        """Sauvegarde les prédictions dans les matchs correspondants.
        
        Args:
            predictions: Liste des prédictions avec match_data et best_bet
        """
        matches = self._load_json(self.matches_file)
        
        # Créer un dict des prédictions par id (l'ID est dans match_data)
        predictions_by_id = {}
        for p in predictions:
            match_data = p.get('match_data', {})
            match_id = match_data.get('id')
            if match_id:
                predictions_by_id[match_id] = p
        
        # Mettre à jour les matchs avec les prédictions
        for match in matches:
            match_id = match.get('id')
            if match_id in predictions_by_id:
                pred = predictions_by_id[match_id]
                
                # Convertir best_bet au format 'pari' (pas 'type')
                best_bet = pred.get('best_bet')
                if best_bet:
                    # Convertir 'type' en 'pari' pour compatibilité
                    match['best_bet'] = {
                        'pari': best_bet.get('type', 'D'),
                        'cote': best_bet.get('cote', 0),
                        'probabilite': best_bet.get('probabilite', 0),
                        'valeur_attendue': best_bet.get('valeur_attendue', 0),
                        'confiance': best_bet.get('confiance', 0)
                    }
                
                match['prediction'] = pred.get('prediction')
                
                # Vérifier si la prédiction est correcte (si le match est terminé)
                if match.get('resultat') and match.get('completed'):
                    best_bet = match.get('best_bet')
                    if best_bet:
                        match['prediction_correcte'] = (
                            best_bet.get('pari') == match['resultat']
                        )
        
        self._save_json(self.matches_file, matches)
    
    def get_api_cache(self) -> List[Dict]:
        """Récupère toutes les données du cache API.
        
        Returns:
            Liste de tous les matchs récupérés de l'API
        """
        return self._load_json(self.api_cache_file)
    
    def get_api_cache_for_ml(self) -> pd.DataFrame:
        """Récupère les données du cache API pour l'entraînement ML.
        
        Returns:
            DataFrame avec les données du cache API
        """
        cache = self.get_api_cache()
        matches_with_results = self.get_matches_with_results()
        
        # Créer un dictionnaire pour mapper api_id aux résultats
        results_map = {}
        for match in matches_with_results:
            api_id = match.get('api_id')
            if api_id:
                results_map[api_id] = {
                    'resultat': match.get('resultat'),
                    'score_domicile': match.get('score_domicile'),
                    'score_exterieur': match.get('score_exterieur')
                }
        
        # Combiner les données du cache avec les résultats
        data = []
        for match in cache:
            api_id = match.get('api_id')
            result_info = results_map.get(api_id, {})
            
            # Inclure seulement les matchs avec résultats pour l'entraînement
            if result_info.get('resultat'):
                data.append({
                    'cote_domicile': match.get('cote_domicile', 0),
                    'cote_nul': match.get('cote_nul', 0),
                    'cote_exterieur': match.get('cote_exterieur', 0),
                    'resultat': result_info.get('resultat', 'N'),
                    'competition': match.get('competition', ''),
                    'sport': match.get('sport', ''),
                    'date_recuperation': match.get('date_recuperation', '')
                })
        
        return pd.DataFrame(data)
    
    def get_enhanced_dataframe(self) -> pd.DataFrame:
        """Récupère un DataFrame enrichi combinant les données principales et le cache API.
        
        Returns:
            DataFrame avec toutes les données disponibles pour l'entraînement
        """
        # Données principales
        main_df = self.get_dataframe()
        
        # Données du cache API
        cache_df = self.get_api_cache_for_ml()
        
        # Combiner les deux DataFrames
        if main_df.empty:
            return cache_df
        elif cache_df.empty:
            return main_df
        else:
            # Combiner en évitant les doublons
            combined = pd.concat([main_df, cache_df], ignore_index=True)
            # Supprimer les doublons basés sur les cotes et le résultat
            combined = combined.drop_duplicates(
                subset=['cote_domicile', 'cote_nul', 'cote_exterieur', 'resultat'],
                keep='first'
            )
            return combined
    
    def clear_data(self):
        """Efface toutes les données (pour réinitialisation)."""
        self._save_json(self.matches_file, [])
        self._save_json(self.results_file, [])
        self._save_json(self.api_cache_file, [])
    
    def clear_api_cache(self):
        """Efface uniquement le cache API."""
        self._save_json(self.api_cache_file, [])
    
    def update_match_results(self, results: List[Dict]) -> Dict:
        """Met à jour les résultats des matchs basé sur les données de l'API.
        
        Args:
            results: Liste des résultats récupérés de l'API
            
        Returns:
            Dictionnaire avec les statistiques de mise à jour
        """
        matches = self._load_json(self.matches_file)
        updated_count = 0
        matched_by_name = 0
        
        # Créer un dictionnaire des résultats par api_id
        results_map = {r.get('api_id'): r for r in results if r.get('api_id')}
        
        for match in matches:
            # Ignorer les matchs qui ont déjà un résultat
            if match.get('resultat'):
                continue
            
            api_id = match.get('api_id')
            result_data = None
            
            # Méthode 1: Correspondance par api_id (préférée)
            if api_id and api_id in results_map:
                result_data = results_map[api_id]
            else:
                # Méthode 2: Correspondance par noms d'équipes et date approximative
                match_home = match.get('equipe_domicile', '').lower().strip()
                match_away = match.get('equipe_exterieur', '').lower().strip()
                match_date = match.get('date', '')[:10] if match.get('date') else None
                
                for result in results:
                    result_home = result.get('equipe_domicile', '').lower().strip()
                    result_away = result.get('equipe_exterieur', '').lower().strip()
                    result_date = result.get('date', '')[:10] if result.get('date') else None
                    
                    # Vérifier si les noms correspondent (avec une tolérance pour les variations)
                    if (self._teams_match(match_home, result_home) and 
                        self._teams_match(match_away, result_away) and
                        match_date == result_date):
                        result_data = result
                        matched_by_name += 1
                        break
            
            # Si on a trouvé un résultat, mettre à jour le match
            if result_data:
                match['resultat'] = result_data.get('resultat')
                match['score_domicile'] = result_data.get('score_domicile')
                match['score_exterieur'] = result_data.get('score_exterieur')
                
                # IMPORTANT : Préserver le statut completed du résultat source
                # Si completed=False dans result_data, c'est un match EN COURS
                match['completed'] = result_data.get('completed', True)
                
                match['date_resultat'] = datetime.now().isoformat()
                updated_count += 1
        
        if updated_count > 0:
            self._save_json(self.matches_file, matches)
        
        return {
            'updated_count': updated_count,
            'total_results': len(results),
            'matched_by_name': matched_by_name
        }
    
    def _teams_match(self, team1: str, team2: str) -> bool:
        """Vérifie si deux noms d'équipes correspondent (algorithme amélioré).
        
        Args:
            team1: Nom de la première équipe
            team2: Nom de la deuxième équipe
            
        Returns:
            True si les équipes correspondent
        """
        if not team1 or not team2:
            return False
        
        # Normaliser (minuscules, strip)
        t1 = team1.lower().strip()
        t2 = team2.lower().strip()
        
        # Correspondance exacte
        if t1 == t2:
            return True
        
        # Normaliser davantage : enlever accents, tirets, points
        import unicodedata
        def normalize(text):
            # Enlever les accents
            text = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
            # Enlever ponctuation
            text = text.replace('.', ' ').replace('-', ' ').replace("'", ' ')
            # Espaces multiples en un seul
            text = ' '.join(text.split())
            return text
        
        t1_norm = normalize(t1)
        t2_norm = normalize(t2)
        
        # Correspondance après normalisation
        if t1_norm == t2_norm:
            return True
        
        # Vérifier si l'un contient l'autre
        if t1_norm in t2_norm or t2_norm in t1_norm:
            return True
        
        # Enlever les mots communs
        common_words = ['fc', 'cf', 'ac', 'sc', 'club', 'united', 'city', 'afc', 'de', 'vs', 'the', 'sporting', 'real']
        t1_words = set([w for w in t1_norm.split() if w not in common_words and len(w) > 2])
        t2_words = set([w for w in t2_norm.split() if w not in common_words and len(w) > 2])
        
        # Si au moins 60% des mots correspondent
        if t1_words and t2_words:
            intersection = len(t1_words.intersection(t2_words))
            min_words = min(len(t1_words), len(t2_words))
            if min_words > 0 and (intersection / min_words) >= 0.6:
                return True
        
        # Vérifier les abréviations et variations courantes
        abbreviations = {
            'psg': 'paris saint germain',
            'paris saint germain': 'paris saint germain',
            'lyon': 'olympique lyonnais',
            'olympique lyonnais': 'lyon',
            'om': 'olympique marseille',
            'ol': 'olympique lyonnais',
            'inter milan': 'internazionale',
            'inter': 'internazionale',
            'barca': 'barcelona',
            'man united': 'manchester united',
            'man city': 'manchester city',
            'feyenoord': 'feyenoord rotterdam',
            'feyenoord rotterdam': 'feyenoord',
            'ajax': 'ajax amsterdam',
            'ajax amsterdam': 'ajax',
            'psv': 'psv eindhoven',
            'psv eindhoven': 'psv',
        }
        
        for key, value in abbreviations.items():
            if (key in t1_norm and value in t2_norm) or (key in t2_norm and value in t1_norm):
                return True
            if (value in t1_norm and key in t2_norm) or (value in t2_norm and key in t1_norm):
                return True
        
        # Dernière tentative : comparer le mot le plus long
        t1_longest = max(t1_words, key=len) if t1_words else ''
        t2_longest = max(t2_words, key=len) if t2_words else ''
        
        if t1_longest and t2_longest and len(t1_longest) > 4:
            if t1_longest in t2_norm or t2_longest in t1_norm:
                return True
        
        return False
    
    def get_match_by_api_id(self, api_id: str) -> Optional[Dict]:
        """Récupère un match par son api_id.
        
        Args:
            api_id: ID du match dans l'API
            
        Returns:
            Dictionnaire du match ou None si non trouvé
        """
        matches = self._load_json(self.matches_file)
        for match in matches:
            if match.get('api_id') == api_id:
                return match
        return None
    
    def remove_matches_by_date(self, target_date: str) -> int:
        """Supprime tous les matchs d'une date spécifique.
        
        Args:
            target_date: Date cible au format YYYY-MM-DD
            
        Returns:
            Nombre de matchs supprimés
        """
        matches = self._load_json(self.matches_file)
        initial_count = len(matches)
        
        # Filtrer pour garder seulement les matchs qui ne sont PAS de la date cible
        filtered_matches = []
        for match in matches:
            match_date = match.get('date', '')[:10] if match.get('date') else None
            if match_date != target_date:
                filtered_matches.append(match)
        
        # Sauvegarder
        self._save_json(self.matches_file, filtered_matches)
        
        removed_count = initial_count - len(filtered_matches)
        return removed_count

