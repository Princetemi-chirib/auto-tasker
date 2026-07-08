from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Callable, Optional

from pynput import keyboard


@dataclass(frozen=True)
class HotkeyConfig:
    kill_key: keyboard.Key | keyboard.KeyCode = keyboard.Key.f12


class HotkeyListener:
    """
    Global hotkey listener.
    Default: F12 is an immediate kill switch.
    """

    def __init__(self, on_kill: Callable[[], None], on_log: Callable[[str], None], config: HotkeyConfig | None = None):
        self._on_kill = on_kill
        self._on_log = on_log
        self._cfg = config or HotkeyConfig()
        self._listener: Optional[keyboard.Listener] = None
        self._lock = threading.Lock()

    def start(self) -> None:
        with self._lock:
            if self._listener is not None:
                return

            def on_press(key):
                try:
                    if key == self._cfg.kill_key:
                        self._on_log("Kill switch pressed (F12). Stopping.")
                        self._on_kill()
                except Exception as e:  # noqa: BLE001
                    self._on_log(f"Hotkey error: {e!r}")

            self._listener = keyboard.Listener(on_press=on_press)
            self._listener.daemon = True
            self._listener.start()
            self._on_log("Hotkeys active: F12 = kill switch.")

    def stop(self) -> None:
        with self._lock:
            if self._listener is None:
                return
            try:
                self._listener.stop()
            finally:
                self._listener = None

