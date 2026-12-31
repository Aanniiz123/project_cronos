from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.simulation.build import build_selection
from app.simulation.run import run_selection


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build both Cronos junctions, run SUMO via TraCI, and write CSV traces."
    )
    parser.add_argument(
        "--junction",
        default="all",
        choices=["j1", "j2", "all"],
        help="j1 four-way, j2 T-junction, or both (default: all)",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="open sumo-gui instead of headless sumo",
    )
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help="reuse existing network.net.xml files",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if not args.skip_build:
        build_selection(args.junction)
    run_selection(args.junction, gui=args.gui)


if __name__ == "__main__":
    main()
