from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .controller import ControllerConfig
from .paths import profiles_dir


@dataclass(frozen=True)
class Profile:
    name: str = "default"
    controller: ControllerConfig = ControllerConfig()


def _profile_path(name: str) -> Path:
    return profiles_dir() / f"{name}.json"


def load_or_create_profile(name: str = "default") -> Profile:
    p = _profile_path(name)
    if not p.exists():
        prof = Profile(name=name)
        save_profile(prof)
        return prof

    raw = json.loads(p.read_text(encoding="utf-8"))
    ctrl_raw: dict[str, Any] = raw.get("controller") if isinstance(raw, dict) else {}
    default_cfg = ControllerConfig()
    ctrl = ControllerConfig(
        min_move_steps=int(ctrl_raw.get("min_move_steps", default_cfg.min_move_steps)),
        max_move_steps=int(ctrl_raw.get("max_move_steps", default_cfg.max_move_steps)),
        jitter_px=int(ctrl_raw.get("jitter_px", default_cfg.jitter_px)),
    )
    return Profile(name=str(raw.get("name") or name), controller=ctrl)


def save_profile(profile: Profile) -> None:
    p = _profile_path(profile.name)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {"name": profile.name, "controller": asdict(profile.controller)}
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")

