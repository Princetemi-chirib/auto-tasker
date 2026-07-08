# Python desktop automation app (Windows)

## Setup

```powershell
cd "c:\Users\adeni\Downloads\auto tasker\python_app"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
python -m python_app
```

## ChatGPT / OpenAI API
- Open the app, click **Settings**, and set:
  - **OpenAI API key**
  - **Model** (default `gpt-4o-mini`)
  - Optional **Base URL** (for OpenAI-compatible providers)
- Settings are stored locally at `python_app/data/settings.json`.

## Prompt packs (YAML/JSON)

The UI lists files under `python_app/prompts/`. A prompt pack can define an `actions` list:

```yaml
name: my_flow
description: Example flow
actions:
  - type: wait
    seconds: 0.5
  - type: screenshot
    file_name: "before.png"
  - type: moveTo
    x: 600
    y: 420
    duration_s: 0.7
  - type: click
    button: left
  - type: typeText
    text: "hello"
```

Supported action types: `moveTo`, `click`, `typeText`, `wait`, `screenshot`.

## Safety
- **Kill switch**: `F12` stops automation immediately.
- **PyAutoGUI failsafe**: moving the mouse to the **top-left corner** should raise an exception and stop actions.

## Run history / logs
- **App log**: `python_app/data/app.log`
- **Per-run records**: `python_app/data/runs/<run_id>/`
  - `run.json`: metadata
  - `events.jsonl`: replayable action/event stream
  - `screenshots/`: captured images

