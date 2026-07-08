from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Optional

from .paths import data_dir


@dataclass(frozen=True)
class LlmSettings:
    api_key: str = ""
    model: str = "gpt-4o-mini"
    base_url: str = ""  # optional; for OpenAI-compatible providers


@dataclass(frozen=True)
class AppSettings:
    llm: LlmSettings = LlmSettings()


def _settings_path() -> Path:
    return data_dir() / "settings.json"


def load_settings() -> AppSettings:
    p = _settings_path()
    if not p.exists():
        s = AppSettings()
        save_settings(s)
        return s

    raw = json.loads(p.read_text(encoding="utf-8"))
    llm_raw: dict[str, Any] = raw.get("llm") if isinstance(raw, dict) else {}
    llm = LlmSettings(
        api_key=str(llm_raw.get("api_key", "")) if llm_raw.get("api_key") is not None else "",
        model=str(llm_raw.get("model", "gpt-4o-mini")) if llm_raw.get("model") is not None else "gpt-4o-mini",
        base_url=str(llm_raw.get("base_url", "")) if llm_raw.get("base_url") is not None else "",
    )
    return AppSettings(llm=llm)


def save_settings(settings: AppSettings) -> None:
    p = _settings_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")

