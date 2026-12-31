from __future__ import annotations

from pathlib import Path

import pandas as pd
import traci


def _is_internal(edge_id: str) -> bool:
    return edge_id.startswith(":")


def _phase_name(tls_id: str) -> str:
    getter = getattr(traci.trafficlight, "getPhaseName", None)
    if getter is None:
        return ""
    try:
        return str(getter(tls_id) or "")
    except traci.TraCIException:
        return ""


class TraCICollector:
    """Records vehicles, pedestrians, traffic lights, and edge stats each step."""

    def __init__(self) -> None:
        self.vehicles: list[dict[str, object]] = []
        self.persons: list[dict[str, object]] = []
        self.traffic_lights: list[dict[str, object]] = []
        self.edges: list[dict[str, object]] = []

    def capture(self) -> None:
        sim_time = traci.simulation.getTime()
        self._capture_vehicles(sim_time)
        self._capture_persons(sim_time)
        self._capture_tls(sim_time)
        self._capture_edges(sim_time)

    def write_csv(self, output_dir: Path) -> dict[str, Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        written: dict[str, Path] = {}
        frames = {
            "vehicles.csv": self.vehicles,
            "persons.csv": self.persons,
            "traffic_lights.csv": self.traffic_lights,
            "edges.csv": self.edges,
        }
        for name, rows in frames.items():
            path = output_dir / name
            pd.DataFrame(rows).to_csv(path, index=False)
            written[name] = path
        return written

    def _capture_vehicles(self, sim_time: float) -> None:
        for vehicle_id in traci.vehicle.getIDList():
            edge_id = traci.vehicle.getRoadID(vehicle_id)
            x, y = traci.vehicle.getPosition(vehicle_id)
            self.vehicles.append(
                {
                    "time_s": sim_time,
                    "vehicle_id": vehicle_id,
                    "type": traci.vehicle.getTypeID(vehicle_id),
                    "edge_id": edge_id,
                    "lane_id": traci.vehicle.getLaneID(vehicle_id),
                    "lane_position_m": traci.vehicle.getLanePosition(vehicle_id),
                    "speed_mps": traci.vehicle.getSpeed(vehicle_id),
                    "waiting_time_s": traci.vehicle.getWaitingTime(vehicle_id),
                    "accumulated_waiting_time_s": traci.vehicle.getAccumulatedWaitingTime(
                        vehicle_id
                    ),
                    "x": x,
                    "y": y,
                }
            )

    def _capture_persons(self, sim_time: float) -> None:
        for person_id in traci.person.getIDList():
            edge_id = traci.person.getRoadID(person_id)
            x, y = traci.person.getPosition(person_id)
            self.persons.append(
                {
                    "time_s": sim_time,
                    "person_id": person_id,
                    "edge_id": edge_id,
                    "speed_mps": traci.person.getSpeed(person_id),
                    "waiting_time_s": traci.person.getWaitingTime(person_id),
                    "x": x,
                    "y": y,
                    "on_crossing": "_c" in edge_id and edge_id.startswith(":"),
                }
            )

    def _capture_tls(self, sim_time: float) -> None:
        for tls_id in traci.trafficlight.getIDList():
            self.traffic_lights.append(
                {
                    "time_s": sim_time,
                    "tls_id": tls_id,
                    "program_id": traci.trafficlight.getProgram(tls_id),
                    "phase_index": traci.trafficlight.getPhase(tls_id),
                    "phase_name": _phase_name(tls_id),
                    "phase_duration_s": traci.trafficlight.getPhaseDuration(tls_id),
                    "state": traci.trafficlight.getRedYellowGreenState(tls_id),
                    "next_switch_s": traci.trafficlight.getNextSwitch(tls_id),
                }
            )

    def _capture_edges(self, sim_time: float) -> None:
        for edge_id in traci.edge.getIDList():
            if _is_internal(edge_id):
                continue
            self.edges.append(
                {
                    "time_s": sim_time,
                    "edge_id": edge_id,
                    "vehicle_count": traci.edge.getLastStepVehicleNumber(edge_id),
                    "halting_count": traci.edge.getLastStepHaltingNumber(edge_id),
                    "mean_speed_mps": traci.edge.getLastStepMeanSpeed(edge_id),
                    "occupancy": traci.edge.getLastStepOccupancy(edge_id),
                    "waiting_time_s": traci.edge.getWaitingTime(edge_id),
                }
            )
