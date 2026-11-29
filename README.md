# GameVault

GameVault is an offline game-library application for organizing your video game collection across platforms. Add games, record playtime and ratings, and search or filter your library.

Your library is saved in `library.json` in the folder where you run GameVault. No account or internet connection is needed after installation. Playtime is entered manually. Use the desktop window, interactive terminal menu, or direct commands to manage games, view statistics, and get a random game recommendation.

==============================

## Installation

Install [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```text
git clone https://github.com/jessesawyers/GameVault.git
cd GameVault
uv python install 3.12
uv sync --locked
```

============================================================

## Desktop window

From the project folder, open the desktop interface:

```text
uv run gamevault gui
```

The desktop uses a dark monochrome theme. Search titles as you type, choose platform and genre-category dropdowns, or enter a genre keyword. Platform choices are All platforms, Xbox, Epic, and Steam; combined-launcher games match each launcher. Results default to Title A–Z. Click Title, Platform, Genre, Hours, or Rating to sort the visible results. The first click on a column sorts descending (Z–A or highest first); another click reverses it. Click ID to restore original entry order (lowest ID first); click it again for highest ID first. An arrow shows the active order, and the Sort by dropdown stays in sync. Missing ratings and unrecorded playtime stay last. Clear filters restores Title A–Z. Click **Add game**, or select a row and click **Edit selected** (double-click also works). Check **Playtime not recorded** for unknown hours; leave the rating blank if unrated. Saves happen after validation, and removing a game asks for confirmation.

The **Statistics** tab shows platform and genre-category counts. **Recommend a game** opens a separate picker with All platforms, Xbox, Epic, and Steam, including combined-launcher games under each matching launcher. Close a form or click Cancel to discard unfinished input.

The desktop window uses the same library file as the terminal and requires Python with Tk support. Windows and macOS use the same installation and launch commands above. On a Mac, use Terminal from the project folder; Cmd+F focuses search and Cmd+N opens Add game (Ctrl+F/Ctrl+N on Windows). To open another file, use `uv run gamevault --data "path/to/library.json" gui`. Existing notes and dates are preserved but stay out of the table and forms.

To check desktop support, run `uv run python -m tkinter`; a small test window should open. If Tk is unavailable, use a Python 3.12 installation that includes it, such as the [official Python macOS installer](https://www.python.org/downloads/macos/), then select that interpreter with `uv sync --python /full/path/to/python3.12`. The terminal interface works without opening a desktop window.

==============================

## Terminal usage

From the project folder, open the interactive menu:

```text
uv run gamevault
```

Choose a numbered option to view, add, edit, remove, search/filter, see statistics, or get a recommendation. Choose `0` to exit. Filtering and recommendations offer numbered platform and broad genre-category choices; press Enter for all. Only categories matching your current platform and search appear. Choose Genre contains... to type a custom keyword. Interactive library results always appear alphabetically by title (A-Z), with no sorting prompts. Changes save after each successful action, and removal asks for confirmation.

When adding, blank optional fields use defaults. When editing, blank fields keep their current values. Enter `?` for unrecorded hours or `-` to clear a rating or note. Invalid input shows an error and returns to the menu. Ctrl+C closes the menu without saving unfinished input; earlier saves are kept.

To view direct commands:

```text
uv run gamevault --help
```

Run `uv run gamevault <command> --help` for command-specific options. `uv run gamevault menu` also opens the menu. You can use `uv run python -m gamevault` as an alternative entry point.

==============================

## Examples

These examples assume an empty library. If you already have games, use `list` to find the correct ID before editing or removing an entry.

### 1. Add a game

```text
uv run gamevault add --title "Hades" --platform "PC" --genre "Roguelike"
```

For an empty library, this prints `Added game 1: Hades.` New games default to zero hours and no rating.

### 2. Search and filter your library

```text
uv run gamevault list
uv run gamevault list --platform "PC" --sort title
uv run gamevault list --search "hades"
uv run gamevault list --category rpg
uv run gamevault list --genre-contains "co-op"
```

Results appear in a table with game IDs, titles, platforms, genres, hours, and ratings. Notes and dates added stay saved but are hidden from tables. An empty result prints `No games found.` Title searches ignore case. CLI platform and `--genre` filters match complete values and ignore case. Use `--category` for a broad group or `--genre-contains` for a keyword search. Add `--descending` to reverse the sort.

With the example game above, `list --search "hades"` shows Hades on PC with genre Roguelike, zero hours, and no rating.

### 3. Update playtime and a rating

Use the game's ID from the table:

```text
uv run gamevault edit 1 --hours 12.5 --rating 9 --notes "Finish the story"
```

This prints `Updated game 1: Hades.` Hours replace the total rather than adding to it. Ratings range from 1 to 10 and allow decimals such as `8.1`. Use `--clear-rating` or `--clear-notes` when editing to remove those values.

Use `--unknown-hours` instead of `--hours` when adding or editing a game whose playtime is unavailable. It displays as `Not recorded`, separately from zero hours. Unknown hours sort last in either direction.

### 4. Remove a game

```text
uv run gamevault remove 1
```

This prints `Removed game 1: Hades.` Removal is immediate. Deleted IDs are not reused, and duplicate title/platform combinations are rejected.

### 5. Use a separate library file

Put `--data` before the command:

```text
uv run gamevault --data "my-library.json" list
```

The containing folder must already exist. Invalid inputs or unreadable library files produce an error; corrupted files are preserved. Keep personal library files out of Git, including any custom filenames you choose.

### 6. View statistics and get a recommendation

```text
uv run gamevault stats
uv run gamevault recommend
uv run gamevault recommend --platform "PC" --category roguelike
```

If you kept the Hades entry from the earlier examples and updated it to 12.5 hours and a rating of 9, a library containing only that game shows one game, 12.50 total recorded hours, and an average rating of 9.00/10. The recommendation command selects Hades because it is the only matching game. If you removed it, the statistics show an empty library and the recommendation prints `No matching games found.`

Statistics show total games, recorded hours, unrecorded-playtime counts, average rating, and counts by platform and the same broad genre categories used for filtering. A game can count toward several categories; unmatched genres appear as Uncategorized. Unknown playtime is excluded from the hours total; unrated games are excluded from the average rating. Combined platform labels such as `Steam / Xbox` are counted as their own category.

The recommendation menu offers All platforms, Xbox, Epic, and Steam. A combined entry such as Steam / Xbox is eligible under either launcher. Recommendations randomly select from all games matching your filters and support platform, category, and keyword filters. Unlike exact-platform CLI listing, recommendation platform matching includes combined-launcher entries. If none qualify, the terminal prints `No matching games found.` Statistics and recommendations do not change your library. Completion status is not tracked; older files remain readable, and obsolete status fields are removed on the next save.

Broad categories are Action, Adventure, RPG, Shooter, FPS, Platformer, Puzzle, Strategy, Simulation, Survival, Horror, Sports/Racing, Party, Roguelike, and Co-op. Categories match keywords in the original genre, and games may match several groups. Original genres stay unchanged. Unrecognized genres remain available under All categories or keyword search; single-player support is not inferred.

==============================

## Tests

```text
uv run pytest
```

The current suite contains **205 test cases**, including parameterized inputs. Desktop widget tests require Tk and a graphical display and may be skipped when no display is available; pytest reports any skips.

GitHub Actions is configured to run tests with Python 3.12 on Windows and on both Apple Silicon and Intel macOS runners for every push to `main` and pull request targeting `main`. Each job installs dependencies from `uv.lock` and checks desktop support before testing. See [Actions → Tests](https://github.com/jessesawyers/GameVault/actions/workflows/tests.yml) for current results or to start a manual run. Passing hosted jobs are required to verify compatibility on those platforms.

==============================

## Limitations

GameVault uses a local, single-user library; concurrent changes from multiple running instances are not supported. Games and playtime are entered manually, and genre categories are keyword-based. The desktop interface requires Tk and a graphical display. Personal library data is not included in the repository, so a fresh installation starts empty; back up your JSON file separately.

==============================

## Future ideas

In the future, I would like GameVault to import games and playtime from launcher files or integrations, reducing the need for manual entry. My goal would be a unified library that updates as games are added to or removed from supported launchers.

I would also like users to compare library statistics and find games they own in common across platforms. These are future ideas; the current application works locally with manually entered data.
