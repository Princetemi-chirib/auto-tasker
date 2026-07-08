from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import mss
from PIL import Image


@dataclass(frozen=True)
class ScreenshotResult:
    path: Path
    width: int
    height: int


class ScreenPerception:
    def __init__(self) -> None:
        self._sct = mss.mss()

    def screenshot_primary(self, out_path: Path) -> ScreenshotResult:
        monitor = self._sct.monitors[1]  # 0 is "all monitors"
        shot = self._sct.grab(monitor)
        img = Image.frombytes("RGB", shot.size, shot.rgb)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path)
        return ScreenshotResult(path=out_path, width=img.width, height=img.height)

