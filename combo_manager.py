"""
Gestionnaire de paris combinés
Sauvegarde et gère les combinés (paris multiples)
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Any


class ComboManager:
    def __init__(self, combos_file: str = "data/combos.json"):
        self.combos_file = combos_file
        self.combos = self._load_combos()
    
    def _load_combos(self) -> List[Dict[str, Any]]:
        """Charge les combinés depuis le fichier."""
        if os.path.exists(self.combos_file):
            try:
                with open(self.combos_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Erreur chargement combos: {e}")
                return []
        return []
    
    def _save_combos(self):
        """Sauvegarde les combinés dans le fichier."""
        try:
            # Créer le répertoire si nécessaire
            os.makedirs(os.path.dirname(self.combos_file), exist_ok=True)
            
            with open(self.combos_file, 'w', encoding='utf-8') as f:
                json.dump(self.combos, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur sauvegarde combos: {e}")
    
    def add_combo(self, matches: List[Dict], stake: float) -> Dict[str, Any]:
        """
        Ajoute un nouveau combiné.
        
        Args:
            matches: Liste des matchs du combiné avec id, match, cote, prediction
            stake: Mise en euros
        
        Returns:
            Le combiné créé
        """
        # Calculer la cote totale
        total_odds = 1.0
        for match in matches:
            total_odds *= match.get('cote', 1.0)
        
        # Calculer le gain potentiel
        potential_win = stake * total_odds
        
        # Créer le combiné
        combo = {
            'id': len(self.combos) + 1,
            'date_creation': datetime.now().isoformat(),
            'matches': matches,
            'nb_matches': len(matches),
            'cote_totale': round(total_odds, 2),
            'mise': stake,
            'gain_potentiel': round(potential_win, 2),
            'statut': 'En cours',  # En cours, Gagné, Perdu
            'nb_correct': 0,
            'nb_incorrect': 0
        }
        
        # Ajouter au début de la liste
        self.combos.insert(0, combo)
        
        # Limiter à 100 combinés max
        self.combos = self.combos[:100]
        
        self._save_combos()
        
        return combo
    
    def get_all_combos(self) -> List[Dict[str, Any]]:
        """Retourne tous les combinés."""
        return self.combos
    
    def get_combo_by_id(self, combo_id: int) -> Dict[str, Any]:
        """Récupère un combiné par son ID."""
        return next((c for c in self.combos if c['id'] == combo_id), None)
    
    def update_combo_status(self, matches_results: List[Dict]):
        """
        Met à jour le statut des combinés en fonction des résultats des matchs.
        
        Args:
            matches_results: Liste des matchs avec id et resultat
        """
        results_map = {m.get('id'): m.get('resultat') for m in matches_results if m.get('id')}
        
        updated = False
        
        for combo in self.combos:
            if combo['statut'] != 'En cours':
                continue
            
            nb_correct = 0
            nb_incorrect = 0
            nb_pending = 0
            
            for match in combo['matches']:
                match_id = match.get('id')
                if match_id in results_map:
                    resultat = results_map[match_id]
                    prediction = match.get('prediction')
                    
                    if resultat == prediction:
                        nb_correct += 1
                    else:
                        nb_incorrect += 1
                else:
                    nb_pending += 1
            
            # Mettre à jour le combo
            combo['nb_correct'] = nb_correct
            combo['nb_incorrect'] = nb_incorrect
            
            # Déterminer le statut
            if nb_incorrect > 0:
                combo['statut'] = 'Perdu'
                updated = True
            elif nb_pending == 0 and nb_correct == combo['nb_matches']:
                combo['statut'] = 'Gagné'
                updated = True
        
        if updated:
            self._save_combos()
    
    def delete_combo(self, combo_id: int) -> bool:
        """Supprime un combiné."""
        combo = self.get_combo_by_id(combo_id)
        if combo:
            self.combos.remove(combo)
            self._save_combos()
            return True
        return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Calcule des statistiques sur les combinés."""
        if not self.combos:
            return {
                'total': 0,
                'won': 0,
                'lost': 0,
                'pending': 0,
                'total_stake': 0,
                'total_won': 0,
                'roi': 0
            }
        
        won = [c for c in self.combos if c['statut'] == 'Gagné']
        lost = [c for c in self.combos if c['statut'] == 'Perdu']
        pending = [c for c in self.combos if c['statut'] == 'En cours']
        
        total_stake = sum(c['mise'] for c in self.combos)
        total_won_amount = sum(c['gain_potentiel'] for c in won)
        
        roi = ((total_won_amount - total_stake) / total_stake * 100) if total_stake > 0 else 0
        
        return {
            'total': len(self.combos),
            'won': len(won),
            'lost': len(lost),
            'pending': len(pending),
            'total_stake': round(total_stake, 2),
            'total_won': round(total_won_amount, 2),
            'roi': round(roi, 2)
        }

