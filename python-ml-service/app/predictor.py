from pathlib import Path
from typing import Any, Optional

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "models" / "salary_model.pkl"

_model_bundle: Optional[dict[str, Any]] = None

INPUT_TO_MODEL_COLUMNS = {
    "rating": "Rating",
    "size": "Size",
    "type_of_ownership": "Type of ownership",
    "industry": "Industry",
    "sector": "Sector",
    "revenue": "Revenue",
    "job_title": "Job Title",
    "location": "Location",
}


def load_model() -> dict[str, Any]:
    global _model_bundle
    if _model_bundle is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model not found at {MODEL_PATH}. Run scripts/train_model.py first."
            )
        _model_bundle = joblib.load(MODEL_PATH)
    return _model_bundle


def model_is_ready() -> bool:
    return MODEL_PATH.exists()


def prepare_dataframe(payloads: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for payload in payloads:
        rows.append(
            {
                model_column: payload[input_column]
                for input_column, model_column in INPUT_TO_MODEL_COLUMNS.items()
            }
        )
    return pd.DataFrame(rows)


def predict_salary(payload: dict[str, Any]) -> float:
    return predict_batch([payload])[0]


def predict_batch(payloads: list[dict[str, Any]]) -> list[float]:
    bundle = load_model()
    pipeline = bundle["pipeline"]
    dataframe = prepare_dataframe(payloads)
    predictions = pipeline.predict(dataframe)
    return [round(float(prediction), 2) for prediction in predictions]


def get_model_metadata() -> dict[str, Any]:
    bundle = load_model()
    return {
        "model": "RandomForestRegressor",
        "features": bundle.get("features", []),
        "target": bundle.get("target"),
        "metrics": bundle.get("metrics", {}),
    }
