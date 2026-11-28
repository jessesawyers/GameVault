# GameVault contributor instructions

## Purpose and current stage
GameVault is an offline Python CLI for managing a personal video game library across platforms. This is a solo IS 4010 final project. The approved features are implemented, including the interactive menu. The desktop GUI is also implemented. Final documentation, CI, and verification remain.

The application and user-authorized desktop GUI are implemented. Final verification is in progress: the CI workflow is prepared locally and its first hosted run is pending. Final documentation cleanup remains. Do not commit or push without explicit authorization. Preserve existing user work and explain changes and verification in chat.

## Approved features
1. Add, edit, and remove games.
2. Persist the library in local JSON.
3. Display the library in formatted Rich tables.
4. Search, sort, and filter games.
5. Manually track playtime and personal ratings.
6. Recommend a random game, optionally filtered by platform or genre.
7. Show library statistics.
8. Provide an interactive terminal menu.
9. Provide direct CLI commands.
10. Provide a separate desktop UI using standard-library tkinter/ttk while retaining the course-required CLI.

Games and playtime are entered manually. Launcher imports, background tracking, and external APIs are outside scope.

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
Use `uv run gamevault` to open the interactive menu, or `uv run gamevault --help` for direct command usage. `uv run python -m gamevault` is also supported. Commands: add, edit, remove, list, stats, recommend, menu, and gui. Tests cover models, storage, library operations, statistics, recommendations, the CLI, and the menu in `tests/`.

CLI options: `--data PATH` goes before the command and defaults to `library.json` in the current directory. Add requires `--title`, `--platform`, and `--genre`. Add/edit support `--hours` (total hours, not an increment), `--rating`, and `--notes`. Edit takes an ID and supports `--clear-rating` and `--clear-notes`; remove takes an ID and deletes immediately. List supports search and platform/genre filters, `--sort`, and `--descending`. Parsing errors exit 2; data/storage errors print to stderr and exit 1; success exits 0. Only successful mutation commands save; listing and help never create a library file.

## Architecture

`gui.py` uses tkinter/ttk without new dependencies. Use TkDefaultFont family instead of a Windows-only font, and keep Cmd+F/Cmd+N shortcuts on macOS alongside Ctrl shortcuts. Mac hosted test results must be verified before claiming confirmed macOS compatibility. Launch with `uv run gamevault gui` (global --data goes before gui). GUI imports are lazy in cli.py so terminal commands work without Tk. GameVaultApp holds a read-only view of the library; save_game and remove_selected load fresh data, call existing library functions, save, and only then replace the displayed state. Forms preserve hidden notes/date added on edits, show inline validation errors, and stay open after failed saves. Removals need confirmation. The desktop theme uses charcoal backgrounds, white text, grayscale controls and selection states across the main window and dialogs. Live filters combine title search, individual launcher matching, broad category, and custom genre keyword. The GUI Sort by dropdown defaults to Title A-Z and also supports platform, rating, and hours played descending, keeping missing values last. Clear filters resets sorting to Title A-Z. Terminal menu results still stay A-Z. Both desktop library and recommendation launcher choices are All platforms/Xbox/Epic/Steam and match slash-separated labels. Keep hybrid strings in saved data and table rows, not dropdown options. Statistics reuse calculate_stats. Do not use the personal library in automated tests. Widget tests require Tk and a desktop display and skip when unavailable; pure form-validation tests cover input conversion.

`menu.run_menu(path)` provides numbered actions through the same library, storage, statistics, and display functions as the CLI. It reloads from disk for each action so a failed save does not leave unsaved state in the session. Startup load errors return through CLI error handling; action errors display and return to the menu. Removal needs confirmation. Blank edit inputs keep current values; ? sets unknown hours; - clears ratings/notes. Ctrl+C or EOF exits cleanly without saving unfinished input. Tests simulate answers using Console.input and temporary libraries, including a subprocess session; never use the personal library as a fixture.
Use the existing `src/gamevault/` package. Proposed responsibilities:

| File | Responsibility |
| --- | --- |
| `__init__.py` | Console entry point wrapper calling cli.main |
| `__main__.py` | Module entry point |
| `cli.py` | argparse parsing and direct command dispatch |
| `menu.py` | Interactive prompts and menu dispatch |
| `gui.py` | Desktop window, game forms, filters, statistics, recommendation dialog |
| `models.py` | Dataclasses and validation |
| `storage.py` | JSON loading and safe saving |
| `library.py` | CRUD, search, filter, sort, and recommendations |
| `stats.py` | Statistics calculations |
| `display.py` | Rich terminal presentation |
| `tests/` | Meaningful pytest tests, organized by behavior |
| `.github/workflows/` | Automated test workflow, added in Phase 7 |

Keep business logic independent of prompts and Rich output. Both interfaces must call the same underlying functionality. The console script remains `gamevault:main`, a wrapper for cli.main. The module entry point exits with the same return code. Rich output must render user text literally, without interpreting it as markup. Keep command success messages after saving succeeds.

`models.py` provides `Game` and `LibraryData` (default: next_id=1, empty games list). Storage exposes `load_library(path)` and `save_library(library, path)`, defaulting to `library.json`, and raises `StorageError` on invalid data or file errors. Stored games require all fields. Missing files return an empty library without creating a file. Saving revalidates mutable games and checks existing data before replacing it. A preexisting `.tmp` file causes an error and is preserved.

`library.py` exposes `add_game`, `get_game`, `edit_game`, `remove_game`, and `find_games`, each taking LibraryData first. Mutations happen in memory; callers explicitly save afterward. IDs are allocated only after successful validation and never reset on deletion. Edits use a validated replacement and preserve ID/date added. Business errors raise ValueError. Title search is a case-insensitive substring; platform/genre filters are case-insensitive exact matches. Filters combine with AND. Sorting defaults to title, supports descending order, leaves unrated games last, and does not reorder the stored list. Interfaces should use these functions rather than directly editing game attributes.

Completion status is outside scope: do not prompt for, store in new files, filter by, or calculate it. Older stored entries may include a legacy status field; storage ignores it and drops it on the next successful save. Loading alone must not rewrite old files. Recommendations use all matching games. The interactive search and recommendation filters use numbered platform choices and broad genre categories. Search narrows candidates before selection; selecting a platform narrows available categories. Blank selections use the first option (all platforms/categories or title); invalid choices reprompt. Keep Rich choice labels literal. Interactive library views and filtered results always sort by title ascending (case-insensitive A-Z); do not prompt for a sort field or order. Notes and dates added remain saved but are hidden from game tables. Direct CLI sorting options remain available. The user has now authorized the desktop GUI. Keep the CLI and terminal menu functional for the course assignment.

Genre categories live in genres.py as keyword rules over normalized original genre text. Do not rewrite saved genres or infer unsupported details such as single-player. A game can match multiple categories. Menu filters show only matching categories (maximum 15), All categories, and Genre contains... for a nonempty custom substring. Unknown genres remain accessible via all/keyword filters. find_games and recommend_game share category and genre_contains arguments, exposed as --category and --genre-contains in both CLI commands. The existing exact --genre filter remains supported. Category phrases use word boundaries to avoid accidental substring matches; custom keywords deliberately use case-insensitive substring matching. All supplied filters combine with AND.

Recommendation platform choices are fixed, in order: All platforms, Xbox, Epic, Steam. Match individual slash-separated launcher names using platform_matches, ignoring case and surrounding spaces, so combined entries qualify for each launcher. Narrow genre-category choices using the same matching rule. Keep stored platform strings unchanged. This applies to recommendation CLI platform matching too; ordinary library filtering retains its existing exact-platform behavior.

## Data and validation

`stats.calculate_stats(library)` returns LibraryStats without modifying the library. Count known zero hours as recorded and exclude unknown playtime from totals; report both recorded and unknown counts. Rating averages use only rated games. Empty libraries have no average rating. Platform grouping ignores case and keeps combined labels as their own category. Genre statistics reuse genre_categories from genres.py, counting each game once per matching category and using Uncategorized when none match. Disclose that these counts overlap and may exceed total games. `display_stats` handles Rich presentation.

`library.recommend_game(library, platform=None, genre=None)` randomly selects from all matching games, reusing find_games filters, and returns None when none qualify. `stats` and `recommend` never save or create library files. Test recommendations by controlling random.choice and inspecting candidates, not by relying on lucky random outcomes.
Each game has a unique positive integer ID, title, platform, genre, hours played, optional numeric rating (1–10, decimals allowed), date added, and optional notes.

Unknown playtime is `None` in Python and `null` in JSON, displayed as `Not recorded`; zero remains a known zero. Add/edit accept `--unknown-hours` as an alternative to `--hours`. Unknown hours sort last in either direction. Statistics must distinguish unknown from zero, exclude unknowns from numeric calculations, and disclose missing playtime. Existing libraries with integer ratings and numeric hours remain compatible.

The user has imported a personal library into ignored `library.json`. Preserve it during development. Private import work and backups are in ignored `work/`; never commit them or use them as test fixtures. Combined launcher names are kept verbatim, and supplied rating symbols are preserved in notes without guessing their meanings.

Use a JSON object containing `next_id` and `games`. Persist `next_id` so deleting a game never causes its ID to be reused. Validate loaded data as well as user input: nonempty trimmed title/platform/genre, finite nonnegative hours, valid IDs, optional rating in range, and a valid date. Reject duplicate title/platform pairs using trimmed, case-insensitive comparisons. Reject invalid edits without partially changing a game.

Use `library.json` as the planned local default. Missing files mean an empty library; malformed JSON or invalid stored data must produce a clear error without overwriting the original. Save with a temporary file beside the target and atomic replacement where supported. Handle filesystem errors clearly. Never use a real personal library in tests. Concurrent writers are outside scope.

## Style and scope
Use simple, beginner-readable Python: clear snake_case names, small focused functions, direct control flow, and useful type hints/docstrings. The user does not need inline notes; avoid unnecessary comments and abstractions.

Do not introduce databases, external APIs, authentication, cloud services, game launching, automatic playtime tracking, or additional GUI dependencies. Do not modify unrelated coursework, credentials, or personal library data. Before changing configuration, inspect it and stay within the authorized phase. Keep local library files, temporary saves, environment files, and test caches ignored; review ignore rules if storage filenames change.

## Tests and verification
Target about 20 meaningful tests; the course minimum is five tests covering core logic. Cover CRUD, duplicates, validation boundaries, stable IDs after deletion, JSON round trips, missing/corrupt files, failed saves, empty results, statistics, and recommendations. Use pytest `tmp_path` for storage tests. Make random behavior testable without fragile probabilistic assertions.

Run the relevant tests during a phase and the complete suite before reporting completion. Report actual commands, outcomes, and limitations; never invent results. Do not treat a no-tests result as a passing suite. `.github/workflows/tests.yml` runs on pushes to main, pull requests targeting main, and manual dispatch. It uses a fail-fast-disabled matrix of windows-latest, macos-latest (Apple Silicon), and macos-15-intel, with uv 0.12.5, Python 3.12, `uv sync --locked --dev`, a Tk startup check, and `uv run --locked pytest -ra`. Keep the desktop check on every operating system so missing Tk support fails visibly instead of silently skipping all widget tests. A GitHub run is not verified until the workflow is pushed and completes successfully.

## Incremental roadmap
1. Initialization and documentation.
2. Data models and JSON storage (implemented).
3. Core library management (implemented).
4. Direct CLI commands and Rich output (implemented).
5. Statistics and recommendations (implemented).
6. Interactive terminal menu and desktop UI (implemented; user reviewed).
7. Documentation, CI, and final verification (workflow prepared; hosted run pending).

During Phase 7, keep README.md concise and focused on the application's purpose, installation, and usage. Replace the scaffold greeting and proposed commands with verified working examples and actual expected output. Include at least two or three realistic examples showing different features or flags, and add links for installing Git and uv. Do not add architecture details, the development roadmap, or a course checklist to the README; keep contributor guidance here.

Complete only the authorized phase, explain the code and verification, and wait for review before moving on. Use meaningful commits when authorized, with clear messages such as `feat: add JSON storage` or `test: cover duplicate games`.

## Course deliverables
Source: https://bgreenwell.github.io/is4010-website/project.html (reviewed November 27, 2026).

Deliver a standalone CLI built from scratch in a public GitHub repository created for this project, with meaningful ongoing commits. README must explain purpose, installation, usage, expected output, and at least two or three realistic examples. Include at least five meaningful pytest tests and a passing GitHub Actions workflow on pushes to `main`.

Keep root `AGENTS.md` forward-looking and root `AI_USAGE.md` a concise, factual summary of AI assistance and the student's contributions. Summarize tools and development areas rather than logging every phase, command, or environment error. Include concrete corrections and lessons when relevant; never fabricate reflections or claim the user reviewed code without confirmation. The student must understand and be able to explain every submitted line. Submit the public repository link through Canvas; Canvas provides the exact deadline.
