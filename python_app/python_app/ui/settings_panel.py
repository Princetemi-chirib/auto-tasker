from __future__ import annotations

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..core.llm import LlmClient
from ..core.settings import AppSettings, LlmSettings, load_settings, save_settings


class SettingsPanel(QWidget):
    def __init__(self, on_log) -> None:
        super().__init__()
        self._on_log = on_log
        self._settings = load_settings()

        self.api_key = QLineEdit(self)
        self.api_key.setEchoMode(QLineEdit.Password)
        self.api_key.setPlaceholderText("sk-... (stored locally in python_app/data/settings.json)")

        self.model = QLineEdit(self)
        self.model.setPlaceholderText("e.g. gpt-4o-mini")

        self.base_url = QLineEdit(self)
        self.base_url.setPlaceholderText("Optional (leave empty for OpenAI)")

        self.btn_save = QPushButton("Save", self)
        self.btn_test = QPushButton("Test API", self)

        form = QFormLayout()
        form.addRow("OpenAI API key", self.api_key)
        form.addRow("Model", self.model)
        form.addRow("Base URL", self.base_url)

        box = QGroupBox("LLM Settings (OpenAI / ChatGPT API)", self)
        box.setLayout(form)

        buttons = QHBoxLayout()
        buttons.addWidget(self.btn_save)
        buttons.addWidget(self.btn_test)
        buttons.addStretch(1)

        help_text = QLabel(
            "Kill switch: F12. Do not share your API key.\n"
            "These settings are saved locally and used by the planner/agent layer.",
            self,
        )
        help_text.setTextInteractionFlags(Qt.TextSelectableByMouse)

        layout = QVBoxLayout()
        layout.addWidget(box)
        layout.addLayout(buttons)
        layout.addWidget(help_text)
        layout.addStretch(1)
        self.setLayout(layout)

        self.btn_save.clicked.connect(self._on_save)
        self.btn_test.clicked.connect(self._on_test)

        self._load_into_fields()

    def _load_into_fields(self) -> None:
        llm = self._settings.llm
        self.api_key.setText(llm.api_key)
        self.model.setText(llm.model)
        self.base_url.setText(llm.base_url)

    def _read_from_fields(self) -> LlmSettings:
        return LlmSettings(
            api_key=self.api_key.text().strip(),
            model=self.model.text().strip() or "gpt-4o-mini",
            base_url=self.base_url.text().strip(),
        )

    @Slot()
    def _on_save(self) -> None:
        llm = self._read_from_fields()
        self._settings = AppSettings(llm=llm)
        save_settings(self._settings)
        self._on_log("Settings saved.")

    @Slot()
    def _on_test(self) -> None:
        llm = self._read_from_fields()
        if not llm.api_key:
            self._on_log("No API key set.")
            return
        try:
            out = LlmClient(llm).test().strip()
            self._on_log(f"LLM test response: {out!r}")
        except Exception as e:  # noqa: BLE001
            self._on_log(f"LLM test failed: {e!r}")

