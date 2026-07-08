from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Union


@dataclass(frozen=True)
class MoveTo:
    x: int
    y: int
    duration_s: float = 0.4


@dataclass(frozen=True)
class Click:
    button: Literal["left", "right", "middle"] = "left"
    clicks: int = 1
    interval_s: float = 0.05


@dataclass(frozen=True)
class TypeText:
    text: str
    min_delay_s: float = 0.03
    max_delay_s: float = 0.12


@dataclass(frozen=True)
class Wait:
    seconds: float


@dataclass(frozen=True)
class Screenshot:
    file_name: str


Action = Union[MoveTo, Click, TypeText, Wait, Screenshot]

