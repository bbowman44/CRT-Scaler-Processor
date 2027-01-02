import tkinter as tk
from pathlib import Path
from tkinter import ttk

ARROW_IMAGE_PATH = Path(__file__).parent.parent / "assets" / "dropdown_arrow.png"

BURNT_PEACH = "#DD6E42"
LIGHT_PEACH = "#E88460"
PEARL_BEIGE = "#E8DAB2"
BLUE_SLATE = "#4F6D7A"
PALE_SKY = "#C0D6DF"
ALABASTER = "#EAEAEA"
DARK_TEXT = "#18242A"
BORDER_COLOR = "#000000"

PANEL_PADDING = 24
WIDGET_SPACING = 12
DIVIDER_THICKNESS = 2
BORDER_THICKNESS = 1

TITLE_FONT = ("Bahnschrift", 20, "bold")
SELECTED_MODE_FONT = ("Bahnschrift", 34, "bold")
VALUE_FONT = ("Bahnschrift", 15, "bold")
HEADING_FONT = ("Bahnschrift", 13, "bold")
BUTTON_FONT = ("Bahnschrift", 13, "bold")
BODY_FONT = ("Segoe UI", 10)


def apply_theme(window):
    window.configure(background=BLUE_SLATE)

    style = ttk.Style(window)
    # The standard Windows theme ignores custom colors. "default" is Tk's own
    # plain theme, which allows them and draws clean square corners.
    style.theme_use("default")

    _style_panels(style)
    _style_labels(style)
    _style_dropdowns(style, window)
    _style_checkboxes(style)
    _style_buttons(style)


def _style_panels(style):
    style.configure("TFrame", background=BLUE_SLATE)
    style.configure("Summary.TFrame", background=PALE_SKY)
    style.configure("Hotkeys.TFrame", background=PEARL_BEIGE)


def _style_labels(style):
    style.configure("TLabel", background=BLUE_SLATE, foreground=ALABASTER, font=BODY_FONT)
    style.configure("Title.TLabel", font=TITLE_FONT)
    style.configure("Heading.TLabel", font=HEADING_FONT)

    style.configure("Summary.TLabel", background=PALE_SKY, foreground=DARK_TEXT)
    style.configure("SelectedMode.Summary.TLabel", font=SELECTED_MODE_FONT)
    style.configure("Value.Summary.TLabel", font=VALUE_FONT)

    style.configure("Hotkeys.TLabel", background=PEARL_BEIGE, foreground=DARK_TEXT)
    style.configure("Heading.Hotkeys.TLabel", font=HEADING_FONT)
    style.configure(
        "KeyCombination.Hotkeys.TLabel",
        background=ALABASTER,
        borderwidth=BORDER_THICKNESS,
        relief="solid",
        padding=(10, 6),
    )


def _style_dropdowns(style, window):
    # Python deletes the image, and the arrow with it, unless something keeps it.
    window.dropdown_arrow_image = tk.PhotoImage(master=window, file=ARROW_IMAGE_PATH)
    style.element_create(
        "Dropdown.arrow", "image", window.dropdown_arrow_image, width=19, sticky="w"
    )

    # The built-in dropdown draws 3D edges that cannot be turned off. This layout
    # rebuilds it with the border the buttons use and the arrow image.
    style.layout(
        "TCombobox",
        [
            ("Button.border", {"sticky": "nswe", "children": [
                ("Dropdown.arrow", {"side": "right"}),
                ("Combobox.padding", {"sticky": "nswe", "children": [
                    ("Combobox.textarea", {"sticky": "nswe"}),
                ]}),
            ]}),
        ],
    )
    style.configure(
        "TCombobox",
        background=ALABASTER,
        foreground=DARK_TEXT,
        selectbackground=ALABASTER,
        selectforeground=DARK_TEXT,
        borderwidth=BORDER_THICKNESS,
        relief="solid",
        padding=6,
    )

    # The open list is a plain tk Listbox, which ttk styles cannot reach.
    window.option_add("*TCombobox*Listbox.background", ALABASTER)
    window.option_add("*TCombobox*Listbox.foreground", DARK_TEXT)
    window.option_add("*TCombobox*Listbox.selectBackground", BURNT_PEACH)
    window.option_add("*TCombobox*Listbox.selectForeground", DARK_TEXT)
    window.option_add("*TCombobox*Listbox.font", BODY_FONT)


def _style_checkboxes(style):
    style.configure(
        "TCheckbutton",
        background=BLUE_SLATE,
        foreground=ALABASTER,
        font=BODY_FONT,
        indicatorbackground=ALABASTER,
        indicatorforeground=DARK_TEXT,
        bordercolor=BORDER_COLOR,
    )
    style.map(
        "TCheckbutton",
        background=[("active", BLUE_SLATE)],
        indicatorbackground=[("selected", BURNT_PEACH)],
    )


def _style_buttons(style):
    style.configure(
        "TButton",
        background=PALE_SKY,
        foreground=DARK_TEXT,
        font=BODY_FONT,
        borderwidth=BORDER_THICKNESS,
        relief="solid",
        padding=(12, 5),
    )
    style.map("TButton", background=[("active", ALABASTER)])

    style.configure("Start.TButton", background=BURNT_PEACH, font=BUTTON_FONT, padding=(44, 12))
    style.map("Start.TButton", background=[("active", LIGHT_PEACH)])

    style.configure("Stop.TButton", background=PEARL_BEIGE, font=BUTTON_FONT, padding=(24, 12))
