import ctypes
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from displays import find_active_displays
from ui import placeholders, theme

ICON_PATH = Path(__file__).parent.parent / "assets" / "crt.ico"

PANEL_PADDING = 24
WIDGET_SPACING = 12

NOT_SELECTED = "--"


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CRT Scaler")
        self._set_icon()
        theme.apply_theme(self)

        self.displays = find_active_displays()
        self.selected_display = None
        self._create_variables()

        self._build_header()
        self._add_horizontal_divider()
        self._build_mode_summary()
        self._add_horizontal_divider()
        self._build_setup_and_hotkeys()
        self._add_horizontal_divider()
        self._build_start_stop_bar()

        self._prevent_shrinking_below_content()

    def _set_icon(self):
        # Without its own ID, Windows can show Python's icon in the taskbar.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CRTScaler")
        self.iconbitmap(default=ICON_PATH)

    def _create_variables(self):
        self.selected_monitor = tk.StringVar(value="Select your CRT")
        self.selected_game_window = tk.StringVar(value=placeholders.GAME_WINDOWS[0])
        self.selected_mode = tk.StringVar(value="Select your CRT first")
        self.keep_widescreen = tk.BooleanVar(value=False)

        self.status = tk.StringVar(value=placeholders.STATUS)
        self.mode_name = tk.StringVar(value="No CRT selected")
        self.resolution = tk.StringVar(value=NOT_SELECTED)
        self.refresh_rate = tk.StringVar(value=NOT_SELECTED)
        self.frame_cap = tk.StringVar(value=NOT_SELECTED)
        self.aspect_ratio = tk.StringVar(value="4:3")
        self.start_hotkey = tk.StringVar(value=placeholders.START_HOTKEY)
        self.stop_hotkey = tk.StringVar(value=placeholders.STOP_HOTKEY)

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

        hotkeys_panel = self._create_hotkeys_panel(container)
        hotkeys_panel.grid(row=0, column=2, sticky="nsew")

    def _create_setup_panel(self, parent):
        panel = ttk.Frame(parent, padding=PANEL_PADDING)
        panel.columnconfigure(1, weight=1)

        self.monitor_dropdown = self._add_dropdown(
            panel, 0, "CRT monitor", self.selected_monitor, self.displays
        )
        self.monitor_dropdown.bind("<<ComboboxSelected>>", self._on_monitor_selected)

        self._add_dropdown(
            panel, 1, "Game window", self.selected_game_window, placeholders.GAME_WINDOWS
        )

        self.mode_dropdown = self._add_dropdown(panel, 2, "Mode", self.selected_mode, [])
        self.mode_dropdown.configure(state="disabled")
        self.mode_dropdown.bind("<<ComboboxSelected>>", self._on_mode_selected)

        refresh_games_button = ttk.Button(panel, text="Refresh")
        refresh_games_button.grid(row=1, column=2, padx=(WIDGET_SPACING, 0))

        widescreen_checkbox = ttk.Checkbutton(
            panel,
            text="Keep 16:9 with black bars",
            variable=self.keep_widescreen,
            command=self._on_widescreen_toggled,
        )
        widescreen_checkbox.grid(row=3, column=1, sticky="w", pady=WIDGET_SPACING)

        save_profile_button = ttk.Button(panel, text="Save profile for this game")
        save_profile_button.grid(row=4, column=1, sticky="w", pady=(WIDGET_SPACING, 0))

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

    def _create_hotkeys_panel(self, parent):
        panel = ttk.Frame(parent, style="Hotkeys.TFrame", padding=PANEL_PADDING)

        heading_label = ttk.Label(panel, text="Hotkeys", style="Heading.Hotkeys.TLabel")
        heading_label.grid(row=0, column=0, sticky="w")

        self._add_hotkey(panel, 1, "Start", self.start_hotkey)
        self._add_hotkey(panel, 3, "Stop and restore", self.stop_hotkey)

        return panel

    def _add_hotkey(self, parent, first_row, name, hotkey_variable):
        name_label = ttk.Label(parent, text=name, style="Hotkeys.TLabel")
        name_label.grid(row=first_row, column=0, sticky="w", pady=(WIDGET_SPACING, 4))

        key_combination_label = ttk.Label(
            parent,
            textvariable=hotkey_variable,
            style="KeyCombination.Hotkeys.TLabel",
            width=18,
        )
        key_combination_label.grid(row=first_row + 1, column=0, sticky="nsew")

        change_button = ttk.Button(parent, text="Change")
        change_button.grid(row=first_row + 1, column=1, padx=(8, 0))

    def _build_start_stop_bar(self):
        bar = ttk.Frame(self, padding=(PANEL_PADDING, 18))
        bar.pack(fill="x")

        stop_hotkey_label = ttk.Label(bar, textvariable=self.stop_hotkey, style="Heading.TLabel")
        stop_hotkey_label.pack(side="left")

        reminder_label = ttk.Label(bar, text="stops and restores the CRT")
        reminder_label.pack(side="left", padx=(8, 0))

        start_button = ttk.Button(bar, text="Start", style="Start.TButton")
        start_button.pack(side="right")

        stop_button = ttk.Button(bar, text="Stop", style="Stop.TButton")
        stop_button.pack(side="right", padx=WIDGET_SPACING)

    def _on_monitor_selected(self, event):
        self.selected_display = self.displays[self.monitor_dropdown.current()]
        current_mode = self.selected_display.current_mode

        self.mode_dropdown.configure(
            values=self.selected_display.available_modes, state="readonly"
        )
        self.selected_mode.set(current_mode)
        self._show_mode(current_mode)

    def _on_mode_selected(self, event):
        self._show_mode(self.selected_display.available_modes[self.mode_dropdown.current()])

    def _show_mode(self, mode):
        self.mode_name.set(mode.short_name)
        self.resolution.set(f"{mode.width} x {mode.height}")
        self.refresh_rate.set(f"{mode.refresh_rate} Hz")
        self.frame_cap.set(f"{mode.refresh_rate} FPS")

    def _on_widescreen_toggled(self):
        self.aspect_ratio.set("16:9" if self.keep_widescreen.get() else "4:3")

    def _prevent_shrinking_below_content(self):
        # tkinter only knows the size its content needs after processing the layout.
        self.update_idletasks()
        self.minsize(self.winfo_reqwidth(), self.winfo_reqheight())
