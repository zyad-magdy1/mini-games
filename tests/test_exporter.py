"""CSV session report tests."""

import csv
import tempfile
import unittest
from pathlib import Path

from utils.exporter import export_sessions_csv


class ExporterTests(unittest.TestCase):
    def test_sessions_are_written_with_headers_and_reported_count(self) -> None:
        rows = [
            {
                "session_id": 7,
                "username": "player_one",
                "game_name": "Number Guessing",
                "score": 80,
                "duration_seconds": 12.5,
                "difficulty": "easy",
                "result": "win",
                "played_at": "2026-12-25 10:00:00",
                "note": "Nice round",
            }
        ]
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / "report.csv"
            count = export_sessions_csv(rows, destination)
            with destination.open("r", newline="", encoding="utf-8") as csv_file:
                exported = list(csv.DictReader(csv_file))
        self.assertEqual(count, 1)
        self.assertEqual(exported[0]["username"], "player_one")
        self.assertEqual(exported[0]["note"], "Nice round")


if __name__ == "__main__":
    unittest.main()
