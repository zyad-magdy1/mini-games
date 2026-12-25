"""Theme preferences and session CSV export."""

import logging
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from gui.common import show_database_error
from gui.theme import PADDING_L, PADDING_M, PADDING_S
from gui.widgets import ColorButton, RoundedCard
from utils.exporter import export_sessions_csv


class SettingsFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text="Make the hub yours", style="Title.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, PADDING_M)
        )

        appearance = RoundedCard(self, padding=PADDING_L)
        appearance.grid(row=1, column=0, sticky="ew", pady=(0, PADDING_M))
        ttk.Label(appearance, text="Appearance", style="SurfaceHeading.TLabel").pack(anchor="w")
        ttk.Label(
            appearance,
            text="Choose the color scheme used throughout the game hub.",
            style="SurfaceMuted.TLabel",
        ).pack(anchor="w", pady=(PADDING_S, PADDING_M))
        self.theme_var = tk.StringVar(value=app.theme_name)
        choices = ttk.Frame(appearance, style="Surface.TFrame")
        choices.pack(anchor="w")
        ttk.Radiobutton(
            choices, text="🌙  Dark", value="dark", variable=self.theme_var,
            command=self._change_theme,
        ).pack(side="left", padx=(0, PADDING_M))
        ttk.Radiobutton(
            choices, text="☀️  Light", value="light", variable=self.theme_var,
            command=self._change_theme,
        ).pack(side="left", padx=PADDING_M)
        self.theme_status = ttk.Label(
            appearance, text="Theme choice is saved for your next visit.",
            style="SurfaceMuted.TLabel",
        )
        self.theme_status.pack(anchor="w", pady=(PADDING_M, 0))

        export_card = RoundedCard(self, padding=PADDING_L)
        export_card.grid(row=2, column=0, sticky="ew", pady=(0, PADDING_M))
        ttk.Label(export_card, text="Export reports", style="SurfaceHeading.TLabel").pack(anchor="w")
        ttk.Label(
            export_card,
            text="Save all recorded sessions as a CSV file, including player, game, score, "
                 "duration, difficulty, result, date, and history note.",
            style="SurfaceMuted.TLabel",
            wraplength=660,
        ).pack(anchor="w", pady=(PADDING_S, PADDING_M))
        ColorButton(
            export_card, text="Export sessions to CSV", command=self.export, variant="Secondary"
        ).pack(anchor="w")

        about_card = RoundedCard(self, padding=PADDING_L)
        about_card.grid(row=3, column=0, sticky="ew")
        ttk.Label(about_card, text="About this installation", style="SurfaceHeading.TLabel").pack(anchor="w")
        ttk.Label(
            about_card, text=f"SQLite database  •  {self.app.database.database_path}",
            style="SurfaceMuted.TLabel",
        ).pack(anchor="w", pady=(PADDING_S, 0))

    def _change_theme(self) -> None:
        theme_name = self.theme_var.get()
        self.app.set_theme(theme_name)
        self.theme_status.configure(text=f"{theme_name.title()} theme is active and saved.")

    def export(self) -> None:
        destination = filedialog.asksaveasfilename(
            parent=self,
            title="Export game sessions",
            defaultextension=".csv",
            filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
        )
        if not destination:
            return
        try:
            count = export_sessions_csv(self.app.database.export_rows(), destination)
            messagebox.showinfo("Export complete", f"Exported {count} session(s).", parent=self)
        except (OSError, sqlite3.Error) as error:
            logging.exception("Unable to export session report")
            show_database_error(error, self)
