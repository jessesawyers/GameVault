# GameVault contributor instructions

## Project and scope

GameVault is an offline video game library manager for the IS 4010 final project. It supports adding, editing, removing, searching, filtering, sorting, statistics, and random recommendations through a CLI, interactive terminal menu, and desktop window.

Use Python 3.12, uv, Rich, pytest, and the standard library, including argparse, dataclasses, pathlib, json, and tkinter/ttk. Keep the implementation beginner-readable. New dependencies and scope changes require user approval. Preserve the CLI for the course requirement.

Games and playtime are entered manually. Completion tracking, launcher imports, background monitoring, APIs, databases, authentication, cloud services, and game launching are outside the current scope. README future ideas are aspirations, not authorization to implement new features. Do not commit or push without explicit authorization.

## Setup and verification

Run from the repository root:

```text
uv python install 3.12
uv sync --locked
uv run gamevault --help
uv run gamevault
uv run gamevault gui
uv run pytest -ra
```

`uv run python -m gamevault` is an alternative entry point. Desktop widgets require Tk and a graphical display; `uv run python -m tkinter` checks availability. Use the system's default font family, retaining Cmd+F/Cmd+N on macOS and Ctrl+F/Ctrl+N on Windows.

## File responsibilities

| Location | Responsibility |
| --- | --- |
| `src/gamevault/__init__.py`, `__main__.py` | Console and module entry points |
| `cli.py` | argparse parsing and direct command dispatch |
| `menu.py` | Interactive terminal prompts |
| `gui.py` | Desktop table, forms, filters, statistics, and recommendation dialog |
| `models.py` | Game and LibraryData dataclasses and validation |
| `storage.py` | JSON loading, validation, and safe saving |
| `library.py` | CRUD, search, filters, sorting, and recommendations |
| `genres.py` | Broad categories derived from genre keywords |
| `stats.py` | Statistics calculations |
| `display.py` | Rich terminal presentation |
| `tests/` | Automated tests with sample data and temporary files |
| `.github/workflows/tests.yml` | Windows and macOS test workflow |

Application modules in this table live in `src/gamevault/`. Keep business logic independent of prompts and widgets; all interfaces must share library, storage, and statistics functions. The console script `gamevault:main` wraps cli.main. Import GUI code lazily so terminal commands remain usable without Tk.

## Data and safe persistence

A game has a positive integer ID, title, platform, original genre description, hours played, optional rating, date added, and optional notes. Require nonempty trimmed title/platform/genre, finite nonnegative recorded hours, ratings from 1 to 10 (decimals allowed), and valid dates. Reject duplicate title/platform pairs without regard to case or surrounding whitespace.

Unknown hours are None in Python and null in JSON, displayed as Not recorded; zero is a known zero. Validate inputs and loaded data. Edits use a validated replacement and must not partially change a game. Preserve notes and dates on desktop edits, although these fields are hidden from the table and desktop forms.

The JSON object contains next_id and games. Never reuse IDs after deletion or reset next_id when the library becomes empty. Missing files return an empty library without creating a file. Reject malformed or invalid files without overwriting them. Saving revalidates data and uses a temporary file beside the target, followed by replacement. Preserve preexisting temporary files and report file errors clearly. Concurrent writers are outside scope.

Older files may contain a status field. Ignore it on load and omit it on the next successful save; loading alone must not rewrite files. Never reintroduce completion tracking.

## Interface behavior

- Running without a subcommand opens the terminal menu. Direct commands are add, edit, remove, list, stats, recommend, menu, and gui.
- Global --data PATH goes before the command; the default is library.json in the current directory.
- Add requires title, platform, and genre. Hours replace the total; --unknown-hours marks missing playtime. Edit supports clearing ratings and notes. CLI remove is immediate; menu and desktop removals require confirmation.
- Print success only after saving. CLI validation/storage errors exit 1, parsing errors exit 2, and success exits 0. Read-only actions never save or create a library.
- Menu actions reload data each time. Desktop mutations load fresh data and update the displayed state only after saving. Failed saves must not leave unsaved changes in the session. Canceling or interrupting unfinished input must not save it.
- Render user text literally in Rich output. Keep status, notes, and dates out of game tables.
- Terminal menu results are title A-Z. The desktop defaults to title A-Z. Title, Platform, Genre, Hours, and Rating headings are clickable: the first click on a column sorts descending and repeated clicks toggle direction. ID is also clickable but starts ascending to restore original entry order, then toggles descending. Show the active arrow and synchronize the Sort by dropdown, which supports both directions. Preserve active filters when sorting. Missing numeric values stay last. Clear filters resets desktop sorting.
- Title search uses a case-insensitive substring. Broad categories come from genres.py and can overlap. Keep original genres intact; do not infer details such as single-player. Custom genre keywords use case-insensitive substring matching. Combine filters with AND.
- Desktop and recommendation platform dropdowns are All platforms, Xbox, Epic, and Steam. Match slash-separated launcher labels individually, ignoring case and spaces. Keep combined labels in saved data. CLI list and terminal library filtering retain exact-platform matching; exact --genre remains supported alongside --category and --genre-contains.
- Recommendations choose from all matching games. Return a clear no-match result when none qualify.
- Statistics exclude unknown hours and unrated games from their respective calculations and disclose missing values. Genre counts reuse the filter categories; unmatched genres are Uncategorized. Explain that overlapping categories can exceed total games. Platform statistics keep combined labels as their own category.

## Tests and CI

Use pytest tmp_path and synthetic data. Cover valid behavior, invalid inputs, duplicates, safe edits, stable IDs, JSON round trips, corrupt files, failed saves, filters, missing values, recommendations, and interface workflows. Control random.choice in tests rather than relying on random outcomes. Run relevant tests while editing and the full suite before reporting completion.

The workflow runs Python 3.12 tests on Windows, Apple Silicon macOS, and Intel macOS for pushes to main, pull requests targeting main, and manual dispatch. It installs uv 0.12.5, synchronizes locked dependencies, checks Tk startup, and runs pytest. Keep the desktop check so missing GUI support fails visibly. Widget tests may skip on machines without a graphical display; report skips accurately. Verify actual hosted results before claiming platform compatibility or CI success.

## Conventions and protected data

Use clear snake_case names, focused functions, direct control flow, and useful type hints/docstrings. Avoid unnecessary abstractions and inline commentary. Explain changes and verification in chat. Keep changes reviewable and use meaningful commit messages when authorized, such as `feat: add genre filtering` or `ci: add macOS tests`.

Never overwrite, commit, or use the user's personal library as a test fixture. library.json, its temporary save, and private work/ imports and backups are ignored. Keep them ignored; check rules before adding storage filenames. Do not alter credentials, unrelated coursework, or user work. Keep uv.lock tracked and consistent with pyproject.toml.

README.md is the concise user guide: installation, both interfaces, working examples, expected results, and limitations. AI_USAGE.md is a short, factual account of assistance and the student's contributions; the student writes their own reflection. Do not invent experiences, testing results, or review claims.

The [course assignment](https://bgreenwell.github.io/is4010-website/project.html) requires a dedicated public repository, meaningful commits, complete README, at least five meaningful pytest tests, passing GitHub Actions on main, and separate AGENTS.md and AI_USAGE.md files. The student must understand the submitted code. Canvas supplies the exact deadline and accepts the public repository link.
