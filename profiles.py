from dataclasses import dataclass

from displays import DisplayMode


@dataclass(frozen=True)
class Profile:
    monitor_code: str
    mode: DisplayMode
    exe_name: str | None  # None means the profile works with any game.

    def matches(self, monitor_code, mode, exe_name):
        is_same_display = (self.monitor_code, self.mode) == (monitor_code, mode)
        return is_same_display and self.exe_name in (None, exe_name)
