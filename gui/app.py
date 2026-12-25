"""Main dashboard window, themed navigation, and active-player state."""

import logging
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from database.db_manager import DatabaseManager
from gui.games_frame import GamesFrame
from gui.history_frame import HistoryFrame
from gui.home_frame import HomeFrame
from gui.leaderboard_frame import LeaderboardFrame
from gui.players_frame import PlayersFrame
from gui.settings_frame import SettingsFrame
from gui.stats_frame import StatsFrame
from gui.theme import apply_theme, load_theme_preference, save_theme_preference
from gui.widgets import NavButton


class GamesHubApp(tk.Tk):
    """Desktop application shell and current-player coordinator."""

    NAV_ITEMS = (
        ("Home", "🏠"),
        ("Players", "👤"),
        ("Games", "🎮"),
        ("Leaderboard", "🏆"),
        ("History", "📜"),
        ("Statistics", "📊"),
        ("Settings / Export", "⚙️"),
    )
    PAGE_TITLES = {
        "Home": "Dashboard",
        "Players": "Player Profiles",
        "Games": "Choose a Game",
        "Leaderboard": "Leaderboard",
        "History": "Game History",
        "Statistics": "Statistics & Achievements",
        "Settings / Export": "Settings & Export",
    }

    def __init__(self, database: DatabaseManager | None = None) -> None:
        super().__init__()
        self.title("Mini Interactive Games Hub — IT301")
        self.geometry("1280x820")
        self.minsize(1000, 650)
        self.database = database or DatabaseManager()
        self.current_player: dict | None = None
        self.theme_name = load_theme_preference()
        self.colors = apply_theme(self, self.theme_name)
        self._build_layout()
        self.pages = {
            "Home": HomeFrame(self.content, self),
            "Players": PlayersFrame(self.content, self),
            "Games": GamesFrame(self.content, self),
            "Leaderboard": LeaderboardFrame(self.content, self),
            "History": HistoryFrame(self.content, self),
            "Statistics": StatsFrame(self.content, self),
            "Settings / Export": SettingsFrame(self.content, self),
        }
        self.nav_buttons: dict[str, NavButton] = {}
        self._build_navigation()
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.active_page: str | None = None
        self.show_page("Home")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self) -> None:
        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", padding=(14, 18, 14, 14))
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.configure(width=232)
        self.sidebar.pack_propagate(False)

        self.main_area = ttk.Frame(self, padding=0)
        self.main_area.pack(side="right", fill="both", expand=True)
        self.header = ttk.Frame(self.main_area, style="Header.TFrame", padding=(24, 16))
        self.header.pack(fill="x")
        self.header.columnconfigure(0, weight=1)
        self.page_title = ttk.Label(self.header, text="Dashboard", style="Heading.TLabel")
        self.page_title.grid(row=0, column=0, sticky="w")
        self.player_status = ttk.Label(
            self.header, text="👤  No player selected", style="SurfaceMuted.TLabel"
        )
        self.player_status.grid(row=0, column=1, sticky="e")
        self.content = ttk.Frame(self.main_area, padding=(20, 18))
        self.content.pack(fill="both", expand=True)

    def _build_navigation(self) -> None:
        ttk.Label(self.sidebar, text="🎲  GAME HUB", style="Brand.TLabel").pack(
            anchor="w", padx=8, pady=(2, 26)
        )
        for name, icon in self.NAV_ITEMS:
            button = NavButton(
                self.sidebar,
                text=f"{icon}   {name}",
                command=lambda page=name: self.show_page(page),
            )
            button.pack(fill="x", pady=3)
            self.nav_buttons[name] = button
        spacer = ttk.Frame(self.sidebar, style="Sidebar.TFrame")
        spacer.pack(fill="both", expand=True)
        ttk.Separator(self.sidebar).pack(fill="x", pady=(8, 12))
        self.exit_button = ttk.Button(
            self.sidebar, text="🚪   Exit", style="Danger.TButton", command=self._on_close
        )
        self.exit_button.pack(fill="x")
        ttk.Label(
            self.sidebar,
            text="IT301  •  ADVANCED TOOLS",
            style="SidebarMuted.TLabel",
        ).pack(anchor="w", padx=8, pady=(18, 0))

    def show_page(self, name: str) -> None:
        if self.active_page:
            self.pages[self.active_page].place_forget()
            self.nav_buttons[self.active_page].set_active(False)
        page = self.pages[name]
        page.place(relx=0, rely=0, relwidth=1, relheight=1)
        page.tkraise()
        self.nav_buttons[name].set_active(True)
        self.page_title.configure(text=self.PAGE_TITLES[name])
        self.active_page = name
        self.refresh_pages()

    def set_current_player(self, player_id: int | None) -> None:
        try:
            self.current_player = (
                self.database.get_player(player_id) if player_id is not None else None
            )
            self._refresh_header()
        except sqlite3.Error as error:
            logging.exception("Unable to select player")
            messagebox.showerror("Database error", str(error), parent=self)

    def _refresh_header(self) -> None:
        username = self.current_player["username"] if self.current_player else "No player selected"
        self.player_status.configure(text=f"👤  {username}")

    def set_theme(self, theme_name: str) -> None:
        if theme_name not in ("dark", "light"):
            raise ValueError(f"Unknown theme: {theme_name}")
        self.theme_name = theme_name
        self.colors = apply_theme(self, theme_name)
        self._refresh_header()
        self.refresh_pages()
        try:
            save_theme_preference(theme_name)
        except OSError as error:
            logging.exception("Unable to save theme preference")
            messagebox.showerror(
                "Theme not saved",
                f"The theme is active for this session, but could not be saved for next time.\n{error}",
                parent=self,
            )

    def refresh_pages(self) -> None:
        self._refresh_header()
        for page in self.pages.values():
            refresh = getattr(page, "refresh", None)
            if refresh:
                refresh()

    def _on_close(self) -> None:
        if messagebox.askyesno("Exit", "Close Mini Interactive Games Hub?", parent=self):
            self.database.close()
            self.destroy()
