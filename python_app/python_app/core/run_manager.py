from __future__ import annotations

import threading
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Callable, Optional

from .action_queue import ActionQueue
from .actions import Action, Screenshot
from .controller import InputController
from .history import RunRecord, append_jsonl, write_run_record
from .paths import runs_dir
from .perception import ScreenPerception
from .planner import plan_actions
from .profile import load_or_create_profile
from .prompts import load_prompt_pack


class RunManager:
    def __init__(self, on_log: Callable[[str], None]) -> None:
        self._on_log = on_log
        self._queue = ActionQueue(on_log=on_log)
        self._profile = load_or_create_profile("default")
        self._controller = InputController(on_log=on_log, config=self._profile.controller)
        self._perception = ScreenPerception()

        self._queue.set_executor(self._execute_action)
        self._active_run_id: Optional[str] = None

    @property
    def queue(self) -> ActionQueue:
        return self._queue

    def capture_screenshot_now(self, file_name: str = "manual.png") -> Path:
        """
        Capture a screenshot immediately (for UI preview / debugging).
        If a run is active, store it under that run folder; otherwise store under `data/runs/manual/`.
        """
        run_id = self._active_run_id or "manual"
        out_path = runs_dir() / run_id / "screenshots" / file_name
        res = self._perception.screenshot_primary(out_path)
        self._on_log(f"Screenshot saved: {res.path} ({res.width}x{res.height})")
        return res.path

    def is_running(self) -> bool:
        return self._active_run_id is not None and not self._queue.stop_event.is_set()

    def start_run(self, prompt_path: Path) -> str:
        run_id = uuid.uuid4().hex[:12]
        self._active_run_id = run_id

        pack = load_prompt_pack(prompt_path)
        planned = plan_actions(pack)

        run_folder = runs_dir() / run_id
        record = RunRecord(
            run_id=run_id,
            started_at=time.strftime("%Y-%m-%dT%H:%M:%S"),
            prompt_path=str(prompt_path),
            prompt_name=pack.name,
        )
        write_run_record(run_folder / "run.json", record)
        append_jsonl(run_folder / "events.jsonl", {"t": "run_started", **asdict(record)})

        self._on_log(f"Run {run_id} started. Actions planned: {len(planned.actions)}")

        for a in planned.actions:
            self._queue.enqueue(a)

        self._queue.start()
        return run_id

    def stop(self) -> None:
        if self._active_run_id:
            append_jsonl(runs_dir() / self._active_run_id / "events.jsonl", {"t": "stop_requested"})
        self._queue.stop()
        self._active_run_id = None

    def _execute_action(self, action: Action, stop_event) -> None:
        if self._active_run_id:
            append_jsonl(
                runs_dir() / self._active_run_id / "events.jsonl",
                {"t": "action", "action": action.__class__.__name__, "data": getattr(action, "__dict__", {})},
            )

        if isinstance(action, Screenshot):
            if not self._active_run_id:
                return
            out_path = runs_dir() / self._active_run_id / "screenshots" / action.file_name
            res = self._perception.screenshot_primary(out_path)
            self._on_log(f"Screenshot saved: {res.path} ({res.width}x{res.height})")
            return

        # Default: input control.
        self._controller.execute(action, stop_event)

