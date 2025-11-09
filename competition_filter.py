"""
Filtre pour identifier les compétitions couvertes par ESPN.
"""

from typing import List, Dict, Set


class CompetitionFilter:
    """Filtre les compétitions selon leur disponibilité dans ESPN."""
    
    def __init__(self):
        """Initialise le filtre avec la liste des compétitions ESPN."""
        
        # Compétitions CONFIRMÉES couvertes par ESPN (basé sur nos tests)
        self.espn_competitions = {
            # Football - Europe Majeure
            'premier league', 'epl', 'english premier league',
            'la liga', 'spanish la liga', 'primera division - spain',
            'serie a', 'italian serie a', 'serie a - italy',
            'bundesliga', 'german bundesliga', 'bundesliga - germany',
            'ligue 1', 'french ligue 1', 'ligue 1 - france',
            
            # Football - Europe Autres
            'eredivisie', 'dutch eredivisie', 'netherlands eredivisie',
            'primeira liga', 'portuguese primeira liga', 'liga portugal',
            'super league - greece', 'greek super league', 'super league greece',
            'allsvenskan', 'swedish allsvenskan', 'allsvenskan - sweden',
            'superliga', 'danish superliga', 'denmark superliga',
            'eliteserien', 'norwegian eliteserien', 'eliteserien - norway',
            'austrian bundesliga', 'bundesliga austria', 'austrian football bundesliga',
            'belgian pro league', 'belgium first div', 'pro league belgium',
            
            # Football - Amériques
            'primera division - argentina', 'argentine primera', 'argentina primera division',
            'brasileirao', 'brazil serie a', 'brazilian serie a', 'brasileirao serie a',
            'liga mx', 'mexican liga mx', 'mexico liga mx',
            'primera division - chile', 'chilean primera', 'chile primera',
            'mls', 'major league soccer',
            
            # Football - Compétitions UEFA
            'champions league', 'uefa champions league',
            'europa league', 'uefa europa league',
            
            # Basketball
            'nba', 'national basketball association',
            'ncaab', 'ncaa basketball', 'college basketball',
        }
        
        # Compétitions NON couvertes (connues)
        self.non_covered_competitions = {
            'ekstraklasa', 'poland ekstraklasa',
            'brazil serie b', 'brazilian serie b', 'brasileirao serie b',
            'swiss superleague', 'switzerland super league', 'swiss super league',
            'veikkausliiga', 'finnish veikkausliiga', 'finland veikkausliiga',
            'championship', 'english championship',
            'la liga 2', 'segunda division',
            'serie b - italy', 'italian serie b',
            '3. liga', '3 liga', 'germany 3 liga',
            'liga 2', 'france ligue 2',
        }
    
    def is_covered(self, competition: str) -> bool:
        """Vérifie si une compétition est couverte par ESPN.
        
        Args:
            competition: Nom de la compétition
            
        Returns:
            True si couverte par ESPN
        """
        if not competition:
            return False
        
        comp_lower = competition.lower().strip()
        
        # Vérifier dans la liste des compétitions couvertes
        for espn_comp in self.espn_competitions:
            if espn_comp in comp_lower or comp_lower in espn_comp:
                return True
        
        # Vérifier si c'est dans la liste des non couvertes
        for non_covered in self.non_covered_competitions:
            if non_covered in comp_lower or comp_lower in non_covered:
                return False
        
        # Par défaut, considérer comme potentiellement couvert
        # (mieux vaut avoir trop que pas assez)
        return True
    
    def filter_matches(self, matches: List[Dict], only_covered: bool = True) -> Dict:
        """Filtre les matchs selon leur compétition.
        
        Args:
            matches: Liste de matchs
            only_covered: Si True, retourne seulement les matchs couverts
            
        Returns:
            Dictionnaire avec matchs couverts et non couverts
        """
        covered = []
        not_covered = []
        
        for match in matches:
            competition = match.get('competition', '')
            
            if self.is_covered(competition):
                covered.append(match)
            else:
                not_covered.append(match)
        
        return {
            'covered': covered,
            'not_covered': not_covered,
            'total': len(matches),
            'covered_count': len(covered),
            'not_covered_count': len(not_covered),
            'coverage_rate': len(covered) / len(matches) * 100 if matches else 0
        }
    
    def get_coverage_info(self, competition: str) -> Dict:
        """Obtient des informations sur la couverture d'une compétition.
        
        Args:
            competition: Nom de la compétition
            
        Returns:
            Dictionnaire avec info de couverture
        """
        covered = self.is_covered(competition)
        
        return {
            'competition': competition,
            'covered': covered,
            'source': 'ESPN' if covered else 'Manuel',
            'icon': '✅' if covered else '❌'
        }


def test_filter():
    """Test du filtre."""
    import sys
    import io
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    cf = CompetitionFilter()
    
    # Test de compétitions
    competitions_test = [
        "Premier League",
        "La Liga - Spain",
        "Serie A - Italy",
        "Ligue 1 - France",
        "Eredivisie",
        "Primera División - Argentina",
        "Brazil Série A",
        "Ekstraklasa - Poland",
        "Brazil Série B",
        "Swiss Superleague",
        "Veikkausliiga - Finland",
        "NCAAB",
        "NBA",
    ]
    
    print("=" * 80)
    print("TEST DU FILTRE DE COMPETITIONS")
    print("=" * 80)
    
    covered_count = 0
    not_covered_count = 0
    
    for comp in competitions_test:
        info = cf.get_coverage_info(comp)
        print(f"\n{info['icon']} {comp:40} → {info['source']}")
        if info['covered']:
            covered_count += 1
        else:
            not_covered_count += 1
    
    print("\n" + "=" * 80)
    print(f"Couvertes: {covered_count}/{len(competitions_test)} ({covered_count/len(competitions_test)*100:.0f}%)")
    print(f"Non couvertes: {not_covered_count}/{len(competitions_test)}")
    print("=" * 80)


if __name__ == "__main__":
    test_filter()

