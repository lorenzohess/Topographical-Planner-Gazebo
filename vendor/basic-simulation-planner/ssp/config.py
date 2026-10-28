"""Load the TOML configs into one resolved dict, apply overrides, and hash it.

Every run stores the resolved config it used, so any number traces back to its settings.
Overrides use dotted keys, e.g. "costfield.risk_lambda=0.5".
"""

from __future__ import annotations

import copy
import hashlib
import json
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
SECTIONS = ("vehicle", "lattice", "costfield", "planner", "sim")


def paths() -> dict[str, str]:
    """Machine-specific locations written by setup.sh (config/paths.toml)."""
    f = CONFIG / "paths.toml"
    if not f.exists():
        raise FileNotFoundError("config/paths.toml is missing: run ./setup.sh (paths are set at its top)")
    return tomllib.loads(f.read_text())


def scenario_names() -> list[str]:
    return sorted(p.stem for p in (CONFIG / "scenarios").glob("*.toml"))


def load(scenario: str, overrides: list[str] | dict[str, Any] | None = None) -> dict[str, Any]:
    cfg: dict[str, Any] = {s: tomllib.loads((CONFIG / f"{s}.toml").read_text()) for s in SECTIONS}
    path = CONFIG / "scenarios" / f"{scenario}.toml"
    if not path.exists():
        raise ValueError(f"unknown scenario {scenario!r}; have {scenario_names()}")
    cfg["scenario"] = tomllib.loads(path.read_text())
    for key, value in _pairs(overrides):
        _set(cfg, key, value)
    return cfg


def digest(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:12]


def _pairs(overrides):
    if not overrides:
        return []
    if isinstance(overrides, dict):
        return list(overrides.items())
    out = []
    for item in overrides:
        key, _, raw = item.partition("=")
        if not _:
            raise ValueError(f"override {item!r} must look like section.key=value")
        try:
            value = tomllib.loads(f"v = {raw}")["v"]
        except tomllib.TOMLDecodeError:
            value = raw  # bare string
        out.append((key.strip(), value))
    return out


def _set(cfg: dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    node = cfg
    for p in parts[:-1]:
        if p not in node or not isinstance(node[p], dict):
            raise KeyError(f"unknown config section in {dotted!r}")
        node = node[p]
    if parts[-1] not in node:
        raise KeyError(f"unknown config key {dotted!r}")
    node[parts[-1]] = copy.deepcopy(value)
