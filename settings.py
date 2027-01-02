import json
from pathlib import Path

from displays import DisplayMode
from hotkey import DEFAULT_PROFILE_HOTKEYS, KeyCombination
from profiles import Profile

SETTINGS_PATH = Path(__file__).parent / "settings.json"


def load_hotkey(setting_name, default):
    try:
        saved = _read_settings()[setting_name]
        hotkey = KeyCombination(saved["modifiers"], saved["key"])
        return hotkey if hotkey.is_allowed else default
    except (KeyError, TypeError):
        return default


def save_hotkey(setting_name, hotkey):
    _save_setting(setting_name, {"modifiers": hotkey.modifiers, "key": hotkey.key})


def load_last_display():
    try:
        return _to_display_choice(_read_settings()["last_display"])
    except (KeyError, TypeError):
        return None, None


def save_last_display(monitor_code, mode):
    _save_setting("last_display", _from_display_choice(monitor_code, mode))


def load_profiles():
    return [profile for profile in _read_profiles("profiles") if profile]


def load_hotkey_profiles():
    """Returns the profile on each hotkey, or None for a hotkey without one."""
    hotkey_count = len(DEFAULT_PROFILE_HOTKEYS)
    profiles = _read_profiles("hotkey_profiles")[:hotkey_count]
    return profiles + [None] * (hotkey_count - len(profiles))


def save_profiles(profiles, hotkey_profiles):
    _save_setting("profiles", [_from_profile(profile) for profile in profiles])
    _save_setting("hotkey_profiles", [_from_profile(profile) for profile in hotkey_profiles])


def _read_profiles(setting_name):
    saved_profiles = _read_settings().get(setting_name)
    if not isinstance(saved_profiles, list):
        return []
    return [_to_profile(saved) for saved in saved_profiles]


def _to_profile(saved):
    try:
        monitor_code, mode = _to_display_choice(saved)
        return Profile(monitor_code, mode, saved["exe_name"])
    except (KeyError, TypeError):
        # A hotkey without a profile, or a damaged profile.
        return None


def _from_profile(profile):
    if profile is None:
        return None
    display_choice = _from_display_choice(profile.monitor_code, profile.mode)
    return {**display_choice, "exe_name": profile.exe_name}


def _to_display_choice(saved):
    mode = DisplayMode(saved["width"], saved["height"], saved["refresh_rate"])
    return saved["monitor_code"], mode


def _from_display_choice(monitor_code, mode):
    return {
        "monitor_code": monitor_code,
        "width": mode.width,
        "height": mode.height,
        "refresh_rate": mode.refresh_rate,
    }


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
