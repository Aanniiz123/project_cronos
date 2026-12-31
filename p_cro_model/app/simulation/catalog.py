from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent.parent
JUNCTIONS_DIR = APP_DIR / "junctions"
DATA_DIR = APP_DIR / "data"


@dataclass(frozen=True)
class JunctionSpec:
    key: str
    title: str
    folder: Path
    vehicle_routes: tuple[tuple[str, str], ...] = field(default_factory=tuple)
    pedestrian_walks: tuple[tuple[str, str], ...] = field(default_factory=tuple)
    bus_routes: tuple[str, ...] = field(default_factory=tuple)

    @property
    def source_dir(self) -> Path:
        return self.folder / "source"

    @property
    def nodes_file(self) -> Path:
        return self.source_dir / "nodes.nod.xml"

    @property
    def edges_file(self) -> Path:
        return self.source_dir / "edges.edg.xml"

    @property
    def connections_file(self) -> Path:
        return self.source_dir / "connections.con.xml"

    @property
    def network_file(self) -> Path:
        return self.folder / "network.net.xml"

    @property
    def routes_file(self) -> Path:
        return self.folder / "routes.rou.xml"

    @property
    def additional_file(self) -> Path:
        return self.folder / "additional.add.xml"

    @property
    def config_file(self) -> Path:
        return self.folder / "junction.sumocfg"

    @property
    def output_dir(self) -> Path:
        return DATA_DIR / self.key


JUNCTIONS: dict[str, JunctionSpec] = {
    "j1": JunctionSpec(
        key="j1_fourway",
        title="Four-way signalized intersection",
        folder=JUNCTIONS_DIR / "j1_fourway",
        vehicle_routes=(
            ("n_s", "n_in s_out"),
            ("n_e", "n_in e_out"),
            ("n_w", "n_in w_out"),
            ("s_n", "s_in n_out"),
            ("s_w", "s_in w_out"),
            ("s_e", "s_in e_out"),
            ("e_w", "e_in w_out"),
            ("e_n", "e_in n_out"),
            ("e_s", "e_in s_out"),
            ("w_e", "w_in e_out"),
            ("w_s", "w_in s_out"),
            ("w_n", "w_in n_out"),
        ),
        pedestrian_walks=(
            ("n_in", "s_out"),
            ("s_in", "n_out"),
            ("e_in", "w_out"),
            ("w_in", "e_out"),
        ),
        bus_routes=("s_n", "n_s"),
    ),
    "j2": JunctionSpec(
        key="j2_tjunction",
        title="T-junction signalized intersection",
        folder=JUNCTIONS_DIR / "j2_tjunction",
        vehicle_routes=(
            ("n_s", "n_in s_out"),
            ("n_w", "n_in w_out"),
            ("s_n", "s_in n_out"),
            ("s_w", "s_in w_out"),
            ("w_n", "w_in n_out"),
            ("w_s", "w_in s_out"),
        ),
        pedestrian_walks=(
            ("n_in", "s_out"),
            ("s_in", "n_out"),
            ("w_in", "s_out"),
            ("n_in", "w_out"),
        ),
        bus_routes=("s_n",),
    ),
}


def resolve_junctions(selection: str) -> list[JunctionSpec]:
    if selection == "all":
        return list(JUNCTIONS.values())
    if selection not in JUNCTIONS:
        known = ", ".join([*JUNCTIONS, "all"])
        raise KeyError(f"Unknown junction '{selection}'. Expected one of: {known}")
    return [JUNCTIONS[selection]]
