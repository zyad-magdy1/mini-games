"""Database CRUD, filtering, and achievement tests."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from database.db_manager import DatabaseManager


class DatabaseManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = DatabaseManager(Path(self.temp_dir.name) / "test.db")

    def tearDown(self) -> None:
        self.database.close()
        self.temp_dir.cleanup()

    def test_database_seeds_four_games_and_enables_foreign_keys(self) -> None:
        self.assertEqual(len(self.database.get_games()), 4)
        enabled = self.database.connection.execute("PRAGMA foreign_keys").fetchone()[0]
        self.assertEqual(enabled, 1)

    def test_player_create_read_update_and_delete(self) -> None:
        player_id = self.database.create_player("player_one", "one@example.com")
        self.assertEqual(self.database.get_player(player_id)["username"], "player_one")
        self.database.update_player(player_id, "updated_player", "new@example.com")
        self.assertEqual(self.database.get_player(player_id)["email"], "new@example.com")
        self.database.delete_player(player_id)
        self.assertIsNone(self.database.get_player(player_id))

    def test_duplicate_username_and_email_are_rejected_by_database(self) -> None:
        self.database.create_player("player_one", "one@example.com")
        for username, email in (
            ("player_one", "other@example.com"),
            ("PLAYER_ONE", "other@example.com"),
            ("player_two", "one@example.com"),
            ("player_two", "ONE@example.com"),
        ):
            with self.subTest(username=username, email=email), self.assertRaises(sqlite3.IntegrityError):
                self.database.create_player(username, email)

    def test_player_search_matches_username_and_email(self) -> None:
        self.database.create_player("blue_player", "blue@example.com")
        self.database.create_player("red_player", "red@example.com")
        self.assertEqual(len(self.database.get_players("blue")), 1)
        self.assertEqual(len(self.database.get_players("red@example")), 1)

    def test_session_save_filter_update_note_and_delete(self) -> None:
        player_id = self.database.create_player("player_one")
        session_id = self.database.save_session(
            player_id, "Number Guessing", 80, 9.5, "easy", "win"
        )
        rows = self.database.get_sessions(player_id=player_id, game_name="Number Guessing")
        self.assertEqual(rows[0]["session_id"], session_id)
        self.database.update_session_note(session_id, "Good round")
        self.database.update_session(session_id, 90, "medium", "win")
        changed = self.database.get_sessions(player_id=player_id)[0]
        self.assertEqual(changed["note"], "Good round")
        self.assertEqual(changed["score"], 90)
        self.database.delete_session(session_id)
        self.assertEqual(self.database.get_sessions(player_id=player_id), [])

    def test_session_rejects_negative_duration_and_unknown_game(self) -> None:
        player_id = self.database.create_player("player_one")
        with self.assertRaises(ValueError):
            self.database.save_session(player_id, "Number Guessing", 1, -1, "easy", "win")
        with self.assertRaises(ValueError):
            self.database.save_session(player_id, "Missing Game", 1, 1, "easy", "win")

    def test_leaderboard_filters_and_sorts_by_score(self) -> None:
        first = self.database.create_player("first_player")
        second = self.database.create_player("second_player")
        self.database.save_session(first, "Number Guessing", 40, 5, "easy", "win")
        self.database.save_session(second, "Number Guessing", 90, 6, "easy", "win")
        self.database.save_session(second, "Tic-Tac-Toe", 100, 6, "normal", "win")
        rows = self.database.get_leaderboard(game_name="Number Guessing", difficulty="easy")
        self.assertEqual([row["score"] for row in rows], [90, 40])
        self.assertEqual(len(self.database.get_leaderboard(player_search="first")), 1)

    def test_statistics_and_achievements(self) -> None:
        player_id = self.database.create_player("player_one")
        for _ in range(10):
            self.database.save_session(player_id, "Number Guessing", 80, 4, "easy", "win")
        stats = self.database.get_statistics(player_id)
        self.assertEqual(stats["games_played"], 10)
        self.assertEqual(stats["win_rate"], 100.0)
        titles = {item["title"] for item in self.database.get_achievements(player_id)}
        self.assertEqual(titles, {"First Win", "10 Games Played"})

    def test_deleting_player_cascades_to_sessions(self) -> None:
        player_id = self.database.create_player("player_one")
        self.database.save_session(player_id, "Tic-Tac-Toe", 100, 3, "normal", "win")
        self.database.delete_player(player_id)
        self.assertEqual(self.database.get_sessions(), [])


if __name__ == "__main__":
    unittest.main()
