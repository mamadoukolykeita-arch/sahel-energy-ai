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
