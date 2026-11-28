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
