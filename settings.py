import json
from pathlib import Path

from hotkey import DEFAULT_HOTKEY, KeyCombination

SETTINGS_PATH = Path(__file__).parent / "settings.json"


def load_hotkey():
    try:
        saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))["hotkey"]
        hotkey = KeyCombination(saved["modifiers"], saved["key"])
        return hotkey if hotkey.is_allowed else DEFAULT_HOTKEY
    except (OSError, ValueError, KeyError, TypeError):
        # Nothing is saved yet, or the file was damaged.
        return DEFAULT_HOTKEY


def save_hotkey(hotkey):
    settings = {"hotkey": {"modifiers": hotkey.modifiers, "key": hotkey.key}}
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")
