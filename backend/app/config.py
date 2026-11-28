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
