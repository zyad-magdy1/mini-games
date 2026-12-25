"""Shared behavior for interactive games."""

from abc import ABC, abstractmethod
import logging
import sqlite3
import time
import tkinter as tk
from tkinter import messagebox, ttk

from database.db_manager import DatabaseManager


class BaseGame(ABC):
    """Base class providing a window and a common session-saving contract."""

    game_name = ""

    def __init__(self, parent: tk.Misc, player_id: int, database: DatabaseManager) -> None:
        self.parent = parent
        self.player_id = player_id
        self.database = database
        self.window = tk.Toplevel(parent)
        self.window.title(self.game_name)
        self.window.geometry("520x520")
        self.window.minsize(420, 380)
        self.window.transient(parent.winfo_toplevel())
        self.started_at = time.monotonic()
        self.finished = False
        self.content = ttk.Frame(self.window, padding=18)
        self.content.pack(fill="both", expand=True)
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

    @abstractmethod
    def build(self) -> None:
        """Build the game-specific controls."""

    def finish(self, score: int, difficulty: str, result: str, summary: str) -> None:
        """Persist one result and notify the player once."""
        if self.finished:
            return
        self.finished = True
        duration = time.monotonic() - self.started_at
        try:
            self.database.save_session(
                self.player_id,
                self.game_name,
                score,
                duration,
                difficulty,
                result,
            )
        except (ValueError, sqlite3.Error) as error:
            logging.exception("Could not save result for %s", self.game_name)
            messagebox.showerror(
                "Could not save result",
                f"The game ended, but its result could not be saved.\n{error}",
                parent=self.window,
            )
            return
        messagebox.showinfo(
            "Game complete",
            f"{summary}\nScore: {score}\nTime: {duration:.1f} seconds",
            parent=self.window,
        )
        self.window.destroy()
