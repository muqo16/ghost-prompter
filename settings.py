"""
Persistent user settings for GhostPrompter.

Stored as JSON in %APPDATA%\\GhostPrompter\\settings.json so they survive
restarts and project updates. Unknown or corrupt files fall back to defaults.
"""

import json
import os
import sys

DEFAULTS = {
    "theme": "Cyan",                 # preset name, or "Custom" when custom_color is set
    "custom_color": None,            # "#RRGGBB" used when theme == "Custom"
    "font_family": "Segoe UI",
    "font_size": 32,
    "line_spacing": 1.45,
    "side_margin": 30,
    "speed": 6,                      # manual speed slider value (0.5 px per step)
    "opacity": 15,                   # background opacity percent
    "mirror": False,
    "click_through_hotkey": "F8",    # portable key string, e.g. "F8" or "Ctrl+Alt+K"
    "last_script": "",
    "window_geometry": None,         # [x, y, w, h]
    "first_run_done": False,
}


def settings_path() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    folder = os.path.join(base, "GhostPrompter")
    return os.path.join(folder, "settings.json")


def load() -> dict:
    data = dict(DEFAULTS)
    try:
        with open(settings_path(), "r", encoding="utf-8") as f:
            stored = json.load(f)
        if isinstance(stored, dict):
            for key in DEFAULTS:
                if key in stored:
                    data[key] = stored[key]
    except (OSError, ValueError):
        pass
    return data


def save(data: dict) -> None:
    path = settings_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        clean = {k: data.get(k, DEFAULTS[k]) for k in DEFAULTS}
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(clean, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except OSError as e:
        print(f"[Settings] Could not save settings: {e}", file=sys.stderr)
