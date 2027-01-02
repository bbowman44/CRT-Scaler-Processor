import threading
from dataclasses import dataclass
from string import ascii_uppercase, digits

import pywintypes
import win32api
import win32con
import win32gui

HOTKEY_ID = 1
MOD_NOREPEAT = 0x4000  # Holding the keys down counts as one press. Missing from win32con.

MODIFIER_NAMES = {
    win32con.MOD_CONTROL: "Ctrl",
    win32con.MOD_ALT: "Alt",
    win32con.MOD_SHIFT: "Shift",
}

LETTERS_AND_NUMBERS = {ord(character): character for character in ascii_uppercase + digits}
# F12 is left out because Windows reserves it for debuggers.
FUNCTION_KEYS = {win32con.VK_F1 + number - 1: f"F{number}" for number in range(1, 12)}
NAVIGATION_KEYS = {
    win32con.VK_HOME: "Home",
    win32con.VK_END: "End",
    win32con.VK_PRIOR: "Page Up",
    win32con.VK_NEXT: "Page Down",
    win32con.VK_INSERT: "Insert",
    win32con.VK_DELETE: "Delete",
    win32con.VK_LEFT: "Left",
    win32con.VK_RIGHT: "Right",
    win32con.VK_UP: "Up",
    win32con.VK_DOWN: "Down",
}
KEY_NAMES = LETTERS_AND_NUMBERS | FUNCTION_KEYS | NAVIGATION_KEYS


@dataclass(frozen=True)
class KeyCombination:
    modifiers: int
    key: int

    @property
    def is_allowed(self):
        # Without Ctrl or Alt, the hotkey would block normal typing in every program.
        has_ctrl_or_alt = self.modifiers & (win32con.MOD_CONTROL | win32con.MOD_ALT)
        return bool(has_ctrl_or_alt) and self.key in KEY_NAMES

    def __str__(self):
        names = [name for modifier, name in MODIFIER_NAMES.items() if self.modifiers & modifier]
        return " + ".join([*names, KEY_NAMES[self.key]])


DEFAULT_HOTKEY = KeyCombination(win32con.MOD_CONTROL | win32con.MOD_ALT, ord("L"))
DEFAULT_PROFILE_HOTKEYS = [
    KeyCombination(win32con.MOD_CONTROL | win32con.MOD_ALT, ord(number)) for number in "123"
]


class GlobalHotkey:
    """Notices the hotkey even while another program, such as a game, is in front."""

    def __init__(self, combination):
        self.combination = combination
        self.is_registered = False
        self._registration_finished = threading.Event()
        self._pressed = threading.Event()

        # tkinter discards hotkey messages, so they need a thread of their own.
        self._thread = threading.Thread(target=self._listen, daemon=True)
        self._thread.start()
        self._registration_finished.wait()

    def was_pressed(self):
        was_pressed = self._pressed.is_set()
        self._pressed.clear()
        return was_pressed

    def stop(self):
        if self.is_registered:
            win32api.PostThreadMessage(self._thread.native_id, win32con.WM_QUIT, 0, 0)
            self._thread.join()

    def _listen(self):
        modifiers = self.combination.modifiers | MOD_NOREPEAT
        try:
            win32gui.RegisterHotKey(None, HOTKEY_ID, modifiers, self.combination.key)
            self.is_registered = True
        except pywintypes.error:
            # Another program already uses this key combination.
            return
        finally:
            self._registration_finished.set()

        while True:
            _, message = win32gui.GetMessage(None, 0, 0)
            if message[1] == win32con.WM_QUIT:
                break
            if message[1] == win32con.WM_HOTKEY:
                self._pressed.set()
        win32gui.UnregisterHotKey(None, HOTKEY_ID)
