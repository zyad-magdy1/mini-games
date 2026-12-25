"""Current player's session history with editable notes and deletion."""

import logging
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from gui.common import selected_id, show_database_error
from gui.theme import PADDING_M, PADDING_S
from gui.widgets import ColorButton, RoundedCard, style_treeview


class HistoryFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        ttk.Label(self, text="Your recent rounds", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.player_label = ttk.Label(self, text="", style="Muted.TLabel")
        self.player_label.grid(row=1, column=0, sticky="w", pady=(4, PADDING_M))
        card = RoundedCard(self, padding=PADDING_M)
        card.grid(row=2, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)
        toolbar = ttk.Frame(card, style="Surface.TFrame")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, PADDING_M))
        self.search = tk.StringVar()
        ttk.Entry(toolbar, textvariable=self.search, width=28).pack(side="left", padx=(0, PADDING_S))
        ColorButton(toolbar, text="Search history", command=self.refresh, variant="Secondary").pack(
            side="left"
        )
        table = ttk.Frame(card, style="Surface.TFrame")
        table.grid(row=1, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        columns = ("game_name", "score", "difficulty", "result", "duration_seconds", "played_at", "note")
        self.tree = ttk.Treeview(table, columns=columns, show="headings")
        for column, label, width in (
            ("game_name", "Game", 165), ("score", "Score", 65), ("difficulty", "Difficulty", 95),
            ("result", "Result", 75), ("duration_seconds", "Seconds", 75),
            ("played_at", "Played at", 150), ("note", "Note", 180),
        ):
            self.tree.heading(column, text=label)
            self.tree.column(column, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        style_treeview(self.tree, app.colors)
        actions = ttk.Frame(card, style="Surface.TFrame")
        actions.grid(row=2, column=0, sticky="ew", pady=(PADDING_M, 0))
        ColorButton(actions, text="Add / edit note", command=self.edit_note, variant="Primary").pack(
            side="left", padx=(0, PADDING_S)
        )
        ColorButton(actions, text="Delete session", command=self.delete_session, variant="Danger").pack(
            side="left", padx=PADDING_S
        )

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        player = self.app.current_player
        self.player_label.configure(
            text=f"History for  •  {player['username']}" if player else "Select a player to see their history."
        )
        if not player:
            return
        try:
            rows = self.app.database.get_sessions(
                player_id=player["player_id"], search=self.search.get()
            )
            for index, row in enumerate(rows):
                self.tree.insert(
                    "", "end", iid=str(row["session_id"]),
                    values=(row["game_name"], row["score"], row["difficulty"], row["result"].title(),
                            f"{row['duration_seconds']:.1f}", row["played_at"], row["note"]),
                    tags=("even" if index % 2 == 0 else "odd",),
                )
            style_treeview(self.tree, self.app.colors)
        except sqlite3.Error as error:
            logging.exception("Unable to load player history")
            show_database_error(error, self)

    def edit_note(self) -> None:
        session_id = selected_id(self.tree)
        if session_id is None:
            messagebox.showwarning("Select a session", "Select a history row first.", parent=self)
            return
        existing = self.tree.item(str(session_id), "values")[-1]
        note = simpledialog.askstring("Session note", "Enter a note:", initialvalue=existing, parent=self)
        if note is None:
            return
        try:
            self.app.database.update_session_note(session_id, note)
            self.refresh()
        except sqlite3.Error as error:
            logging.exception("Unable to update session note")
            show_database_error(error, self)

    def delete_session(self) -> None:
        session_id = selected_id(self.tree)
        if session_id is None:
            messagebox.showwarning("Select a session", "Select a history row first.", parent=self)
            return
        if not messagebox.askyesno("Delete session", "Delete this game session?", parent=self):
            return
        try:
            self.app.database.delete_session(session_id)
            self.refresh()
            self.app.refresh_pages()
        except sqlite3.Error as error:
            logging.exception("Unable to delete session")
            show_database_error(error, self)
