"""Application color palettes, typography, and ttk style configuration."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk


THEMES = {
    "dark": {
        "background": "#0F172A",
        "surface": "#1E293B",
        "sidebar": "#111827",
        "primary": "#6366F1",
        "secondary": "#06B6D4",
        "accent": "#F59E0B",
        "success": "#22C55E",
        "warning": "#FACC15",
        "danger": "#EF4444",
        "text_primary": "#F1F5F9",
        "text_muted": "#94A3B8",
        "border": "#334155",
        "table_row_even": "#1E293B",
        "table_row_odd": "#243247",
        "table_selected": "#4338CA",
        "game_number": "#06B6D4",
        "game_tictactoe": "#6366F1",
        "game_memory": "#F59E0B",
        "game_rps": "#22C55E",
        "button_text": "#FFFFFF",
        "entry_background": "#0F172A",
        "plot_grid": "#334155",
        "plot_win": "#22C55E",
        "plot_loss": "#EF4444",
        "plot_draw": "#F59E0B",
    },
    "light": {
        "background": "#F1F5F9",
        "surface": "#FFFFFF",
        "sidebar": "#E2E8F0",
        "primary": "#4F46E5",
        "secondary": "#0891B2",
        "accent": "#D97706",
        "success": "#16A34A",
        "warning": "#CA8A04",
        "danger": "#DC2626",
        "text_primary": "#0F172A",
        "text_muted": "#64748B",
        "border": "#CBD5E1",
        "table_row_even": "#FFFFFF",
        "table_row_odd": "#F1F5F9",
        "table_selected": "#C7D2FE",
        "game_number": "#0891B2",
        "game_tictactoe": "#4F46E5",
        "game_memory": "#D97706",
        "game_rps": "#16A34A",
        "button_text": "#FFFFFF",
        "entry_background": "#FFFFFF",
        "plot_grid": "#CBD5E1",
        "plot_win": "#16A34A",
        "plot_loss": "#DC2626",
        "plot_draw": "#D97706",
    },
}

FONT_FAMILY = "Segoe UI"
FONT_FAMILY_FALLBACK = "Arial"
FONT_TITLE = (FONT_FAMILY, 22, "bold")
FONT_HEADING = (FONT_FAMILY, 16, "bold")
FONT_BODY = (FONT_FAMILY, 11)
FONT_SMALL = (FONT_FAMILY, 9)
FONT_BUTTON = (FONT_FAMILY, 11, "bold")

PADDING_S = 6
PADDING_M = 12
PADDING_L = 20

_BUTTON_VARIANTS = {
    "Primary": "primary",
    "Secondary": "secondary",
    "Success": "success",
    "Warning": "warning",
    "Danger": "danger",
    "GameNumber": "game_number",
    "GameTicTacToe": "game_tictactoe",
    "GameMemory": "game_memory",
    "GameRps": "game_rps",
}


def palette(theme_name: str) -> dict[str, str]:
    """Return a known palette, using dark as the safe default."""
    return THEMES.get(theme_name, THEMES["dark"])


def _font_family(root) -> str:
    try:
        available = set(tkfont.families(root))
    except tk.TclError:
        logging.exception("Unable to enumerate system fonts; using Arial.")
        return FONT_FAMILY_FALLBACK
    if FONT_FAMILY in available:
        return FONT_FAMILY
    return FONT_FAMILY_FALLBACK


def apply_theme(root, theme_name: str) -> dict[str, str]:
    """Apply one palette to ttk widgets and return its resolved colors."""
    colors = palette(theme_name)
    family = _font_family(root)
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    style.configure(".", font=(family, 11), foreground=colors["text_primary"])
    style.configure("TFrame", background=colors["background"])
    style.configure("Surface.TFrame", background=colors["surface"])
    style.configure("Sidebar.TFrame", background=colors["sidebar"])
    style.configure("Header.TFrame", background=colors["surface"])
    style.configure("TLabel", background=colors["background"], foreground=colors["text_primary"])
    style.configure("Surface.TLabel", background=colors["surface"], foreground=colors["text_primary"])
    style.configure("Muted.TLabel", background=colors["background"], foreground=colors["text_muted"])
    style.configure("SurfaceMuted.TLabel", background=colors["surface"], foreground=colors["text_muted"])
    style.configure("Title.TLabel", font=(family, 22, "bold"), foreground=colors["text_primary"])
    style.configure("Heading.TLabel", font=(family, 16, "bold"), foreground=colors["text_primary"])
    style.configure("Small.TLabel", font=(family, 9), foreground=colors["text_muted"])
    style.configure("Success.TLabel", background=colors["background"],
                    foreground=colors["success"], font=(family, 10, "bold"))
    style.configure("SurfaceHeading.TLabel", background=colors["surface"],
                    foreground=colors["text_primary"], font=(family, 16, "bold"))
    style.configure("Brand.TLabel", background=colors["sidebar"], foreground=colors["text_primary"],
                    font=(family, 14, "bold"))
    style.configure("SidebarMuted.TLabel", background=colors["sidebar"],
                    foreground=colors["text_muted"], font=(family, 9))
    style.configure("TButton", padding=(12, 8), font=(family, 11, "bold"),
                    background=colors["primary"], foreground=colors["button_text"],
                    bordercolor=colors["primary"], focusthickness=2, focuscolor=colors["secondary"])
    style.map(
        "TButton",
        background=[("disabled", colors["border"]), ("pressed", colors["secondary"]),
                    ("active", colors["secondary"])],
        foreground=[("disabled", colors["text_muted"]), ("!disabled", colors["button_text"])],
    )
    for style_name, color_role in _BUTTON_VARIANTS.items():
        color = colors[color_role]
        style.configure(f"{style_name}.TButton", background=color, bordercolor=color,
                        foreground=colors["button_text"], padding=(12, 8),
                        font=(family, 11, "bold"))
        style.map(f"{style_name}.TButton",
                  background=[("disabled", colors["border"]), ("pressed", colors["primary"]),
                              ("active", colors["primary"])])
    style.configure("Nav.TButton", background=colors["sidebar"], bordercolor=colors["sidebar"],
                    foreground=colors["text_muted"], anchor="w", padding=(14, 11),
                    font=(family, 11, "bold"))
    style.map("Nav.TButton", background=[("active", colors["surface"])],
              foreground=[("active", colors["text_primary"])])
    style.configure("NavActive.TButton", background=colors["primary"], bordercolor=colors["primary"],
                    foreground=colors["button_text"], anchor="w", padding=(14, 11),
                    font=(family, 11, "bold"))
    style.map("NavActive.TButton", background=[("active", colors["primary"])])
    style.configure("TEntry", fieldbackground=colors["entry_background"],
                    foreground=colors["text_primary"], insertcolor=colors["text_primary"],
                    bordercolor=colors["border"], padding=7)
    style.configure("TCombobox", fieldbackground=colors["entry_background"],
                    background=colors["surface"], foreground=colors["text_primary"],
                    arrowcolor=colors["text_primary"], bordercolor=colors["border"], padding=6)
    style.map("TCombobox", fieldbackground=[("readonly", colors["entry_background"])],
              foreground=[("readonly", colors["text_primary"])])
    style.configure("TCheckbutton", background=colors["surface"], foreground=colors["text_primary"])
    style.configure("TRadiobutton", background=colors["surface"], foreground=colors["text_primary"])
    style.configure("Treeview", background=colors["table_row_even"],
                    fieldbackground=colors["table_row_even"], foreground=colors["text_primary"],
                    rowheight=31, bordercolor=colors["border"], font=(family, 10))
    style.configure("Treeview.Heading", background=colors["sidebar"],
                    foreground=colors["secondary"], font=(family, 10, "bold"),
                    padding=(8, 9), relief="flat")
    style.map("Treeview", background=[("selected", colors["table_selected"])],
              foreground=[("selected", colors["text_primary"])])
    style.configure("TNotebook", background=colors["background"], bordercolor=colors["border"])
    style.configure("TNotebook.Tab", background=colors["sidebar"], foreground=colors["text_muted"],
                    padding=(12, 8), font=(family, 10, "bold"))
    style.map("TNotebook.Tab", background=[("selected", colors["primary"])],
              foreground=[("selected", colors["button_text"])])
    style.configure("TProgressbar", background=colors["secondary"],
                    troughcolor=colors["border"], bordercolor=colors["border"])
    style.configure("TScrollbar", background=colors["surface"], troughcolor=colors["background"],
                    arrowcolor=colors["text_muted"], bordercolor=colors["background"])
    style.configure("Card.TLabelframe", background=colors["surface"],
                    bordercolor=colors["border"], relief="solid")
    style.configure("Card.TLabelframe.Label", background=colors["surface"],
                    foreground=colors["text_muted"], font=(family, 10, "bold"))
    for style_name, color_role in (
        ("GameNumber", "game_number"), ("GameTicTacToe", "game_tictactoe"),
        ("GameMemory", "game_memory"), ("GameRps", "game_rps"),
    ):
        style.configure(f"{style_name}.Card.TFrame", background=colors["surface"],
                        bordercolor=colors[color_role], relief="solid")
        style.configure(f"{style_name}.Icon.TLabel", background=colors["surface"],
                        foreground=colors[color_role], font=(family, 34, "bold"))
    for role in ("primary", "secondary", "accent", "success"):
        style.configure(f"Stat.{role}.TFrame", background=colors["surface"],
                        bordercolor=colors[role], relief="solid")
    style.configure("StatTitle.TLabel", background=colors["surface"], foreground=colors["text_muted"],
                    font=(family, 10, "bold"))
    style.configure("StatValue.TLabel", background=colors["surface"], foreground=colors["text_primary"],
                    font=(family, 23, "bold"))
    for role in ("primary", "secondary", "accent", "success"):
        style.configure(f"StatIcon.{role}.TLabel", background=colors["surface"],
                        foreground=colors[role], font=(family, 19, "bold"))
    style.configure("Error.TLabel", background=colors["surface"], foreground=colors["danger"])
    style.configure("Success.TLabel", background=colors["surface"], foreground=colors["success"])
    root.configure(background=colors["background"])
    return colors


def preference_path() -> Path:
    """Locate the per-user theme preference without adding project files."""
    base = Path(os.environ.get("APPDATA", Path.home()))
    return base / "MiniGamesHub" / "theme.json"


def load_theme_preference() -> str:
    try:
        with preference_path().open("r", encoding="utf-8") as config_file:
            saved_theme = json.load(config_file).get("theme", "dark")
    except FileNotFoundError:
        return "dark"
    except (OSError, json.JSONDecodeError, AttributeError, TypeError):
        logging.exception("Unable to read saved theme preference; using dark theme.")
        return "dark"
    return saved_theme if saved_theme in THEMES else "dark"


def save_theme_preference(theme_name: str) -> None:
    """Persist a validated theme choice for the current user."""
    if theme_name not in THEMES:
        raise ValueError(f"Unknown theme: {theme_name}")
    destination = preference_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as config_file:
        json.dump({"theme": theme_name}, config_file, indent=2)
