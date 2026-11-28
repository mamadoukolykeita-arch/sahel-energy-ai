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
