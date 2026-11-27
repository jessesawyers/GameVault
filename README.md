# GameVault

GameVault is an offline terminal application for organizing your video game collection across platforms. Add games, manage your backlog, record playtime and ratings, and search or filter your library.

Your library is saved in `library.json` in the folder where you run GameVault. No account or internet connection is needed after installation. Playtime is entered manually. You can view library statistics and get a random backlog recommendation. An interactive menu is still planned.

## Installation

Install [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```text
git clone https://github.com/jessesawyers/GameVault.git
cd GameVault
uv python install 3.12
uv sync --locked
```

## Usage

From the project folder, view available commands:

```text
uv run gamevault --help
```

Run `uv run gamevault <command> --help` for command-specific options. Running GameVault without a command shows help. You can also use `uv run python -m gamevault`.

Add a game:

```text
uv run gamevault add --title "Hades" --platform "PC" --genre "Roguelike"
```

For an empty library, this prints `Added game 1: Hades.` New games default to backlog status, zero hours, and no rating.

View your library or find specific games:

```text
uv run gamevault list
uv run gamevault list --status backlog --platform "PC" --sort title
uv run gamevault list --search "hades"
```

Results appear in a table with game IDs, titles, platforms, genres, statuses, hours, ratings, dates added, and notes. An empty result prints `No games found.` Title searches ignore case; platform and genre filters match complete values and ignore case. Add `--descending` to reverse the sort.

Update a game using its ID from the table:

```text
uv run gamevault edit 1 --status playing --hours 12.5 --rating 9 --notes "Finish the story"
```

This prints `Updated game 1: Hades.` Hours replace the total rather than adding to it. Status must be `backlog`, `playing`, `completed`, or `dropped`; ratings range from 1 to 10 and allow decimals such as `8.1`. Use `--clear-rating` or `--clear-notes` when editing to remove those values.

Use `--unknown-hours` instead of `--hours` when adding or editing a game whose playtime is unavailable. It displays as `Not recorded`, separately from zero hours. Unknown hours sort last in either direction.

Remove a game:

```text
uv run gamevault remove 1
```

This prints `Removed game 1: Hades.` Removal is immediate. Deleted IDs are not reused, and duplicate title/platform combinations are rejected.

To use another library file, put `--data` before the command:

```text
uv run gamevault --data "my-library.json" list
```

The containing folder must already exist. Invalid inputs or unreadable library files produce an error; corrupted files are preserved. Keep personal library files out of Git, including any custom filenames you choose.

View statistics or get a backlog recommendation:

```text
uv run gamevault stats
uv run gamevault recommend
uv run gamevault recommend --platform "Steam" --genre "RPG"
```

Statistics show total games, recorded hours, unrecorded-playtime counts, average rating, completion percentage, and counts by status, platform, and genre. Unknown playtime is excluded from the hours total; unrated games are excluded from the average rating. Completion is completed games divided by all games. Combined platform labels such as `Steam / Xbox` are counted as their own category.

Recommendations randomly select a game marked `backlog`, with optional exact platform and genre filters that ignore case. If none qualify, GameVault prints `No matching backlog games found.` Neither command changes your library.

## Tests

```text
uv run pytest
```
