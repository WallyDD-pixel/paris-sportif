"""
Module de machine learning pour les prédictions de paris sportifs.
Utilise un modèle de classification pour prédire les résultats de matchs.
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
from typing import Dict, Tuple, Optional


class MLModel:
    """Modèle de machine learning pour prédire les résultats de matchs."""
    
    def __init__(self, model_dir: str = "models"):
        """Initialise le modèle ML.
        
        Args:
            model_dir: Répertoire pour sauvegarder le modèle
        """
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        self.model_file = os.path.join(model_dir, "betting_model.pkl")
        self.label_encoder_file = os.path.join(model_dir, "label_encoder.pkl")
        
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.label_encoder = LabelEncoder()
        self.is_trained = False
    
    def _save_model(self):
        """Sauvegarde le modèle et l'encodeur."""
        with open(self.model_file, 'wb') as f:
            pickle.dump(self.model, f)
        with open(self.label_encoder_file, 'wb') as f:
            pickle.dump(self.label_encoder, f)
    
    def _load_model(self) -> bool:
        """Charge le modèle et l'encodeur depuis le disque.
        
        Returns:
            True si le modèle a été chargé, False sinon
        """
        if os.path.exists(self.model_file) and os.path.exists(self.label_encoder_file):
            try:
                with open(self.model_file, 'rb') as f:
                    self.model = pickle.load(f)
                with open(self.label_encoder_file, 'rb') as f:
                    self.label_encoder = pickle.load(f)
                self.is_trained = True
                return True
            except Exception as e:
                print(f"Erreur lors du chargement du modèle: {e}")
                return False
        return False
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """Prépare les features pour l'entraînement ou la prédiction.
        
        Args:
            df: DataFrame avec les données
            
        Returns:
            Tuple (X, y) où X sont les features et y les labels (None si pas de labels)
        """
        if df.empty:
            return np.array([]), None
        
        # Features: cotes et compétition encodée
        features = ['cote_domicile', 'cote_nul', 'cote_exterieur']
        
        # Encoder la compétition si elle existe
        if 'competition' in df.columns and df['competition'].notna().any():
            df['competition_encoded'] = pd.Categorical(df['competition']).codes
            features.append('competition_encoded')
        
        X = df[features].values
        
        # Labels si disponibles
        y = None
        if 'resultat' in df.columns and df['resultat'].notna().any():
            y = self.label_encoder.fit_transform(df['resultat'].values)
        
        return X, y
    
    def train(self, df: pd.DataFrame) -> Dict[str, float]:
        """Entraîne le modèle sur les données fournies.
        
        Args:
            df: DataFrame avec les données d'entraînement
            
        Returns:
            Dictionnaire avec les métriques d'évaluation
        """
        if df.empty or len(df) < 10:
            return {
                'accuracy': 0.0,
                'status': 'insufficient_data',
                'message': 'Pas assez de données pour entraîner (minimum 10 matchs avec résultats)'
            }
        
        X, y = self.prepare_features(df)
        
        if y is None:
            return {
                'accuracy': 0.0,
                'status': 'no_labels',
                'message': 'Aucun résultat disponible pour l\'entraînement'
            }
        
        # Séparation train/test
        if len(X) > 20:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
        else:
            X_train, X_test, y_train, y_test = X, X, y, y
        
        # Entraînement
        self.model.fit(X_train, y_train)
        
        # Évaluation
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        self.is_trained = True
        self._save_model()
        
        return {
            'accuracy': float(accuracy),
            'status': 'success',
            'message': f'Modèle entraîné avec {len(X_train)} exemples',
            'test_samples': len(X_test)
        }
    
    def predict(self, match_data: Dict) -> Dict[str, float]:
        """Prédit le résultat d'un match.
        
        Args:
            match_data: Dictionnaire avec les données du match
                - cote_domicile: Cote pour la victoire à domicile
                - cote_nul: Cote pour le match nul
                - cote_exterieur: Cote pour la victoire à l'extérieur
                - competition: (optionnel) Nom de la compétition
                
        Returns:
            Dictionnaire avec les probabilités pour chaque résultat
        """
        if not self.is_trained:
            # Essayer de charger un modèle existant
            if not self._load_model():
                # Retourner des probabilités basées sur les cotes si pas de modèle
                return self._predict_from_odds(match_data)
        
        # Préparer les features
        df = pd.DataFrame([match_data])
        
        # Encoder la compétition si nécessaire
        if 'competition' in match_data and match_data['competition']:
            # Pour la prédiction, on utilise un encodage simple
            # Dans un vrai système, on utiliserait le même encodage que l'entraînement
            df['competition_encoded'] = hash(match_data['competition']) % 100
        
        features = ['cote_domicile', 'cote_nul', 'cote_exterieur']
        if 'competition_encoded' in df.columns:
            features.append('competition_encoded')
        
        X = df[features].values
        
        # Prédiction
        probabilities = self.model.predict_proba(X)[0]
        classes = self.label_encoder.classes_
        
        result = {}
        for i, cls in enumerate(classes):
            result[cls] = float(probabilities[i])
        
        # Ajouter la prédiction principale
        predicted_class = classes[np.argmax(probabilities)]
        result['prediction'] = predicted_class
        result['confidence'] = float(np.max(probabilities))
        
        return result
    
    def _predict_from_odds(self, match_data: Dict) -> Dict[str, float]:
        """Prédiction basique basée uniquement sur les cotes (fallback).
        
        Args:
            match_data: Dictionnaire avec les cotes
            
        Returns:
            Dictionnaire avec les probabilités estimées
        """
        cote_d = match_data.get('cote_domicile', 2.0)
        cote_n = match_data.get('cote_nul', 3.0)
        cote_e = match_data.get('cote_exterieur', 2.0)
        
        # Probabilités inverses des cotes (normalisées)
        prob_d = 1.0 / cote_d
        prob_n = 1.0 / cote_n
        prob_e = 1.0 / cote_e
        
        total = prob_d + prob_n + prob_e
        prob_d /= total
        prob_n /= total
        prob_e /= total
        
        # Déterminer la prédiction
        probs = {'D': prob_d, 'N': prob_n, 'E': prob_e}
        prediction = max(probs, key=probs.get)
        
        return {
            'D': prob_d,
            'N': prob_n,
            'E': prob_e,
            'prediction': prediction,
            'confidence': probs[prediction]
        }
    
    def retrain(self, df: pd.DataFrame) -> Dict[str, float]:
        """Réentraîne le modèle avec de nouvelles données.
        
        Args:
            df: DataFrame avec toutes les données (anciennes + nouvelles)
            
        Returns:
            Dictionnaire avec les métriques d'évaluation
        """
        return self.train(df)

