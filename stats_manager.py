"""
Gestionnaire de statistiques quotidiennes.
Stocke les performances par jour.
"""

import json
import os
from datetime import datetime, date
from typing import Dict, List, Optional


class StatsManager:
    """Gère les statistiques quotidiennes et l'historique."""
    
    def __init__(self, stats_file: str = "data/daily_stats.json"):
        """Initialise le gestionnaire de statistiques.
        
        Args:
            stats_file: Fichier de statistiques
        """
        self.stats_file = stats_file
        
        # Créer le dossier si nécessaire
        os.makedirs(os.path.dirname(stats_file), exist_ok=True)
        
        # Initialiser le fichier
        if not os.path.exists(stats_file):
            self._save_stats({})
    
    def _save_stats(self, data: Dict):
        """Sauvegarde les statistiques."""
        with open(self.stats_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _load_stats(self) -> Dict:
        """Charge les statistiques."""
        try:
            with open(self.stats_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def get_today_stats(self, data_manager) -> Dict:
        """Calcule les statistiques du jour.
        
        Args:
            data_manager: Instance de DataManager
            
        Returns:
            Dictionnaire avec les stats du jour
        """
        today = date.today().isoformat()
        all_matches = data_manager.get_all_matches()
        
        # Filtrer les matchs d'aujourd'hui
        today_matches = [m for m in all_matches if m.get('date', '')[:10] == today]
        
        # Calculer les stats
        total_today = len(today_matches)
        with_results = len([m for m in today_matches if m.get('resultat')])
        pending = total_today - with_results
        in_progress = len([m for m in today_matches if m.get('score_domicile') is not None and not m.get('completed', True)])
        
        # Calculer la précision pour les matchs terminés
        correct = 0
        incorrect = 0
        
        for match in today_matches:
            if match.get('resultat'):
                # Faire une prédiction pour ce match
                from ml_model import MLModel
                from predictor import Predictor
                
                ml_model = MLModel()
                ml_model._load_model()
                predictor = Predictor(data_manager, ml_model)
                
                pred = predictor.predict_match(match)
                predicted = pred['prediction'].get('prediction', 'N/A')
                actual = match.get('resultat')
                
                if predicted == actual:
                    correct += 1
                else:
                    incorrect += 1
        
        accuracy = (correct / (correct + incorrect) * 100) if (correct + incorrect) > 0 else 0
        
        return {
            'date': today,
            'total_matchs': total_today,
            'avec_resultat': with_results,
            'en_attente': pending,
            'en_cours': in_progress,
            'predictions_correctes': correct,
            'predictions_incorrectes': incorrect,
            'precision': accuracy,
            'tous_termines': pending == 0 and total_today > 0
        }
    
    def save_daily_stats(self, daily_stats: Dict):
        """Sauvegarde les statistiques quotidiennes.
        
        Args:
            daily_stats: Statistiques du jour
        """
        all_stats = self._load_stats()
        today = daily_stats['date']
        
        # Ajouter/mettre à jour les stats du jour
        all_stats[today] = {
            **daily_stats,
            'saved_at': datetime.now().isoformat()
        }
        
        self._save_stats(all_stats)
    
    def get_stats_history(self, days: int = 7) -> List[Dict]:
        """Récupère l'historique des statistiques.
        
        Args:
            days: Nombre de jours à récupérer
            
        Returns:
            Liste des statistiques par jour
        """
        all_stats = self._load_stats()
        
        # Trier par date décroissante
        sorted_stats = sorted(all_stats.items(), key=lambda x: x[0], reverse=True)
        
        return [{'date': k, **v} for k, v in sorted_stats[:days]]
    
    def check_and_save_if_complete(self, data_manager) -> bool:
        """Vérifie si tous les matchs du jour sont terminés et sauvegarde.
        
        Args:
            data_manager: Instance de DataManager
            
        Returns:
            True si sauvegarde effectuée
        """
        stats = self.get_today_stats(data_manager)
        
        # Si tous les matchs sont terminés ET qu'on a au moins 1 match
        if stats['tous_termines']:
            # Vérifier si on n'a pas déjà sauvegardé aujourd'hui
            all_stats = self._load_stats()
            today = stats['date']
            
            if today not in all_stats or all_stats[today].get('avec_resultat', 0) < stats['avec_resultat']:
                # Sauvegarder
                self.save_daily_stats(stats)
                return True
        
        return False

