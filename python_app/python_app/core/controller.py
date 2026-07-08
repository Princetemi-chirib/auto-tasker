from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Callable

import pyautogui

from .actions import Action, Click, MoveTo, Screenshot, TypeText, Wait


@dataclass(frozen=True)
class ControllerConfig:
    min_move_steps: int = 18
    max_move_steps: int = 42
    jitter_px: int = 2


class InputController:
    def __init__(self, on_log: Callable[[str], None], config: ControllerConfig | None = None) -> None:
        self._on_log = on_log
        self._cfg = config or ControllerConfig()

        # Safety: moving cursor to top-left triggers fail-safe exception.
        pyautogui.FAILSAFE = True
        # Global pause between calls (small; we control timing explicitly).
        pyautogui.PAUSE = 0.0

    def execute(self, action: Action, stop_event) -> None:
        if stop_event.is_set():
            return

        if isinstance(action, MoveTo):
            self._move_human(action.x, action.y, action.duration_s, stop_event)
            return
        if isinstance(action, Click):
            self._click(action, stop_event)
            return
        if isinstance(action, TypeText):
            self._type(action, stop_event)
            return
        if isinstance(action, Wait):
            self._wait(action.seconds, stop_event)
            return
        if isinstance(action, Screenshot):
            # Placeholder: perception module will handle this; controller just logs.
            self._on_log(f"Screenshot requested: {action.file_name} (handled by perception).")
            return

        raise TypeError(f"Unknown action: {action!r}")

    def _move_human(self, x: int, y: int, duration_s: float, stop_event) -> None:
        start_x, start_y = pyautogui.position()
        dx = x - start_x
        dy = y - start_y

        steps = random.randint(self._cfg.min_move_steps, self._cfg.max_move_steps)
        if steps <= 0:
            pyautogui.moveTo(x, y)
            return

        total = max(duration_s, 0.02)
        per = total / steps

        # Slight target jitter so repeated runs aren’t pixel-identical.
        tx = x + random.randint(-self._cfg.jitter_px, self._cfg.jitter_px)
        ty = y + random.randint(-self._cfg.jitter_px, self._cfg.jitter_px)

        for i in range(1, steps + 1):
            if stop_event.is_set():
                return
            t = i / steps
            # Smoothstep easing
            t2 = t * t * (3 - 2 * t)
            cx = int(start_x + dx * t2 + random.uniform(-0.35, 0.35))
            cy = int(start_y + dy * t2 + random.uniform(-0.35, 0.35))
            pyautogui.moveTo(cx, cy)
            time.sleep(per)

        if not stop_event.is_set():
            pyautogui.moveTo(tx, ty)

    def _click(self, action: Click, stop_event) -> None:
        if stop_event.is_set():
            return
        pyautogui.click(button=action.button, clicks=action.clicks, interval=action.interval_s)

    def _type(self, action: TypeText, stop_event) -> None:
        for ch in action.text:
            if stop_event.is_set():
                return
            pyautogui.typewrite(ch)
            time.sleep(random.uniform(action.min_delay_s, action.max_delay_s))

    def _wait(self, seconds: float, stop_event) -> None:
        end = time.time() + max(0.0, seconds)
        while time.time() < end:
            if stop_event.is_set():
                return
            time.sleep(0.02)

