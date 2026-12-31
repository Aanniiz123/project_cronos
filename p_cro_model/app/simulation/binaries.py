from __future__ import annotations

import os
import shutil
from pathlib import Path


def _sumo_home() -> Path | None:
    raw = os.environ.get("SUMO_HOME")
    if not raw:
        return None
    return Path(raw)


def _from_home(name: str) -> str | None:
    home = _sumo_home()
    if home is None:
        return None
    candidate = home / "bin" / name
    if candidate.is_file():
        return str(candidate)
    return None


def require_binary(name: str) -> str:
    found = shutil.which(name) or _from_home(f"{name}.exe") or _from_home(name)
    if found:
        return found
    raise FileNotFoundError(
        f"{name} was not found on PATH. Set SUMO_HOME or install Eclipse SUMO."
    )


def sumo_binary(*, gui: bool) -> str:
    if gui:
        return require_binary("sumo-gui")
    return require_binary("sumo")


def netconvert_binary() -> str:
    return require_binary("netconvert")
