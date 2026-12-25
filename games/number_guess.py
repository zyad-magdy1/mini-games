"""Number-guessing mini game."""

import random
import time
import tkinter as tk
from tkinter import messagebox, ttk

from games.base_game import BaseGame


class NumberGuessGame(BaseGame):
    game_name = "Number Guessing"

    def build(self) -> None:
        ttk.Label(self.content, text="Number Guessing", style="Title.TLabel").pack(pady=8)
        ttk.Label(self.content, text="Choose a difficulty, then find the hidden number.").pack()
        self.difficulty = tk.StringVar(value="easy")
        difficulty_row = ttk.Frame(self.content)
        difficulty_row.pack(pady=12)
        ttk.Label(difficulty_row, text="Difficulty:").pack(side="left", padx=5)
        difficulty_box = ttk.Combobox(
            difficulty_row,
            textvariable=self.difficulty,
            values=("easy", "medium", "hard"),
            state="readonly",
            width=12,
        )
        difficulty_box.pack(side="left")
        difficulty_box.bind("<<ComboboxSelected>>", lambda _event: self.reset())
        self.range_limit, self.max_attempts = self._settings()
        self.target = random.randint(1, self.range_limit)
        self.attempts = 0
        self.status = ttk.Label(self.content, text="")
        self.status.pack(pady=8)
        self.entry = ttk.Entry(self.content, width=18)
        self.entry.pack(pady=6)
        self.entry.bind("<Return>", lambda _event: self.guess())
        ttk.Button(self.content, text="Guess", command=self.guess).pack(pady=8)
        ttk.Button(self.content, text="New game", command=self.reset).pack()
        self._update_status()

    def _settings(self) -> tuple[int, int]:
        return {
            "easy": (20, 8),
            "medium": (100, 8),
            "hard": (500, 7),
        }[self.difficulty.get()]

    def _update_status(self, hint: str = "") -> None:
        prefix = f"{hint} " if hint else ""
        self.status.configure(
            text=f"{prefix}Guess from 1 to {self.range_limit}. "
            f"Attempts left: {self.max_attempts - self.attempts}"
        )

    def guess(self) -> None:
        try:
            value = int(self.entry.get())
        except ValueError:
            messagebox.showwarning("Invalid guess", "Enter a whole number.", parent=self.window)
            return
        if not 1 <= value <= self.range_limit:
            messagebox.showwarning(
                "Out of range", f"Choose a number from 1 to {self.range_limit}.", parent=self.window
            )
            return
        self.attempts += 1
        if value == self.target:
            score = max(10, 100 - (self.attempts - 1) * 10)
            self.finish(score, self.difficulty.get(), "win", f"Correct! The number was {self.target}.")
        elif self.attempts >= self.max_attempts:
            self.finish(0, self.difficulty.get(), "loss", f"No attempts left. The number was {self.target}.")
        else:
            self._update_status("Too low!" if value < self.target else "Too high!")
            self.entry.delete(0, "end")
            self.entry.focus_set()

    def reset(self) -> None:
        self.started_at = time.monotonic()
        self.range_limit, self.max_attempts = self._settings()
        self.target = random.randint(1, self.range_limit)
        self.attempts = 0
        self._update_status()
        self.entry.delete(0, "end")
