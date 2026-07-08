from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class PromptPack:
    name: str
    description: str | None
    data: dict[str, Any]


def load_prompt_pack(path: Path) -> PromptPack:
    raw: dict[str, Any]
    if path.suffix.lower() in {".yml", ".yaml"}:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    elif path.suffix.lower() == ".json":
        raw = json.loads(path.read_text(encoding="utf-8"))
    else:
        raise ValueError(f"Unsupported prompt pack type: {path.suffix}")

    name = str(raw.get("name") or path.stem)
    desc = raw.get("description")
    return PromptPack(name=name, description=desc if isinstance(desc, str) else None, data=raw)

