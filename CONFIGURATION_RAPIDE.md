# ⚡ Configuration Rapide - Récupération des Scores

## 🎯 Résumé du problème

Les erreurs que vous voyez confirment que **The Odds API ne fournit PAS les scores** (erreur 422).

## ✅ LA SOLUTION : API-Football (RapidAPI)

**API-Football** est l'API la plus complète et **100% GRATUITE** (100 requêtes/jour).

### 🚀 Configuration en 3 minutes

## Étape 1 : Obtenir une clé RapidAPI (Gratuit)

1. **Inscrivez-vous sur RapidAPI** : https://rapidapi.com/
   - Cliquez sur "Sign Up" (gratuit)
   - Email ou compte Google

2. **Abonnez-vous à API-Football** : https://rapidapi.com/api-sports/api/api-football
   - Cliquez sur "Subscribe to Test"
   - Sélectionnez le plan **"Basic" (FREE)**
   - 100 requêtes/jour
   - **Aucune carte bancaire requise**

3. **Copiez votre clé API**
   - Dans l'onglet "Endpoints"
   - Cherchez **"X-RapidAPI-Key"** en haut à droite
   - Copiez la clé (ex: `abc123def456...`)

## Étape 2 : Configurer l'application

### Option A : Modifier config.json

Ouvrez `config.json` et ajoutez votre clé :

```json
{
  "api_key": "4290d4326149ae2301db058223867e80",
  "rapidapi_key": "COLLEZ_VOTRE_CLE_ICI"
}
```

### Option B : Créer config.json

Si le fichier n'existe pas, créez-le :

```json
{
  "rapidapi_key": "COLLEZ_VOTRE_CLE_ICI"
}
```

**⚠️ Important** : Remplacez `COLLEZ_VOTRE_CLE_ICI` par votre vraie clé RapidAPI

## Étape 3 : Tester

1. **Relancez l'application**

```bash
python main.py
```

2. **Dans le Dashboard**
   - Cliquez sur **"🔄 Mettre à jour les résultats"**

3. **Résultat attendu**

```
🔍 Récupération depuis API-Football (RapidAPI)...
   ✅ 47 matchs trouvés

Récupération depuis Football-Data.org...
   ✅ 0 matchs trouvés

Récupération depuis TheSportsDB...
   ✅ 0 matchs trouvés

📊 Total: 47 matchs uniques avec scores
```

## ✅ Vos matchs seront trouvés !

API-Football couvre **TOUTES** vos compétitions :

- ✅ **Dutch Eredivisie** (Go Ahead Eagles vs Feyenoord)
- ✅ **Primera División - Argentina** (Boca Juniors vs River Plate)
- ✅ **Serie A - Italy** (Inter Milan vs Lazio)
- ✅ **NCAAB** (tous les matchs de basketball universitaire)

Plus **1000+ autres ligues** dans le monde entier !

## 🎨 Résultat dans le Dashboard

Après la mise à jour, vous verrez :

| Match | Score | Résultat | Couleur |
|-------|-------|----------|---------|
| Go Ahead Eagles vs Feyenoord | 1-3 | Extérieur | 🟢 VERT si correct |
| Boca Juniors vs River Plate | 2-1 | Domicile | 🔴 ROUGE si incorrect |
| Inter Milan vs Lazio | 3-0 | Domicile | 🟢 VERT si correct |

## 💡 Avantages API-Football

| Critère | The Odds API | API-Football |
|---------|--------------|--------------|
| **Scores disponibles** | ❌ NON | ✅ OUI |
| **Coût** | Payant pour scores | ✅ 100% Gratuit |
| **Compétitions** | Limitées | ✅ 1000+ ligues |
| **Requêtes/jour** | Limitées | ✅ 100 (suffisant) |
| **Configuration** | Simple | ✅ Simple (1 clé) |

## 🔧 Dépannage

### "Clé RapidAPI non configurée"

✅ **Solution :**
1. Vérifiez que `config.json` existe
2. Vérifiez l'orthographe : `"rapidapi_key"`
3. Vérifiez que la clé est entre guillemets
4. Relancez l'application

### "Limite atteinte (100/jour)"

✅ **Solution :**
- Vous avez fait plus de 100 requêtes aujourd'hui
- Attendez demain (reset à minuit UTC)
- Utilisez l'ajout manuel en attendant

### "API-Football status: 401"

✅ **Solution :**
- Clé API invalide
- Vérifiez que vous êtes bien abonné au plan (même gratuit)
- Recopiez la clé depuis RapidAPI

## 📊 Utilisation quotidienne

### Recommandé : 1 mise à jour par jour

```
Matin → Cliquez sur "Mettre à jour les résultats"
        → Tous les matchs de la veille sont mis à jour
        → 1 seule requête utilisée
        → Il vous reste 99 requêtes pour aujourd'hui
```

### À éviter : Cliquer en boucle

Ne cliquez pas 10 fois de suite ! Une fois par jour suffit.

## 🎯 Étapes Résumées

```
1. RapidAPI → Sign Up (gratuit)
2. API-Football → Subscribe to Basic (gratuit)
3. Copier la clé RapidAPI
4. Coller dans config.json
5. Relancer l'application
6. Cliquer "Mettre à jour les résultats"
7. ✅ C'EST FAIT !
```

## 📝 Exemple de config.json complet

```json
{
  "api_key": "4290d4326149ae2301db058223867e80",
  "rapidapi_key": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "default_sport": "soccer",
  "regions": ["us", "uk", "eu"],
  "auto_refresh_interval": 300
}
```

## 🎉 Résultat Final

Une fois configuré :

✅ Les colonnes **"Score"** et **"Résultat"** se remplissent automatiquement  
✅ Les matchs avec bonnes prédictions apparaissent en **VERT**  
✅ Les matchs avec mauvaises prédictions apparaissent en **ROUGE**  
✅ Vous voyez la précision de votre modèle ML en temps réel  

## 📞 Liens

- **Inscription RapidAPI** : https://rapidapi.com/
- **API-Football** : https://rapidapi.com/api-sports/api/api-football
- **Guide complet** : Voir `GUIDE_API_FOOTBALL.md`

---

**Temps total : 2-3 minutes**  
**Coût : 0€**  
**Résultat : Scores automatiques pour TOUTES vos compétitions** 🚀

