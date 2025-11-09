"""
Test pour comprendre le problème des noms de métriques.
"""

# Simuler la génération des noms
titles = [
    "🎯 Aujourd'hui",
    "✅ Résultats",
    "📊 Précision",
    "🔴 En cours"
]

for title in titles:
    attr_name = title.replace("📈", "predictions").replace("💰", "valeur").replace("🎯", "precision").replace("📊", "donnees")
    attr_name = attr_name.replace("✅", "resultats").replace("🔴", "en_cours")
    attr_name = attr_name.replace(" ", "_").replace("'", "").lower().replace("é", "e").replace("è", "e").replace("à", "a")
    
    metric_name = f'metric_{attr_name}'
    print(f"Titre: '{title}' → Attribut: '{metric_name}'")

