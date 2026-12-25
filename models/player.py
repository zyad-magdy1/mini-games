"""Player model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Player:
    player_id: int
    username: str
    email: str | None
    created_at: str
