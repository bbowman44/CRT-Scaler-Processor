import ctypes
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from displays import (
    DisplayModeError,
    find_active_displays,
    read_screen_area,
    restore_default_mode,
    switch_mode,
)
from game_windows import (
    UNKNOWN_EXE,
    GameWindowError,
    ensure_fills_area,
    find_game_windows,
    is_open,
    move_borderless,
    prepare_window,
    restore_window,
)
from hotkey import DEFAULT_HOTKEY, DEFAULT_PROFILE_HOTKEYS
from profiles import Profile
from settings import (
    load_hotkey_profiles,
    load_last_display,
    load_profiles,
    save_last_display,
    save_profiles,
)
from ui import placeholders, theme
from ui.hotkeys_panel import HotkeysPanel
from ui.theme import PANEL_PADDING, WIDGET_SPACING

ICON_PATH = Path(__file__).parent.parent / "assets" / "crt.ico"

NOT_SELECTED = "--"
NO_GAME_SELECTED = "Select your game"
NO_PROFILE_SELECTED = "Select a profile"
NO_HOTKEY_PROFILE = "No profile"

SIZE_CHECK_COUNT = 4
SIZE_CHECK_INTERVAL_MS = 500
GAME_OPEN_CHECK_INTERVAL_MS = 1000
HOTKEY_COOLDOWN_SECONDS = 3

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CRT Scaler")
        self._set_icon()
        theme.apply_theme(self)
        self._ignore_scrolling_on_dropdowns()

        self.displays = find_active_displays()
        self.selected_display = None
        self.mode_to_apply = None
        self.game_windows = []
        self.selected_game = None
        self.original_window = None
        self.is_running = False
        self.hotkey_ready_at = 0
        self.profiles = load_profiles()
        self.hotkey_profiles = load_hotkey_profiles()
        self.selected_profile = None
        self._create_variables()

        self._build_header()
        self._add_horizontal_divider()
        self._build_mode_summary()
        self._add_horizontal_divider()
        self._build_setup_and_hotkeys()
        self._add_horizontal_divider()
        self._build_start_stop_bar()

        self._select_last_display()
        self._refresh_game_windows()
        self._show_profiles()
        self._prevent_shrinking_below_content()
        self.protocol("WM_DELETE_WINDOW", self._on_window_closed)

    def _set_icon(self):
        # Without its own ID, Windows can show Python's icon in the taskbar.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CRTScaler")
        self.iconbitmap(default=ICON_PATH)

    def _ignore_scrolling_on_dropdowns(self):
        # Otherwise scrolling over a closed dropdown changes its choice by accident.
        for event in self.bind_class("TCombobox"):
            if "MouseWheel" in event or "TouchpadScroll" in event:
                self.unbind_class("TCombobox", event)

    def _create_variables(self):
        self.selected_monitor = tk.StringVar(value="Select your CRT")
        self.selected_game_window = tk.StringVar(value=NO_GAME_SELECTED)
        self.selected_mode = tk.StringVar(value="Select your CRT first")
        self.selected_profile_name = tk.StringVar(value=NO_PROFILE_SELECTED)
        self.keep_widescreen = tk.BooleanVar(value=False)

        self.status = tk.StringVar(value=placeholders.STATUS)
        self.mode_name = tk.StringVar(value="No CRT selected")
        self.resolution = tk.StringVar(value=NOT_SELECTED)
        self.refresh_rate = tk.StringVar(value=NOT_SELECTED)
        self.frame_cap = tk.StringVar(value=NOT_SELECTED)
        self.aspect_ratio = tk.StringVar(value="4:3")

    def _add_horizontal_divider(self):
        divider = tk.Frame(self, background=theme.BORDER_COLOR, height=theme.DIVIDER_THICKNESS)
        divider.pack(fill="x")

    def _add_vertical_divider(self, parent, column, rowspan=1, padx=0):
        divider = tk.Frame(parent, background=theme.BORDER_COLOR, width=theme.DIVIDER_THICKNESS)
        divider.grid(row=0, column=column, rowspan=rowspan, sticky="ns", padx=padx)

    def _build_header(self):
        header = ttk.Frame(self, padding=(PANEL_PADDING, 16))
        header.pack(fill="x")

        title_label = ttk.Label(header, text="CRT Scaler", style="Title.TLabel")
        title_label.pack(side="left")

        status_label = ttk.Label(header, textvariable=self.status, style="Heading.TLabel")
        status_label.pack(side="right")

    def _build_mode_summary(self):
        summary = ttk.Frame(self, style="Summary.TFrame", padding=(PANEL_PADDING, 18))
        summary.pack(fill="x")

        mode_name_label = ttk.Label(
            summary,
            textvariable=self.mode_name,
            style="SelectedMode.Summary.TLabel",
        )
        mode_name_label.pack(side="left", padx=(0, PANEL_PADDING))

        details = ttk.Frame(summary, style="Summary.TFrame")
        details.pack(side="right")

        self._add_summary_detail(details, 0, "Resolution", self.resolution)
        self._add_summary_detail(details, 1, "Refresh rate", self.refresh_rate)
        self._add_summary_detail(details, 2, "Frame cap", self.frame_cap)
        self._add_summary_detail(details, 3, "Aspect", self.aspect_ratio)

    def _add_summary_detail(self, parent, position, name, value_variable):
        divider_column = position * 2
        text_column = divider_column + 1

        self._add_vertical_divider(parent, divider_column, rowspan=2, padx=WIDGET_SPACING)

        name_label = ttk.Label(parent, text=name, style="Summary.TLabel")
        name_label.grid(row=0, column=text_column, sticky="w")

        value_label = ttk.Label(parent, textvariable=value_variable, style="Value.Summary.TLabel")
        value_label.grid(row=1, column=text_column, sticky="w")

    def _build_setup_and_hotkeys(self):
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        setup_panel = self._create_setup_panel(container)
        setup_panel.grid(row=0, column=0, sticky="nsew")

        self._add_vertical_divider(container, column=1)

        self.hotkeys_panel = HotkeysPanel(container, self.status, self._update_start_button)
        self.hotkeys_panel.grid(row=0, column=2, sticky="nsew")
        self._add_hotkeys()

    def _add_hotkeys(self):
        self.start_stop_hotkey = self.hotkeys_panel.add_hotkey(
            "Start / Stop", "hotkey", DEFAULT_HOTKEY, self._on_start_stop_hotkey
        )
        self.profile_hotkeys = [
            self.hotkeys_panel.add_profile_hotkey(
                f"profile_{index + 1}_hotkey",
                default,
                lambda index=index: self._select_profile(self.hotkey_profiles[index]),
                lambda event, index=index: self._on_hotkey_profile_picked(index),
            )
            for index, default in enumerate(DEFAULT_PROFILE_HOTKEYS)
        ]

    def _create_setup_panel(self, parent):
        panel = ttk.Frame(parent, padding=PANEL_PADDING)
        panel.columnconfigure(1, weight=1)

        self.monitor_dropdown = self._add_dropdown(
            panel, 0, "CRT monitor", self.selected_monitor, self.displays
        )
        self.monitor_dropdown.bind("<<ComboboxSelected>>", self._on_monitor_selected)

        self.game_dropdown = self._add_dropdown(
            panel, 1, "Game window", self.selected_game_window, []
        )
        self.game_dropdown.bind("<<ComboboxSelected>>", self._on_game_selected)

        windowed_hint_label = ttk.Label(panel, text="Set your game to windowed mode first")
        windowed_hint_label.grid(row=2, column=1, sticky="w")

        self.mode_dropdown = self._add_dropdown(panel, 3, "Mode", self.selected_mode, [])
        self.mode_dropdown.configure(state="disabled")
        self.mode_dropdown.bind("<<ComboboxSelected>>", self._on_mode_selected)

        self.refresh_button = ttk.Button(
            panel, text="Refresh", command=self._refresh_game_windows
        )
        self.refresh_button.grid(row=1, column=2, padx=(WIDGET_SPACING, 0))

        widescreen_checkbox = ttk.Checkbutton(
            panel,
            text="Keep 16:9 with black bars",
            variable=self.keep_widescreen,
            command=self._on_widescreen_toggled,
        )
        widescreen_checkbox.grid(row=4, column=1, sticky="w", pady=WIDGET_SPACING)

        self.save_profile_button = ttk.Button(
            panel, text="Save as profile", command=self._on_save_profile_clicked
        )
        self.save_profile_button.grid(row=5, column=1, sticky="w", pady=WIDGET_SPACING)

        self.profile_dropdown = self._add_dropdown(
            panel, 6, "Profile", self.selected_profile_name, []
        )
        self.profile_dropdown.bind("<<ComboboxSelected>>", self._on_profile_selected)

        self.delete_profile_button = ttk.Button(
            panel, text="Delete", command=self._on_delete_profile_clicked
        )
        self.delete_profile_button.grid(
            row=6, column=2, sticky="ew", padx=(WIDGET_SPACING, 0)
        )

        return panel

    def _add_dropdown(self, parent, row, name, selected_variable, options):
        name_label = ttk.Label(parent, text=name)
        name_label.grid(row=row, column=0, sticky="w", padx=(0, PANEL_PADDING))

        dropdown = ttk.Combobox(
            parent,
            textvariable=selected_variable,
            values=options,
            state="readonly",
            font=theme.BODY_FONT,
            width=34,
        )
        dropdown.grid(row=row, column=1, sticky="ew", pady=6)
        return dropdown

    def _build_start_stop_bar(self):
        bar = ttk.Frame(self, padding=(PANEL_PADDING, 18))
        bar.pack(fill="x")

        hotkey_label = ttk.Label(
            bar, textvariable=self.start_stop_hotkey.name, style="Heading.TLabel"
        )
        hotkey_label.pack(side="left")

        reminder_label = ttk.Label(bar, text="starts, or stops and restores")
        reminder_label.pack(side="left", padx=(8, 0))

        self.start_button = ttk.Button(
            bar,
            text="Start",
            style="Start.TButton",
            state="disabled",
            command=self._on_start_clicked,
        )
        self.start_button.pack(side="right")

        self.stop_button = ttk.Button(
            bar,
            text="Stop",
            style="Stop.TButton",
            state="disabled",
            command=self._on_stop_clicked,
        )
        self.stop_button.pack(side="right", padx=WIDGET_SPACING)

    def _on_start_stop_hotkey(self):
        # The cooldown stops accidental double presses from switching the CRT repeatedly.
        if time.monotonic() < self.hotkey_ready_at:
            return
        if self.is_running:
            self._on_stop_clicked()
        else:
            self._start_from_hotkey()
        self.hotkey_ready_at = time.monotonic() + HOTKEY_COOLDOWN_SECONDS

    def _start_from_hotkey(self):
        # The profile's game may have been opened since the list was last read.
        self._refresh_game_windows()
        if self.selected_display and self.selected_game:
            self._on_start_clicked()
        else:
            self.status.set("Choose your CRT and game first")

    def _on_profile_selected(self, event):
        self._select_profile(self.profiles[self.profile_dropdown.current()])

    def _on_hotkey_profile_picked(self, index):
        choices = [None, *self.profiles]
        hotkey_profiles = self.hotkey_profiles.copy()
        hotkey_profiles[index] = choices[self.profile_hotkeys[index].profile_dropdown.current()]
        self._save_profiles(self.profiles, hotkey_profiles, "Hotkey changed")

    def _select_profile(self, profile):
        display = self._find_display(profile.monitor_code) if profile else None

        if self.is_running:
            self.status.set("Press Stop to change profile")
        elif profile is None:
            self.status.set("That hotkey has no profile")
        elif display is None:
            self.status.set("That monitor is not connected")
        elif profile.mode not in display.available_modes:
            self.status.set(f"{profile.mode.short_name} is not available")
        else:
            self._apply_profile(profile, display)
        self._show_profiles()

    def _apply_profile(self, profile, display):
        self.selected_profile = profile
        self._choose_display(display, profile.mode)
        self.status.set("Ready")
        self._save_display_choice()

        if profile.exe_name:
            self.selected_game = None
            self._refresh_game_windows()
            if self.selected_game is None:
                self.status.set(f"{profile.exe_name} is not open")

    def _on_save_profile_clicked(self):
        profile = Profile(
            self.selected_display.monitor_code, self.mode_to_apply, self._read_selected_exe()
        )
        self.selected_profile = profile
        if profile in self.profiles:
            self._show_profiles()
            self.status.set("That profile is already saved")
        else:
            self._save_profiles([*self.profiles, profile], self.hotkey_profiles, "Profile saved")

    def _on_delete_profile_clicked(self):
        deleted = self.selected_profile
        self.selected_profile = None
        self._save_profiles(
            [profile for profile in self.profiles if profile != deleted],
            [None if profile == deleted else profile for profile in self.hotkey_profiles],
            "Profile deleted",
        )

    def _save_profiles(self, profiles, hotkey_profiles, success_message):
        try:
            save_profiles(profiles, hotkey_profiles)
            self.profiles = profiles
            self.hotkey_profiles = hotkey_profiles
            self.status.set(success_message)
        except OSError:
            self.status.set("Could not save profiles")
        self._show_profiles()

    def _show_profiles(self):
        names = [self._name_profile(profile) for profile in self.profiles]
        self.profile_dropdown.configure(values=names)
        is_saved = self.selected_profile in self.profiles
        self.selected_profile_name.set(
            self._name_profile(self.selected_profile) if is_saved else NO_PROFILE_SELECTED
        )

        for hotkey, profile in zip(self.profile_hotkeys, self.hotkey_profiles, strict=True):
            hotkey.profile_dropdown.configure(values=[NO_HOTKEY_PROFILE, *names])
            hotkey.profile_name.set(self._name_profile(profile) if profile else NO_HOTKEY_PROFILE)
        self._update_profile_buttons()

    def _name_profile(self, profile):
        display = self._find_display(profile.monitor_code)
        display_name = display.short_name if display else profile.monitor_code
        # The game goes last because its name can be too long to fit.
        return f"{profile.mode.short_name}, {display_name}, {profile.exe_name or 'any game'}"

    def _update_profile_buttons(self):
        can_save = self.selected_display and not self.is_running
        can_delete = self.selected_profile in self.profiles and not self.is_running
        self.save_profile_button.configure(state="normal" if can_save else "disabled")
        self.delete_profile_button.configure(state="normal" if can_delete else "disabled")

    def _deselect_changed_profile(self):
        profile = self.selected_profile
        if profile and not profile.matches(
            self.selected_display.monitor_code, self.mode_to_apply, self._read_selected_exe()
        ):
            self.selected_profile = None
            self.status.set("Ready")
        self._show_profiles()

    def _read_selected_exe(self):
        if self.selected_game is None or self.selected_game.exe_name == UNKNOWN_EXE:
            return None
        return self.selected_game.exe_name

    def _find_display(self, monitor_code):
        for display in self.displays:
            if display.monitor_code == monitor_code:
                return display
        return None

    def _select_last_display(self):
        monitor_code, mode = load_last_display()
        display = self._find_display(monitor_code)
        if display:
            is_available = mode in display.available_modes
            self._choose_display(display, mode if is_available else display.current_mode)

    def _on_monitor_selected(self, event):
        display = self.displays[self.monitor_dropdown.current()]
        self._choose_display(display, display.current_mode)
        self._save_display_choice()
        self._deselect_changed_profile()

    def _choose_display(self, display, mode):
        self.selected_display = display
        self.selected_monitor.set(display)
        self.mode_dropdown.configure(values=display.available_modes, state="readonly")
        self._choose_mode(mode)
        self._update_start_button()

    def _save_display_choice(self):
        try:
            save_last_display(self.selected_display.monitor_code, self.mode_to_apply)
        except OSError:
            self.status.set("Could not save your choice")

    def _refresh_game_windows(self):
        self.game_windows = find_game_windows()
        self.game_dropdown.configure(values=self.game_windows)

        for window in self.game_windows:
            if self.selected_game and window.handle == self.selected_game.handle:
                self._choose_game(window)
                return
        for window in self.game_windows:
            if self.selected_profile and window.exe_name == self.selected_profile.exe_name:
                self._choose_game(window)
                return
        self.selected_game = None
        self.selected_game_window.set(NO_GAME_SELECTED)
        self._update_start_button()

    def _on_game_selected(self, event):
        self._choose_game(self.game_windows[self.game_dropdown.current()])
        self._deselect_changed_profile()

    def _choose_game(self, window):
        self.selected_game = window
        self.selected_game_window.set(window)
        self._update_start_button()

    def _update_start_button(self):
        is_busy = self.is_running or self.hotkeys_panel.changing_row
        can_start = self.selected_display and self.selected_game and not is_busy
        self.start_button.configure(state="normal" if can_start else "disabled")

    def _on_mode_selected(self, event):
        self._choose_mode(self.selected_display.available_modes[self.mode_dropdown.current()])
        self._save_display_choice()
        self._deselect_changed_profile()

    def _choose_mode(self, mode):
        self.mode_to_apply = mode
        self.selected_mode.set(mode)
        self.mode_name.set(mode.short_name)
        self.resolution.set(f"{mode.width} x {mode.height}")
        self.refresh_rate.set(f"{mode.refresh_rate} Hz")
        self.frame_cap.set(f"{mode.refresh_rate} FPS")

    def _on_start_clicked(self):
        try:
            # Done before switching, so a refused game never makes the CRT blink, and
            # the saved position is from before Windows rearranges anything.
            self.original_window = prepare_window(self.selected_game.handle)
        except GameWindowError as error:
            self.status.set(str(error))
            return

        device_name = self.selected_display.device_name
        try:
            switch_mode(device_name, self.mode_to_apply)
            move_borderless(self.original_window, *read_screen_area(device_name))
        except (DisplayModeError, GameWindowError) as error:
            self._restore_game()
            if self._restore_crt():
                self.status.set(str(error))
            return
        self._set_running(True)
        self.after(SIZE_CHECK_INTERVAL_MS, self._check_game_size, SIZE_CHECK_COUNT)
        self.after(GAME_OPEN_CHECK_INTERVAL_MS, self._check_game_open)

    def _check_game_open(self):
        if not self.is_running:
            return
        if is_open(self.selected_game.handle):
            self.after(GAME_OPEN_CHECK_INTERVAL_MS, self._check_game_open)
            return

        # Tried only once. Retrying every second could make the CRT blink repeatedly.
        self._on_stop_clicked()
        if not self.is_running:
            self._refresh_game_windows()
            self.status.set("Game closed, CRT restored")

    def _check_game_size(self, checks_left):
        # Some games change their size back shortly after being moved.
        if not self.is_running:
            return
        try:
            crt_area = read_screen_area(self.selected_display.device_name)
        except DisplayModeError as error:
            self.status.set(str(error))
            return
        fills_crt = ensure_fills_area(self.selected_game.handle, *crt_area)

        if checks_left > 1:
            self.after(SIZE_CHECK_INTERVAL_MS, self._check_game_size, checks_left - 1)
        elif not fills_crt:
            self.status.set("The game won't fit the CRT")

    def _on_stop_clicked(self):
        game_error = self._restore_game()
        if self._restore_crt():
            self._set_running(False)
            if game_error:
                self.status.set(game_error)

    def _restore_game(self):
        try:
            restore_window(self.original_window)
        except GameWindowError as error:
            return str(error)
        return None

    def _restore_crt(self):
        try:
            restore_default_mode(self.selected_display.device_name)
        except DisplayModeError as error:
            self.status.set(str(error))
            return False
        return True

    def _on_window_closed(self):
        try:
            if self.is_running:
                self._on_stop_clicked()
        finally:
            self.destroy()

    def _set_running(self, is_running):
        self.is_running = is_running
        self.status.set("Running" if is_running else "Ready")
        self._update_start_button()
        self.stop_button.configure(state="normal" if is_running else "disabled")
        self.refresh_button.configure(state="disabled" if is_running else "normal")
        self.hotkeys_panel.set_enabled(not is_running)
        self._update_profile_buttons()

        dropdown_state = "disabled" if is_running else "readonly"
        self.monitor_dropdown.configure(state=dropdown_state)
        self.game_dropdown.configure(state=dropdown_state)
        self.mode_dropdown.configure(state=dropdown_state)
        self.profile_dropdown.configure(state=dropdown_state)

    def _on_widescreen_toggled(self):
        self.aspect_ratio.set("16:9" if self.keep_widescreen.get() else "4:3")

    def _prevent_shrinking_below_content(self):
        # tkinter only knows the size its content needs after processing the layout.
        self.update_idletasks()
        self.minsize(self.winfo_reqwidth(), self.winfo_reqheight())
