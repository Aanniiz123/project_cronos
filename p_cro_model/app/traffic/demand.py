from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.simulation.catalog import JunctionSpec

SIM_END_S = 600
DEMAND_END_S = 540
WINDOW_S = 60
STRAIGHT_ROUTES = {"n_s", "s_n", "e_w", "w_e"}


@dataclass(frozen=True)
class Spawn:
    depart: float
    xml: str


def write_random_routes(spec: JunctionSpec, *, seed: int) -> int:
    """Overwrite routes.rou.xml with Poisson / bursty random demand."""
    rng = np.random.default_rng(seed)
    spawns = _vehicle_spawns(spec, rng) + _person_spawns(spec, rng) + _bus_spawns(spec, rng)
    spawns.sort(key=lambda item: (item.depart, item.xml))

    route_lines = [
        f'    <route id="{route_id}" edges="{edges}"/>'
        for route_id, edges in spec.vehicle_routes
    ]
    body = "\n".join([spawn.xml for spawn in spawns])
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">
    <vType id="car" vClass="passenger" accel="2.6" decel="4.5" length="5.0" minGap="2.5" maxSpeed="13.89" sigma="0.5" speedDev="0.1"/>
    <vType id="bus" vClass="bus" accel="1.2" decel="4.0" length="12.0" minGap="3.0" maxSpeed="11.11" sigma="0.3"/>
    <vType id="pedestrian" vClass="pedestrian" width="0.5" length="0.3" minGap="0.25" maxSpeed="1.4"/>

{chr(10).join(route_lines)}

    <!-- Random demand; vehicles and persons sorted by depart -->
{body}
</routes>
"""
    spec.routes_file.write_text(xml, encoding="utf-8")
    print(f"Wrote {len(spawns)} random trips ({spec.key}), seed={seed}: {spec.routes_file}")
    return len(spawns)


def _regime_multiplier(rng: np.random.Generator) -> float:
    roll = float(rng.random())
    if roll < 0.25:
        return float(rng.uniform(0.25, 0.55))
    if roll < 0.7:
        return float(rng.uniform(0.75, 1.25))
    return float(rng.uniform(1.6, 2.6))


def _vehicle_spawns(spec: JunctionSpec, rng: np.random.Generator) -> list[Spawn]:
    spawns: list[Spawn] = []
    vid = 0
    for window_start in range(0, DEMAND_END_S, WINDOW_S):
        regime = _regime_multiplier(rng)
        for route_id, _edges in spec.vehicle_routes:
            base_vph = 320.0 if route_id in STRAIGHT_ROUTES else 90.0
            rate = (base_vph / 3600.0) * regime * float(rng.uniform(0.6, 1.4))
            count = int(rng.poisson(rate * WINDOW_S))
            for _ in range(count):
                depart = float(window_start + rng.uniform(0.0, WINDOW_S))
                spawns.append(
                    Spawn(
                        depart,
                        (
                            f'    <vehicle id="car_{vid}" type="car" route="{route_id}" '
                            f'depart="{depart:.2f}" departLane="random" departSpeed="max"/>'
                        ),
                    )
                )
                vid += 1
    return spawns


def _bus_spawns(spec: JunctionSpec, rng: np.random.Generator) -> list[Spawn]:
    spawns: list[Spawn] = []
    bid = 0
    for route_id in spec.bus_routes:
        depart = float(rng.uniform(8.0, 25.0))
        while depart < DEMAND_END_S:
            spawns.append(
                Spawn(
                    depart,
                    (
                        f'    <vehicle id="bus_{bid}" type="bus" route="{route_id}" '
                        f'depart="{depart:.2f}" departLane="best"/>'
                    ),
                )
            )
            bid += 1
            depart += float(rng.uniform(45.0, 110.0))
    return spawns


def _person_spawns(spec: JunctionSpec, rng: np.random.Generator) -> list[Spawn]:
    spawns: list[Spawn] = []
    pid = 0
    for window_start in range(0, DEMAND_END_S, WINDOW_S):
        regime = _regime_multiplier(rng)
        for origin, dest in spec.pedestrian_walks:
            rate = (120.0 / 3600.0) * regime * float(rng.uniform(0.5, 1.5))
            count = int(rng.poisson(max(rate * WINDOW_S, 0.1)))
            for _ in range(count):
                depart = float(window_start + rng.uniform(0.0, WINDOW_S))
                spawns.append(
                    Spawn(
                        depart,
                        (
                            f'    <person id="ped_{pid}" type="pedestrian" depart="{depart:.2f}">\n'
                            f'        <walk from="{origin}" to="{dest}"/>\n'
                            f"    </person>"
                        ),
                    )
                )
                pid += 1
    return spawns
