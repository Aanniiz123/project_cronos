from __future__ import annotations

from pathlib import Path

import traci

from app.simulation.binaries import sumo_binary
from app.simulation.catalog import JunctionSpec, resolve_junctions
from app.simulation.collector import TraCICollector


def run_junction(spec: JunctionSpec, *, gui: bool) -> dict[str, Path]:
    if not spec.config_file.is_file():
        raise FileNotFoundError(f"SUMO config missing: {spec.config_file}")
    if not spec.network_file.is_file():
        raise FileNotFoundError(
            f"Compiled network missing: {spec.network_file}. Run: python main.py"
        )

    traci.start(
        [
            sumo_binary(gui=gui),
            "-c",
            str(spec.config_file),
            "--no-step-log",
            "true",
            "--duration-log.disable",
            "true",
            "--waiting-time-memory",
            "1000",
        ]
    )
    collector = TraCICollector()
    try:
        node_ids = sorted(traci.junction.getIDList())
        tls_ids = sorted(traci.trafficlight.getIDList())
        print(f"{spec.title}")
        print(f"  nodes: {', '.join(node_ids)}")
        print(f"  traffic lights: {', '.join(tls_ids) if tls_ids else '(none)'}")

        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
            collector.capture()
    finally:
        traci.close()

    written = collector.write_csv(spec.output_dir)
    print(f"  rows: vehicles={len(collector.vehicles)} persons={len(collector.persons)}")
    for name, path in written.items():
        print(f"  wrote {name}: {path}")
    return written


def run_selection(selection: str, *, gui: bool) -> None:
    for spec in resolve_junctions(selection):
        run_junction(spec, gui=gui)
