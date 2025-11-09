# 🚀 Guide : Configuration API-Football (RapidAPI)

## 🎯 Pourquoi API-Football ?

**API-Football** est l'**API la plus complète** pour récupérer les scores :

✅ **100% Gratuit** : 100 requêtes/jour (largement suffisant)  
✅ **Toutes les compétitions** : 1000+ ligues mondiales  
✅ **Temps réel** : Scores disponibles quelques minutes après les matchs  
✅ **Fiable** : Utilisée par des milliers d'applications  
✅ **Facile à configurer** : 2 minutes top chrono  

## 📝 Étape 1 : Créer un compte RapidAPI (Gratuit)

### 1.1 Inscription

1. Allez sur **https://rapidapi.com/**
2. Cliquez sur **"Sign Up"** (inscription gratuite)
3. Créez un compte avec :
   - Email
   - Ou compte Google/GitHub

### 1.2 Accédez à API-Football

1. Une fois connecté, allez sur :
   **https://rapidapi.com/api-sports/api/api-football**

2. Ou cherchez "API-Football" dans la barre de recherche

## 🔑 Étape 2 : Obtenir votre clé API

### 2.1 S'abonner au plan gratuit

1. Sur la page API-Football, cliquez sur **"Subscribe to Test"**
2. Sélectionnez le plan **"Basic"** (FREE)
   - 100 requêtes/jour
   - Accès à toutes les fonctionnalités
   - Carte bancaire NON requise
3. Cliquez sur **"Subscribe"**

### 2.2 Copier votre clé API

1. Une fois abonné, allez dans **"Endpoints"**
2. En haut à droite, vous verrez **"X-RapidAPI-Key"**
3. **Copiez cette clé** (elle ressemble à : `abc123def456...`)

## ⚙️ Étape 3 : Configurer dans l'application

### Méthode 1 : Via le fichier config.json (Recommandé)

1. Ouvrez le fichier **`config.json`** dans votre projet
2. Ajoutez votre clé RapidAPI :

```json
{
  "api_key": "votre_cle_the_odds_api",
  "rapidapi_key": "VOTRE_CLE_RAPIDAPI_ICI"
}
```

3. Sauvegardez le fichier

### Méthode 2 : Créer le fichier si il n'existe pas

Si `config.json` n'existe pas :

1. Créez un fichier **`config.json`** à la racine du projet
2. Ajoutez :

```json
{
  "rapidapi_key": "VOTRE_CLE_RAPIDAPI_ICI"
}
```

3. Remplacez `VOTRE_CLE_RAPIDAPI_ICI` par votre vraie clé
4. Sauvegardez

## ✅ Étape 4 : Tester

### 4.1 Relancez l'application

```bash
python main.py
```

### 4.2 Utilisez le bouton "Mettre à jour les résultats"

1. Allez dans le **Dashboard**
2. Cliquez sur **"🔄 Mettre à jour les résultats"**
3. Vous devriez voir :

```
🔍 Récupération depuis API-Football (RapidAPI)...
   ✅ 47 matchs trouvés
```

## 📊 Compétitions Couvertes

API-Football couvre **1000+ ligues** dont :

### ⚽ Football Europe
- ✅ Premier League (Angleterre)
- ✅ La Liga (Espagne)
- ✅ Serie A (Italie)
- ✅ Bundesliga (Allemagne)
- ✅ Ligue 1 (France)
- ✅ **Eredivisie (Pays-Bas)**  ← Vos matchs !
- ✅ Champions League
- ✅ Europa League
- ✅ Et toutes les autres ligues européennes

### 🌎 Football Monde
- ✅ **Primera División (Argentine)**  ← Vos matchs !
- ✅ Brasileirão (Brésil)
- ✅ MLS (USA)
- ✅ Liga MX (Mexique)
- ✅ Et 900+ autres ligues

### 🏀 Basketball
- ✅ **NBA**
- ✅ **NCAAB**  ← Vos matchs !
- ✅ Euroleague
- ✅ Et plus...

## 🎯 Utilisation dans l'application

### Récupération automatique

Une fois configuré, le système :

1. ✅ Récupère **automatiquement** les scores des 10 derniers jours
2. ✅ Trouve **tous vos matchs** (Dutch Eredivisie, Primera División, NCAAB, Serie A, etc.)
3. ✅ Met à jour **automatiquement** les scores et résultats
4. ✅ Affiche en **VERT** les bonnes prédictions
5. ✅ Affiche en **ROUGE** les mauvaises prédictions

### Bouton "Mettre à jour les résultats"

Cliquez simplement sur le bouton et laissez faire ! 🚀

## 💡 Conseils d'utilisation

### Quota de requêtes

- 100 requêtes/jour (plan gratuit)
- 1 requête = 1 appel à l'API
- Récupérer les scores des 10 derniers jours = **1 seule requête**

### Optimisation

- ✅ Mettez à jour **1 fois par jour** (suffisant)
- ✅ Ne cliquez pas en boucle sur le bouton
- ✅ 100 requêtes/jour = largement suffisant pour un usage normal

### Voir votre consommation

1. Allez sur https://rapidapi.com/
2. Cliquez sur votre profil → **"My Apps"**
3. Voyez votre consommation quotidienne

## 🔧 Dépannage

### Problème : "Clé RapidAPI non configurée"

**Solution :**
1. Vérifiez que `config.json` existe
2. Vérifiez que la clé est bien entre guillemets
3. Vérifiez qu'il n'y a pas d'espace avant/après la clé
4. Relancez l'application

### Problème : "Limite atteinte"

**Solution :**
- Vous avez dépassé les 100 requêtes/jour
- Attendez le lendemain (reset à minuit UTC)
- Utilisez l'ajout manuel en attendant

### Problème : "API-Football status: 401"

**Solution :**
- Votre clé API est invalide
- Vérifiez que vous l'avez bien copiée
- Vérifiez que vous êtes bien abonné au plan (même gratuit)

## 📈 Comparaison des sources

| Source | Gratuit | Compétitions | Requêtes/jour | Configuration |
|--------|---------|--------------|---------------|---------------|
| **API-Football** | ✅ | 1000+ | 100 | Clé RapidAPI |
| Football-Data.org | ✅ | ~20 | 10 | Clé API (optionnel) |
| TheSportsDB | ✅ | ~50 | Illimité | Aucune |
| The Odds API | ❌ | Aucun score | N/A | N/A |

**Recommandation : API-Football** 🏆

## 🎉 Résumé

1. ✅ Inscrivez-vous sur RapidAPI (gratuit)
2. ✅ Abonnez-vous à API-Football plan Basic (gratuit)
3. ✅ Copiez votre clé RapidAPI
4. ✅ Ajoutez-la dans `config.json`
5. ✅ Relancez l'application
6. ✅ Cliquez sur "Mettre à jour les résultats"
7. ✅ Profitez ! 🚀

**Temps total : 2-3 minutes**

---

## 📞 Liens utiles

- **RapidAPI** : https://rapidapi.com/
- **API-Football** : https://rapidapi.com/api-sports/api/api-football
- **Documentation** : https://www.api-football.com/documentation-v3

---

**Astuce finale** : Une fois configuré, c'est totalement automatique. Vous n'avez plus qu'à cliquer sur le bouton "Mettre à jour les résultats" et tous vos scores s'affichent ! 🎯

