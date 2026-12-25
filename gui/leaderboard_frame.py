"""Filterable, color-themed leaderboard."""

import logging
import sqlite3
import tkinter as tk
from tkinter import ttk

from gui.common import show_database_error
from gui.theme import PADDING_M, PADDING_S
from gui.widgets import ColorButton, RoundedCard, style_treeview


class LeaderboardFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        ttk.Label(self, text="Top scores across the arcade", style="Title.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, PADDING_M)
        )
        card = RoundedCard(self, padding=PADDING_M)
        card.grid(row=1, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)
        filters = ttk.Frame(card, style="Surface.TFrame")
        filters.grid(row=0, column=0, sticky="ew", pady=(0, PADDING_M))
        self.search = tk.StringVar()
        self.game = tk.StringVar(value="All games")
        self.difficulty = tk.StringVar(value="All")
        self.date_from = tk.StringVar()
        self.date_to = tk.StringVar()
        self._filter_field(filters, "Player", ttk.Entry, self.search, 0, 0, width=16)
        self._filter_field(filters, "Game", ttk.Combobox, self.game, 0, 1,
                           width=18, state="readonly")
        self.game_box = filters.grid_slaves(row=1, column=1)[0]
        self._filter_field(filters, "Difficulty", ttk.Combobox, self.difficulty, 0, 2,
                           width=12, state="readonly",
                           values=("All", "easy", "medium", "hard", "normal", "8 pairs", "best of 3"))
        self._filter_field(filters, "From date", ttk.Entry, self.date_from, 0, 3,
                           width=13)
        self._filter_field(filters, "To date", ttk.Entry, self.date_to, 0, 4,
                           width=13)
        ColorButton(filters, text="Apply filters", command=self.refresh, variant="Secondary").grid(
            row=1, column=5, padx=(PADDING_S, 0), pady=(3, 0), sticky="ew"
        )
        columns = ("rank", "username", "game_name", "score", "difficulty", "result", "played_at")
        table = ttk.Frame(card, style="Surface.TFrame")
        table.grid(row=1, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, columns=columns, show="headings")
        for column, label, width in (
            ("rank", "#", 50), ("username", "Player", 130), ("game_name", "Game", 190),
            ("score", "Score", 75), ("difficulty", "Difficulty", 100),
            ("result", "Result", 85), ("played_at", "Played at", 165),
        ):
            self.tree.heading(column, text=label)
            self.tree.column(column, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        style_treeview(self.tree, app.colors)
        self.refresh()

    @staticmethod
    def _filter_field(parent, label, widget_type, variable, row, column, **kwargs):
        ttk.Label(parent, text=label, style="SurfaceMuted.TLabel").grid(
            row=0, column=column, sticky="w", padx=(0, PADDING_S)
        )
        widget = widget_type(parent, textvariable=variable, **kwargs)
        widget.grid(row=1, column=column, sticky="ew", padx=(0, PADDING_S), pady=(3, 0))
        parent.columnconfigure(column, weight=1)
        return widget

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            games = ["All games"] + [game["game_name"] for game in self.app.database.get_games()]
            self.game_box.configure(values=games)
            game_name = "" if self.game.get() == "All games" else self.game.get()
            difficulty = "" if self.difficulty.get() == "All" else self.difficulty.get()
            rows = self.app.database.get_leaderboard(
                game_name, self.search.get(), difficulty,
                self.date_from.get().strip(), self.date_to.get().strip(),
            )
            for rank, row in enumerate(rows, start=1):
                self.tree.insert(
                    "", "end",
                    values=(rank, row["username"], row["game_name"], row["score"],
                            row["difficulty"], row["result"].title(), row["played_at"]),
                    tags=("even" if rank % 2 else "odd",),
                )
            style_treeview(self.tree, self.app.colors)
        except (sqlite3.Error, ValueError) as error:
            logging.exception("Unable to load leaderboard")
            show_database_error(error, self)
