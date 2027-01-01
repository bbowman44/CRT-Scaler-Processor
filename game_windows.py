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


@dataclass
class GameWindow:
    handle: int
    exe_name: str
    title: str

    def __str__(self):
        return f"{self.exe_name} - {self.title}"


def find_game_windows():
    handles = []
    win32gui.EnumWindows(lambda handle, _: handles.append(handle), None)

    windows = [_read_window(handle) for handle in handles if _could_be_game(handle)]
    return sorted(windows, key=lambda window: window.exe_name.lower())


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
        return "Unknown exe"


if __name__ == "__main__":
    for window in find_game_windows():
        print(window)
