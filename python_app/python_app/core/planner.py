from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from .actions import Action, Click, MoveTo, TypeText, Wait, Screenshot
from .prompts import PromptPack


@dataclass(frozen=True)
class PlanResult:
    actions: list[Action]


def plan_actions(pack: PromptPack) -> PlanResult:
    """
    Minimal “prompt pack -> actions” translator.

    Format (YAML/JSON):
      actions:
        - type: moveTo
          x: 100
          y: 200
          duration_s: 0.6
        - type: click
          button: left
        - type: typeText
          text: "hello"
        - type: wait
          seconds: 0.5
        - type: screenshot
          file_name: "after.png"

    If no actions are present, we return an empty plan (UI still runs).
    """
    raw_actions = pack.data.get("actions", [])
    if not isinstance(raw_actions, list):
        raw_actions = []

    actions: list[Action] = []
    for item in raw_actions:
        if not isinstance(item, dict):
            continue
        t = str(item.get("type") or "").strip()
        if t == "moveTo":
            actions.append(
                MoveTo(
                    x=int(item.get("x", 0)),
                    y=int(item.get("y", 0)),
                    duration_s=float(item.get("duration_s", 0.4)),
                )
            )
        elif t == "click":
            actions.append(
                Click(
                    button=str(item.get("button", "left")),
                    clicks=int(item.get("clicks", 1)),
                    interval_s=float(item.get("interval_s", 0.05)),
                )
            )
        elif t == "typeText":
            actions.append(
                TypeText(
                    text=str(item.get("text", "")),
                    min_delay_s=float(item.get("min_delay_s", 0.03)),
                    max_delay_s=float(item.get("max_delay_s", 0.12)),
                )
            )
        elif t == "wait":
            actions.append(Wait(seconds=float(item.get("seconds", 0.1))))
        elif t == "screenshot":
            actions.append(Screenshot(file_name=str(item.get("file_name", "shot.png"))))

    return PlanResult(actions=actions)

