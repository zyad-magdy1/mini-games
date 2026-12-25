"""CSV report export helpers."""

import csv
from pathlib import Path
from typing import Any


def export_sessions_csv(rows: list[dict[str, Any]], destination: str | Path) -> int:
    """Write session rows to a UTF-8 CSV file and return the number of records."""
    columns = (
        "session_id",
        "username",
        "game_name",
        "score",
        "duration_seconds",
        "difficulty",
        "result",
        "played_at",
        "note",
    )
    with Path(destination).open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
