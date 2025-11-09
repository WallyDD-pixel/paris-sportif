"""
Gestionnaire de cache pour optimiser les requêtes API.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class CacheManager:
    """Gère le cache des scores pour éviter les requêtes inutiles."""
    
    def __init__(self, cache_file: str = "data/scores_cache.json"):
        """Initialise le gestionnaire de cache.
        
        Args:
            cache_file: Fichier de cache
        """
        self.cache_file = cache_file
        self.cache_ttl = 300  # 5 minutes (en secondes)
        
        # Créer le dossier si nécessaire
        os.makedirs(os.path.dirname(cache_file), exist_ok=True)
        
        # Initialiser le cache
        if not os.path.exists(cache_file):
            self._save_cache({
                'last_update': None,
                'scores': [],
                'live_scores': []
            })
    
    def _save_cache(self, data: Dict):
        """Sauvegarde le cache."""
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _load_cache(self) -> Dict:
        """Charge le cache."""
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {'last_update': None, 'scores': [], 'live_scores': []}
    
    def is_cache_valid(self, cache_type: str = 'scores') -> bool:
        """Vérifie si le cache est encore valide.
        
        Args:
            cache_type: Type de cache ('scores' ou 'live_scores')
            
        Returns:
            True si le cache est valide
        """
        cache = self._load_cache()
        last_update = cache.get(f'{cache_type}_last_update')
        
        if not last_update:
            return False
        
        try:
            last_dt = datetime.fromisoformat(last_update)
            ttl = 30 if cache_type == 'live_scores' else self.cache_ttl  # 30s pour live, 5min pour le reste
            
            if (datetime.now() - last_dt).total_seconds() < ttl:
                return True
        except:
            pass
        
        return False
    
    def get_cached_scores(self, cache_type: str = 'scores') -> List[Dict]:
        """Récupère les scores du cache.
        
        Args:
            cache_type: Type de cache
            
        Returns:
            Liste des scores en cache
        """
        if self.is_cache_valid(cache_type):
            cache = self._load_cache()
            return cache.get(cache_type, [])
        return []
    
    def save_scores(self, scores: List[Dict], cache_type: str = 'scores'):
        """Sauvegarde les scores dans le cache.
        
        Args:
            scores: Liste des scores
            cache_type: Type de cache
        """
        cache = self._load_cache()
        cache[cache_type] = scores
        cache[f'{cache_type}_last_update'] = datetime.now().isoformat()
        self._save_cache(cache)
    
    def clear_cache(self):
        """Vide le cache."""
        self._save_cache({
            'last_update': None,
            'scores': [],
            'live_scores': []
        })

