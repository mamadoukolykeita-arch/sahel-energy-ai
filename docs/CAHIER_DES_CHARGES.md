# SAHEL-ENERGY AI — Cahier des charges

**Plateforme intelligente de prévision et d’analyse de la production solaire au Mali**

Version 1.0 — 28 novembre 2026

---

## 1. Contexte et justification

Le Mali dispose d’un potentiel solaire exceptionnel (ensoleillement compris entre 5 et 7 kWh/m²/jour selon les régions). Pourtant, les responsables d’installations photovoltaïques disposent rarement d’outils simples pour anticiper la production de demain. Une sous-estimation entraîne des achats d’énergie coûteux ; une surestimation provoque des coupures ou un gaspillage de batteries.

SAHEL-ENERGY AI apporte une prévision horaire de la production, exploitant les données météorologiques publiques et les caractéristiques de l’installation, sans capteur propriétaire ni abonnement payant.

## 2. Objectifs

### Objectif principal
Fournir une estimation fiable de la production d’une installation solaire pour les 24 prochaines heures, accessible sur ordinateur et téléphone.

### Objectifs secondaires
1. Identifier les plages horaires à risque de baisse de production.
2. Expliquer l’influence de la température et de l’ensoleillement.
3. Comparer production réelle et production prévue.
4. Permettre une installation sur téléphone (PWA) et sur ordinateur (application native).
5. Offrir une plateforme évolutive, testable et hébergée en ligne en permanence.

## 3. Acteurs

| Acteur | Besoin |
|---|---|
| Responsable d’installation | Anticiper la production, planifier la maintenance et les réserves |
| Technicien | Comprendre les écarts entre prévision et réalité |
| Décideur / collectivité | Suivre le potentiel solaire d’un site |
| Agrégateur de données | Consommer l’API pour ses propres tableaux de bord |

## 4. Périmètre fonctionnel

### F1 — Sélection du site
L’utilisateur choisit une localisation parmi les principales villes maliennes (Bamako, Sikasso, Ségou, Koulikoro, Kayes, Mopti, Tombouctou, Gao, Kidal, Ménaka). Chaque ville est associée à sa latitude et sa longitude.

### F2 — Paramétrage de l’installation
L’utilisateur renseigne :
- la puissance installée (kWc), de 0,5 à 500 kWc ;
- le type de panneaux (monocristallin, polycristallin, thin-film) ;
- l’inclinaison (0 à 60 degrés) ;
- l’orientation / azimut (0 = sud, -90 = est, +90 = ouest) ;
- les pertes système (câbles, onduleur, salissure), de 0 à 25 %.

### F3 — Prévision horaire
Pour chaque heure de la journée suivante, l’application affiche :
- l’irradiance solaire (W/m²) ;
- la température ambiante (°C) ;
- la couverture nuageuse (%) ;
- la production prévue (kW) ;
- la production issue du modèle physique et celle du modèle IA.

### F4 — Synthèse journalière
L’application affiche l’énergie totale estimée (kWh), le pic de puissance (kW) et l’heure du pic.

### F5 — Détection des périodes à risque
L’application identifie automatiquement les plageshoraires où la production risque de baisser, avec la raison (nuages, température élevée, fin de journée) et la perte estimée en pourcentage.

### F6 — Analyse d’influence
L’application quantifie l’effet de la température cellule et de l’irradiance sur la production, sous forme de valeurs et de barres comparatives.

### F7 — Comparaison prévu / réel
L’utilisateur saisit les valeurs réelles de production (une valeur par heure, séparées par des virgules). L’application calcule :
- l’erreur moyenne absolue (MAE) ;
- la racine de l’erreur quadratique moyenne (RMSE) ;
- l’erreur moyenne absolue en pourcentage (MAPE) ;
- un graphique comparatif prévu / réel.

### F8 — Installation et accès
L’application est accessible via une URL permanente, installable sur téléphone (PWA) et fournie sous forme d’exécutables Mac, Windows et Linux ainsi que d’un APK Android.

## 5. Données

### 5.1 Données météorologiques
Source : **Open-Meteo** (API gratuite, sans clé, licence CC-BY 4.0).

Variables utilisées : température à 2 m, couverture nuageuse, rayonnement de courte onde, irradiance directe normale, irradiance diffuse, heure locale.

### 5.2 Données de simulation
Le modèle est entraîné sur un jeu de données généré par un modèle physique du module photovoltaïque (position solaire, incidence, température de cellule, pertes). Les conditions sont randomisées pour couvrir varies saisons, régions et états de ciel.

### 5.3 Limite connue
Aucun relevé de production réel n’est disponible au démarrage. Les métriques du modèle sont donc calculées sur les données de simulation. Brancher des relevés réels permettra de recalibrer le modèle.

## 6. Modélisation

### 6.1 Modèle physique (référence)
- Position du soleil : déclinaison, angle horaire, hauteur et azimut.
- Irradiance sur plan incliné : composantes directe, diffuse et réfléchie (albédo 0,2).
- Température de cellule : `T_cell = T_air + (NOCT - 20) / 800 × G`.
- Puissance : `P = P_nominal × (G_POA / 1000) × [1 + γ (T_cell - 25)] × (1 - pertes)`.

### 6.2 Modèle d’apprentissage
Gradient Boosting Regressor (scikit-learn) entraîné pour reproduire la puissance simulée à partir des variables météo, de l’heure, de la saison, de la latitude et des paramètres de l’installation. La prévision affichée est une pondération entre le modèle physique (60 %) et le modèle d’apprentissage (40 %).

### 6.3 Indicateurs de qualité
MAE, RMSE et R² calculés sur un jeu de test de simulation, conservés dans la réponse API.

## 7. Architecture technique

```
Frontend React (Vite, Recharts, PWA)
        │  HTTPS / JSON
        ▼
API FastAPI  ──►  Open-Meteo (météo)
        │
        ├── services/weather.py      récupération et repli hors ligne
        ├── services/solar_physics.py calculs solaires
        ├── models/pv_model.py       modèle entraîné + métriques
        └── api/routes/energy.py     endpoints
```

Conteneur Docker unique : l’API sert l’interface compilée sur le même port. Hébergement sur Render (offre gratuite), déploiement automatique depuis GitHub.

## 8. Interface et ergonomie

- Interface en français, thème clair et accent solaire orangé.
- Pageunique avec trois onglets : Prévision, Comparaison, À propos.
- Cartes de synthèse lisible sur téléphone.
- Graphique interactif production / irradiance / température.
- Liste des périodes à risque avec pastilles de couleur.
- Bouton d’installation PWA et lien vers l’application native.

## 9. Sécurité et confidentialité

- Aucune donnée personnelle collectée.
- Aucune clé d’API secrète exposée au navigateur.
- Toutes les requêtes passent en HTTPS.
- Les saisies sont validées côté API (bornes et types).

## 10. Performance et disponibilité

- Réponse API cible : moins de 3 secondes hors mise en veille du serveur.
- Offre gratuite Render : mise en veille après inactivité, réveil en ~50 secondes.
- Repli automatique sur une météo synthétique si Open-Meteo est indisponible.

## 11. Tests et recette

| Test | Critère accepté |
|---|---|
| Santé du service | `/health` renvoie 200 et `status: healthy` |
| Villes | la liste contient 10 villes maliennes |
| Prévision | 24 heures renvoyées, énergie > 0 en journée |
| Risques | au moins une période détectée si nuages > 60 % |
| Comparaison | MAE / RMSE / MAPE calculés correctement |
| Modèle | fichier entraîné non vide et métriques renseignées |
| Interface | page chargée sans erreur console |

Les tests sont conservés dans `backend/tests` et lancés depuis VS Code avec :

```bash
cd backend
venv/bin/python -m unittest discover -s tests -v
```

## 12. Jalons

1. Cahier des charges et architecture.
2. API, physique solaire, modèle IA et tests.
3. Interface React et PWA.
4. Conteneurisation, dépôt GitHub et hébergement permanent.
5. QR code, guide PDF, lien de partage.
6. Intégration dans l’application installable Mali IA Suite.
7. Recette et documentation utilisateur.

## 13. Évolutions futures

- Brancher des compteurs réels pour recalibrer le modèle.
- Prévision sur 7 jours avec séries temporelles.
- Alertes SMS / e-mail en cas de forte baisse attendue.
- Optimisation automatique de l’inclinaison et de l’orientation.
- Export PDF du rapport journalier.

## 14. Glossaire

| Terme | Définition |
|---|---|
| kWc | Kilowatt-crête, puissance nominale d’une installation |
| kWh | Kilowattheure, unité d’énergie produite sur une heure |
| Irradiance | Puissance solaire reçue par mètre carré (W/m²) |
| POA | Irradiance sur le plan du panneau (Plane Of Array) |
| NOCT | Température nominale de fonctionnement de la cellule |
| MAE / RMSE | Erreurs moyenne absolue et quadratique moyenne |
| PWA | Application web installable sur téléphone |
