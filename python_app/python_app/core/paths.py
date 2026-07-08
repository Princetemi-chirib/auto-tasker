from __future__ import annotations

from pathlib import Path


def app_root() -> Path:
    # python_app/python_app/core/paths.py -> python_app/
    return Path(__file__).resolve().parents[2]


def data_dir() -> Path:
    d = app_root() / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d


def runs_dir() -> Path:
    d = data_dir() / "runs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def profiles_dir() -> Path:
    d = data_dir() / "profiles"
    d.mkdir(parents=True, exist_ok=True)
    return d


def prompts_dir() -> Path:
    d = app_root() / "prompts"
    d.mkdir(parents=True, exist_ok=True)
    return d

