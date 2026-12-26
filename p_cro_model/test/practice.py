import os
import sys
from pathlib import Path


SUMO_HOME = os.environ.get("SUMO_HOME")
if not SUMO_HOME:
    raise SystemExit("Please set the SUMO_HOME environment variable.")

TOOLS_PATH = os.path.join(SUMO_HOME, "tools")
if TOOLS_PATH not in sys.path:
    sys.path.append(TOOLS_PATH)

import traci


def main():
    base_dir = Path(__file__).resolve().parent
    sumo_config = base_dir / "Traci.sumocfg"
    sumo_config_env = os.path.join(SUMO_HOME, "bin", "sumo-gui.exe")
    if sys.platform != "win32":
        sumo_config_env = os.path.join(SUMO_HOME, "bin", "sumo-gui")

    sumo_command = [
        sumo_config_env,
        "-c",
        str(sumo_config),
        "--step-length",
        "0.2",
        "--lateral-resolution",
        "1.0",
        "--no-warnings",
    ]

    traci.start(sumo_command)
    vehicle_speed = 0.0
    total_speed = 0.0

    try:
        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
            if "car2" in traci.vehicle.getIDList():
                vehicle_speed = traci.vehicle.getSpeed("car2")
                total_speed += vehicle_speed
            print(
                f"car2 speed: {vehicle_speed:.2f} m/s, "
                f"total speed: {total_speed:.2f} m/s"
            )
    finally:
        traci.close()


if __name__ == "__main__":
    main()