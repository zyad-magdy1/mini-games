"""Application logging configuration."""

import logging
from pathlib import Path


def configure_logging() -> None:
    logging.basicConfig(
        filename=Path("mini_games_hub.log"),
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )
