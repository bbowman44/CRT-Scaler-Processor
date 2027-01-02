import tkinter as tk
from tkinter import ttk

import win32con

from hotkey import GlobalHotkey, KeyCombination
from settings import load_hotkey, save_hotkey
from ui.theme import BODY_FONT, PANEL_PADDING, WIDGET_SPACING

CHECK_INTERVAL_MS = 50

# How tkinter reports held keys, and what Windows calls them.
TK_MODIFIERS = {
    0x0004: win32con.MOD_CONTROL,
    0x20000: win32con.MOD_ALT,
    0x0001: win32con.MOD_SHIFT,
}


class HotkeyRow:
    def __init__(self, setting_name, hotkey, on_pressed):
        self.setting_name = setting_name
        self.hotkey = hotkey
        self.on_pressed = on_pressed
        self.name = tk.StringVar(value=hotkey.combination)
        self.field = tk.StringVar(value=hotkey.combination)
        self.change_button = None
        self.profile_name = tk.StringVar()
        self.profile_dropdown = None


class HotkeysPanel(ttk.Frame):
    """Lists the hotkeys, runs their actions, and lets the user change their keys."""

    def __init__(self, parent, status, on_changing):
        super().__init__(parent, style="Hotkeys.TFrame", padding=PANEL_PADDING)
        self.status = status
        self.on_changing = on_changing
        self.rows = []
        self.changing_row = None

        heading_label = ttk.Label(self, text="Hotkeys", style="Heading.Hotkeys.TLabel")
        heading_label.grid(row=0, column=0, sticky="w")

        self.winfo_toplevel().bind("<KeyPress>", self._on_key_pressed)
        self._check_hotkeys()

    def add_hotkey(self, label, setting_name, default, on_pressed):
        row = self._add_row(setting_name, default, on_pressed)
        name_label = ttk.Label(self, text=label, style="Hotkeys.TLabel")
        self._place_above_keys(row, name_label)
        return row

    def add_profile_hotkey(self, setting_name, default, on_pressed, on_profile_picked):
        row = self._add_row(setting_name, default, on_pressed)
        row.profile_dropdown = ttk.Combobox(
            self, textvariable=row.profile_name, state="readonly", font=BODY_FONT
        )
        row.profile_dropdown.bind("<<ComboboxSelected>>", on_profile_picked)
        self._place_above_keys(row, row.profile_dropdown)
        return row

    def _add_row(self, setting_name, default, on_pressed):
        hotkey = GlobalHotkey(load_hotkey(setting_name, default))
        if not hotkey.is_registered:
            self.status.set(f"{hotkey.combination} is already in use")

        row = HotkeyRow(setting_name, hotkey, on_pressed)
        self.rows.append(row)
        self._build_keys(row)
        return row

    def set_enabled(self, is_enabled):
        for row in self.rows:
            row.change_button.configure(state="normal" if is_enabled else "disabled")
            if row.profile_dropdown:
                row.profile_dropdown.configure(state="readonly" if is_enabled else "disabled")

    def _place_above_keys(self, row, widget):
        grid_row = self.rows.index(row) * 2 + 1
        widget.grid(row=grid_row, column=0, columnspan=2, sticky="ew", pady=(WIDGET_SPACING, 4))

    def _build_keys(self, row):
        grid_row = self.rows.index(row) * 2 + 2
        key_combination_label = ttk.Label(
            self,
            textvariable=row.field,
            style="KeyCombination.Hotkeys.TLabel",
            width=18,
        )
        key_combination_label.grid(row=grid_row, column=0, sticky="nsew")

        row.change_button = ttk.Button(
            self, text="Change", command=lambda: self._on_change_clicked(row)
        )
        row.change_button.grid(row=grid_row, column=1, padx=(8, 0))

    def _check_hotkeys(self):
        self.after(CHECK_INTERVAL_MS, self._check_hotkeys)
        for row in self.rows:
            if not row.hotkey.was_pressed():
                continue
            if self.changing_row is None:
                row.on_pressed()
            elif row is self.changing_row:
                # Pressing the hotkey it already has keeps it.
                self._finish_changing()
            else:
                self.status.set(f"{row.hotkey.combination} is already in use")

    def _on_change_clicked(self, row):
        if row is self.changing_row:
            self._finish_changing()
            return
        if self.changing_row:
            self._finish_changing()

        self.changing_row = row
        row.field.set("Press new keys")
        row.change_button.configure(text="Cancel")
        self.on_changing()
        # Otherwise keys like Space would also press the focused button.
        self.focus_set()

    def _finish_changing(self):
        row = self.changing_row
        self.changing_row = None
        row.name.set(row.hotkey.combination)
        row.field.set(row.hotkey.combination)
        row.change_button.configure(text="Change")
        self.status.set("Ready")
        self.on_changing()

    def _on_key_pressed(self, event):
        if self.changing_row is None or event.keysym.endswith(("_L", "_R")):
            return
        if event.keysym == "Escape":
            self._finish_changing()
            return

        modifiers = sum(
            windows_modifier
            for tk_modifier, windows_modifier in TK_MODIFIERS.items()
            if event.state & tk_modifier
        )
        combination = KeyCombination(modifiers, event.keycode)
        if combination.is_allowed:
            self._change_keys(self.changing_row, combination)
        else:
            self.status.set("Use Ctrl or Alt with another key")

    def _change_keys(self, row, combination):
        new_hotkey = GlobalHotkey(combination)
        if not new_hotkey.is_registered:
            self.status.set(f"{combination} is already in use")
            return
        row.hotkey.stop()
        row.hotkey = new_hotkey
        self._finish_changing()
        try:
            save_hotkey(row.setting_name, combination)
            self.status.set("Hotkey changed")
        except OSError:
            self.status.set("Hotkey changed, but not saved")
