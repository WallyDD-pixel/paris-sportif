# 🎨 Légende des Couleurs - Dashboard

## 📊 SYSTÈME À 4 COULEURS

Votre dashboard utilise maintenant **4 couleurs distinctes** pour identifier rapidement le statut de chaque match :

---

### 🟢 VERT (#15803d) - Prédiction CORRECTE
**Quand :** Match **TERMINÉ** avec prédiction correcte

**Exemple :**
```
Inter Milan vs Lazio
Score: 2-0
Résultat: Domicile
Votre prédiction: D (Domicile) ✅
→ LIGNE VERTE
```

---

### 🔴 ROUGE (#b91c1c) - Prédiction INCORRECTE  
**Quand :** Match **TERMINÉ** avec prédiction incorrecte

**Exemple :**
```
Lyon vs PSG
Score: 2-3
Résultat: Extérieur
Votre prédiction: D (Domicile) ❌
→ LIGNE ROUGE
```

---

### 🟠 ORANGE VIF (#ea580c) - Match EN COURS 🔴
**Quand :** Match **EN TRAIN DE SE JOUER**

**Caractéristiques :**
- Score affiché avec 🔴 LIVE
- Colonne "Résultat" : "🔴 EN COURS"
- Mise à jour automatique toutes les 30s

**Exemple :**
```
Barcelona vs Real Madrid
Score: 1-1 🔴 LIVE
Résultat: 🔴 EN COURS
→ LIGNE ORANGE VIF
```

---

### 🔵 BLEU/VIOLET - Match À VENIR
**Quand :** Match **PAS ENCORE COMMENCÉ**

**3 nuances selon la valeur attendue :**

#### 🔵 BLEU FONCÉ (#1e40af) - Haute valeur
- Valeur attendue > 15%
- Recommandation forte

#### 🔵 BLEU MOYEN (#4338ca) - Valeur moyenne
- Valeur attendue entre 5% et 15%
- Opportunité intéressante

#### 🟣 VIOLET (#6b21a8) - Faible valeur
- Valeur attendue < 5%
- Opportunité limitée

**Exemple :**
```
Team1 vs Team2
Score: -
Résultat: -
Valeur attendue: 18%
→ LIGNE BLEU FONCÉ
```

---

## ⚡ RAFRAÎCHISSEMENT AUTOMATIQUE

### Mode Automatique (ACTIVÉ par défaut)

- ✅ **Toutes les 30 secondes** : Mise à jour automatique
- ✅ **Matchs en cours** : Scores mis à jour en temps réel
- ✅ **Indicateur LIVE** : ● clignote quand mise à jour
- ✅ **Aucune action requise** : Tout est automatique

### Indicateurs visuels :

```
🔴 LIVE • 3 nouveaux • 12 en cours • Auto-refresh 30s
```

- **🔴 LIVE** : Au moins un match en cours
- **X nouveaux** : Nouveaux scores récupérés
- **Y en cours** : Nombre de matchs EN COURS
- **Auto-refresh 30s** : Prochain rafraîchissement dans 30s

### Contrôle manuel :

- **☑️ Auto 30s** : Cocher/décocher pour activer/désactiver
- **⚡ RAFRAÎCHIR MAINTENANT** : Force une mise à jour immédiate
- **🔴 LIVE NOW** : Récupère seulement les matchs en direct

---

## 📊 STATUT DES MATCHS

### Dans le tableau :

| Colonne Score | Colonne Résultat | Status | Couleur |
|---------------|------------------|--------|---------|
| `2-1` | `Domicile` | Terminé | 🟢 ou 🔴 |
| `1-1 🔴 LIVE` | `🔴 EN COURS` | En cours | 🟠 |
| `-` | `-` | À venir | 🔵 ou 🟣 |

---

## 🎯 EXEMPLES RÉELS

### Match Terminé - Prédiction Correcte
```
╔══════════════════════════════════════════════════╗
║ Inter Milan vs Lazio      │ 2-0 │ Domicile    ║ 🟢 VERT
╚══════════════════════════════════════════════════╝
Votre prédiction: D → CORRECT ✅
```

### Match Terminé - Prédiction Incorrecte
```
╔══════════════════════════════════════════════════╗
║ Lyon vs PSG               │ 2-3 │ Extérieur   ║ 🔴 ROUGE
╚══════════════════════════════════════════════════╝
Votre prédiction: D → INCORRECT ❌
```

### Match EN COURS
```
╔══════════════════════════════════════════════════╗
║ Barcelona vs Real Madrid │ 1-1 🔴│ EN COURS   ║ 🟠 ORANGE
╚══════════════════════════════════════════════════╝
Score mis à jour toutes les 30 secondes automatiquement
```

### Match À Venir - Haute Valeur
```
╔══════════════════════════════════════════════════╗
║ Man City vs Arsenal       │  -  │    -        ║ 🔵 BLEU FONCÉ
╚══════════════════════════════════════════════════╝
Valeur attendue: 18% → FORTE RECOMMANDATION
```

---

## 💡 CONSEILS D'UTILISATION

### Pendant les matchs :

1. **Laissez l'application ouverte**
2. **Auto-refresh fait tout** (30s)
3. **Regardez les lignes ORANGE** 🟠 pour suivre en direct

### Après les matchs :

1. **Les couleurs changent automatiquement** :
   - 🟠 ORANGE → 🟢 VERT (si bon)
   - 🟠 ORANGE → 🔴 ROUGE (si mauvais)

### Pour forcer une mise à jour :

- Cliquez sur **"⚡ RAFRAÎCHIR MAINTENANT"**
- Ou **"🔴 LIVE NOW"** (juste les matchs en cours)

---

## 🔧 PARAMÈTRES

### Modifier l'intervalle de rafraîchissement :

Dans `main.py`, ligne ~76 :
```python
self.auto_refresh_interval = 30000  # 30 secondes (en millisecondes)
```

Changez à :
- `15000` = 15 secondes (plus rapide)
- `60000` = 60 secondes (économise ressources)

---

## 🎉 RÉSUMÉ VISUEL

```
┌─────────────────────────────────────────┐
│ 🟢 VERT    = Prédiction CORRECTE       │
│ 🔴 ROUGE   = Prédiction INCORRECTE     │
│ 🟠 ORANGE  = Match EN COURS 🔴 LIVE    │
│ 🔵 BLEU    = Match À VENIR (haute val) │
│ 🟣 VIOLET  = Match À VENIR (faible val)│
└─────────────────────────────────────────┘

Auto-refresh : ✅ ACTIVÉ (30s)
Surveillance : 1150+ matchs
```

---

**Profitez de votre dashboard dynamique et coloré !** 🚀

