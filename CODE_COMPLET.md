# SAHEL-ENERGY AI — Code complet

Tous les fichiers texte du projet, réunis dans un seul document.

---

## `docs/CAHIER_DES_CHARGES.md`

```text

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

```

---

## `docs/GUIDE_UTILISATEUR.md`

```text

# SAHEL-ENERGY AI — Guide utilisateur

**Prévoir la production solaire de demain en 3 clics**

Version 1.0 — Novembre 2026

## 1. Accéder à l’application

Ouvre le lien permanent : https://sahel-energy-ai.onrender.com

Sur téléphone, avec Safari ou Chrome : menu **Partager → Sur l’écran d’accueil** pour installer l’icône. L’application fonctionne alors comme une application native.

L’application est aussi incluse dans **Mali IA Suite** (onglet Énergie), téléchargeable ici : https://github.com/mamadoukolykeita-arch/mali-ia-apps/releases/latest

## 2. Prévoir la production

1. Choisis la **ville** du site (10 villes maliennes disponibles).
2. Indique la **puissance installée** en kWc (ex. 20 pour 20 panneaux de 1 kWc).
3. Choisis le **type de panneaux**.
4. Règle l’**inclinaison** (25° est un bon réglage au Mali), l’**orientation** (0° = plein sud) et les **pertes système** (8 % par défaut).
5. Clique sur **Prévoir la production de demain**.

Résultats affichés :

| Information | Ce que cela signifie |
|---|---|
| Énergie totale (kWh) | Ce que l’installation devrait produire sur la journée |
| Pic de production | La puissance maximale attendue et l’heure correspondante |
| Courbe horaire | Prévision, modèle physique et température heure par heure |
| Périodes à risque | Plages où nuages ou chaleur font baisser la production |
| Influence du climat | Effet mesuré de la température et de l’irradiance |

## 3. Comparer avec la réalité

1. Ouvre l’onglet **Comparaison**.
2. Saisis les valeurs réelles mesurées (kW) séparées par des virgules.
3. Clique sur **Comparer**.

L’application calcule **MAE**, **RMSE** et **MAPE**, et affiche un graphique prévu / réel. Le bouton **Générer un exemple** permet de voir le fonctionnement immédiatement.

## 4. Bien interpréter les résultats

- La prévision porte sur **la journée de demain**, heure locale de Bamako.
- Les valeurs sont des **estimations** : le temps réel peut varier, notamment en saison des pluies.
- Le modèle combine **60 % de physique** et **40 % d’apprentissage automatique**.
- Les indicateurs de qualité du modèle sont calculés sur des **simulations**, pas encore sur des compteurs réels.
- Si « Simulation locale » s’affiche, Open-Meteo est momentanément indisponible : les chiffres restent indicatifs.

## 5. Conseils pratiques

- Pour une installation au sol au Mali : inclinaison 20–30°, orientation sud, pertes 8–12 %.
- Sur toiture très chaude, privilégier des panneaux monocristallins (moins sensibles à la chaleur).
- Nettoyer les panneaux réduit les pertes : ajuste le paramètre « pertes système » en conséquence.
- Pour planifier des batteries, regarde surtout les **périodes à risque** et l’énergie totale.

## 6. Assistance

- Code source et signalements : https://github.com/mamadoukolykeita-arch/sahel-energy-ai
- Cahier des charges : fichier `CAHIER_DES_CHARGES_SAHEL-ENERGY_AI.pdf`
- Tests locaux : `cd backend && venv/bin/python -m unittest discover -s tests -v`

```

---

## `backend/app/config.py`

```python

"""Paramètres centraux de SAHEL-ENERGY AI."""

# Villes maliennes : latitude, longitude (degrés décimaux)
REGIONS = {
    "Bamako": (12.6392, -8.0029),
    "Sikasso": (11.1944, -5.6739),
    "Ségou": (13.4443, -6.2631),
    "Koulikoro": (12.8547, -7.2574),
    "Kayes": (14.4966, -11.3905),
    "Mopti": (14.4898, -4.1985),
    "Tombouctou": (16.7732, -3.0076),
    "Gao": (16.2717, -0.0506),
    "Kidal": (18.4399, 1.4078),
    "Ménaka": (16.9174, 2.4047),
}

# Caractéristiques par technologie de panneau
PANEL_TYPES = {
    "Monocristallin": {"efficiency": 0.205, "gamma": -0.0035, "noct": 45,
                       "description": "Rendement élevé, meilleur comportement par forte chaleur."},
    "Polycristallin": {"efficiency": 0.175, "gamma": -0.0040, "noct": 47,
                       "description": "Coût maîtrisé, rendement légèrement inférieur."},
    "Thin-film": {"efficiency": 0.125, "gamma": -0.0020, "noct": 42,
                  "description": "Moins sensible à la chaleur, nécessite plus de surface."},
}

ALBEDO = 0.20  # réflectivité du sol (sable / sol sec)
WEATHER_API = "https://api.open-meteo.com/v1/forecast"
WEATHER_TIMEZONE = "Africa/Bamako"

```

---

## `backend/app/services/solar_physics.py`

```python

"""Calculs solaires : position du soleil, irradiance sur plan incliné, puissance PV."""
import math
from datetime import datetime

from ..config import ALBEDO, PANEL_TYPES


def clamp(value, low, high):
    return max(low, min(high, value))


def solar_position(latitude, longitude, moment):
    """Retourne (hauteur°, azimut°, angle horaire, déclinaison) pour une date/heure locale."""
    day = moment.timetuple().tm_yday
    hour = moment.hour + moment.minute / 60.0
    gamma = 2 * math.pi / 365 * (day - 1 + (hour - 12) / 24)

    eqtime = 229.18 * (
        0.000075 + 0.001868 * math.cos(gamma) - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma) - 0.040849 * math.sin(2 * gamma)
    )
    declination = (
        0.006918 - 0.399912 * math.cos(gamma) + 0.070257 * math.sin(gamma)
        - 0.006758 * math.cos(2 * gamma) + 0.000907 * math.sin(2 * gamma)
        - 0.002697 * math.cos(3 * gamma) + 0.00148 * math.sin(3 * gamma)
    )
    true_solar_time = hour * 60 + eqtime + 4 * longitude
    hour_angle = math.radians(true_solar_time / 4 - 180)
    phi = math.radians(latitude)

    cos_zenith = clamp(
        math.sin(phi) * math.sin(declination)
        + math.cos(phi) * math.cos(declination) * math.cos(hour_angle),
        -1, 1,
    )
    elevation = 90 - math.degrees(math.acos(cos_zenith))
    azimuth = (
        math.degrees(math.atan2(
            math.sin(hour_angle),
            math.cos(hour_angle) * math.sin(phi) - math.tan(declination) * math.cos(phi),
        )) + 180
    ) % 360
    return elevation, azimuth, hour_angle, declination


def incidence_cos(hour_angle, declination, latitude, tilt, azimuth_offset):
    """Cosinus de l'angle d'incidence. azimuth_offset : 0 = sud, -90 = est, +90 = ouest."""
    phi = math.radians(latitude)
    beta = math.radians(tilt)
    panel_azimuth = math.radians((180 + azimuth_offset) % 360)
    value = (
        math.sin(declination) * math.sin(phi) * math.cos(beta)
        - math.sin(declination) * math.cos(phi) * math.sin(beta) * math.cos(panel_azimuth)
        + math.cos(declination) * math.cos(phi) * math.cos(beta) * math.cos(hour_angle)
        + math.cos(declination) * math.sin(phi) * math.sin(beta) * math.cos(panel_azimuth) * math.cos(hour_angle)
        + math.cos(declination) * math.sin(beta) * math.sin(panel_azimuth) * math.sin(hour_angle)
    )
    return clamp(value, -1, 1)


def plane_irradiance(ghi, dni, dhi, elevation, cos_incidence, tilt, albedo=ALBEDO):
    """Irradiance reçue par le panneau (W/m²)."""
    if elevation <= 0:
        return 0.0
    beta = math.radians(tilt)
    direct = dni * max(cos_incidence, 0)
    diffuse = dhi * (1 + math.cos(beta)) / 2
    reflected = ghi * albedo * (1 - math.cos(beta)) / 2
    return clamp(direct + diffuse + reflected, 0, 1600)


def panel_power(g_poa, temperature_air, capacity_kw, panel_type, losses, gamma_override=None):
    """Puissance produite (kW) avec correction thermique et pertes système."""
    if g_poa <= 0:
        return 0.0, temperature_air
    panel = PANEL_TYPES.get(panel_type, PANEL_TYPES["Monocristallin"])
    noct = panel["noct"]
    gamma = panel["gamma"] if gamma_override is None else gamma_override
    temperature_cell = temperature_air + (noct - 20) / 800 * g_poa
    factor = 1 + gamma * (temperature_cell - 25)
    power = capacity_kw * (g_poa / 1000) * factor * (1 - losses)
    return clamp(power, 0, capacity_kw * 1.15), temperature_cell


def physics_power(latitude, longitude, moment, weather_row, capacity_kw,
                  panel_type, tilt, azimuth_offset, losses, gamma_override=None):
    """Calcul complet pour une heure donnée."""
    elevation, _sun_azimuth, hour_angle, declination = solar_position(
        latitude, longitude, moment
    )
    cos_incidence = incidence_cos(hour_angle, declination, latitude, tilt, azimuth_offset)
    g_poa = plane_irradiance(
        weather_row["ghi"], weather_row["dni"], weather_row["dhi"],
        elevation, cos_incidence, tilt,
    )
    power, temperature_cell = panel_power(
        g_poa, weather_row["temperature"], capacity_kw, panel_type, losses, gamma_override
    )
    return {
        "power_kw": round(power, 3),
        "poa_wm2": round(g_poa, 1),
        "cell_temperature": round(temperature_cell, 1),
        "elevation": round(elevation, 1),
    }

```

---

## `backend/app/services/weather.py`

```python

"""Météo Open-Meteo (gratuite, sans clé) avec repli hors ligne."""
import math
from datetime import datetime, timedelta, timezone

import httpx

from ..config import WEATHER_API, WEATHER_TIMEZONE


def fetch_weather(latitude, longitude):
    """Retourne 24 heures de météo pour demain : {'source', 'hours': [...]}."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join([
            "temperature_2m", "cloud_cover", "shortwave_radiation",
            "direct_normal_irradiance", "diffuse_radiation",
        ]),
        "timezone": WEATHER_TIMEZONE,
        "forecast_days": 3,
    }
    try:
        response = httpx.get(WEATHER_API, params=params, timeout=10.0)
        response.raise_for_status()
        hourly = response.json()["hourly"]
        tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).date().isoformat()
        rows = []
        for i, timestamp in enumerate(hourly["time"]):
            if not timestamp.startswith(tomorrow):
                continue
            rows.append({
                "time": timestamp,
                "temperature": round(_number(hourly["temperature_2m"][i]), 1),
                "cloud_cover": round(_number(hourly["cloud_cover"][i])),
                "ghi": round(_number(hourly["shortwave_radiation"][i]), 1),
                "dni": round(_number(hourly["direct_normal_irradiance"][i]), 1),
                "dhi": round(_number(hourly["diffuse_radiation"][i]), 1),
            })
        if len(rows) >= 20:
            return {"source": "Open-Meteo (données réelles)", "hours": rows[:24]}
    except Exception:
        pass
    return synthetic_weather(latitude)


def synthetic_weather(latitude):
    """Repli déterministe quand l'API météo est indisponible."""
    tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).date()
    rows = []
    for hour in range(24):
        day_fraction = max(0.0, math.sin(math.pi * (hour - 6) / 12)) if 6 <= hour <= 18 else 0.0
        ghi = round(920 * day_fraction * (0.85 + 0.15 * math.sin(hour)), 1)
        cloud = int(15 + 35 * abs(math.sin(hour / 3.0)))
        rows.append({
            "time": f"{tomorrow.isoformat()}T{hour:02d}:00",
            "temperature": round(26 + 9 * math.sin((hour - 9) / 24 * 2 * math.pi), 1),
            "cloud_cover": min(100, cloud),
            "ghi": ghi,
            "dni": round(ghi * 0.78, 1),
            "dhi": round(ghi * 0.22, 1),
        })
    return {"source": "Simulation locale (Open-Meteo indisponible)", "hours": rows}


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0

```

---

## `backend/app/models/pv_model.py`

```python

"""Modèle d'apprentissage : prévision de puissance PV à partir de la météo."""
import math
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from ..config import PANEL_TYPES, REGIONS
from ..services.solar_physics import physics_power, solar_position

MODEL_PATH = Path(__file__).resolve().parents[1] / "models_trained" / "solar_power_model.pkl"
FEATURES = [
    "hour", "month", "latitude", "temperature", "cloud_cover",
    "ghi", "dni", "dhi", "tilt", "azimuth", "capacity_kw",
    "gamma", "noct", "losses",
]


class PVModel:
    """Régresseur entraîné sur des simulations physiques du module photovoltaïque."""

    def __init__(self):
        self.model = None
        self.metrics = {}
        self._load_or_train()

    def _load_or_train(self):
        if MODEL_PATH.is_file() and MODEL_PATH.stat().st_size > 0:
            try:
                artifact = joblib.load(MODEL_PATH)
                self.model = artifact["model"]
                self.metrics = artifact.get("metrics", {})
                return
            except Exception as error:  # modèle corrompu ou ancienne version
                print(f"Modèle solaire invalide ({error}), réentraînement...")
        self._train()

    def _train(self):
        print("Entraînement du modèle solaire (données simulées)...")
        rng = np.random.default_rng(42)
        panel_names = list(PANEL_TYPES)
        rows = []
        attempts = 0
        while len(rows) < 5000 and attempts < 12000:
            attempts += 1
            latitude, longitude = REGIONS[rng.choice(list(REGIONS))]
            month = int(rng.integers(1, 13))
            day = int(rng.integers(1, 28))
            hour = int(rng.integers(5, 19))
            moment = datetime(2026, month, day, hour)
            elevation, _az, _ha, _decl = solar_position(latitude, longitude, moment)
            if elevation <= 0:
                continue

            temperature = 24 + 10 * math.sin((hour - 9) / 24 * 2 * math.pi) + float(rng.normal(0, 3))
            cloud = float(rng.uniform(0, 100))
            clear_ghi = 1000 * math.sin(math.radians(elevation))
            ghi = clear_ghi * (1 - 0.75 * cloud / 100) * float(rng.uniform(0.85, 1.05))
            dni = ghi * 0.78
            dhi = ghi * 0.22
            tilt = float(rng.uniform(0, 45))
            azimuth = float(rng.uniform(-90, 90))
            capacity = float(rng.uniform(1, 200))
            panel = panel_names[int(rng.integers(0, len(panel_names)))]
            losses = float(rng.uniform(0.02, 0.22))

            row = {
                "time": moment.isoformat(), "temperature": temperature,
                "cloud_cover": cloud, "ghi": ghi, "dni": dni, "dhi": dhi,
            }
            power = physics_power(
                latitude, longitude, moment, row, capacity, panel, tilt, azimuth, losses
            )["power_kw"]

            spec = PANEL_TYPES[panel]
            rows.append([
                hour, month, latitude, temperature, cloud, ghi, dni, dhi,
                tilt, azimuth, capacity, spec["gamma"], spec["noct"], losses, power,
            ])

        data = np.asarray(rows, dtype=float)
        X, y = data[:, :-1], data[:, -1]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model = GradientBoostingRegressor(
            n_estimators=60, max_depth=4, learning_rate=0.08, random_state=42
        )
        model.fit(X_train, y_train)
        prediction = model.predict(X_test)

        self.metrics = {
            "algorithm": "Gradient Boosting Regressor",
            "samples": int(len(rows)),
            "mae_kw": round(float(mean_absolute_error(y_test, prediction)), 3),
            "rmse_kw": round(float(math.sqrt(mean_squared_error(y_test, prediction))), 3),
            "r2": round(float(r2_score(y_test, prediction)), 4),
            "source": "simulation physique (position solaire + température cellule)",
        }
        self.model = model
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": model, "metrics": self.metrics, "features": FEATURES}, MODEL_PATH)
        print("Modèle entraîné :", self.metrics)

    def predict(self, features):
        if self.model is None:
            raise RuntimeError("Modèle solaire indisponible")
        if isinstance(features, dict):
            features = [features]
        if isinstance(features, list) and features and isinstance(features[0], dict):
            features = [[row[name] for name in FEATURES] for row in features]
        return np.asarray(self.model.predict(np.asarray(features, dtype=float)), dtype=float)


model = PVModel()

```

---

## `backend/app/services/forecast.py`

```python

"""Prévision journalière : météo + physique + modèle d'apprentissage."""
import math
from datetime import datetime

from ..config import PANEL_TYPES, REGIONS
from ..models.pv_model import FEATURES, model as pv_model
from .solar_physics import physics_power, solar_position
from .weather import fetch_weather


def build_forecast(region, capacity_kw, panel_type, tilt, azimuth, losses):
    latitude, longitude = REGIONS[region]
    panel = PANEL_TYPES[panel_type]
    weather = fetch_weather(latitude, longitude)

    hours = []
    risk_flags = []
    for index, row in enumerate(weather["hours"]):
        moment = datetime.fromisoformat(row["time"])
        elevation, _az, _ha, _decl = solar_position(latitude, longitude, moment)
        physics = physics_power(
            latitude, longitude, moment, row, capacity_kw, panel_type, tilt, azimuth, losses
        )
        features = [[
            moment.hour, moment.month, latitude, row["temperature"], row["cloud_cover"],
            row["ghi"], row["dni"], row["dhi"], tilt, azimuth, capacity_kw,
            panel["gamma"], panel["noct"], losses,
        ]]
        ml_kw = round(float(pv_model.predict(features)[0]), 3)
        forecast_kw = round(0.6 * physics["power_kw"] + 0.4 * max(0.0, ml_kw), 3)

        clear_ghi = 1000 * max(0.0, math.sin(math.radians(max(0.0, elevation))))
        clear_row = {
            "temperature": row["temperature"], "cloud_cover": 0,
            "ghi": clear_ghi, "dni": clear_ghi * 0.85, "dhi": clear_ghi * 0.15,
        }
        clear_power = physics_power(
            latitude, longitude, moment, clear_row, capacity_kw, panel_type,
            tilt, azimuth, losses,
        )["power_kw"]
        loss_percent = 0.0
        if clear_power > 0.5:
            loss_percent = round(max(0.0, (1 - forecast_kw / clear_power) * 100), 1)

        flagged = (
            elevation > 10
            and (row["cloud_cover"] >= 60 or row["temperature"] >= 40 or loss_percent >= 45)
        )
        risk_flags.append({
            "hour": moment.hour,
            "cloud": row["cloud_cover"],
            "temperature": row["temperature"],
            "loss_percent": loss_percent,
            "flagged": flagged,
        })

        hours.append({
            "time": moment.strftime("%H:%M"),
            "date": moment.strftime("%Y-%m-%d"),
            "irradiance_wm2": row["ghi"],
            "temperature_c": row["temperature"],
            "cloud_cover": row["cloud_cover"],
            "physics_kw": physics["power_kw"],
            "model_kw": ml_kw,
            "forecast_kw": forecast_kw,
            "cell_temperature_c": physics["cell_temperature"],
        })

    peak = max(hours, key=lambda item: item["forecast_kw"])
    daily_kwh = round(sum(item["forecast_kw"] for item in hours), 2)
    sunlight_hours = [item for item in hours if item["irradiance_wm2"] > 50]

    # Regroupement des heures à risque consécutives
    risks = []
    for index, flag in enumerate(risk_flags):
        if not flag["flagged"] or (index > 0 and risk_flags[index - 1]["flagged"]):
            continue
        start = flag["hour"]
        end = flag["hour"]
        group = [flag]
        j = index + 1
        while j < len(risk_flags) and risk_flags[j]["flagged"]:
            end = risk_flags[j]["hour"]
            group.append(risk_flags[j])
            j += 1
        if group[0]["cloud"] >= 60:
            reason = f"Couverture nuageuse élevée ({group[0]['cloud']} %)"
        elif group[0]["temperature"] >= 40:
            reason = f"Température élevée ({group[0]['temperature']} °C)"
        else:
            reason = "Baisse d’irradiance"
        risks.append({
            "start": f"{start:02d}:00",
            "end": f"{end + 1:02d}:00",
            "reason": reason,
            "loss_percent": round(sum(g["loss_percent"] for g in group) / len(group), 1),
        })
    # éviter les doublons de groupes déjà absorbés
    unique_risks = []
    for risk in risks:
        if not unique_risks or risk["start"] != unique_risks[-1]["start"]:
            unique_risks.append(risk)

    # Influence de la température et de l'ensoleillement
    avg_cell = round(sum(h["cell_temperature_c"] for h in sunlight_hours) / max(1, len(sunlight_hours)), 1)
    avg_ghi = round(sum(h["irradiance_wm2"] for h in sunlight_hours) / max(1, len(sunlight_hours)), 1)
    heat_gain = 0.0
    for row in weather["hours"]:
        moment = datetime.fromisoformat(row["time"])
        normal = physics_power(
            latitude, longitude, moment, row, capacity_kw, panel_type,
            tilt, azimuth, losses,
        )["power_kw"]
        without_heat = physics_power(
            latitude, longitude, moment, row, capacity_kw, panel_type,
            tilt, azimuth, losses, gamma_override=0.0,
        )["power_kw"]
        heat_gain += without_heat - normal
    reference = dict(weather["hours"][12]) if weather["hours"] else {}
    reference["ghi"] = avg_ghi * 0.35
    reference["dni"] = avg_ghi * 0.28
    reference["dhi"] = avg_ghi * 0.07
    low_irr = physics_power(
        latitude, longitude, datetime.fromisoformat(reference["time"]), reference,
        capacity_kw, panel_type, tilt, azimuth, losses,
    )["power_kw"] if reference else 0.0

    influence = {
        "temperature": {
            "valeur_c": avg_cell,
            "perte_kw": round(heat_gain / max(1, len(weather["hours"])), 2),
            "commentaire": "Perte moyenne liée à la température des cellules par rapport à 25 °C.",
        },
        "ensoleillement": {
            "valeur_wm2": avg_ghi,
            "gain_kw": round(max(0.0, physics_power(
                latitude, longitude,
                datetime.fromisoformat(weather["hours"][12]["time"]),
                weather["hours"][12], capacity_kw, panel_type, tilt, azimuth, losses,
            )["power_kw"] - low_irr), 2),
            "commentaire": "Gain de puissance par rapport à un ciel nettement moins ensoleillé.",
        },
    }

    return {
        "site": {
            "region": region,
            "latitude": latitude,
            "longitude": longitude,
            "date": weather["hours"][0]["time"][:10] if weather["hours"] else "",
        },
        "installation": {
            "capacity_kw": capacity_kw,
            "panel_type": panel_type,
            "tilt_deg": tilt,
            "azimuth_offset_deg": azimuth,
            "losses_percent": round(losses * 100, 1),
        },
        "source_meteo": weather["source"],
        "daily_energy_kwh": daily_kwh,
        "peak_kw": peak["forecast_kw"],
        "peak_hour": peak["time"],
        "hours": hours,
        "risk_periods": unique_risks,
        "influence": influence,
        "model": {
            **pv_model.metrics,
            "ponderation": "60 % physique / 40 % apprentissage",
        },
    }

```

---

## `backend/app/api/routes/energy.py`

```python

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.config import PANEL_TYPES, REGIONS
from app.models.pv_model import model
from app.services.forecast import build_forecast

router = APIRouter()


class ForecastRequest(BaseModel):
    region: str = "Bamako"
    capacity_kw: float = Field(10.0, ge=0.5, le=500)
    panel_type: str = "Monocristallin"
    tilt: float = Field(25.0, ge=0, le=60)
    azimuth: float = Field(0.0, ge=-90, le=90)
    losses: float = Field(8.0, ge=0, le=25)  # pourcentage


class CompareRequest(BaseModel):
    forecast_kw: list[float]
    actual_kw: list[float]


@router.get("/regions")
def get_regions():
    return list(REGIONS)


@router.get("/panels")
def get_panels():
    return [
        {"name": name, **spec} for name, spec in PANEL_TYPES.items()
    ]


@router.get("/model")
def get_model():
    return {
        **model.metrics,
        "ponderation": "60 % modèle physique / 40 % apprentissage",
        "statut": "entraîné",
    }


@router.post("/forecast")
def forecast(request: ForecastRequest):
    if request.region not in REGIONS:
        raise HTTPException(status_code=400, detail="Région inconnue")
    if request.panel_type not in PANEL_TYPES:
        raise HTTPException(status_code=400, detail="Type de panneau inconnu")
    return build_forecast(
        region=request.region,
        capacity_kw=request.capacity_kw,
        panel_type=request.panel_type,
        tilt=request.tilt,
        azimuth=request.azimuth,
        losses=request.losses / 100,
    )


@router.post("/compare")
def compare(request: CompareRequest):
    predicted = request.forecast_kw
    actual = request.actual_kw
    if not predicted or len(predicted) != len(actual):
        raise HTTPException(
            status_code=400,
            detail="Fournis autant de valeurs réelles que de valeurs prévues.",
        )
    rows = []
    errors = []
    percent_errors = []
    for hour, (forecast_value, actual_value) in enumerate(zip(predicted, actual)):
        difference = round(actual_value - forecast_value, 3)
        rows.append({
            "hour": f"{hour:02d}:00",
            "forecast_kw": round(forecast_value, 3),
            "actual_kw": round(actual_value, 3),
            "difference_kw": difference,
        })
        errors.append(difference)
        if actual_value > 0.1:
            percent_errors.append(abs(difference) / actual_value * 100)

    mae = sum(abs(e) for e in errors) / len(errors)
    rmse = (sum(e * e for e in errors) / len(errors)) ** 0.5
    mape = sum(percent_errors) / len(percent_errors) if percent_errors else 0.0
    return {
        "mae_kw": round(mae, 3),
        "rmse_kw": round(rmse, 3),
        "mape_percent": round(mape, 2),
        "energy_forecast_kwh": round(sum(predicted), 2),
        "energy_actual_kwh": round(sum(actual), 2),
        "hours": rows,
    }

```

---

## `backend/app/main.py`

```python

"""API SAHEL-ENERGY AI : prévision solaire + interface React compilée."""
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn

from app.api.routes import energy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "..", "static")
INDEX_HTML = os.path.join(STATIC_DIR, "index.html")

app = FastAPI(
    title="SAHEL-ENERGY AI",
    description="Prévision et analyse de la production solaire au Mali",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(energy.router, prefix="/api/energy", tags=["Énergie solaire"])


@app.get("/")
def root():
    if os.path.isfile(INDEX_HTML):
        return FileResponse(INDEX_HTML)
    return {
        "message": "Bienvenue sur SAHEL-ENERGY AI",
        "version": "1.0.0",
        "status": "online",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_files(full_path: str):
    """Sert le frontend compilé (API et interface sur le même port)."""
    if not os.path.isdir(STATIC_DIR):
        raise HTTPException(status_code=404, detail="Frontend non compilé")
    candidate = os.path.abspath(os.path.join(STATIC_DIR, full_path))
    if candidate.startswith(os.path.abspath(STATIC_DIR)) and os.path.isfile(candidate):
        return FileResponse(candidate)
    return FileResponse(INDEX_HTML)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
    )

```

---

## `backend/requirements.txt`

```text

fastapi>=0.104.1
uvicorn>=0.24.0
scikit-learn>=1.3.2
numpy>=1.26.0
pandas>=2.1.3
httpx>=0.25.1
joblib>=1.3.2

```

---

## `backend/tests/test_energy.py`

```python

import os
import unittest

from fastapi.testclient import TestClient

from app.main import app
from app.models.pv_model import MODEL_PATH, model
from app.services.solar_physics import panel_power, solar_position
from app.services.weather import synthetic_weather


class TestSante(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    def test_accueil(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])


class TestRegions(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_liste_villes(self):
        regions = self.client.get("/api/energy/regions").json()
        self.assertEqual(len(regions), 10)
        self.assertIn("Bamako", regions)
        self.assertIn("Sikasso", regions)

    def test_panneaux(self):
        panels = self.client.get("/api/energy/panels").json()
        self.assertEqual(len(panels), 3)

    def test_modele(self):
        info = self.client.get("/api/energy/model").json()
        self.assertIn("r2", info)
        self.assertGreater(info["r2"], 0.8)


class TestPhysique(unittest.TestCase):
    def test_position_solaire_midi(self):
        elevation, _azimuth, _ha, _decl = solar_position(12.6392, -8.0029, __import__("datetime").datetime(2026, 3, 21, 13))
        self.assertGreater(elevation, 50)

    def test_puissance_nuit(self):
        power, _cell = panel_power(0, 25, 10, "Monocristallin", 0.08)
        self.assertEqual(power, 0.0)

    def test_temperature_reduces_power(self):
        cool, _ = panel_power(900, 20, 10, "Monocristallin", 0.08)
        hot, _ = panel_power(900, 45, 10, "Monocristallin", 0.08)
        self.assertGreater(cool, hot)


class TestModel(unittest.TestCase):
    def test_fichier_entaine(self):
        self.assertTrue(MODEL_PATH.is_file())
        self.assertGreater(MODEL_PATH.stat().st_size, 10_000)

    def test_prediction(self):
        value = model.predict([{
            "hour": 12, "month": 3, "latitude": 12.6392, "temperature": 30,
            "cloud_cover": 10, "ghi": 850, "dni": 660, "dhi": 190,
            "tilt": 25, "azimuth": 0, "capacity_kw": 10,
            "gamma": -0.0035, "noct": 45, "losses": 0.08,
        }])[0]
        self.assertGreater(value, 0)
        self.assertLess(value, 12)


class TestPrevision(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_forecast_24h(self):
        response = self.client.post("/api/energy/forecast", json={
            "region": "Bamako", "capacity_kw": 10, "tilt": 25, "losses": 8,
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["hours"]), 24)
        self.assertGreater(data["daily_energy_kwh"], 0)
        self.assertGreater(data["peak_kw"], 0)
        self.assertIn("risk_periods", data)
        self.assertIn("influence", data)

    def test_mauvaise_region(self):
        response = self.client.post("/api/energy/forecast", json={"region": "Paris"})
        self.assertEqual(response.status_code, 400)

    def test_bornes(self):
        response = self.client.post("/api/energy/forecast", json={"capacity_kw": 900})
        self.assertEqual(response.status_code, 422)

    def test_risque_nuageux(self):
        from app.services.forecast import build_forecast
        from unittest.mock import patch
        weather = synthetic_weather(12.6392)
        for row in weather["hours"]:
            row["cloud_cover"] = 90
            row["ghi"] *= 0.2
            row["dni"] *= 0.2
            row["dhi"] *= 0.2
        with patch("app.services.forecast.fetch_weather", return_value=weather):
            result = build_forecast("Bamako", 10, "Monocristallin", 25, 0, 0.08)
        self.assertGreater(len(result["risk_periods"]), 0)


class TestComparaison(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_metrics(self):
        response = self.client.post("/api/energy/compare", json={
            "forecast_kw": [1, 2, 3], "actual_kw": [1.5, 2, 2.5],
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertAlmostEqual(data["mae_kw"], 0.333, places=2)
        self.assertGreater(data["rmse_kw"], 0)
        self.assertGreater(data["mape_percent"], 0)

    def test_longueurs_differentes(self):
        response = self.client.post("/api/energy/compare", json={
            "forecast_kw": [1, 2], "actual_kw": [1],
        })
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()

```

---

## `frontend/package.json`

```json

{
  "name": "sahel-energy-ai-frontend",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "recharts": "^2.12.7"
  },
  "devDependencies": {
    "vite": "^5.4.8"
  }
}

```

---

## `frontend/vite.config.js`

```text

import { defineConfig } from "vite";

export default defineConfig({
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
  build: {
    outDir: "dist",
  },
});

```

---

## `frontend/index.html`

```html

<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
    <meta name="theme-color" content="#f6a623" />
    <meta name="description" content="SAHEL-ENERGY AI : prévision intelligente de la production solaire au Mali." />
    <link rel="manifest" href="/manifest.webmanifest" />
    <link rel="icon" type="image/png" href="/icon-192.png" />
    <link rel="apple-touch-icon" href="/icon-192.png" />
    <title>SAHEL-ENERGY AI — Prévision solaire au Mali</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
    <script>
      if ("serviceWorker" in navigator) {
        window.addEventListener("load", () => {
          navigator.serviceWorker.register("/sw.js").catch(() => {});
        });
      }
    </script>
  </body>
</html>

```

---

## `frontend/src/main.jsx`

```jsx

import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

```

---

## `frontend/src/App.jsx`

```jsx

import React, { useEffect, useMemo, useState } from "react";
import {
  Area, Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

const DEFAULT_FORM = {
  region: "Bamako",
  capacity_kw: 20,
  panel_type: "Monocristallin",
  tilt: 25,
  azimuth: 0,
  losses: 8,
};

const fmt = (value, digits = 1) =>
  Number(value ?? 0).toLocaleString("fr-FR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

function Card({ title, value, unit, icon, tone = "" }) {
  return (
    <div className={`card ${tone}`}>
      <div className="card-head"><span>{icon}</span><span>{title}</span></div>
      <div className="card-value">{value}<small> {unit}</small></div>
    </div>
  );
}

function TabButton({ active, label, onClick }) {
  return <button className={`tab ${active ? "active" : ""}`} onClick={onClick}>{label}</button>;
}

export default function App() {
  const [tab, setTab] = useState("prevision");
  const [form, setForm] = useState(DEFAULT_FORM);
  const [regions, setRegions] = useState([]);
  const [panels, setPanels] = useState([]);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [online, setOnline] = useState(navigator.onLine);
  const [installPrompt, setInstallPrompt] = useState(null);
  const [actualText, setActualText] = useState("");
  const [comparison, setComparison] = useState(null);

  useEffect(() => {
    const on = () => setOnline(true);
    const off = () => setOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    window.addEventListener("beforeinstallprompt", (event) => {
      event.preventDefault();
      setInstallPrompt(event);
    });
    Promise.all([
      fetch("/api/energy/regions").then((r) => r.json()),
      fetch("/api/energy/panels").then((r) => r.json()),
    ]).then(([r, p]) => {
      setRegions(Array.isArray(r) ? r : []);
      setPanels(Array.isArray(p) ? p : []);
    }).catch(() => {});
    forecast(DEFAULT_FORM);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, []);

  async function forecast(payload = form) {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/api/energy/forecast", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error("Le service de prévision est momentanément indisponible.");
      const result = await response.json();
      setData(result);
      setComparison(null);
      setActualText("");
    } catch (err) {
      setError(err.message || "Erreur de connexion au service.");
    } finally {
      setLoading(false);
    }
  }

  async function compare() {
    if (!data) return;
    const values = actualText.split(/[;,]/).map((s) => Number(s.trim().replace(",", ".")))
      .filter((n) => Number.isFinite(n));
    if (!values.length) {
      setError("Saisis au moins une valeur réelle (kW).");
      return;
    }
    setError("");
    try {
      const response = await fetch("/api/energy/compare", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          forecast_kw: data.hours.map((h) => h.forecast_kw),
          actual_kw: Array.from({ length: data.hours.length }, (_, i) => values[i % values.length]),
        }),
      });
      if (!response.ok) throw new Error("Les valeurs saisies sont invalides.");
      setComparison(await response.json());
    } catch (err) {
      setError(err.message);
    }
  }

  const chartData = useMemo(() => (data?.hours || []).map((h) => ({
    heure: h.time.slice(0, 2),
    Prévision: h.forecast_kw,
    Physique: h.physics_kw,
    Irradiance: h.irradiance_wm2,
    Température: h.temperature_c,
  })), [data]);

  const compareData = useMemo(() => (comparison?.hours || []).map((h) => ({
    heure: h.hour.slice(0, 2),
    Prévu: h.forecast_kw,
    Réel: h.actual_kw,
  })), [comparison]);

  const update = (key, value) => setForm((old) => ({ ...old, [key]: value }));

  return (
    <div className="app">
      <header className="hero">
        <div className="hero-inner">
          <div className="brand">
            <div className="logo">☀</div>
            <div>
              <h1>SAHEL-ENERGY <span>AI</span></h1>
              <p>Prévision intelligente de la production solaire au Mali</p>
            </div>
          </div>
          <div className="hero-actions">
            <span className={`status ${online ? "ok" : "off"}`}>{online ? "● En ligne" : "● Hors ligne"}</span>
            <a className="ghost-btn" href="https://github.com/mamadoukolykeita-arch/sahel-energy-ai" target="_blank" rel="noreferrer">Code source</a>
            {installPrompt && <button className="ghost-btn" onClick={() => { installPrompt.prompt(); setInstallPrompt(null); }}>Installer l’app</button>}
          </div>
        </div>
      </header>

      <main className="main">
        <section className="panel form-panel">
          <div className="panel-title"><span className="step">1</span> Configure ton installation</div>
          <div className="form-grid">
            <label>Ville
              <select value={form.region} onChange={(e) => update("region", e.target.value)}>
                {(regions.length ? regions : ["Bamako", "Sikasso", "Ségou", "Koulikoro", "Kayes", "Mopti", "Tombouctou", "Gao", "Kidal", "Ménaka"]).map((r) => <option key={r}>{r}</option>)}
              </select>
            </label>
            <label>Puissance (kWc)
              <input type="number" min="0.5" max="500" step="0.5" value={form.capacity_kw} onChange={(e) => update("capacity_kw", Number(e.target.value))} />
            </label>
            <label>Type de panneaux
              <select value={form.panel_type} onChange={(e) => update("panel_type", e.target.value)}>
                {(panels.length ? panels.map((p) => p.name) : ["Monocristallin", "Polycristallin", "Thin-film"]).map((p) => <option key={p}>{p}</option>)}
              </select>
            </label>
            <label>Inclinaison (°)
              <input type="number" min="0" max="60" value={form.tilt} onChange={(e) => update("tilt", Number(e.target.value))} />
            </label>
            <label>Orientation (°)
              <input type="number" min="-90" max="90" value={form.azimuth} onChange={(e) => update("azimuth", Number(e.target.value))} />
              <small>0 = Sud, −90 = Est, +90 = Ouest</small>
            </label>
            <label>Pertes système (%)
              <input type="number" min="0" max="25" value={form.losses} onChange={(e) => update("losses", Number(e.target.value))} />
            </label>
          </div>
          <button className="primary-btn" onClick={() => forecast()} disabled={loading}>
            {loading ? "Calcul en cours…" : "Prévoir la production de demain →"}
          </button>
          {error && <p className="error">{error}</p>}
        </section>

        <nav className="tabs">
          <TabButton active={tab === "prevision"} label="📈 Prévision" onClick={() => setTab("prevision")} />
          <TabButton active={tab === "comparaison"} label="🔍 Comparaison" onClick={() => setTab("comparaison")} />
          <TabButton active={tab === "apropos"} label="ℹ️ À propos" onClick={() => setTab("apropos")} />
        </nav>

        {tab === "prevision" && data && (
          <>
            <section className="cards">
              <Card icon="⚡" title="Énergie totale estimée" value={fmt(data.daily_energy_kwh)} unit="kWh" tone="sun" />
              <Card icon="📈" title="Pic de production" value={fmt(data.peak_kw)} unit="kW" tone="blue" />
              <Card icon="🕐" title="Heure du pic" value={data.peak_hour} unit="" tone="green" />
              <Card icon="🌤️" title="Source météo" value={data.source_meteo.includes("réelles") ? "Temps réel" : "Simulation"} unit="" tone="amber" />
            </section>

            <section className="panel">
              <div className="panel-title"><span className="step">2</span> Production prévue pour le {data.site.date}</div>
              <p className="hint">Production (kW), irradiance (W/m²) et température (°C) heure par heure.</p>
              <div className="chart">
                <ResponsiveContainer width="100%" height={320}>
                  <ComposedChart data={chartData} margin={{ top: 10, right: 12, left: -10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="sunFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#f6a623" stopOpacity={0.7} />
                        <stop offset="100%" stopColor="#f6a623" stopOpacity={0.05} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e4e9f0" />
                    <XAxis dataKey="heure" tickFormatter={(v) => `${v}h`} />
                    <YAxis yAxisId="left" />
                    <YAxis yAxisId="right" orientation="right" hide />
                    <Tooltip formatter={(v, n) => [fmt(v), n]} labelFormatter={(v) => `${v}h00`} />
                    <Legend />
                    <Area yAxisId="left" type="monotone" dataKey="Prévision" stroke="#e8871a" fill="url(#sunFill)" strokeWidth={3} />
                    <Line yAxisId="left" type="monotone" dataKey="Physique" stroke="#2a6f97" dot={false} strokeDasharray="5 4" />
                    <Line yAxisId="right" type="monotone" dataKey="Irradiance" stroke="#8e44ad" dot={false} hide />
                    <Line yAxisId="right" type="monotone" dataKey="Température" stroke="#d9534f" dot={false} />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            </section>

            <div className="two-cols">
              <section className="panel">
                <div className="panel-title">⚠️ Périodes à risque de baisse</div>
                {data.risk_periods.length === 0 ? (
                  <p className="hint">Aucune baisse significative attendue demain. Bonne production prévue ☀️</p>
                ) : (
                  <div className="risk-list">
                    {data.risk_periods.map((risk, i) => (
                      <div className="risk" key={i}>
                        <span className="dot">●</span>
                        <div><strong>{risk.start} – {risk.end}</strong><p>{risk.reason}</p></div>
                        <span className="loss">−{fmt(risk.loss_percent)} %</span>
                      </div>
                    ))}
                  </div>
                )}
              </section>
              <section className="panel">
                <div className="panel-title">🌡️ Influence du climat</div>
                <div className="influence">
                  <div className="influence-item">
                    <div className="inf-head"><span>Température cellule</span><strong>{fmt(data.influence.temperature.valeur_c)} °C</strong></div>
                    <div className="bar"><span style={{ width: `${Math.min(100, data.influence.temperature.valeur_c)}%`, background: "#d9534f" }} /></div>
                    <small>Perte estimée : {fmt(data.influence.temperature.perte_kw, 2)} kW en moyenne</small>
                  </div>
                  <div className="influence-item">
                    <div className="inf-head"><span>Irradiance moyenne</span><strong>{fmt(data.influence.ensoleillement.valeur_wm2, 0)} W/m²</strong></div>
                    <div className="bar"><span style={{ width: `${Math.min(100, data.influence.ensoleillement.valeur_wm2 / 10)}%`, background: "#f6a623" }} /></div>
                    <small>Gain estimé : +{fmt(data.influence.ensoleillement.gain_kw, 2)} kW</small>
                  </div>
                  <p className="hint">{data.influence.temperature.commentaire}</p>
                </div>
              </section>
            </div>

            <section className="panel">
              <div className="panel-title">📋 Détail horaire</div>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Heure</th><th>Irradiance</th><th>Temp.</th><th>Nuages</th><th>Physique</th><th>IA</th><th>Prévu</th></tr></thead>
                  <tbody>
                    {data.hours.map((h, i) => (
                      <tr key={i} className={h.forecast_kw === 0 ? "night" : ""}>
                        <td>{h.time}</td><td>{fmt(h.irradiance_wm2, 0)} W/m²</td><td>{fmt(h.temperature_c)} °C</td>
                        <td>{h.cloud_cover} %</td><td>{fmt(h.physics_kw, 2)} kW</td><td>{fmt(h.model_kw, 2)} kW</td>
                        <td><strong>{fmt(h.forecast_kw, 2)} kW</strong></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

        {tab === "comparaison" && (
          <section className="panel">
            <div className="panel-title"><span className="step">3</span> Comparer prévision et production réelle</div>
            <p className="hint">Saisis les valeurs réelles mesurées (kW), séparées par des virgules. Exemple : 0,0,0,0,2.1,5.4,8.2…</p>
            <textarea rows={4} value={actualText} onChange={(e) => setActualText(e.target.value)}
              placeholder="0, 0, 0, 0, 1.2, 4.5, 7.8, 9.1, 10.2, 9.8, 8.4, 6.1, 3.2, 0.8, 0, 0…" />
            <div className="btn-row">
              <button className="primary-btn" onClick={compare} disabled={!data}>Comparer</button>
              {data && <button className="ghost-btn" onClick={() => setActualText(data.hours.map((h) => fmt(h.forecast_kw * (0.9 + 0.2 * Math.random()), 1).replace(",", ".")).join(", "))}>Générer un exemple</button>}
            </div>
            {comparison && (
              <>
                <div className="cards">
                  <Card icon="📏" title="Erreur moyenne (MAE)" value={fmt(comparison.mae_kw, 2)} unit="kW" />
                  <Card icon="📐" title="Erreur quadratique (RMSE)" value={fmt(comparison.rmse_kw, 2)} unit="kW" />
                  <Card icon="🎯" title="Erreur relative (MAPE)" value={fmt(comparison.mape_percent)} unit="%" tone="sun" />
                  <Card icon="⚡" title="Énergie réelle" value={fmt(comparison.energy_actual_kwh)} unit="kWh" tone="green" />
                </div>
                <div className="chart">
                  <ResponsiveContainer width="100%" height={300}>
                    <ComposedChart data={compareData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e4e9f0" />
                      <XAxis dataKey="heure" tickFormatter={(v) => `${v}h`} />
                      <YAxis />
                      <Tooltip formatter={(v) => `${fmt(v, 2)} kW`} />
                      <Legend />
                      <Bar dataKey="Prévu" fill="#f6a623" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="Réel" fill="#2a6f97" radius={[4, 4, 0, 0]} />
                    </ComposedChart>
                  </ResponsiveContainer>
                </div>
              </>
            )}
          </section>
        )}

        {tab === "apropos" && (
          <section className="panel about">
            <div className="panel-title">À propos de SAHEL-ENERGY AI</div>
            <p>Plateforme de prévision de production photovoltaïque développée pour le Mali. Elle combine un modèle physique du module solaire et un modèle d’apprentissage automatique entraîné sur des simulations.</p>
            <div className="cards">
              <Card icon="🧠" title="Algorithme" value={data?.model.algorithm || "Gradient Boosting"} unit="" />
              <Card icon="🎯" title="Qualité (R²)" value={data?.model.r2 ?? "—"} unit="" tone="green" />
              <Card icon="📊" title="Échantillons" value={data?.model.samples ?? "—"} unit="" tone="blue" />
              <Card icon="⚖️" title="Pondération" value="60 / 40" unit="% physique / IA" tone="amber" />
            </div>
            <h3>Comment ça marche ?</h3>
            <ul>
              <li><strong>Météo :</strong> Open-Meteo fournit température, nuages et irradiance pour demain (gratuit, sans clé).</li>
              <li><strong>Physique :</strong> position du soleil, irradiance sur panneau incliné et correction de température de cellule.</li>
              <li><strong>IA :</strong> Gradient Boosting entraîné sur 5 000 simulations couvrant 10 villes et 3 technologies.</li>
              <li><strong>Repli :</strong> si Open-Meteo est indisponible, une météo simulée garde l’application utilisable.</li>
            </ul>
            <p className="hint">Limite : sans relevés de production réels, les indicateurs de qualité sont calculés sur simulation. Brancher des compteurs permettra de recalibrer le modèle.</p>
            <h3>Liens utiles</h3>
            <div className="links">
              <a href="https://github.com/mamadoukolykeita-arch/sahel-energy-ai" target="_blank" rel="noreferrer">📦 Code source</a>
              <a href="https://github.com/mamadoukolykeita-arch/mali-ia-apps/releases/latest" target="_blank" rel="noreferrer">📱 Application installable</a>
              <a href="https://sahel-therm-ai.onrender.com" target="_blank" rel="noreferrer">🌡️ SAHEL-THERM AI</a>
              <a href="https://maliagri-ai.onrender.com" target="_blank" rel="noreferrer">🌾 MaliAgri AI</a>
            </div>
          </section>
        )}
      </main>

      <footer>SAHEL-ENERGY AI · Données météo : Open-Meteo (CC-BY 4.0) · Fait au Mali 🇲🇱</footer>
    </div>
  );
}

```

---

## `frontend/src/styles.css`

```css

:root {
  --orange: #f6a623;
  --orange-dark: #e8871a;
  --blue: #2a6f97;
  --ink: #12212f;
  --muted: #64748b;
  --line: #e2e8f0;
  --bg: #f5f7fa;
  --white: #fff;
}

* { box-sizing: border-box; }
body { margin: 0; font-family: "Inter", "Segoe UI", system-ui, sans-serif; background: var(--bg); color: var(--ink); }
button, input, select, textarea { font-family: inherit; }
button { cursor: pointer; }

.hero {
  background: linear-gradient(120deg, #10243a 0%, #1d4a6b 55%, #2a6f97 100%);
  color: #fff; padding: 26px 20px 34px;
  border-bottom: 4px solid var(--orange);
}
.hero-inner { max-width: 1120px; margin: auto; display: flex; flex-wrap: wrap; gap: 18px; align-items: center; justify-content: space-between; }
.brand { display: flex; align-items: center; gap: 15px; }
.logo {
  width: 54px; height: 54px; border-radius: 16px; font-size: 30px;
  display: grid; place-items: center; color: #4a2c00;
  background: linear-gradient(145deg, #ffd36b, var(--orange));
  box-shadow: 0 8px 24px rgba(246,166,35,.35);
}
.brand h1 { margin: 0; font-size: 24px; letter-spacing: .3px; }
.brand h1 span { color: var(--orange); }
.brand p { margin: 4px 0 0; font-size: 13px; opacity: .82; }
.hero-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.status { font-size: 12px; padding: 7px 12px; border-radius: 99px; background: rgba(255,255,255,.12); }
.status.ok { color: #8ef0b5; }
.status.off { color: #ffc4c4; }

.ghost-btn, .primary-btn { border-radius: 10px; padding: 10px 15px; font-size: 13px; font-weight: 650; }
.ghost-btn { border: 1px solid rgba(255,255,255,.4); background: rgba(255,255,255,.1); color: #fff; text-decoration: none; }
.ghost-btn:hover { background: rgba(255,255,255,.2); }
.primary-btn { border: 0; color: #3a2300; background: linear-gradient(120deg, #ffd36b, var(--orange)); box-shadow: 0 6px 16px rgba(246,166,35,.3); }
.primary-btn:disabled { opacity: .6; cursor: not-allowed; }

.main { max-width: 1120px; margin: -18px auto 40px; padding: 0 16px; }
.panel, .card {
  background: var(--white); border: 1px solid var(--line); border-radius: 16px;
  box-shadow: 0 6px 24px rgba(16,36,58,.05);
}
.panel { padding: 20px; margin-bottom: 18px; }
.panel-title { font-size: 15px; font-weight: 750; margin-bottom: 14px; display: flex; align-items: center; gap: 10px; }
.step { width: 24px; height: 24px; border-radius: 8px; display: grid; place-items: center; background: var(--orange); color: #3a2300; font-size: 12px; }
.hint { color: var(--muted); font-size: 12.5px; margin: 0 0 14px; }
.error { color: #c0392b; font-size: 13px; margin: 12px 0 0; }

.form-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
label { font-size: 12px; font-weight: 650; color: #475569; display: flex; flex-direction: column; gap: 6px; }
label small { font-weight: 400; color: var(--muted); }
input, select, textarea {
  border: 1px solid #cfd8e3; border-radius: 10px; padding: 10px 12px;
  font-size: 13px; background: #fff; color: var(--ink); width: 100%; outline: none;
}
input:focus, select:focus, textarea:focus { border-color: var(--orange); box-shadow: 0 0 0 3px rgba(246,166,35,.15); }
.form-panel .primary-btn { margin-top: 16px; }

.tabs { display: flex; gap: 6px; margin: 4px 0 18px; flex-wrap: wrap; }
.tab { border: 1px solid var(--line); background: #fff; color: var(--muted); padding: 10px 16px; border-radius: 10px; font-size: 13px; font-weight: 650; }
.tab.active { background: var(--ink); color: #fff; border-color: var(--ink); }

.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 18px; }
.card { padding: 15px; }
.card-head { font-size: 11.5px; color: var(--muted); display: flex; align-items: center; gap: 6px; }
.card-value { font-size: 21px; font-weight: 800; margin-top: 8px; word-break: break-word; }
.card-value small { font-size: 11px; font-weight: 600; color: var(--muted); }
.card.sun { border-top: 3px solid var(--orange); }
.card.blue { border-top: 3px solid var(--blue); }
.card.green { border-top: 3px solid #2e9e6b; }
.card.amber { border-top: 3px solid #8e44ad; }

.chart { width: 100%; margin-top: 8px; }
.two-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.risk-list { display: flex; flex-direction: column; gap: 10px; }
.risk { display: flex; align-items: center; gap: 12px; border: 1px solid #f3ddb5; background: #fffaf0; border-radius: 12px; padding: 10px 12px; }
.risk .dot { color: var(--orange-dark); }
.risk strong { font-size: 13px; }
.risk p { margin: 2px 0 0; font-size: 11.5px; color: var(--muted); }
.risk .loss { margin-left: auto; font-size: 13px; font-weight: 750; color: #c0392b; white-space: nowrap; }
.influence-item { margin-bottom: 14px; }
.inf-head { display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 6px; }
.bar { height: 8px; border-radius: 99px; background: #eef2f7; overflow: hidden; }
.bar span { display: block; height: 100%; border-radius: 99px; }
.influence small { display: block; margin-top: 5px; color: var(--muted); font-size: 11.5px; }

.table-wrap { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: 12px; }
th, td { padding: 9px 10px; text-align: left; border-bottom: 1px solid #eef2f7; white-space: nowrap; }
th { color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: .4px; }
tr.night { color: #94a3b8; }
.btn-row { display: flex; gap: 10px; margin: 12px 0; flex-wrap: wrap; }
.btn-row .ghost-btn { border-color: var(--line); background: #f8fafc; color: var(--ink); }
.about h3 { font-size: 14px; margin: 20px 0 8px; }
.about ul { font-size: 13px; line-height: 1.7; padding-left: 20px; }
.links { display: flex; flex-wrap: wrap; gap: 10px; }
.links a { font-size: 12px; color: var(--blue); text-decoration: none; border: 1px solid var(--line); border-radius: 9px; padding: 8px 12px; }
.links a:hover { border-color: var(--orange); }

footer { text-align: center; color: var(--muted); font-size: 11.5px; padding: 18px 10px 30px; }

@media (max-width: 820px) {
  .form-grid { grid-template-columns: 1fr 1fr; }
  .cards { grid-template-columns: 1fr 1fr; }
  .two-cols { grid-template-columns: 1fr; }
  .brand h1 { font-size: 20px; }
  .hero-actions { width: 100%; }
}
@media (max-width: 520px) {
  .form-grid { grid-template-columns: 1fr; }
  .cards { grid-template-columns: 1fr 1fr; gap: 8px; }
  .card-value { font-size: 17px; }
  .panel { padding: 14px; }
  .tab { padding: 9px 11px; font-size: 12px; }
}

```

---

## `frontend/public/manifest.webmanifest`

```json

{
  "name": "SAHEL-ENERGY AI — Prévision solaire",
  "short_name": "SAHEL-ÉNERGIE",
  "description": "Prévision et analyse de la production solaire au Mali",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#f5f7fa",
  "theme_color": "#f6a623",
  "lang": "fr",
  "icons": [
    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable" }
  ]
}

```

---

## `frontend/public/sw.js`

```text

const CACHE = "sahel-energy-v1";
const ASSETS = ["/", "/manifest.webmanifest", "/icon-192.png", "/icon-512.png"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET") return;
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith("/api/")) return; // les prévisions doivent toujours être fraîches
  if (url.pathname.includes(".") && !url.pathname.startsWith("/icon-")) return; // modules JS/CSS non mis en cache

  event.respondWith(
    fetch(event.request)
      .then((response) => {
        const copy = response.clone();
        caches.open(CACHE).then((cache) => cache.put(event.request, copy));
        return response;
      })
      .catch(() => caches.match(event.request).then((cached) => cached || caches.match("/")))
  );
});

```

---

## `Dockerfile`

```text

# Étape 1 : compilation de l'interface React
FROM node:22-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Étape 2 : API FastAPI qui sert aussi l'interface compilée
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PORT=10000
COPY backend/requirements-cloud.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ /app/backend/
COPY --from=frontend /app/frontend/dist /app/backend/static
WORKDIR /app/backend
EXPOSE 10000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "10000"]

```

---

## `render.yaml`

```yaml

services:
  - type: web
    name: sahel-energy-ai
    runtime: docker
    plan: free
    region: frankfurt
    autoDeploy: true
    healthCheckPath: /health
    envVars:
      - key: PYTHONUNBUFFERED
        value: "1"

```

---

## `docs/generate_pdf.py`

```python

"""Convertit le cahier des charges Markdown en PDF avec la mise en page conservée."""
import html
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "CAHIER_DES_CHARGES.md"
TARGET = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT.parent / "CAHIER_DES_CHARGES_SAHEL-ENERGY_AI.pdf"

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=19, spaceAfter=10,
                    textColor=colors.HexColor("#E4572E"))
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13.5, spaceBefore=12,
                    spaceAfter=6, textColor=colors.HexColor("#2A6F97"))
H3 = ParagraphStyle("H3", parent=styles["Heading3"], fontSize=11, spaceBefore=8,
                    spaceAfter=4, textColor=colors.HexColor("#0c1520"))
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9.5, leading=14,
                      alignment=TA_LEFT, spaceAfter=5)
LIST = ParagraphStyle("List", parent=BODY, leftIndent=12, bulletIndent=3)
CODE = ParagraphStyle("Code", parent=BODY, fontName="Courier", fontSize=8,
                      backColor=colors.HexColor("#f2f4f7"), leftIndent=8, spaceAfter=2)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=8, leading=10.5, spaceAfter=0)
CELLH = ParagraphStyle("CellH", parent=CELL, fontName="Helvetica-Bold",
                       textColor=colors.white)


def inline(text):
    cleaned = html.escape(text, quote=False)
    cleaned = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", cleaned)
    cleaned = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', cleaned)
    return cleaned


def build():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    story = []
    i = 0
    in_code = False
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if stripped.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            if stripped:
                story.append(Paragraph(html.escape(stripped), CODE))
            i += 1
            continue
        if not stripped or stripped == "---":
            if stripped == "---":
                story.append(HRFlowable(width="100%", thickness=0.6,
                                         color=colors.HexColor("#d8dee8"),
                                         spaceBefore=6, spaceAfter=6))
            i += 1
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(inline(stripped[2:]), H1))
        elif stripped.startswith("## "):
            story.append(Paragraph(inline(stripped[3:]), H2))
        elif stripped.startswith("### "):
            story.append(Paragraph(inline(stripped[4:]), H3))
        elif stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|$", lines[i + 1]):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not re.match(r"^[\s:|-]+$", " ".join(cells)):
                    rows.append(cells)
                i += 1
            data = [[Paragraph(inline(c), CELLH if r == 0 else CELL)
                     for c in row] for r, row in enumerate(rows)]
            table = Table(data, repeatRows=1, colWidths=[155 * mm / len(rows[0])] * len(rows[0]))
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2A6F97")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c7d0dc")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#f5f7fa")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
            story.append(Spacer(1, 6))
            continue
        elif re.match(r"^\d+\.\s", stripped):
            story.append(Paragraph(inline(re.sub(r"^\d+\.\s+", "", stripped)), LIST,
                                   bulletText=stripped.split(".")[0] + "."))
        elif stripped.startswith("- "):
            story.append(Paragraph(inline(stripped[2:]), LIST, bulletText="•"))
        else:
            story.append(Paragraph(inline(stripped), BODY))
        i += 1

    doc = SimpleDocTemplate(str(TARGET), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Cahier des charges SAHEL-ENERGY AI",
                            author="Mamadou Koly Keita")
    doc.build(story)
    print("PDF créé :", TARGET)


if __name__ == "__main__":
    build()

```

---
