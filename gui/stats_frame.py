"""Player statistics, theme-aware Matplotlib charts, and achievements."""

import logging
import sqlite3
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from gui.common import show_database_error
from gui.theme import PADDING_M, PADDING_S
from gui.widgets import RoundedCard, style_treeview


class StatsFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app: tk.Misc) -> None:
        super().__init__(parent)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)
        ttk.Label(self, text="Performance & achievements", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.player_label = ttk.Label(self, text="", style="Muted.TLabel")
        self.player_label.grid(row=1, column=0, sticky="w", pady=(4, PADDING_S))
        self.metrics = ttk.Label(self, text="", style="Heading.TLabel")
        self.metrics.grid(row=2, column=0, sticky="w", pady=(0, PADDING_M))

        self.chart_card = RoundedCard(self, padding=PADDING_S)
        self.chart_card.grid(row=3, column=0, sticky="nsew", pady=(0, PADDING_M))
        self.chart_widget: FigureCanvasTkAgg | None = None
        self.achievement_card = RoundedCard(self, padding=PADDING_M)
        self.achievement_card.grid(row=4, column=0, sticky="ew")
        ttk.Label(self.achievement_card, text="Achievements", style="SurfaceHeading.TLabel").pack(
            anchor="w", pady=(0, PADDING_S)
        )
        self.achievement_tree = ttk.Treeview(
            self.achievement_card, columns=("title", "earned_at"), show="headings", height=3
        )
        self.achievement_tree.heading("title", text="Achievement")
        self.achievement_tree.heading("earned_at", text="Earned")
        self.achievement_tree.column("title", width=240, anchor="w")
        self.achievement_tree.column("earned_at", width=220, anchor="w")
        self.achievement_tree.pack(fill="x")
        style_treeview(self.achievement_tree, app.colors)

    def refresh(self) -> None:
        for item in self.achievement_tree.get_children():
            self.achievement_tree.delete(item)
        player = self.app.current_player
        self.player_label.configure(
            text=f"Player  •  {player['username']}" if player else "Select a player to view statistics."
        )
        if not player:
            self.metrics.configure(text="")
            self._draw_charts([], [])
            return
        try:
            player_id = player["player_id"]
            stats = self.app.database.get_statistics(player_id)
            sessions = self.app.database.get_sessions(player_id=player_id)
            self.metrics.configure(
                text=(
                    f"Games  {stats['games_played']}     •     "
                    f"Win rate  {stats['win_rate']:.1f}%     •     "
                    f"Best score  {stats['best_score']}     •     "
                    f"Average  {stats['average_score']:.1f}"
                )
            )
            self._draw_charts(stats["by_game"], sessions)
            achievements = self.app.database.get_achievements(player_id)
            for index, achievement in enumerate(achievements):
                self.achievement_tree.insert(
                    "", "end",
                    values=(achievement["title"], achievement["earned_at"]),
                    tags=("even" if index % 2 == 0 else "odd",),
                )
            if not achievements:
                self.achievement_tree.insert("", "end", values=("No achievements yet", "Play a game to earn one"))
            style_treeview(self.achievement_tree, self.app.colors)
        except sqlite3.Error as error:
            logging.exception("Unable to load statistics")
            show_database_error(error, self)

    def _draw_charts(self, games: list[dict], sessions: list[dict]) -> None:
        if self.chart_widget:
            self.chart_widget.get_tk_widget().destroy()
        colors = self.app.colors
        figure = Figure(figsize=(9.4, 4.1), dpi=100, constrained_layout=True)
        figure.patch.set_facecolor(colors["surface"])
        axes = figure.subplots(2, 2)
        self._style_axis(axes)

        names = [game["game_name"] for game in games]
        counts = [game["games_played"] for game in games]
        axes[0, 0].bar(names, counts, color=colors["secondary"])
        axes[0, 0].set_title("Games played by game", color=colors["text_primary"])
        axes[0, 0].tick_params(axis="x", labelrotation=12)
        for label in axes[0, 0].get_xticklabels():
            label.set_ha("right")
        axes[0, 0].set_ylabel("Sessions", color=colors["text_muted"])

        ordered_sessions = list(reversed(sessions))
        scores = [row["score"] for row in ordered_sessions]
        labels = [str(row["played_at"])[:10] for row in ordered_sessions]
        axes[0, 1].plot(
            range(1, len(scores) + 1), scores,
            color=colors["primary"], marker="o", linewidth=2,
        )
        axes[0, 1].set_title("Score over time", color=colors["text_primary"])
        axes[0, 1].set_xlabel("Session", color=colors["text_muted"])
        axes[0, 1].set_ylabel("Score", color=colors["text_muted"])
        if scores:
            tick_step = max(1, len(scores) // 5)
            positions = list(range(0, len(scores), tick_step))
            axes[0, 1].set_xticks([position + 1 for position in positions])
            axes[0, 1].set_xticklabels([labels[position] for position in positions], rotation=15, ha="right")

        result_counts = {
            result: sum(1 for row in sessions if row["result"].lower() == result)
            for result in ("win", "loss", "draw")
        }
        if sum(result_counts.values()):
            axes[1, 0].pie(
                list(result_counts.values()),
                labels=[f"{result.title()} ({count})" for result, count in result_counts.items()],
                colors=(colors["plot_win"], colors["plot_loss"], colors["plot_draw"]),
                startangle=90,
                wedgeprops={"width": 0.42, "edgecolor": colors["surface"]},
                textprops={"color": colors["text_primary"]},
            )
            axes[1, 0].set_title("Results breakdown", color=colors["text_primary"])
        else:
            axes[1, 0].text(
                0.5, 0.5, "Play a game to see results",
                color=colors["text_muted"], ha="center", va="center",
            )
            axes[1, 0].set_title("Results breakdown", color=colors["text_primary"])
            axes[1, 0].set_axis_off()

        axes[1, 1].bar(
            names,
            [game["average_score"] for game in games],
            color=colors["accent"],
        )
        axes[1, 1].set_title("Average score by game", color=colors["text_primary"])
        axes[1, 1].set_ylabel("Average score", color=colors["text_muted"])
        axes[1, 1].tick_params(axis="x", labelrotation=12)
        for label in axes[1, 1].get_xticklabels():
            label.set_ha("right")
        if not games:
            for axis in (axes[0, 0], axes[0, 1], axes[1, 1]):
                axis.text(
                    0.5, 0.5, "No sessions yet",
                    color=colors["text_muted"], ha="center", va="center",
                    transform=axis.transAxes,
                )
        self.chart_widget = FigureCanvasTkAgg(figure, master=self.chart_card)
        self.chart_widget.draw()
        self.chart_widget.get_tk_widget().pack(fill="both", expand=True)

    def _style_axis(self, axes) -> None:
        colors = self.app.colors
        for row in axes:
            for axis in row:
                axis.set_facecolor(colors["surface"])
                axis.tick_params(colors=colors["text_muted"], labelsize=8)
                axis.grid(axis="y", color=colors["plot_grid"], alpha=0.45)
                for spine in axis.spines.values():
                    spine.set_color(colors["border"])
