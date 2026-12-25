# IT301 project report notes

## Test cases

| Feature | Input | Expected result |
|---|---|---|
| Register player | Username `sam_01`, valid email | Player is stored and selected |
| Validate username | Two-character username | Form rejects it with a friendly validation message |
| Prevent duplicate account | Reuse an existing username or email | SQLite rejects the duplicate; the app reports the error |
| Save game result | Finish a game while signed in | Score, duration, difficulty, result, and time appear in history |
| Filter leaderboard | Select Number Guessing and `easy` | Only matching sessions are listed, highest score first |
| Edit session note | Enter `Personal best` for a history row | The note remains visible after refreshing history |
| Delete player | Confirm deletion for a selected player | Player and dependent sessions/achievements are deleted |
| Export report | Choose a destination ending in `.csv` | CSV header and session rows are written; app confirms record count |

## Use Case Diagram

**Description:** A player registers/selects their account, plays games, and can consult their history, leaderboard, statistics, achievements, and exportable report. The player can also update profile details or delete the account.

```mermaid
flowchart LR
    Player([Player])
    Register((Register / select profile))
    Edit((Edit or delete profile))
    Play((Play mini game))
    History((View / edit history))
    Leaderboard((View filtered leaderboard))
    Stats((View statistics / achievements))
    Export((Export CSV report))
    Player --- Register
    Player --- Edit
    Player --- Play
    Player --- History
    Player --- Leaderboard
    Player --- Stats
    Player --- Export
```

## ER Diagram

**Description:** One player can have many game sessions and achievements. Each session refers to one seeded game. Deleting a player cascades to related sessions and achievements. An additional `note` field on a session supports history annotations.

```mermaid
erDiagram
    PLAYERS ||--o{ GAME_SESSIONS : plays
    GAMES ||--o{ GAME_SESSIONS : identifies
    PLAYERS ||--o{ ACHIEVEMENTS : earns
    PLAYERS {
        integer player_id PK
        string username UK
        string email UK
        timestamp created_at
    }
    GAMES {
        integer game_id PK
        string game_name UK
        string description
    }
    GAME_SESSIONS {
        integer session_id PK
        integer player_id FK
        integer game_id FK
        integer score
        real duration_seconds
        string difficulty
        string result
        timestamp played_at
        string note
    }
    ACHIEVEMENTS {
        integer achievement_id PK
        integer player_id FK
        string title
        timestamp earned_at
    }
```

## System Architecture Diagram

**Description:** Tkinter pages collect input and display data. Game subclasses implement game rules and use `BaseGame` to time and persist results. The database manager validates player data and owns all parameterized SQLite operations. Utilities provide validation, CSV output, and logging.

```mermaid
flowchart TB
    User([Player])
    subgraph Presentation["Tkinter / ttk presentation"]
        App[Application navigation]
        Pages[Players, Games, Leaderboard, History, Statistics, Export]
    end
    subgraph Logic["Application and game logic"]
        Base[BaseGame]
        Games[Number Guessing / Tic-Tac-Toe / Memory / RPS]
        Validators[Input validators]
        Exporter[CSV exporter]
    end
    DBM[DatabaseManager]
    DB[(SQLite database)]
    Logs[Log file]
    User --> App --> Pages
    Pages --> Validators
    Pages --> DBM
    Pages --> Games
    Games --> Base --> DBM
    Pages --> Exporter
    Exporter --> DBM
    DBM --> DB
    App -. errors .-> Logs
```

## Likely discussion questions

1. **Why separate GUI, games, and database code?**  
   Each module has one main responsibility, which makes testing and future changes easier.
2. **Why use SQLite?**  
   It is built into Python, stores data locally in one file, and is suitable for a single-user desktop project.
3. **How are SQL injection risks reduced?**  
   Runtime values are passed as `?` parameters instead of being concatenated into SQL strings.
4. **How does inheritance appear in the project?**  
   Each game subclasses `BaseGame` and shares its timer, window setup, and result-saving method.
5. **How does the Tic-Tac-Toe computer choose a move?**  
   It first looks for a winning move, then a move that blocks the player, then chooses center or a random open cell.
6. **How are duplicate accounts prevented?**  
   Username and email have SQLite unique constraints, and username/email input is validated before insertion.
7. **How are achievements awarded?**  
   After a result is saved, the database manager checks win status, total game count, and perfect-memory score; unique player/title pairs prevent duplicates.
8. **How would you add another game?**  
   Create a `BaseGame` subclass, add its display name to the seeded game catalog, register it in the games page, and call `finish()` at game end.
