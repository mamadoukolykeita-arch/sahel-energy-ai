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
