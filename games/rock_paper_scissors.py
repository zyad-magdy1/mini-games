"""Best-of-three Rock-Paper-Scissors game."""

import random
import tkinter as tk
from tkinter import ttk

from games.base_game import BaseGame


class RockPaperScissorsGame(BaseGame):
    game_name = "Rock-Paper-Scissors"
    choices = ("Rock", "Paper", "Scissors")

    def build(self) -> None:
        ttk.Label(self.content, text="Rock-Paper-Scissors", style="Title.TLabel").pack(pady=8)
        ttk.Label(self.content, text="Best of 3 rounds").pack(pady=3)
        self.status = ttk.Label(self.content, text="Choose your move.")
        self.status.pack(pady=12)
        self.score_label = ttk.Label(self.content, text="You 0  -  0 Computer")
        self.score_label.pack(pady=8)
        self.player_wins = 0
        self.computer_wins = 0
        self.rounds = 0
        controls = ttk.Frame(self.content)
        controls.pack(pady=12)
        for choice in self.choices:
            ttk.Button(
                controls, text=choice, command=lambda move=choice: self.play_round(move)
            ).pack(side="left", padx=5, ipadx=8, ipady=6)

    def play_round(self, player_choice: str) -> None:
        if self.finished:
            return
        computer_choice = random.choice(self.choices)
        self.rounds += 1
        if player_choice == computer_choice:
            outcome = "Draw"
        elif (player_choice, computer_choice) in (
            ("Rock", "Scissors"),
            ("Paper", "Rock"),
            ("Scissors", "Paper"),
        ):
            outcome = "You win the round!"
            self.player_wins += 1
        else:
            outcome = "Computer wins the round."
            self.computer_wins += 1
        self.status.configure(
            text=f"You chose {player_choice}; computer chose {computer_choice}. {outcome}"
        )
        self.score_label.configure(
            text=f"You {self.player_wins}  -  {self.computer_wins} Computer"
        )
        if self.player_wins == 2 or self.computer_wins == 2 or self.rounds == 3:
            if self.player_wins > self.computer_wins:
                result, summary = "win", "You won the series!"
            elif self.player_wins < self.computer_wins:
                result, summary = "loss", "The computer won the series."
            else:
                result, summary = "draw", "The series is a draw."
            self.finish(self.player_wins, "best of 3", result, summary)
