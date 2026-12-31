from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.simulation.build import build_selection
from app.simulation.catalog import resolve_junctions
from app.simulation.run import run_selection
from app.traffic.demand import write_random_routes


def simulate(
    *,
    junction: str = "all",
    gui: bool = False,
    skip_build: bool = False,
    seed: int = 42,
) -> None:
    if not skip_build:
        build_selection(junction)
    for offset, spec in enumerate(resolve_junctions(junction)):
        write_random_routes(spec, seed=seed + offset)
    run_selection(junction, gui=gui)


def main(argv: list[str] | None = None) -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Build junctions and run SUMO via TraCI with random demand."
    )
    parser.add_argument("--junction", default="all", choices=["j1", "j2", "all"])
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    simulate(
        junction=args.junction,
        gui=args.gui,
        skip_build=args.skip_build,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
