# GameVault contributor instructions

## Purpose and current stage
GameVault is an offline Python CLI for managing a personal video game library across platforms. This is a solo IS 4010 final project. Models, validation, JSON storage, library operations, direct CLI commands, and Rich tables are implemented and tested. Statistics, recommendations, the interactive menu, and Steam import are still planned.

Phase 4 (CLI and Rich output) is implemented. Stop for review before Phase 5 (statistics and recommendations). Do not commit or push without explicit authorization. Preserve existing user work and explain changes and verification in chat.

## Approved features
1. Add, edit, and remove games.
2. Persist the library in local JSON.
3. Display the library in formatted Rich tables.
4. Search, sort, and filter games.
5. Manually track playtime and personal ratings.
6. Track completion status and backlog.
7. Recommend a random backlog game, optionally filtered by platform or genre.
8. Show library statistics.
9. Provide an interactive terminal menu.
10. Provide direct CLI commands.
11. Optionally import Steam playtime from local files, while keeping manual entry for every platform.

## Planned Steam import
Implement this as a separate section after the core interfaces, statistics, and recommendations, before final verification. Read a user-selected local Steam file without changing launcher files. First verify the available VDF data and game-ID matching using sample files; do not assume complete or current playtime is available for every game. Keep parsing separate from library operations, with a proposed `steam_import.py` module.

Preview matches and playtime changes before applying them. Convert verified source units to hours, update totals rather than adding them repeatedly, and leave unmatched or invalid entries unchanged with a clear explanation. Require an explicit mapping when a Steam game cannot be matched confidently. Use synthetic fixtures in tests, including malformed files, missing playtime, unmatched IDs, unit conversion, and repeat imports. Do not read real launcher/account files during automated tests. Any new dependency still needs approval.

Manual playtime entry remains supported for Steam, Epic, Xbox, and other platforms. Epic and Xbox parsing are future ideas, not part of the current implementation scope. This import is user-triggered; background playtime monitoring and external APIs remain outside scope.

## Stack and setup
Use Python 3.12, uv, Rich, pytest, and the standard library: argparse, dataclasses, pathlib, and json. Do not add dependencies without justification and user approval. Keep uv.lock in version control.

From the repository root:
```text
uv sync --locked
uv run python --version
uv run pytest --version
uv run gamevault
uv run pytest
```
Use `uv run gamevault --help` or `uv run python -m gamevault --help`. No command shows help until the interactive menu is implemented. Supported commands: add, edit, remove, and list. Tests cover models, storage, library operations, and the CLI in `tests/`.

CLI options: `--data PATH` goes before the command and defaults to `library.json` in the current directory. Add requires `--title`, `--platform`, and `--genre`. Add/edit support `--status`, `--hours` (total hours, not an increment), `--rating`, and `--notes`. Edit takes an ID and supports `--clear-rating` and `--clear-notes`; remove takes an ID and deletes immediately. List supports search, platform/genre/status filters, `--sort`, and `--descending`. Parsing errors exit 2; data/storage errors print to stderr and exit 1; success exits 0. Only successful mutation commands save; listing and help never create a library file.

## Architecture
Use the existing `src/gamevault/` package. Proposed responsibilities:

| File | Responsibility |
| --- | --- |
| `__init__.py` | Console entry point wrapper calling cli.main |
| `__main__.py` | Module entry point |
| `cli.py` | argparse parsing and direct command dispatch |
| `menu.py` | Interactive prompts and menu dispatch |
| `models.py` | Dataclasses and validation |
| `storage.py` | JSON loading and safe saving |
| `library.py` | CRUD, search, filter, sort, and recommendations |
| `stats.py` | Statistics calculations |
| `display.py` | Rich terminal presentation |
| `tests/` | Meaningful pytest tests, organized by behavior |
| `.github/workflows/` | Automated test workflow, added in Phase 8 |

Keep business logic independent of prompts and Rich output. Both interfaces must call the same underlying functionality. The console script remains `gamevault:main`, a wrapper for cli.main. The module entry point exits with the same return code. Rich output must render user text literally, without interpreting it as markup. Keep command success messages after saving succeeds.

`models.py` provides `Game` and `LibraryData` (default: next_id=1, empty games list). Storage exposes `load_library(path)` and `save_library(library, path)`, defaulting to `library.json`, and raises `StorageError` on invalid data or file errors. Stored games require all fields. Missing files return an empty library without creating a file. Saving revalidates mutable games and checks existing data before replacing it. A preexisting `.tmp` file causes an error and is preserved.

`library.py` exposes `add_game`, `get_game`, `edit_game`, `remove_game`, and `find_games`, each taking LibraryData first. Mutations happen in memory; callers explicitly save afterward. IDs are allocated only after successful validation and never reset on deletion. Edits use a validated replacement and preserve ID/date added. Business errors raise ValueError. Title search is a case-insensitive substring; platform/genre filters are case-insensitive exact matches; status uses the defined lowercase values. Filters combine with AND. Sorting defaults to title, supports descending order, leaves unrated games last, and does not reorder the stored list. Interfaces should use these functions rather than directly editing game attributes.

## Data and validation
Each game has a unique positive integer ID, title, platform, genre, status, hours played, optional numeric rating (1–10, decimals allowed), date added, and optional notes. Status is one of `backlog`, `playing`, `completed`, or `dropped`.

Unknown playtime is `None` in Python and `null` in JSON, displayed as `Not recorded`; zero remains a known zero. Add/edit accept `--unknown-hours` as an alternative to `--hours`. Unknown hours sort last in either direction. Future statistics must distinguish unknown from zero, exclude unknowns from numeric calculations, and disclose missing playtime. Existing libraries with integer ratings and numeric hours remain compatible.

The user has imported a personal library into ignored `library.json`. Preserve it during development. Private import work and backups are in ignored `work/`; never commit them or use them as test fixtures. Imported games use backlog as agreed without inferring playing/completed status. Combined launcher names are kept verbatim, and supplied rating symbols are preserved in notes without guessing their meanings.

Use a JSON object containing `next_id` and `games`. Persist `next_id` so deleting a game never causes its ID to be reused. Validate loaded data as well as user input: nonempty trimmed title/platform/genre, finite nonnegative hours, valid status, valid IDs, optional rating in range, and a valid date. Reject duplicate title/platform pairs using trimmed, case-insensitive comparisons. Reject invalid edits without partially changing a game.

Use `library.json` as the planned local default. Missing files mean an empty library; malformed JSON or invalid stored data must produce a clear error without overwriting the original. Save with a temporary file beside the target and atomic replacement where supported. Handle filesystem errors clearly. Never use a real personal library in tests. Concurrent writers are outside scope.

## Style and scope
Use simple, beginner-readable Python: clear snake_case names, small focused functions, direct control flow, and useful type hints/docstrings. The user does not need inline notes; avoid unnecessary comments and abstractions.

Do not introduce databases, external APIs, authentication, cloud services, game launching, automatic playtime tracking, or a graphical interface. Do not modify unrelated coursework, credentials, or personal library data. Before changing configuration, inspect it and stay within the authorized phase. Keep local library files, temporary saves, environment files, and test caches ignored; review ignore rules if storage filenames change.

## Tests and verification
Target about 20 meaningful tests; the course minimum is five tests covering core logic. Cover CRUD, duplicates, validation boundaries, stable IDs after deletion, JSON round trips, missing/corrupt files, failed saves, empty results, statistics, and recommendations. Use pytest `tmp_path` for storage tests. Make random behavior testable without fragile probabilistic assertions.

Run the relevant tests during a phase and the complete suite before reporting completion. Report actual commands, outcomes, and limitations; never invent results. Do not treat a no-tests result as a passing suite. In Phase 8 configure GitHub Actions to install locked dependencies and run all tests on every push to `main`.

## Incremental roadmap
1. Initialization and documentation.
2. Data models and JSON storage (implemented).
3. Core library management (implemented).
4. Direct CLI commands and Rich output (implemented; awaiting review).
5. Statistics and recommendations.
6. Interactive terminal menu.
7. Optional local Steam playtime import.
8. Documentation, CI, and final verification.

During Phase 8, keep README.md concise and focused on the application's purpose, installation, and usage. Replace the scaffold greeting and proposed commands with verified working examples and actual expected output. Include at least two or three realistic examples showing different features or flags, and add links for installing Git and uv. Do not add architecture details, the development roadmap, or a course checklist to the README; keep contributor guidance here.

Complete only the authorized phase, explain the code and verification, and wait for review before moving on. Use meaningful commits when authorized, with clear messages such as `feat: add JSON storage` or `test: cover duplicate games`.

## Course deliverables
Source: https://bgreenwell.github.io/is4010-website/project.html (reviewed November 27, 2026).

Deliver a standalone CLI built from scratch in a public GitHub repository created for this project, with meaningful ongoing commits. README must explain purpose, installation, usage, expected output, and at least two or three realistic examples. Include at least five meaningful pytest tests and a passing GitHub Actions workflow on pushes to `main`.

Keep root `AGENTS.md` forward-looking and root `AI_USAGE.md` a concise, factual summary of AI assistance and the student's contributions. Summarize tools and development areas rather than logging every phase, command, or environment error. Include concrete corrections and lessons when relevant; never fabricate reflections or claim the user reviewed code without confirmation. The student must understand and be able to explain every submitted line. Submit the public repository link through Canvas; Canvas provides the exact deadline.
