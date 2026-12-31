from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.simulation.catalog import DATA_DIR, JunctionSpec, resolve_junctions
from app.traffic.demand import DEMAND_END_S

WARMUP_S = 30

HORIZON_S = 10
LAGS = (1, 5, 10)
FEATURE_COLUMNS = [
    "vehicle_count",
    "halting_count",
    "mean_speed_mps",
    "occupancy",
    "waiting_time_s",
    "phase_index",
    "phase_duration_s",
    "tls_remaining_s",
    "is_approach",
]
LAG_SOURCES = [
    "occupancy",
    "vehicle_count",
    "mean_speed_mps",
    "waiting_time_s",
]


def build_density_frame(selection: str = "all") -> pd.DataFrame:
    frames = [_junction_frame(spec) for spec in resolve_junctions(selection)]
    frames = [frame for frame in frames if not frame.empty]
    if not frames:
        raise FileNotFoundError(
            f"No edge traces found under {DATA_DIR}. Run: python main.py simulate"
        )
    frame = pd.concat(frames, ignore_index=True)
    active = frame[
        (frame["time_s"] >= WARMUP_S) & (frame["time_s"] <= DEMAND_END_S - HORIZON_S)
    ]
    if active.empty:
        raise ValueError("No rows remain after dropping warmup and post-demand cooldown.")
    return active.reset_index(drop=True)


def _junction_frame(spec: JunctionSpec) -> pd.DataFrame:
    edges_path = spec.output_dir / "edges.csv"
    tls_path = spec.output_dir / "traffic_lights.csv"
    if not edges_path.is_file():
        return pd.DataFrame()

    edges = pd.read_csv(edges_path)
    if edges.empty:
        return pd.DataFrame()

    edges["junction"] = spec.key
    edges["is_approach"] = edges["edge_id"].astype(str).str.endswith("_in").astype(int)
    if tls_path.is_file():
        tls = pd.read_csv(tls_path)
        tls = tls.sort_values("time_s").drop_duplicates("time_s", keep="first")
        tls["tls_remaining_s"] = (tls["next_switch_s"] - tls["time_s"]).clip(lower=0)
        edges = edges.merge(
            tls[["time_s", "phase_index", "phase_duration_s", "tls_remaining_s"]],
            on="time_s",
            how="left",
        )
    else:
        edges["phase_index"] = 0
        edges["phase_duration_s"] = 0.0
        edges["tls_remaining_s"] = 0.0

    edges = edges.sort_values(["edge_id", "time_s"])
    grouped = edges.groupby("edge_id", sort=False)
    for source in LAG_SOURCES:
        for lag in LAGS:
            edges[f"{source}_lag{lag}"] = grouped[source].shift(lag)
        edges[f"{source}_roll10"] = grouped[source].transform(
            lambda series: series.rolling(10, min_periods=3).mean()
        )

    edges["density"] = edges["occupancy"]
    edges["density_ahead"] = grouped["density"].shift(-HORIZON_S)
    edges["vehicle_count_ahead"] = grouped["vehicle_count"].shift(-HORIZON_S)
    return edges.dropna(subset=["density_ahead"]).reset_index(drop=True)


def feature_columns(frame: pd.DataFrame) -> list[str]:
    extra = [
        column
        for column in frame.columns
        if column.endswith("_roll10") or any(column.endswith(f"_lag{lag}") for lag in LAGS)
    ]
    return FEATURE_COLUMNS + extra


def split_by_time(frame: pd.DataFrame, test_fraction: float = 0.2) -> tuple[pd.DataFrame, pd.DataFrame]:
    cutoff = frame["time_s"].quantile(1.0 - test_fraction)
    train = frame[frame["time_s"] <= cutoff]
    test = frame[frame["time_s"] > cutoff]
    if train.empty or test.empty:
        raise ValueError("Time split produced an empty train or test set.")
    return train, test


def require_traces(spec: JunctionSpec) -> Path:
    path = spec.output_dir / "edges.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Missing {path}. Run simulate first.")
    return path
