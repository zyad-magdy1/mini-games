"""Dashboard overview, global metrics, and recent activity."""

import logging
import sqlite3
import tkinter as tk
from tkinter import ttk

from gui.common import show_database_error
from gui.widgets import RoundedCard, StatCard, style_treeview


class HomeFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text="Welcome to your arcade", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.welcome_label = ttk.Label(
            self, text="Your games, records, and achievements — all in one place.",
            style="Muted.TLabel",
        )
        self.welcome_label.grid(row=1, column=0, sticky="w", pady=(4, 18))

        metrics = ttk.Frame(self)
        metrics.grid(row=2, column=0, sticky="ew", pady=(0, 18))
        for column in range(4):
            metrics.columnconfigure(column, weight=1, uniform="stats")
        self.stat_cards = (
            StatCard(metrics, "Total Players", "0", "👤", "primary"),
            StatCard(metrics, "Games Played", "0", "🎮", "secondary"),
            StatCard(metrics, "Best Score", "0", "🏆", "accent"),
            StatCard(metrics, "Win Rate", "0%", "📈", "success"),
        )
        for column, card in enumerate(self.stat_cards):
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))

        recent_card = RoundedCard(self, padding=16)
        recent_card.grid(row=3, column=0, sticky="nsew")
        self.rowconfigure(3, weight=1)
        title_row = ttk.Frame(recent_card, style="Surface.TFrame")
        title_row.pack(fill="x", pady=(0, 10))
        ttk.Label(title_row, text="Recent Activity", style="SurfaceHeading.TLabel").pack(side="left")
        ttk.Label(title_row, text="Latest player sessions", style="SurfaceMuted.TLabel").pack(
            side="right"
        )
        table_wrap = ttk.Frame(recent_card, style="Surface.TFrame")
        table_wrap.pack(fill="both", expand=True)
        columns = ("username", "game", "score", "result", "played_at")
        self.tree = ttk.Treeview(table_wrap, columns=columns, show="headings", height=8)
        for key, label, width in (
            ("username", "Player", 150), ("game", "Game", 210), ("score", "Score", 90),
            ("result", "Result", 100), ("played_at", "Played at", 190),
        ):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        style_treeview(self.tree, app.colors)

    def refresh(self) -> None:
        try:
            players = self.app.database.get_players()
            sessions = self.app.database.get_sessions()
            wins = sum(1 for row in sessions if row["result"].lower() == "win")
            best_score = max((row["score"] for row in sessions), default=0)
            win_rate = wins / len(sessions) * 100 if sessions else 0
            values = (
                str(len(players)),
                str(len(sessions)),
                str(best_score),
                f"{win_rate:.1f}%",
            )
            for card, value in zip(self.stat_cards, values):
                card.set_value(value)
            player = self.app.current_player
            self.welcome_label.configure(
                text=(
                    f"Welcome back, {player['username']} — ready for another round?"
                    if player
                    else "Your games, records, and achievements — all in one place."
                )
            )
            for item in self.tree.get_children():
                self.tree.delete(item)
            for index, row in enumerate(sessions[:8]):
                self.tree.insert(
                    "", "end",
                    values=(row["username"], row["game_name"], row["score"],
                            row["result"].title(), row["played_at"]),
                    tags=("even" if index % 2 == 0 else "odd",),
                )
            style_treeview(self.tree, self.app.colors)
        except sqlite3.Error as error:
            logging.exception("Unable to load dashboard")
            show_database_error(error, self)
