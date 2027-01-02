import json
from pathlib import Path

from displays import DisplayMode
from hotkey import DEFAULT_HOTKEY, KeyCombination

SETTINGS_PATH = Path(__file__).parent / "settings.json"


def load_hotkey():
    try:
        saved = _read_settings()["hotkey"]
        hotkey = KeyCombination(saved["modifiers"], saved["key"])
        return hotkey if hotkey.is_allowed else DEFAULT_HOTKEY
    except (KeyError, TypeError):
        return DEFAULT_HOTKEY


def save_hotkey(hotkey):
    _save_setting("hotkey", {"modifiers": hotkey.modifiers, "key": hotkey.key})


def load_last_display():
    try:
        saved = _read_settings()["last_display"]
        mode = DisplayMode(saved["width"], saved["height"], saved["refresh_rate"])
        return saved["monitor_code"], mode
    except (KeyError, TypeError):
        return None, None


def save_last_display(monitor_code, mode):
    last_display = {
        "monitor_code": monitor_code,
        "width": mode.width,
        "height": mode.height,
        "refresh_rate": mode.refresh_rate,
    }
    _save_setting("last_display", last_display)


def _read_settings():
    try:
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        # Nothing is saved yet, or the file was damaged.
        return {}
    return settings if isinstance(settings, dict) else {}


def _save_setting(name, value):
    # Read first, so saving one setting keeps the others.
    settings = _read_settings()
    settings[name] = value
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")
