"""Project entry: simulate traffic in app/, train or predict density in models/."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import simulate


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Cronos: random SUMO demand (app) and traffic-density model (models)."
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="all",
        choices=["simulate", "train", "predict", "all"],
        help="simulate random traffic, train density model, predict, or all (default)",
    )
    parser.add_argument(
        "--junction",
        default="all",
        choices=["j1", "j2", "all"],
        help="j1 four-way, j2 T-junction, or both",
    )
    parser.add_argument("--gui", action="store_true", help="open sumo-gui")
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help="reuse existing network.net.xml files",
    )
    parser.add_argument("--seed", type=int, default=42, help="random demand seed")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.command in {"simulate", "all"}:
        simulate(
            junction=args.junction,
            gui=args.gui,
            skip_build=args.skip_build,
            seed=args.seed,
        )
    if args.command in {"train", "all"}:
        from models.train import train_density_model

        train_density_model(args.junction)
    if args.command == "predict":
        from models.predict import predict_density

        predict_density(args.junction)


if __name__ == "__main__":
    main()
