"""Tic-Tac-Toe against a small rule-based computer opponent."""

import random
import tkinter as tk
from tkinter import ttk

from games.base_game import BaseGame


class TicTacToeGame(BaseGame):
    game_name = "Tic-Tac-Toe"
    winning_lines = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
                     (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))

    def build(self) -> None:
        ttk.Label(self.content, text="Tic-Tac-Toe", style="Title.TLabel").pack(pady=8)
        ttk.Label(self.content, text="You are X. The computer is O.").pack(pady=4)
        self.status = ttk.Label(self.content, text="Your turn")
        self.status.pack(pady=8)
        self.board = [""] * 9
        grid = ttk.Frame(self.content)
        grid.pack(pady=12)
        self.cells: list[ttk.Button] = []
        for index in range(9):
            button = ttk.Button(
                grid, text=" ", width=8, command=lambda cell=index: self.play(cell)
            )
            button.grid(row=index // 3, column=index % 3, padx=4, pady=4, ipady=16)
            self.cells.append(button)

    def play(self, index: int) -> None:
        if self.finished or self.board[index]:
            return
        self._place(index, "X")
        if self._check_end("X"):
            return
        self.status.configure(text="Computer is thinking...")
        self.window.after(350, self.computer_turn)

    def computer_turn(self) -> None:
        if self.finished:
            return
        choice = self._best_move("O")
        self._place(choice, "O")
        if not self._check_end("O"):
            self.status.configure(text="Your turn")

    def _place(self, index: int, symbol: str) -> None:
        self.board[index] = symbol
        self.cells[index].configure(text=symbol, state="disabled")

    def _best_move(self, symbol: str) -> int:
        empty = [index for index, value in enumerate(self.board) if not value]
        for candidate in empty:
            self.board[candidate] = symbol
            if self._winner() == symbol:
                self.board[candidate] = ""
                return candidate
            self.board[candidate] = ""
        opponent = "X" if symbol == "O" else "O"
        for candidate in empty:
            self.board[candidate] = opponent
            if self._winner() == opponent:
                self.board[candidate] = ""
                return candidate
            self.board[candidate] = ""
        return 4 if 4 in empty else random.choice(empty)

    def _winner(self) -> str:
        for first, second, third in self.winning_lines:
            if self.board[first] and self.board[first] == self.board[second] == self.board[third]:
                return self.board[first]
        return ""

    def _check_end(self, symbol: str) -> bool:
        if self._winner():
            if symbol == "X":
                self.finish(100, "normal", "win", "You beat the computer!")
            else:
                self.finish(0, "normal", "loss", "The computer won this round.")
            return True
        if all(self.board):
            self.finish(50, "normal", "draw", "The game is a draw.")
            return True
        return False
