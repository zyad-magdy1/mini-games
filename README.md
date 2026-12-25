# Mini Interactive Games Hub

**Course:** IT301 – Advanced Programming Tools  
**Team members:** [Add team member names and student IDs]

## Project description

Mini Interactive Games Hub is a desktop application built with Python, Tkinter/ttk, and SQLite. Players can create profiles, play four mini games, and review persistent scores, achievements, leaderboards, statistics, and session history. A CSV export supports simple reporting.

## Requirements and installation

- Python 3.10 or newer
- Tkinter (included with most standard Python installations; on some Linux distributions install the OS package `python3-tk`)
- SQLite (included through Python's `sqlite3` module)
- No required third-party packages
- Optional charting extension dependency listed in `requirements.txt`: matplotlib

From the project directory:

```text
python -m pip install -r requirements.txt
python main.py
```

The dashboard currently draws its charts using a Tkinter Canvas, so matplotlib is not needed to run the project. To run automated tests:

```text
python -m unittest discover -s tests -v
```

## Database setup

On first launch, `DatabaseManager.create_database()` executes `database/schema.sql`, enables SQLite foreign-key checks, and seeds the games table. The database file `mini_games_hub.db` is created in the current working directory. Player deletion cascades to that player's sessions and achievements. All runtime SQL values use parameterized queries.

## Main features

- Player registration and selection, profile editing, and confirmed deletion
- Number Guessing (easy, medium, hard), Tic-Tac-Toe vs. a simple AI, Memory Match, and best-of-three Rock-Paper-Scissors
- Saved scores, duration, difficulty, result, and date for completed games
- Searchable leaderboard with game, player, difficulty, and date filters
- Player session history with editable notes and session deletion
- Per-player games-played, win-rate, best-score, average-score, and per-game score chart
- First Win, 10 Games Played, and Perfect Memory Game achievements
- CSV export and application log file

## Project structure

```text
main.py
database/   schema.sql, db_manager.py
models/     player.py, session.py
games/      base_game.py and four game implementations
gui/        app and feature-specific Tkinter pages
utils/      validators, exporter, logger
tests/      unittest coverage for validation and database behavior
data/       sample words for a possible word-scramble extension
REPORT.md   test cases, diagrams, and discussion preparation
```

## Usage

1. Start the app and register a player in **Players**. The new player is selected automatically.
2. Choose a game in **Games** and finish the round. Results are saved automatically.
3. Browse **Leaderboard**, **History**, and **Statistics** to review activity.
4. Use **Settings / Export** to write all sessions to a CSV file.

## Design notes

The GUI, persistence, validation, and game rules are separate modules. `BaseGame` centralizes timer and result saving for the four game subclasses. `DatabaseManager` owns all SQL operations. The report diagrams, short test-case table, and likely discussion questions are in [REPORT.md](./REPORT.md).
