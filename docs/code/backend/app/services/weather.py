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
