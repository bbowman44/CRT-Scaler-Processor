import ctypes
import os
from dataclasses import dataclass
from pathlib import Path

import pywintypes
import win32api
import win32con
import win32gui
import win32process

# Windows constants that pywin32 does not include.
DWMWA_CLOAKED = 14
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

UNKNOWN_EXE = "Unknown exe"
BORDER_STYLES = win32con.WS_CAPTION | win32con.WS_THICKFRAME


@dataclass
class GameWindow:
    handle: int
    exe_name: str
    title: str

    def __str__(self):
        return f"{self.exe_name} - {self.title}"


@dataclass
class OriginalWindow:
    handle: int
    style: int
    x: int
    y: int
    width: int
    height: int
    was_maximized: bool


class GameWindowError(Exception):
    pass


def find_game_windows():
    handles = []
    win32gui.EnumWindows(lambda handle, _: handles.append(handle), None)

    windows = []
    for handle in handles:
        try:
            if _could_be_game(handle):
                windows.append(_read_window(handle))
        except pywintypes.error:
            # The window closed while the list was being read.
            continue
    return sorted(windows, key=lambda window: window.exe_name.lower())


def is_open(handle):
    return bool(win32gui.IsWindow(handle))


def prepare_window(handle):
    if not is_open(handle):
        raise GameWindowError("The game is closed")
    try:
        if win32gui.IsIconic(handle):
            raise GameWindowError("The game is minimized")
        if _is_fullscreen_or_borderless(handle):
            raise GameWindowError("Set the game to windowed mode")

        was_maximized = _is_maximized(handle)
        if was_maximized:
            # Un-maximize first, so the saved size is the window's normal one.
            win32gui.ShowWindow(handle, win32con.SW_RESTORE)
        return _read_original_window(handle, was_maximized)
    except pywintypes.error:
        raise GameWindowError("Could not read the game window")


def move_borderless(original, x, y, width, height):
    # WS_POPUP marks a window as having no border, so Windows stops allowing for one.
    borderless_style = original.style & ~BORDER_STYLES | win32con.WS_POPUP
    try:
        _apply_style_and_area(original.handle, borderless_style, x, y, width, height)
    except pywintypes.error:
        raise GameWindowError("Windows could not move the game")


def ensure_fills_area(handle, x, y, width, height):
    target = (x, y, x + width, y + height)
    try:
        if win32gui.GetWindowRect(handle) != target:
            _set_area(handle, x, y, width, height)
        return win32gui.GetWindowRect(handle) == target
    except pywintypes.error:
        return False


def restore_window(original):
    if not is_open(original.handle):
        return
    try:
        if win32gui.IsIconic(original.handle):
            # A minimized window ignores the size and position it is given.
            win32gui.ShowWindow(original.handle, win32con.SW_RESTORE)
        _apply_style_and_area(
            original.handle,
            original.style,
            original.x,
            original.y,
            original.width,
            original.height,
        )
        if original.was_maximized:
            win32gui.ShowWindow(original.handle, win32con.SW_MAXIMIZE)
    except pywintypes.error:
        raise GameWindowError("Could not restore the game window")


def _is_fullscreen_or_borderless(handle):
    style = win32gui.GetWindowLong(handle, win32con.GWL_STYLE)
    has_title_bar = style & win32con.WS_CAPTION == win32con.WS_CAPTION

    monitor = win32api.MonitorFromWindow(handle, win32con.MONITOR_DEFAULTTONEAREST)
    fills_monitor = win32gui.GetWindowRect(handle) == win32api.GetMonitorInfo(monitor)["Monitor"]

    # Some fullscreen games keep the title bar style, so check the size as well.
    return not has_title_bar or fills_monitor


def _is_maximized(handle):
    _, show_state, *_ = win32gui.GetWindowPlacement(handle)
    return show_state == win32con.SW_SHOWMAXIMIZED


def _read_original_window(handle, was_maximized):
    left, top, right, bottom = win32gui.GetWindowRect(handle)
    return OriginalWindow(
        handle=handle,
        style=win32gui.GetWindowLong(handle, win32con.GWL_STYLE),
        x=left,
        y=top,
        width=right - left,
        height=bottom - top,
        was_maximized=was_maximized,
    )


def _apply_style_and_area(handle, style, x, y, width, height):
    win32gui.SetWindowLong(handle, win32con.GWL_STYLE, style)
    _set_area(handle, x, y, width, height)


def _set_area(handle, x, y, width, height):
    # Without SWP_FRAMECHANGED, Windows keeps drawing the old border.
    # Without SWP_NOSENDCHANGING, games with a fixed window size can refuse the new one.
    flags = win32con.SWP_FRAMECHANGED | win32con.SWP_NOSENDCHANGING
    win32gui.SetWindowPos(handle, win32con.HWND_TOP, x, y, width, height, flags)


def _could_be_game(handle):
    return (
        win32gui.IsWindowVisible(handle)
        and win32gui.GetWindowText(handle) != ""
        and not _is_cloaked(handle)
        and not _is_popup_or_tool(handle)
        and _get_process_id(handle) != os.getpid()
    )


def _is_cloaked(handle):
    # Windows keeps some suspended apps "visible" but hides them by cloaking them.
    cloaked = ctypes.c_int()
    ctypes.windll.dwmapi.DwmGetWindowAttribute(
        handle, DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked)
    )
    return cloaked.value != 0


def _is_popup_or_tool(handle):
    has_owner = win32gui.GetWindow(handle, win32con.GW_OWNER) != 0
    extended_style = win32gui.GetWindowLong(handle, win32con.GWL_EXSTYLE)
    return has_owner or bool(extended_style & win32con.WS_EX_TOOLWINDOW)


def _read_window(handle):
    return GameWindow(
        handle=handle,
        exe_name=_read_exe_name(_get_process_id(handle)),
        title=win32gui.GetWindowText(handle),
    )


def _get_process_id(handle):
    _, process_id = win32process.GetWindowThreadProcessId(handle)
    return process_id


def _read_exe_name(process_id):
    try:
        process = win32api.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, process_id)
        return Path(win32process.GetModuleFileNameEx(process, 0)).name
    except pywintypes.error:
        # Windows can refuse this for protected programs or ones run as administrator.
        return UNKNOWN_EXE


if __name__ == "__main__":
    for window in find_game_windows():
        print(window)
