"""Persisted game-session model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GameSession:
    session_id: int
    player_id: int
    username: str
    game_name: str
    score: int
    duration_seconds: float
    difficulty: str
    result: str
    played_at: str
    note: str = ""
