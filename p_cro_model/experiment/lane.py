import shutil
import subprocess
from pathlib import Path

import traci

def find_sumo_binary() -> str:
    binary = shutil.which("sumo-gui")

    if binary:
        return binary

    raise FileNotFoundError("SUMO-GUI was not found on PATH.")

def find_netconvert() -> str:
    binary = shutil.which("netconvert")
    if not binary:
        raise FileNotFoundError("netconvert was not found on PATH.")
    return binary


def create_network(config_dir: Path) -> Path:
    network_file = config_dir / "lane.net.xml"
    nodes_file = config_dir / "lane.nod.xml"
    edges_file = config_dir / "lane.edg.xml"

    if not network_file.exists():
        subprocess.run(
            [
                find_netconvert(),
                "--node-files",
                str(nodes_file),
                "--edge-files",
                str(edges_file),
                "--output-file",
                str(network_file),
            ],
            check=True,
            cwd=config_dir,
        )
    return network_file


def main() -> None:
    config_dir = Path(__file__).resolve().parent
    create_network(config_dir)

    traci.start(
        [
            find_sumo_binary(),
            "-c",
            str(config_dir / "lane.sumocfg"),
            "--no-step-log",
            "true",
        ]
    )

    try:
        displayed_edges: set[str] = set()
        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()

            for vehicle_id in traci.vehicle.getIDList():
                edge_id = traci.vehicle.getRoadID(vehicle_id)
                if edge_id.startswith(":") or edge_id in displayed_edges:
                    continue

                lane_count = traci.edge.getLaneNumber(edge_id)
                lane_ids = [
                    f"{edge_id}_{lane_index}"
                    for lane_index in range(lane_count)
                ]
                print(
                    f"{edge_id}: {lane_count} lanes "
                    f"({', '.join(lane_ids)})"
                )
                displayed_edges.add(edge_id)
    finally:
        traci.close()


if __name__ == "__main__":
    main()
