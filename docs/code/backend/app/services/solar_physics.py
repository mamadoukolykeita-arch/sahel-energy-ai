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
