from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from models.dataset import build_density_frame, feature_columns, split_by_time

ARTIFACT_DIR = Path(__file__).resolve().parent / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "density_model.joblib"
METRICS_PATH = ARTIFACT_DIR / "metrics.json"
PREDICTIONS_PATH = ARTIFACT_DIR / "test_predictions.csv"
CATEGORICAL = ["junction", "edge_id"]


def _pipeline(numeric: list[str]) -> Pipeline:
    transform = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
            ("num", "passthrough", numeric),
        ]
    )
    model = HistGradientBoostingRegressor(
        max_depth=6,
        learning_rate=0.08,
        max_iter=250,
        l2_regularization=0.1,
        random_state=42,
    )
    return Pipeline([("features", transform), ("model", model)])


def _scores(y_true: pd.Series, y_pred: pd.Series) -> dict[str, float]:
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(mean_squared_error(y_true, y_pred) ** 0.5),
        "r2": float(r2_score(y_true, y_pred)),
    }


def train_density_model(selection: str = "all") -> dict[str, object]:
    frame = build_density_frame(selection)
    numeric = feature_columns(frame)
    train, test = split_by_time(frame)
    x_cols = CATEGORICAL + numeric
    pipeline = _pipeline(numeric)
    pipeline.fit(train[x_cols], train["density_ahead"])
    prediction = pipeline.predict(test[x_cols]).clip(min=0.0)

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": pipeline, "feature_columns": x_cols, "horizon_s": 10}, MODEL_PATH)

    metrics = {
        "target": "edge occupancy (density) 10s ahead",
        "rows_train": int(len(train)),
        "rows_test": int(len(test)),
        "junctions": sorted(frame["junction"].unique().tolist()),
        "test": _scores(test["density_ahead"], prediction),
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    export = test[["time_s", "junction", "edge_id", "density", "density_ahead"]].copy()
    export["density_pred"] = prediction
    export.to_csv(PREDICTIONS_PATH, index=False)

    print(f"Trained density model: {MODEL_PATH}")
    print(
        "Test MAE={mae:.4f} RMSE={rmse:.4f} R2={r2:.3f} (n={n})".format(
            n=len(test), **metrics["test"]
        )
    )
    print(f"Wrote {PREDICTIONS_PATH}")
    return metrics
