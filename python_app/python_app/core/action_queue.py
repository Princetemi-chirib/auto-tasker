from __future__ import annotations

import queue
import threading
from dataclasses import dataclass
from typing import Callable, Optional

from .actions import Action


@dataclass(frozen=True)
class QueueStats:
    queued: int
    running: bool


class ActionQueue:
    """
    Single-worker, interruptible action queue.
    - Call `stop()` to cancel immediately (actions should check stop_event).
    - Call `enqueue()` to schedule actions in order.
    """

    def __init__(self, on_log: Callable[[str], None]) -> None:
        self._on_log = on_log
        self._q: queue.Queue[Action] = queue.Queue()
        self._stop_event = threading.Event()
        self._worker: Optional[threading.Thread] = None
        self._running_lock = threading.Lock()
        self._running = False

        # Set by owner (RunManager) to execute actions.
        self._executor: Optional[Callable[[Action, threading.Event], None]] = None

    def set_executor(self, executor: Callable[[Action, threading.Event], None]) -> None:
        self._executor = executor

    def enqueue(self, action: Action) -> None:
        self._q.put(action)

    def start(self) -> None:
        if self._worker and self._worker.is_alive():
            return
        self._stop_event.clear()
        self._worker = threading.Thread(target=self._run, name="ActionQueueWorker", daemon=True)
        self._worker.start()

    def stop(self) -> None:
        self._stop_event.set()
        # Drain queue so stop feels immediate.
        try:
            while True:
                self._q.get_nowait()
        except queue.Empty:
            pass

    def stats(self) -> QueueStats:
        with self._running_lock:
            running = self._running
        return QueueStats(queued=self._q.qsize(), running=running)

    @property
    def stop_event(self) -> threading.Event:
        return self._stop_event

    def _run(self) -> None:
        if not self._executor:
            self._on_log("ActionQueue: no executor set; nothing will run.")
            return

        with self._running_lock:
            self._running = True
        try:
            while not self._stop_event.is_set():
                try:
                    action = self._q.get(timeout=0.1)
                except queue.Empty:
                    continue
                if self._stop_event.is_set():
                    break
                try:
                    self._executor(action, self._stop_event)
                except Exception as e:  # noqa: BLE001
                    self._on_log(f"Action failed: {e!r}")
                    self._stop_event.set()
                    break
        finally:
            with self._running_lock:
                self._running = False

