"""SQLite persistence for players, games, sessions, and achievements."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from utils.validators import validate_email, validate_username


DEFAULT_GAMES = (
    ("Number Guessing", "Find the hidden number using as few guesses as possible."),
    ("Tic-Tac-Toe", "Play a game of Tic-Tac-Toe against the computer."),
    ("Memory Match", "Match all pairs of cards while keeping moves low."),
    ("Rock-Paper-Scissors", "Compete against the computer in a best-of series."),
)


class DatabaseManager:
    """Owns the SQLite connection and exposes parameterized data operations."""

    def __init__(self, database_path: str | Path = "mini_games_hub.db") -> None:
        self.database_path = str(database_path)
        self.connection = sqlite3.connect(self.database_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.create_database()

    def create_database(self) -> None:
        """Create all tables and seed the supported games on first run."""
        schema_path = Path(__file__).with_name("schema.sql")
        with schema_path.open("r", encoding="utf-8") as schema_file:
            self.connection.executescript(schema_file.read())
        self.connection.executemany(
            "INSERT OR IGNORE INTO games (game_name, description) VALUES (?, ?)",
            DEFAULT_GAMES,
        )
        self.connection.commit()

    def create_player(self, username: str, email: str = "") -> int:
        username = validate_username(username)
        email = email.strip() or None
        if email is not None:
            validate_email(email)
        cursor = self.connection.execute(
            "INSERT INTO players (username, email) VALUES (?, ?)",
            (username, email),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def get_players(self, search: str = "") -> list[dict[str, Any]]:
        query = (
            "SELECT player_id, username, email, created_at FROM players "
            "WHERE username LIKE ? OR COALESCE(email, '') LIKE ? ORDER BY username"
        )
        term = f"%{search.strip()}%"
        return [dict(row) for row in self.connection.execute(query, (term, term))]

    def get_player(self, player_id: int) -> dict[str, Any] | None:
        row = self.connection.execute(
            "SELECT player_id, username, email, created_at FROM players WHERE player_id = ?",
            (player_id,),
        ).fetchone()
        return dict(row) if row else None

    def update_player(self, player_id: int, username: str, email: str = "") -> None:
        username = validate_username(username)
        email = email.strip() or None
        if email is not None:
            validate_email(email)
        self.connection.execute(
            "UPDATE players SET username = ?, email = ? WHERE player_id = ?",
            (username, email, player_id),
        )
        self.connection.commit()

    def delete_player(self, player_id: int) -> None:
        self.connection.execute("DELETE FROM players WHERE player_id = ?", (player_id,))
        self.connection.commit()

    def get_games(self) -> list[dict[str, Any]]:
        return [
            dict(row)
            for row in self.connection.execute(
                "SELECT game_id, game_name, description FROM games ORDER BY game_name"
            )
        ]

    def save_session(
        self,
        player_id: int,
        game_name: str,
        score: int,
        duration_seconds: float,
        difficulty: str,
        result: str,
    ) -> int:
        duration = float(duration_seconds)
        if duration < 0:
            raise ValueError("Game duration cannot be negative.")
        if not difficulty.strip() or not result.strip():
            raise ValueError("Difficulty and result are required.")
        game = self.connection.execute(
            "SELECT game_id FROM games WHERE game_name = ?", (game_name,)
        ).fetchone()
        if game is None:
            raise ValueError(f"Unknown game: {game_name}")
        cursor = self.connection.execute(
            """INSERT INTO game_sessions
               (player_id, game_id, score, duration_seconds, difficulty, result)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                player_id,
                game["game_id"],
                int(score),
                duration,
                difficulty.strip() or "normal",
                result.strip() or "completed",
            ),
        )
        self.connection.commit()
        session_id = int(cursor.lastrowid)
        self.award_eligible_achievements(player_id, game_name, score, result)
        return session_id

    def get_sessions(
        self,
        player_id: int | None = None,
        game_name: str = "",
        search: str = "",
        difficulty: str = "",
        date_from: str = "",
        date_to: str = "",
    ) -> list[dict[str, Any]]:
        sql = """SELECT s.session_id, s.player_id, p.username, g.game_name, s.score,
                        s.duration_seconds, s.difficulty, s.result, s.played_at, s.note
                 FROM game_sessions s
                 JOIN players p ON p.player_id = s.player_id
                 JOIN games g ON g.game_id = s.game_id
                 WHERE (p.username LIKE ? OR g.game_name LIKE ?)"""
        params: list[Any] = [f"%{search.strip()}%", f"%{search.strip()}%"]
        if player_id is not None:
            sql += " AND s.player_id = ?"
            params.append(player_id)
        if game_name:
            sql += " AND g.game_name = ?"
            params.append(game_name)
        if difficulty:
            sql += " AND s.difficulty = ?"
            params.append(difficulty)
        if date_from:
            sql += " AND date(s.played_at) >= date(?)"
            params.append(date_from)
        if date_to:
            sql += " AND date(s.played_at) <= date(?)"
            params.append(date_to)
        sql += " ORDER BY s.played_at DESC, s.session_id DESC"
        return [dict(row) for row in self.connection.execute(sql, params)]

    def update_session_note(self, session_id: int, note: str) -> None:
        self.connection.execute(
            "UPDATE game_sessions SET note = ? WHERE session_id = ?",
            (note.strip(), session_id),
        )
        self.connection.commit()

    def update_session(self, session_id: int, score: int, difficulty: str, result: str) -> None:
        self.connection.execute(
            """UPDATE game_sessions SET score = ?, difficulty = ?, result = ?
               WHERE session_id = ?""",
            (int(score), difficulty.strip(), result.strip(), session_id),
        )
        self.connection.commit()

    def delete_session(self, session_id: int) -> None:
        self.connection.execute(
            "DELETE FROM game_sessions WHERE session_id = ?", (session_id,)
        )
        self.connection.commit()

    def get_leaderboard(
        self,
        game_name: str = "",
        player_search: str = "",
        difficulty: str = "",
        date_from: str = "",
        date_to: str = "",
    ) -> list[dict[str, Any]]:
        rows = self.get_sessions(
            game_name=game_name,
            search=player_search,
            difficulty=difficulty,
            date_from=date_from,
            date_to=date_to,
        )
        return sorted(rows, key=lambda row: (-row["score"], row["played_at"]))

    def get_statistics(self, player_id: int) -> dict[str, Any]:
        row = self.connection.execute(
            """SELECT COUNT(*) AS games_played,
                      SUM(CASE WHEN lower(result) = 'win' THEN 1 ELSE 0 END) AS wins,
                      MAX(score) AS best_score, AVG(score) AS average_score
               FROM game_sessions WHERE player_id = ?""",
            (player_id,),
        ).fetchone()
        stats = dict(row)
        stats["wins"] = stats["wins"] or 0
        stats["win_rate"] = (
            (stats["wins"] / stats["games_played"] * 100)
            if stats["games_played"]
            else 0.0
        )
        stats["best_score"] = stats["best_score"] or 0
        stats["average_score"] = stats["average_score"] or 0.0
        by_game = self.connection.execute(
            """SELECT g.game_name, COUNT(*) AS games_played, AVG(s.score) AS average_score
               FROM game_sessions s JOIN games g ON g.game_id = s.game_id
               WHERE s.player_id = ? GROUP BY g.game_name ORDER BY g.game_name""",
            (player_id,),
        )
        stats["by_game"] = [dict(item) for item in by_game]
        return stats

    def get_achievements(self, player_id: int) -> list[dict[str, Any]]:
        return [
            dict(row)
            for row in self.connection.execute(
                """SELECT title, earned_at FROM achievements
                   WHERE player_id = ? ORDER BY earned_at DESC""",
                (player_id,),
            )
        ]

    def award_eligible_achievements(
        self, player_id: int, game_name: str, score: int, result: str
    ) -> None:
        earned: set[str] = set()
        count_row = self.connection.execute(
            "SELECT COUNT(*) AS total FROM game_sessions WHERE player_id = ?",
            (player_id,),
        ).fetchone()
        if result.lower() == "win":
            earned.add("First Win")
        if count_row["total"] >= 10:
            earned.add("10 Games Played")
        if game_name == "Memory Match" and score >= 100:
            earned.add("Perfect Memory Game")
        self.connection.executemany(
            "INSERT OR IGNORE INTO achievements (player_id, title) VALUES (?, ?)",
            [(player_id, title) for title in earned],
        )
        self.connection.commit()

    def export_rows(self) -> list[dict[str, Any]]:
        return self.get_sessions()

    def close(self) -> None:
        self.connection.close()
