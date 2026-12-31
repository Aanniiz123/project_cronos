from __future__ import annotations

import joblib
import pandas as pd

from models.dataset import build_density_frame
from models.train import ARTIFACT_DIR, MODEL_PATH, PREDICTIONS_PATH


def predict_density(selection: str = "all") -> pd.DataFrame:
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"No saved model at {MODEL_PATH}. Run: python main.py train")

    bundle = joblib.load(MODEL_PATH)
    frame = build_density_frame(selection)
    columns = bundle["feature_columns"]
    frame["density_pred"] = bundle["pipeline"].predict(frame[columns]).clip(min=0.0)
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    out = ARTIFACT_DIR / f"predictions_{selection}.csv"
    export = frame[
        ["time_s", "junction", "edge_id", "density", "density_ahead", "density_pred"]
    ]
    export.to_csv(out, index=False)
    print(f"Wrote predictions: {out} ({len(export)} rows)")
    print(f"Reference test split also at {PREDICTIONS_PATH}")
    return export
