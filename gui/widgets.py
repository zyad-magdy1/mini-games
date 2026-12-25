"""Reusable themed widgets for the dashboard interface."""

from tkinter import ttk

from gui.theme import PADDING_M, PADDING_S


class RoundedCard(ttk.Frame):
    """Surface-colored content card with consistent spacing."""

    def __init__(self, parent, padding: int = PADDING_M, **kwargs) -> None:
        style = kwargs.pop("style", "Surface.TFrame")
        super().__init__(parent, style=style, padding=padding, **kwargs)


class StatCard(RoundedCard):
    """Compact dashboard metric with title, value, and visual icon."""

    def __init__(self, parent, title: str, value: str, icon: str, role: str) -> None:
        super().__init__(parent, padding=PADDING_M, style=f"Stat.{role}.TFrame")
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text=title.upper(), style="StatTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.value_label = ttk.Label(self, text=value, style="StatValue.TLabel")
        self.value_label.grid(row=1, column=0, sticky="w", pady=(PADDING_S, 0))
        ttk.Label(self, text=icon, style=f"StatIcon.{role}.TLabel").grid(
            row=0, column=1, rowspan=2, padx=(PADDING_S, 0)
        )

    def set_value(self, value: str) -> None:
        self.value_label.configure(text=value)


class NavButton(ttk.Button):
    """Navigation button with distinct active and inactive styles."""

    def __init__(self, parent, text: str, command, active: bool = False) -> None:
        super().__init__(
            parent,
            text=text,
            command=command,
            style="NavActive.TButton" if active else "Nav.TButton",
        )

    def set_active(self, active: bool) -> None:
        self.configure(style="NavActive.TButton" if active else "Nav.TButton")


class ColorButton(ttk.Button):
    """Button using one of the named, theme-aware semantic color variants."""

    def __init__(self, parent, text: str, command, variant: str = "Primary", **kwargs) -> None:
        super().__init__(
            parent,
            text=text,
            command=command,
            style=f"{variant}.TButton",
            **kwargs,
        )


def style_treeview(tree: ttk.Treeview, theme: dict[str, str]) -> None:
    """Apply consistent alternating row colors to a tree table."""
    tree.tag_configure("even", background=theme["table_row_even"])
    tree.tag_configure("odd", background=theme["table_row_odd"])
