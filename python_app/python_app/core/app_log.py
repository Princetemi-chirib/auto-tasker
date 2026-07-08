from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .paths import data_dir


def _ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%fZ")


@dataclass(frozen=True)
class AppLog:
    path: Path

    def write_line(self, msg: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"[{_ts()}] {msg}\n")


def default_app_log() -> AppLog:
    return AppLog(path=data_dir() / "app.log")

