from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QObject, Qt, QTimer, Signal, Slot
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..core.hotkeys import HotkeyListener
from ..core.run_manager import RunManager
from ..core.app_log import default_app_log
from .settings_panel import SettingsPanel


@dataclass(frozen=True)
class PromptChoice:
    name: str
    path: Path


class UiLogger(QObject):
    line = Signal(str)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("AutoTasker (Python)")
        self.resize(920, 620)

        self._app_log = default_app_log()
        self._logger = UiLogger()
        self._logger.line.connect(self._append_log)

        root = QWidget(self)
        self.setCentralWidget(root)

        self.status_label = QLabel("Idle", self)
        self.status_label.setTextInteractionFlags(Qt.TextSelectableByMouse)

        self.prompt_combo = QComboBox(self)
        self._prompt_choices = self._load_prompt_choices()
        for c in self._prompt_choices:
            self.prompt_combo.addItem(c.name)
        if not self._prompt_choices:
            self.prompt_combo.addItem("(no prompts found)")
            self.prompt_combo.setEnabled(False)

        self.btn_run = QPushButton("Run", self)
        self.btn_stop = QPushButton("Stop (F12)", self)
        self.btn_stop.setEnabled(False)
        self.btn_screenshot = QPushButton("Screenshot", self)
        self.btn_settings = QPushButton("Settings", self)

        self.log = QTextEdit(self)
        self.log.setReadOnly(True)

        top = QHBoxLayout()
        top.addWidget(QLabel("Prompt:", self))
        top.addWidget(self.prompt_combo, 1)
        top.addSpacing(12)
        top.addWidget(self.btn_run)
        top.addWidget(self.btn_stop)
        top.addWidget(self.btn_screenshot)
        top.addWidget(self.btn_settings)

        self.screenshot_preview = QLabel(self)
        self.screenshot_preview.setMinimumHeight(220)
        self.screenshot_preview.setAlignment(Qt.AlignCenter)
        self.screenshot_preview.setText("Screenshot preview")

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.status_label)
        self._settings_panel = SettingsPanel(on_log=self._log)
        self._settings_panel.setVisible(False)
        layout.addWidget(self._settings_panel)
        layout.addWidget(self.screenshot_preview)
        layout.addWidget(self.log, 1)

        root.setLayout(layout)

        # Runtime systems (need UI widgets ready before they emit logs).
        self._run_manager = RunManager(on_log=self._log)
        self._hotkeys = HotkeyListener(on_kill=self._on_kill_switch, on_log=self._log)
        self._hotkeys.start()

        self.btn_run.clicked.connect(self._on_run_clicked)
        self.btn_stop.clicked.connect(self._on_stop_clicked)
        self.btn_screenshot.clicked.connect(self._on_screenshot_clicked)
        self.btn_settings.clicked.connect(self._on_settings_clicked)

        # Placeholder “heartbeat” so you can see the UI is alive.
        self._tick = QTimer(self)
        self._tick.setInterval(1000)
        self._tick.timeout.connect(self._on_tick)
        self._tick.start()

        self._running = False
        self._log("Ready. Select a prompt and click Run.")
        self._log("Kill switch: F12")

    def _workspace_root(self) -> Path:
        # python_app/python_app/ui/main_window.py -> python_app/
        return Path(__file__).resolve().parents[2]

    def _prompts_dir(self) -> Path:
        return self._workspace_root() / "prompts"

    def _load_prompt_choices(self) -> list[PromptChoice]:
        prompts_dir = self._prompts_dir()
        if not prompts_dir.exists():
            return []
        choices: list[PromptChoice] = []
        for p in sorted(prompts_dir.glob("*.yml")) + sorted(prompts_dir.glob("*.yaml")) + sorted(
            prompts_dir.glob("*.json")
        ):
            choices.append(PromptChoice(name=p.name, path=p))
        return choices

    def _selected_prompt_path(self) -> Optional[Path]:
        if not self._prompt_choices:
            return None
        idx = self.prompt_combo.currentIndex()
        if idx < 0 or idx >= len(self._prompt_choices):
            return None
        return self._prompt_choices[idx].path

    @Slot()
    def _on_run_clicked(self) -> None:
        prompt_path = self._selected_prompt_path()
        if not prompt_path:
            self._log("No prompt selected.")
            return

        self._running = True
        self.btn_run.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.status_label.setText(f"Running: {prompt_path.name}")
        self._log(f"Run started with prompt: {prompt_path}")
        run_id = self._run_manager.start_run(prompt_path)
        self._log(f"Run id: {run_id}")

    @Slot()
    def _on_stop_clicked(self) -> None:
        self._run_manager.stop()
        self._running = False
        self.btn_run.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.status_label.setText("Idle")
        self._log("Stopped.")

    @Slot()
    def _on_screenshot_clicked(self) -> None:
        path = self._run_manager.capture_screenshot_now("preview.png")
        pix = QPixmap(str(path))
        if pix.isNull():
            self.screenshot_preview.setText(f"Failed to load preview: {path}")
            return
        self.screenshot_preview.setPixmap(pix.scaled(self.screenshot_preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    @Slot()
    def _on_settings_clicked(self) -> None:
        now = not self._settings_panel.isVisible()
        self._settings_panel.setVisible(now)
        self.screenshot_preview.setVisible(not now)
        self.log.setVisible(not now)

    def _on_kill_switch(self) -> None:
        # Called from hotkey thread; keep it thread-safe via Qt timer.
        QTimer.singleShot(0, self._on_stop_clicked)

    @Slot()
    def _on_tick(self) -> None:
        # Keep this trivial for now; later this will reflect controller state / queue length.
        if self._running:
            stats = self._run_manager.queue.stats()
            self.status_label.setText(
                f"Running… queued={stats.queued} running={stats.running} (F12 to stop)"
            )

    def _log(self, msg: str) -> None:
        self._logger.line.emit(msg)

    @Slot(str)
    def _append_log(self, msg: str) -> None:
        try:
            self._app_log.write_line(msg)
        except Exception:
            pass
        self.log.append(msg)

