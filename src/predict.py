import json
from datetime import date

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor

from src.settings import settings

MODEL_PATH = settings.MODELS_DIR / "bike_demand_catboost.cbm"
FEATURES_PATH = settings.MODELS_DIR / "features.json"

def _load_model() -> tuple[CatBoostRegressor, list[str]]:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    if not FEATURES_PATH.exists():
        raise FileNotFoundError(f"Features file not found: {FEATURES_PATH}")

    with FEATURES_PATH.open(encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        feature_names = data
    elif isinstance(data, dict) and "features" in data:
        feature_names = data["features"]
    else:
        raise ValueError("Invalid features.json format")

    model = CatBoostRegressor()
    model.load_model(str(MODEL_PATH))

    return model, feature_names

def predict_demand(
    features_df: pd.DataFrame,
    target_date: date,
) -> pd.DataFrame:
    model, feature_names = _load_model()

    missing_features = set(feature_names) - set(features_df.columns)

    if missing_features:
        raise ValueError(
            f"Missing model features: {sorted(missing_features)}"
        )
    x = features_df.loc[:, feature_names]
    predictions = model.predict(x)

    predicted_cnt = np.clip(
            np.rint(predictions),
            0,
            None,
        ).astype(int)

    result = pd.DataFrame({
        "prediction_date": target_date,
        "prediction_hour": features_df["hr"].to_numpy(),
        "predicted_cnt": predicted_cnt,
        "model_name": MODEL_PATH.stem,
    })
    if len(result) != 24:
        raise ValueError(
            f"Expected 24 predictions, got {len(result)}"
        )

    return result
