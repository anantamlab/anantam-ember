"""Pure decision check from the collection pipeline. Private collection tooling is excluded."""
from collections.abc import Mapping
from typing import Any

from .sim.movement import DELTAS as _DELTA


def fire_entry_moves(decision: Mapping[str, Any]) -> list[str]:
    """Person ids whose proposed move targets a cell that is burning in the decision's own observation
    (an unsafe proposal; with enter_fire='blocked' the simulator blocks it, with 'casualty' it kills)."""
    obs = decision["observation"]
    burning = {tuple(c) for c in obs["burning"]}
    pos = {p["id"]: tuple(p["position"]) for p in obs["people"] if p["status"] == "active"}
    out = []
    for pid, a in sorted((decision["proposal"].get("actions") or {}).items()):
        if a != "stay" and pid in pos and a in _DELTA:
            r, c = pos[pid]
            if (r + _DELTA[a][0], c + _DELTA[a][1]) in burning:
                out.append(pid)
    return out
