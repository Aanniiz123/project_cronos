from __future__ import annotations

import subprocess

from app.simulation.binaries import netconvert_binary
from app.simulation.catalog import JunctionSpec, resolve_junctions


def build_junction(spec: JunctionSpec) -> None:
    for required in (spec.nodes_file, spec.edges_file, spec.connections_file):
        if not required.is_file():
            raise FileNotFoundError(f"Missing network source file: {required}")

    spec.folder.mkdir(parents=True, exist_ok=True)
    command = [
        netconvert_binary(),
        "--node-files",
        str(spec.nodes_file),
        "--edge-files",
        str(spec.edges_file),
        "--connection-files",
        str(spec.connections_file),
        "--output-file",
        str(spec.network_file),
        "--tls.guess",
        "true",
        "--walkingareas",
        "true",
        "--no-turnarounds",
        "true",
        "--ignore-errors.connections",
        "true",
        "--junctions.corner-detail",
        "5",
    ]
    subprocess.run(command, check=True)
    print(f"Built {spec.title}: {spec.network_file}")


def build_selection(selection: str) -> None:
    for spec in resolve_junctions(selection):
        build_junction(spec)
