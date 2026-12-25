"""Player profile management with inline form validation."""

import logging
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from gui.common import selected_id, show_database_error
from gui.theme import PADDING_M, PADDING_S
from gui.widgets import ColorButton, RoundedCard, style_treeview
from utils.validators import validate_email, validate_username


class PlayersFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        ttk.Label(self, text="Player profiles", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.current_label = ttk.Label(self, text="No player selected", style="Muted.TLabel")
        self.current_label.grid(row=1, column=0, sticky="w", pady=(4, 14))
        self.feedback_label = ttk.Label(self, text="", style="Success.TLabel")
        self.feedback_label.grid(row=2, column=0, sticky="w", pady=(0, 10))
        card = RoundedCard(self, padding=PADDING_M)
        card.grid(row=3, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)
        toolbar = ttk.Frame(card, style="Surface.TFrame")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, PADDING_M))
        toolbar.columnconfigure(0, weight=1)
        self.search = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search, width=30)
        search_entry.grid(row=0, column=0, sticky="w", padx=(0, PADDING_S))
        search_entry.bind("<Return>", lambda _event: self.refresh())
        ColorButton(toolbar, text="Search", command=self.refresh, variant="Secondary").grid(
            row=0, column=1, padx=(0, PADDING_M)
        )
        ColorButton(toolbar, text="+ Register player", command=self.add_player, variant="Success").grid(
            row=0, column=2, padx=(0, PADDING_S)
        )
        table_wrap = ttk.Frame(card, style="Surface.TFrame")
        table_wrap.grid(row=1, column=0, sticky="nsew")
        table_wrap.columnconfigure(0, weight=1)
        table_wrap.rowconfigure(0, weight=1)
        columns = ("username", "email", "created_at")
        self.tree = ttk.Treeview(table_wrap, columns=columns, show="headings")
        for key, label, width in (
            ("username", "Username", 210),
            ("email", "Email", 280),
            ("created_at", "Registered", 200),
        ):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, anchor="w")
        scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        style_treeview(self.tree, app.colors)
        actions = ttk.Frame(card, style="Surface.TFrame")
        actions.grid(row=2, column=0, sticky="ew", pady=(PADDING_M, 0))
        ColorButton(actions, text="Edit profile", command=self.edit_player, variant="Primary").pack(
            side="left", padx=(0, PADDING_S)
        )
        ColorButton(actions, text="Delete player", command=self.delete_player, variant="Danger").pack(
            side="left", padx=PADDING_S
        )
        ColorButton(actions, text="Select / Login", command=self.select_player, variant="Secondary").pack(
            side="left", padx=PADDING_S
        )

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            for index, player in enumerate(self.app.database.get_players(self.search.get())):
                self.tree.insert(
                    "", "end", iid=str(player["player_id"]),
                    values=(player["username"], player["email"] or "", player["created_at"]),
                    tags=("even" if index % 2 == 0 else "odd",),
                )
            current = self.app.current_player
            self.current_label.configure(
                text=f"Selected player  •  {current['username']}" if current else "No player selected"
            )
            style_treeview(self.tree, self.app.colors)
        except sqlite3.Error as error:
            logging.exception("Unable to load player list")
            show_database_error(error, self)

    def _selected_player(self) -> dict | None:
        player_id = selected_id(self.tree)
        if player_id is None:
            messagebox.showwarning("Select a player", "Select a player row first.", parent=self)
            return None
        try:
            return self.app.database.get_player(player_id)
        except sqlite3.Error as error:
            logging.exception("Unable to load player")
            show_database_error(error, self)
            return None

    def _player_dialog(
        self, title: str, username: str = "", email: str = ""
    ) -> tuple[str, str] | None:
        dialog = tk.Toplevel(self)
        dialog.title(title)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.resizable(False, False)
        body = RoundedCard(dialog, padding=PADDING_M)
        body.pack(fill="both", expand=True)
        username_var, email_var = tk.StringVar(value=username), tk.StringVar(value=email)
        ttk.Label(body, text="Username", style="Surface.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, PADDING_S)
        )
        username_entry = ttk.Entry(body, textvariable=username_var, width=36)
        username_entry.grid(row=1, column=0, sticky="ew")
        ttk.Label(body, text="3–20 characters; letters, numbers, _ and -", style="SurfaceMuted.TLabel").grid(
            row=2, column=0, sticky="w", pady=(3, PADDING_S)
        )
        ttk.Label(body, text="Email (optional)", style="Surface.TLabel").grid(
            row=3, column=0, sticky="w", pady=(PADDING_S, PADDING_S)
        )
        email_entry = ttk.Entry(body, textvariable=email_var, width=36)
        email_entry.grid(row=4, column=0, sticky="ew")
        error_label = ttk.Label(body, text="", style="Error.TLabel", wraplength=330)
        error_label.grid(row=5, column=0, sticky="w", pady=(PADDING_S, 0))
        result: list[tuple[str, str] | None] = [None]

        def save() -> None:
            try:
                cleaned_username = validate_username(username_var.get())
                cleaned_email = validate_email(email_var.get()) if email_var.get().strip() else ""
            except ValueError as error:
                error_label.configure(text=str(error))
                return
            result[0] = (cleaned_username, cleaned_email)
            dialog.destroy()

        controls = ttk.Frame(body, style="Surface.TFrame")
        controls.grid(row=6, column=0, sticky="e", pady=(PADDING_M, 0))
        ColorButton(controls, text="Cancel", command=dialog.destroy, variant="Secondary").pack(
            side="right", padx=(PADDING_S, 0)
        )
        ColorButton(controls, text="Save", command=save, variant="Success").pack(side="right")
        username_entry.focus_set()
        self.wait_window(dialog)
        return result[0]

    def add_player(self) -> None:
        values = self._player_dialog("Register player")
        if values is None:
            return
        try:
            player_id = self.app.database.create_player(*values)
            self.app.set_current_player(player_id)
            self.refresh()
            self.app.refresh_pages()
            self.feedback_label.configure(text="Player registered and selected successfully.")
            messagebox.showinfo("Player registered", "The player was registered and selected.", parent=self)
        except (ValueError, sqlite3.Error) as error:
            logging.exception("Unable to register player")
            show_database_error(error, self)

    def edit_player(self) -> None:
        player = self._selected_player()
        if not player:
            return
        values = self._player_dialog("Edit profile", player["username"], player["email"] or "")
        if values is None:
            return
        try:
            self.app.database.update_player(player["player_id"], *values)
            self.refresh()
            self.app.set_current_player(player["player_id"])
            self.app.refresh_pages()
            self.feedback_label.configure(text="Player profile updated successfully.")
            messagebox.showinfo("Profile updated", "Player details were updated.", parent=self)
        except (ValueError, sqlite3.Error) as error:
            logging.exception("Unable to update player")
            show_database_error(error, self)

    def delete_player(self) -> None:
        player = self._selected_player()
        if not player:
            return
        if not messagebox.askyesno(
            "Delete player",
            f"Delete {player['username']} and all of their sessions and achievements?",
            parent=self,
        ):
            return
        try:
            self.app.database.delete_player(player["player_id"])
            if self.app.current_player and self.app.current_player["player_id"] == player["player_id"]:
                self.app.set_current_player(None)
            self.refresh()
            self.app.refresh_pages()
            self.feedback_label.configure(text="Player and associated records deleted.")
            messagebox.showinfo("Player deleted", "The player was deleted.", parent=self)
        except sqlite3.Error as error:
            logging.exception("Unable to delete player")
            show_database_error(error, self)

    def select_player(self) -> None:
        player = self._selected_player()
        if player:
            self.app.set_current_player(player["player_id"])
            self.refresh()
            self.app.refresh_pages()
            self.feedback_label.configure(text=f"{player['username']} is now selected.")
            messagebox.showinfo("Player selected", f"Welcome, {player['username']}!", parent=self)
