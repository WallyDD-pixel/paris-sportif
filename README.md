# Bot de Paris Sportifs Professionnel avec Machine Learning

Un bot intelligent et professionnel pour les paris sportifs qui utilise le machine learning et l'intégration API pour améliorer ses prédictions en temps réel.

## 🎯 Fonctionnalités

- **🌐 Intégration API** : Récupération automatique des matchs et cotes depuis The Odds API
- **📊 Prédictions intelligentes** : Analyse des cotes et prédiction des résultats avec ML
- **💰 Recommandations de paris** : Suggère les meilleurs paris basés sur la valeur attendue
- **🤖 Machine Learning** : Modèle Random Forest qui s'améliore automatiquement
- **🎨 Interface professionnelle** : Interface Tkinter moderne et intuitive
- **📜 Historique complet** : Suivi de tous les matchs et résultats
- **🔄 Rafraîchissement automatique** : Mise à jour automatique des données

## 📋 Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Clé API The Odds API (gratuite disponible)

## 🚀 Installation

1. Clonez ou téléchargez ce projet

2. Installez les dépendances :
```bash
pip install -r requirements.txt
```
   Ou sur Windows si `pip` n'est pas reconnu :
```bash
python -m pip install -r requirements.txt
```

3. Obtenez une clé API gratuite :
   - Visitez [The Odds API](https://the-odds-api.com/)
   - Créez un compte gratuit
   - Obtenez votre clé API (500 requêtes/mois gratuites)

## 💻 Utilisation

Lancez l'application :
```bash
python main.py
```

### Configuration de l'API

1. Ouvrez l'onglet **"🌐 API & Matchs"**
2. Entrez votre clé API The Odds API
3. Cliquez sur **"💾 Sauvegarder"**
4. Cliquez sur **"🔍 Tester"** pour vérifier que la clé fonctionne

### Interface

L'application contient 5 onglets :

1. **📊 Dashboard** : Affiche les meilleures opportunités de paris avec prédictions
2. **🌐 API & Matchs** : Configuration API et récupération automatique des matchs
3. **📜 Historique** : Consultez l'historique des matchs et ajoutez les résultats
4. **🤖 Machine Learning** : Entraînez le modèle et consultez les statistiques
5. **⚙️ Paramètres** : Configuration générale de l'application

### Comment utiliser le bot

#### Méthode 1 : Récupération automatique via API (Recommandé)

1. **Configurer l'API** :
   - Allez dans l'onglet "API & Matchs"
   - Entrez votre clé API et sauvegardez

2. **Récupérer les matchs** :
   - Sélectionnez un sport (football, basketball, etc.)
   - Cliquez sur "📥 Récupérer les Matchs"
   - Les matchs avec leurs cotes s'affichent automatiquement

3. **Ajouter les matchs** :
   - Sélectionnez les matchs qui vous intéressent
   - Cliquez sur "➕ Ajouter les Matchs Sélectionnés"

4. **Voir les prédictions** :
   - Allez dans l'onglet "📊 Dashboard"
   - Les meilleures opportunités sont affichées avec les recommandations

#### Méthode 2 : Ajout manuel

1. **Ajouter des matchs manuellement** :
   - Utilisez l'ancienne méthode si vous préférez entrer les données manuellement
   - Les données peuvent être ajoutées via l'API ou manuellement

2. **Ajouter les résultats** :
   - Après chaque match, allez dans l'onglet "📜 Historique"
   - Entrez l'ID du match, le résultat (D/N/E) et les scores
   - Cliquez sur "✅ Ajouter Résultat"

3. **Entraîner le modèle** :
   - Allez dans l'onglet "🤖 Machine Learning"
   - Cliquez sur "🎓 Entraîner le Modèle"
   - Le modèle s'améliore avec chaque nouveau résultat

## 🧠 Comment fonctionne le Machine Learning

Le bot utilise un modèle **Random Forest** qui apprend à partir de :
- Les cotes des matchs (domicile, nul, extérieur)
- Les compétitions
- Les résultats historiques
- Les bookmakers

Le modèle calcule :
- **Probabilités** : Probabilité de chaque résultat (D/N/E)
- **Valeur attendue (EV)** : Calcul basé sur les cotes et probabilités
- **Recommandations** : Suggère les paris avec une valeur attendue positive

### Système de recommandation

Le bot recommande un pari si :
- La valeur attendue est positive (> 0.1)
- La probabilité prédite est suffisamment élevée
- La confiance du modèle est acceptable

Les recommandations sont colorées :
- 🟢 **Vert** : Haute valeur attendue (> 15%)
- 🟡 **Jaune** : Valeur attendue moyenne (5-15%)
- 🔴 **Rouge** : Faible valeur attendue (< 5%)

## 📁 Structure du projet

```
paris-sportif/
├── main.py              # Interface Tkinter professionnelle
├── api_manager.py        # Gestionnaire API The Odds API
├── data_manager.py       # Gestion des données (stockage, chargement)
├── ml_model.py          # Modèle de machine learning
├── predictor.py         # Logique de prédiction et recommandations
├── requirements.txt     # Dépendances Python
├── config.json.example  # Exemple de configuration
├── README.md           # Documentation
├── data/               # Données stockées (créé automatiquement)
│   ├── matches.json    # Liste des matchs
│   └── results.json    # Résultats des matchs
├── models/            # Modèles ML sauvegardés (créé automatiquement)
│   ├── betting_model.pkl
│   └── label_encoder.pkl
└── config.json        # Configuration (créé automatiquement)
```

## 🔑 Configuration API

### The Odds API

**Plan gratuit** :
- 500 requêtes/mois
- Accès à tous les sports
- Cotes de plusieurs bookmakers

**Pour obtenir une clé** :
1. Visitez https://the-odds-api.com/
2. Créez un compte gratuit
3. Copiez votre clé API
4. Entrez-la dans l'application

**Sports supportés** :
- Soccer (Football)
- Basketball
- Baseball
- Hockey
- Tennis
- Football Américain
- Rugby
- Et plus...

## ⚠️ Avertissement

Ce bot est un outil éducatif et de démonstration. Les paris sportifs comportent des risques financiers. Utilisez ce bot à vos propres risques et ne pariez que ce que vous pouvez vous permettre de perdre.

**Important** :
- Les prédictions ne garantissent pas les résultats
- Toujours faire vos propres recherches
- Ne pariez jamais plus que vous ne pouvez perdre
- Respectez les lois de votre pays concernant les paris en ligne

## 🔧 Personnalisation

Vous pouvez modifier :
- Le modèle ML dans `ml_model.py` (actuellement Random Forest)
- Les critères de recommandation dans `predictor.py`
- L'interface dans `main.py`
- Les paramètres API dans `api_manager.py`

## 📝 Notes importantes

- Le modèle nécessite au moins **10 matchs avec résultats** pour s'entraîner efficacement
- Plus vous ajoutez de données, plus les prédictions s'améliorent
- Les données sont stockées localement en JSON
- Le modèle est sauvegardé automatiquement après chaque entraînement
- La clé API est stockée localement dans `config.json`

## 🐛 Dépannage

### L'API ne fonctionne pas
- Vérifiez que votre clé API est correcte
- Vérifiez votre connexion internet
- Vérifiez que vous n'avez pas dépassé la limite de requêtes

### Le modèle ne s'entraîne pas
- Assurez-vous d'avoir au moins 10 matchs avec résultats
- Vérifiez que les résultats sont correctement formatés (D/N/E)

### L'interface ne s'affiche pas correctement
- Vérifiez que toutes les dépendances sont installées
- Essayez de redémarrer l'application

## 🚀 Améliorations futures

- Support de plus d'APIs (API-Football, etc.)
- Analyse de forme des équipes
- Statistiques avancées
- Export des données en CSV/Excel
- Graphiques de performance
- Notifications pour les meilleures opportunités
- Support multi-sports avancé

## 🤝 Contribution

N'hésitez pas à améliorer ce projet en ajoutant :
- Plus de features (formes des équipes, statistiques, etc.)
- D'autres modèles ML (réseaux de neurones, etc.)
- Amélioration de l'interface
- Support d'autres APIs
- Tests unitaires

## 📄 Licence

Ce projet est fourni à des fins éducatives.

## 🙏 Remerciements

- The Odds API pour l'API gratuite
- Scikit-learn pour les outils de machine learning
- La communauté Python pour les excellentes bibliothèques
