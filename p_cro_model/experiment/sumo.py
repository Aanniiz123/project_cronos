import shutil
import subprocess
import tempfile
from pathlib import Path

import pandas as pd
import traci


def find_sumo_binary() -> str:
    binary = shutil.which("sumo-gui") or shutil.which("sumo-gui")
    if binary is None:
        raise FileNotFoundError("SUMO was not found on PATH (expected sumo-gui or sumo).")
    return binary


def run_demo() -> None:
    netconvert = shutil.which("netconvert")
    if netconvert is None:
        raise FileNotFoundError("netconvert was not found on PATH.")

    with tempfile.TemporaryDirectory(prefix="sumo_two_edges_") as temp_dir:
        work_dir = Path(temp_dir)
        nodes_file = work_dir / "nodes.nod.xml"
        edges_file = work_dir / "edges.edg.xml"
        network_file = work_dir / "network.net.xml"
        routes_file = work_dir / "routes.rou.xml"

        nodes_file.write_text(
            """<nodes>
    <node id="west" x="0" y="0" type="priority"/>
    <node id="east" x="100" y="0" type="priority"/>
</nodes>
""",
            encoding="utf-8",
        )
        edges_file.write_text(
            """<edges>
    <edge id="forward" from="west" to="east" numLanes="1" speed="10"/>
    <edge id="reverse" from="east" to="west" numLanes="1" speed="10"/>
</edges>
""",
            encoding="utf-8",
        )
        routes_file.write_text(
            """<routes>
    <vType id="car" vClass="passenger"/>
    <route id="round_trip" edges="forward reverse"/>
    <vehicle id="car1" type="car" route="round_trip" depart="0"/>
</routes>
""",
            encoding="utf-8",
        )

        subprocess.run(
            [
                netconvert,
                "--node-files",
                str(nodes_file),
                "--edge-files",
                str(edges_file),
                "--output-file",
                str(network_file),
            ],
            check=True,
        )

        traci.start(
            [
                find_sumo_binary(),
                "--net-file",
                str(network_file),
                "--route-files",
                str(routes_file),
                "--no-step-log",
                "true",
            ]
        )
        try:
            last_edge = None
            while traci.simulation.getMinExpectedNumber() > 0:
                traci.simulationStep()
                if "car1" in traci.vehicle.getIDList():
                    edge = traci.vehicle.getRoadID("car1")
                    if not edge.startswith(":") and edge != last_edge:
                        print(f"car1 is on edge: {edge}")
                        last_edge = edge
        finally:
            traci.close()


if __name__ == "__main__":
    run_demo()


## This is the project/experiment specific code for SUMO simulation. It is used to run the SUMO simulation and collect the data from the simulation.

