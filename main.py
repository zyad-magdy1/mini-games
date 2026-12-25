"""Launch Mini Interactive Games Hub."""

import logging
import sqlite3
import tkinter as tk
from tkinter import messagebox

from database.db_manager import DatabaseManager
from gui.app import GamesHubApp
from utils.logger import configure_logging


def main() -> int:
    configure_logging()
    database: DatabaseManager | None = None
    try:
        database = DatabaseManager()
        app = GamesHubApp(database)
        app.mainloop()
    except sqlite3.Error as error:
        logging.exception("Application startup or database failure")
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Mini Games Hub",
            f"The application could not open its database.\n{error}",
            parent=root,
        )
        root.destroy()
        if database is not None:
            database.close()
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
