from dataclasses import dataclass
from itertools import count

import pywintypes
import win32api
import win32con


@dataclass(frozen=True)
class DisplayMode:
    width: int
    height: int
    refresh_rate: int

    def __str__(self):
        return f"{self.width} x {self.height} @ {self.refresh_rate} Hz"

    @property
    def short_name(self):
        return f"{self.height}p @ {self.refresh_rate} Hz"


@dataclass
class Display:
    device_name: str
    monitor_code: str
    x: int
    y: int
    current_mode: DisplayMode
    available_modes: list[DisplayMode]

    def __str__(self):
        return f"{self.short_name} - {self.current_mode}"

    @property
    def short_name(self):
        number = self.device_name.removeprefix(r"\\.\DISPLAY")
        return f"Display {number}"


class DisplayModeError(Exception):
    pass


def find_active_displays():
    return [
        _read_display(device.DeviceName)
        for device in _list_devices()
        if device.StateFlags & win32con.DISPLAY_DEVICE_ATTACHED_TO_DESKTOP
    ]


def switch_mode(device_name, mode):
    settings = _read_settings(device_name, win32con.ENUM_CURRENT_SETTINGS)
    # Every switch makes the CRT turn its picture off and on, so skip needless ones.
    if _to_display_mode(settings) == mode:
        return

    settings.PelsWidth = mode.width
    settings.PelsHeight = mode.height
    settings.DisplayFrequency = mode.refresh_rate
    settings.Fields = (
        win32con.DM_PELSWIDTH | win32con.DM_PELSHEIGHT | win32con.DM_DISPLAYFREQUENCY
    )

    error_message = f"Windows rejected {mode}"
    _change_settings(device_name, settings, win32con.CDS_TEST, error_message)
    # Despite its name, CDS_FULLSCREEN means "temporary": the saved default is kept.
    _change_settings(device_name, settings, win32con.CDS_FULLSCREEN, error_message)


def restore_default_mode(device_name):
    current = _read_settings(device_name, win32con.ENUM_CURRENT_SETTINGS)
    default = _read_settings(device_name, win32con.ENUM_REGISTRY_SETTINGS)
    if _to_display_mode(current) == _to_display_mode(default):
        return

    # Passing no settings tells Windows to go back to its saved default.
    _change_settings(device_name, None, 0, "Could not restore the CRT")


def read_screen_area(device_name):
    settings = _read_settings(device_name, win32con.ENUM_CURRENT_SETTINGS)
    return settings.Position_x, settings.Position_y, settings.PelsWidth, settings.PelsHeight


def _read_settings(device_name, which_settings):
    try:
        return win32api.EnumDisplaySettings(device_name, which_settings)
    except pywintypes.error:
        # Unplugging a display or restarting the graphics driver can change its name.
        raise DisplayModeError("CRT not found, restart the app")


def _change_settings(device_name, settings, flags, error_message):
    result = win32api.ChangeDisplaySettingsEx(device_name, settings, flags)
    if result != win32con.DISP_CHANGE_SUCCESSFUL:
        raise DisplayModeError(error_message)


def _list_devices():
    for index in count():
        try:
            yield win32api.EnumDisplayDevices(None, index)
        except pywintypes.error:
            # Windows signals the end of the list with an error.
            return


def _read_display(device_name):
    settings = _read_settings(device_name, win32con.ENUM_CURRENT_SETTINGS)
    return Display(
        device_name=device_name,
        monitor_code=_read_monitor_code(device_name),
        x=settings.Position_x,
        y=settings.Position_y,
        current_mode=_to_display_mode(settings),
        available_modes=_read_available_modes(device_name),
    )


def _read_monitor_code(device_name):
    # DeviceID looks like MONITOR\ITEF966\{...}\0005. Only the second part stays
    # the same when Windows renumbers the displays.
    monitor = win32api.EnumDisplayDevices(device_name, 0)
    return monitor.DeviceID.split("\\")[1]


def _read_available_modes(device_name):
    # Windows repeats a mode for each color depth and scaling option.
    modes = set()
    for index in count():
        try:
            settings = win32api.EnumDisplaySettings(device_name, index)
        except pywintypes.error:
            break
        modes.add(_to_display_mode(settings))
    return sorted(modes, key=lambda mode: (mode.width, mode.height, mode.refresh_rate))


def _to_display_mode(settings):
    return DisplayMode(settings.PelsWidth, settings.PelsHeight, settings.DisplayFrequency)


#debugging information if needing to diagnose display code
if __name__ == "__main__":
    for display in find_active_displays():
        print(display)
        print(f"  Monitor code: {display.monitor_code}")
        print(f"  Position: {display.x}, {display.y}")
        print(f"  Available modes: {len(display.available_modes)}")
