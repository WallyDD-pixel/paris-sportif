"""
Module de prédiction et recommandation de paris.
Combine le modèle ML avec la logique métier pour recommander des paris.
"""

from typing import Dict, List, Optional
from data_manager import DataManager
from ml_model import MLModel
import pandas as pd


class Predictor:
    """Gère les prédictions et recommandations de paris."""
    
    def __init__(self, data_manager: DataManager, ml_model: MLModel):
        """Initialise le prédicteur.
        
        Args:
            data_manager: Instance du gestionnaire de données
            ml_model: Instance du modèle ML
        """
        self.data_manager = data_manager
        self.ml_model = ml_model
    
    def predict_match(self, match_data: Dict) -> Dict:
        """Prédit le résultat d'un match et recommande un pari.
        
        Args:
            match_data: Dictionnaire avec les données du match
            
        Returns:
            Dictionnaire avec la prédiction et la recommandation
        """
        # Obtenir la prédiction du modèle
        prediction = self.ml_model.predict(match_data)
        
        # Calculer la valeur attendue (expected value)
        cote_d = match_data.get('cote_domicile', 1.0)
        cote_n = match_data.get('cote_nul', 1.0)
        cote_e = match_data.get('cote_exterieur', 1.0)
        
        # Valeur attendue pour chaque pari
        ev_d = prediction['D'] * cote_d - 1
        ev_n = prediction['N'] * cote_n - 1
        ev_e = prediction['E'] * cote_e - 1
        
        # Recommandation basée sur la valeur attendue et la confiance
        recommendations = []
        
        if ev_d > 0.1 and prediction['D'] > 0.4:
            recommendations.append({
                'type': 'D',
                'cote': cote_d,
                'probabilite': prediction['D'],
                'valeur_attendue': ev_d,
                'confiance': prediction['confidence']
            })
        
        if ev_n > 0.1 and prediction['N'] > 0.25:
            recommendations.append({
                'type': 'N',
                'cote': cote_n,
                'probabilite': prediction['N'],
                'valeur_attendue': ev_n,
                'confiance': prediction['confidence']
            })
        
        if ev_e > 0.1 and prediction['E'] > 0.4:
            recommendations.append({
                'type': 'E',
                'cote': cote_e,
                'probabilite': prediction['E'],
                'valeur_attendue': ev_e,
                'confiance': prediction['confidence']
            })
        
        # Trier par valeur attendue
        recommendations.sort(key=lambda x: x['valeur_attendue'], reverse=True)
        
        return {
            'prediction': prediction,
            'recommendations': recommendations,
            'best_bet': recommendations[0] if recommendations else None,
            'match_data': match_data
        }
    
    def get_all_predictions(self) -> List[Dict]:
        """Obtient les prédictions pour tous les matchs à venir.
        
        Returns:
            Liste de dictionnaires avec les prédictions
        """
        pending_matches = self.data_manager.get_pending_matches()
        predictions = []
        
        for match in pending_matches:
            pred = self.predict_match(match)
            predictions.append(pred)
        
        # Trier par confiance et valeur attendue
        predictions.sort(
            key=lambda x: (
                x['best_bet']['valeur_attendue'] if x['best_bet'] else -1,
                x['prediction']['confidence']
            ),
            reverse=True
        )
        
        return predictions
    
    def train_model(self) -> Dict:
        """Entraîne le modèle avec les données disponibles (incluant le cache API).
        
        Returns:
            Dictionnaire avec les résultats de l'entraînement
        """
        # Utiliser le DataFrame enrichi qui combine les données principales et le cache API
        df = self.data_manager.get_enhanced_dataframe()
        
        if df.empty:
            return {
                'success': False,
                'message': 'Aucune donnée disponible pour l\'entraînement'
            }
        
        result = self.ml_model.train(df)
        result['success'] = result['status'] == 'success'
        result['data_samples'] = len(df)
        
        return result
    
    def get_statistics(self) -> Dict:
        """Obtient les statistiques du modèle et des données.
        
        Returns:
            Dictionnaire avec les statistiques
        """
        all_matches = self.data_manager.get_all_matches()
        matches_with_results = self.data_manager.get_matches_with_results()
        pending_matches = self.data_manager.get_pending_matches()
        
        stats = {
            'total_matches': len(all_matches),
            'matches_with_results': len(matches_with_results),
            'pending_matches': len(pending_matches),
            'model_trained': self.ml_model.is_trained
        }
        
        if matches_with_results:
            # Statistiques des résultats
            results = [m['resultat'] for m in matches_with_results]
            stats['resultats'] = {
                'D': results.count('D'),
                'N': results.count('N'),
                'E': results.count('E')
            }
        
        return stats
    
    def get_all_predictions_with_results(self) -> List[Dict]:
        """Obtient toutes les prédictions incluant celles avec des résultats réels.
        
        Returns:
            Liste de dictionnaires avec les prédictions et comparaisons
        """
        all_matches = self.data_manager.get_all_matches()
        predictions = []
        
        for match in all_matches:
            pred = self.predict_match(match)
            
            # Ajouter le résultat réel si disponible
            if match.get('resultat'):
                pred['resultat_reel'] = match.get('resultat')
                pred['score_domicile'] = match.get('score_domicile')
                pred['score_exterieur'] = match.get('score_exterieur')
                
                # Vérifier si la prédiction était correcte
                predicted_result = pred['prediction'].get('prediction', 'N/A')
                pred['prediction_correcte'] = (predicted_result == match.get('resultat'))
            else:
                pred['resultat_reel'] = None
                pred['prediction_correcte'] = None
            
            predictions.append(pred)
        
        # Trier : matchs avec résultats en premier, puis par confiance
        predictions.sort(
            key=lambda x: (
                x['resultat_reel'] is None,  # False (avec résultat) avant True (sans résultat)
                -(x['best_bet']['valeur_attendue'] if x['best_bet'] else -1),
                -x['prediction']['confidence']
            )
        )
        
        return predictions
    
    def get_prediction_accuracy(self) -> Dict:
        """Calcule la précision des prédictions par rapport aux résultats réels.
        
        Returns:
            Dictionnaire avec les statistiques de précision
        """
        matches_with_results = self.data_manager.get_matches_with_results()
        
        if not matches_with_results:
            return {
                'total': 0,
                'correct': 0,
                'incorrect': 0,
                'accuracy': 0.0
            }
        
        correct = 0
        total = len(matches_with_results)
        
        for match in matches_with_results:
            prediction = self.ml_model.predict(match)
            predicted_result = prediction.get('prediction', 'N/A')
            actual_result = match.get('resultat')
            
            if predicted_result == actual_result:
                correct += 1
        
        accuracy = correct / total if total > 0 else 0.0
        
        return {
            'total': total,
            'correct': correct,
            'incorrect': total - correct,
            'accuracy': accuracy
        }

