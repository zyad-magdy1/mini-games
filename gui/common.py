"""Small reusable GUI helpers."""

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk


def show_database_error(error: Exception, parent: tk.Misc) -> None:
    if isinstance(error, sqlite3.IntegrityError):
        message = (
            "This change conflicts with existing data. Check that the username or email is unique "
            "and that all required records still exist."
        )
    else:
        message = f"The requested change could not be completed.\n{error}"
    messagebox.showerror(
        "Database error",
        message,
        parent=parent,
    )


def selected_id(tree: ttk.Treeview) -> int | None:
    selection = tree.selection()
    if not selection:
        return None
    try:
        return int(selection[0])
    except ValueError:
        return None
