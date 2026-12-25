"""Colorful mini-game selection cards."""

import logging
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from games.memory_match import MemoryMatchGame
from games.number_guess import NumberGuessGame
from games.rock_paper_scissors import RockPaperScissorsGame
from games.tic_tac_toe import TicTacToeGame
from gui.widgets import ColorButton, RoundedCard


class GamesFrame(ttk.Frame):
    GAME_TYPES = (
        (NumberGuessGame, "🔢", "Choose a difficulty and find the hidden number.", "GameNumber"),
        (TicTacToeGame, "❌⭕", "Play X against a computer that can win or block.", "GameTicTacToe"),
        (MemoryMatchGame, "🃏", "Match every pair while keeping moves low.", "GameMemory"),
        (RockPaperScissorsGame, "✂️", "Challenge the computer in a best-of-three series.", "GameRps"),
    )

    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text="Pick your next challenge", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.player_label = ttk.Label(self, text="", style="Muted.TLabel")
        self.player_label.grid(row=1, column=0, sticky="w", pady=(4, 16))
        grid = ttk.Frame(self)
        grid.grid(row=2, column=0, sticky="nsew")
        self.rowconfigure(2, weight=1)
        for column in range(2):
            grid.columnconfigure(column, weight=1, uniform="game-cards")
        for row in range(2):
            grid.rowconfigure(row, weight=1, uniform="game-cards")
        for index, (game_type, icon, description, variant) in enumerate(self.GAME_TYPES):
            card = RoundedCard(grid, padding=18, style=f"{variant}.Card.TFrame")
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=7, pady=7)
            card.columnconfigure(0, weight=1)
            ttk.Label(card, text=icon, style=f"{variant}.Icon.TLabel").grid(
                row=0, column=0, sticky="w"
            )
            ttk.Label(card, text=game_type.game_name, style="SurfaceHeading.TLabel").grid(
                row=1, column=0, sticky="w", pady=(8, 4)
            )
            ttk.Label(
                card, text=description, style="SurfaceMuted.TLabel", wraplength=330
            ).grid(row=2, column=0, sticky="w", pady=(0, 16))
            ColorButton(
                card, text="Play now  →", command=lambda cls=game_type: self.launch(cls),
                variant=variant,
            ).grid(row=3, column=0, sticky="w")

    def refresh(self) -> None:
        player = self.app.current_player
        self.player_label.configure(
            text=f"Playing as  •  {player['username']}" if player else "Select a player to save your scores."
        )

    def launch(self, game_type: type) -> None:
        if not self.app.current_player:
            messagebox.showwarning(
                "Player required", "Select a player before starting a game.", parent=self
            )
            return
        try:
            game_type(self, self.app.current_player["player_id"], self.app.database).build()
        except (sqlite3.Error, ValueError, tk.TclError) as error:
            logging.exception("Unable to start game")
            messagebox.showerror("Unable to start game", str(error), parent=self)
