"""
Gestionnaire d'archivage des journées
Sauvegarde et gère l'historique des journées de paris
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Any


class DailyArchiveManager:
    def __init__(self, archive_file: str = "daily_archives.json"):
        self.archive_file = archive_file
        self.archives = self._load_archives()
    
    def _load_archives(self) -> List[Dict[str, Any]]:
        """Charge les archives depuis le fichier."""
        if os.path.exists(self.archive_file):
            try:
                with open(self.archive_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Erreur chargement archives: {e}")
                return []
        return []
    
    def _save_archives(self):
        """Sauvegarde les archives dans le fichier."""
        try:
            with open(self.archive_file, 'w', encoding='utf-8') as f:
                json.dump(self.archives, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur sauvegarde archives: {e}")
    
    def archive_current_day(self, predictions: List[Dict[str, Any]], date: str = None) -> Dict[str, Any]:
        """
        Archive la journée actuelle.
        
        Args:
            predictions: Liste des prédictions/matchs de la journée
            date: Date de la journée (YYYY-MM-DD), par défaut aujourd'hui
        
        Returns:
            Statistiques de la journée archivée
        """
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # Vérifier si cette date existe déjà
        existing = next((a for a in self.archives if a['date'] == date), None)
        if existing:
            # Mettre à jour l'archive existante
            self.archives.remove(existing)
        
        # Calculer les statistiques
        total_matches = len(predictions)
        completed = sum(1 for p in predictions if p.get('completed', False))
        correct = sum(1 for p in predictions 
                     if p.get('completed', False) and p.get('prediction_correcte', False))
        incorrect = sum(1 for p in predictions 
                       if p.get('completed', False) and p.get('prediction_correcte') == False)
        
        accuracy = (correct / completed * 100) if completed > 0 else 0
        
        # Créer l'archive
        archive = {
            'date': date,
            'archived_at': datetime.now().isoformat(),
            'total_matches': total_matches,
            'completed_matches': completed,
            'correct_predictions': correct,
            'incorrect_predictions': incorrect,
            'accuracy': round(accuracy, 2),
            'predictions': predictions
        }
        
        # Ajouter au début de la liste (plus récent en premier)
        self.archives.insert(0, archive)
        
        # Limiter à 90 jours d'historique
        self.archives = self.archives[:90]
        
        self._save_archives()
        
        return {
            'date': date,
            'total_matches': total_matches,
            'completed': completed,
            'correct': correct,
            'incorrect': incorrect,
            'accuracy': accuracy
        }
    
    def get_all_archives(self) -> List[Dict[str, Any]]:
        """Retourne toutes les archives."""
        return self.archives
    
    def get_archive_by_date(self, date: str) -> Dict[str, Any]:
        """Récupère une archive spécifique par date."""
        return next((a for a in self.archives if a['date'] == date), None)
    
    def get_recent_archives(self, limit: int = 30) -> List[Dict[str, Any]]:
        """Récupère les N dernières archives."""
        return self.archives[:limit]
    
    def delete_archive(self, date: str) -> bool:
        """Supprime une archive."""
        archive = self.get_archive_by_date(date)
        if archive:
            self.archives.remove(archive)
            self._save_archives()
            return True
        return False
    
    def get_statistics_summary(self) -> Dict[str, Any]:
        """Calcule des statistiques globales sur toutes les archives."""
        if not self.archives:
            return {
                'total_days': 0,
                'total_matches': 0,
                'total_completed': 0,
                'total_correct': 0,
                'total_incorrect': 0,
                'overall_accuracy': 0,
                'best_day': None,
                'worst_day': None
            }
        
        total_matches = sum(a['total_matches'] for a in self.archives)
        total_completed = sum(a['completed_matches'] for a in self.archives)
        total_correct = sum(a['correct_predictions'] for a in self.archives)
        total_incorrect = sum(a['incorrect_predictions'] for a in self.archives)
        
        overall_accuracy = (total_correct / total_completed * 100) if total_completed > 0 else 0
        
        # Meilleur et pire jour (parmi ceux avec au moins 3 matchs terminés)
        valid_days = [a for a in self.archives if a['completed_matches'] >= 3]
        best_day = max(valid_days, key=lambda a: a['accuracy']) if valid_days else None
        worst_day = min(valid_days, key=lambda a: a['accuracy']) if valid_days else None
        
        return {
            'total_days': len(self.archives),
            'total_matches': total_matches,
            'total_completed': total_completed,
            'total_correct': total_correct,
            'total_incorrect': total_incorrect,
            'overall_accuracy': round(overall_accuracy, 2),
            'best_day': best_day,
            'worst_day': worst_day
        }

