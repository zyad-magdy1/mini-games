"""Memory matching game with move and time tracking."""

import random
import tkinter as tk
from tkinter import ttk

from games.base_game import BaseGame


class MemoryMatchGame(BaseGame):
    game_name = "Memory Match"
    symbols = ("A", "B", "C", "D", "E", "F", "G", "H")

    def build(self) -> None:
        ttk.Label(self.content, text="Memory Card Match", style="Title.TLabel").pack(pady=8)
        self.status = ttk.Label(self.content, text="Find all 8 matching pairs.")
        self.status.pack(pady=8)
        self.cards = list(self.symbols) * 2
        random.shuffle(self.cards)
        self.open_cards: list[int] = []
        self.matched: set[int] = set()
        self.moves = 0
        grid = ttk.Frame(self.content)
        grid.pack(pady=8)
        self.buttons: list[ttk.Button] = []
        for index, symbol in enumerate(self.cards):
            button = ttk.Button(
                grid, text="?", width=7, command=lambda card=index: self.reveal(card)
            )
            button.grid(row=index // 4, column=index % 4, padx=3, pady=3, ipady=10)
            self.buttons.append(button)

    def reveal(self, index: int) -> None:
        if self.finished or index in self.matched or index in self.open_cards:
            return
        self.buttons[index].configure(text=self.cards[index], state="disabled")
        self.open_cards.append(index)
        if len(self.open_cards) < 2:
            return
        self.moves += 1
        first, second = self.open_cards
        self.open_cards.clear()
        if self.cards[first] == self.cards[second]:
            self.matched.update((first, second))
            self.status.configure(text=f"Moves: {self.moves}. Pair found!")
            if len(self.matched) == len(self.cards):
                score = 100 if self.moves == len(self.symbols) else max(
                    0, 100 - (self.moves - len(self.symbols)) * 5
                )
                self.finish(score, "8 pairs", "win", f"All pairs matched in {self.moves} moves.")
        else:
            self.status.configure(text=f"Moves: {self.moves}. Try to remember the cards.")
            self.window.after(700, lambda: self._hide(first, second))

    def _hide(self, first: int, second: int) -> None:
        if self.finished:
            return
        for index in (first, second):
            if index not in self.matched:
                self.buttons[index].configure(text="?", state="normal")
