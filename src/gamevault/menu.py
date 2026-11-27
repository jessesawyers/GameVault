"""Interactive prompts using the same operations as the direct CLI."""

from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.text import Text

from gamevault.display import display_games, display_stats
from gamevault.genres import GENRE_RULES, genre_categories
from gamevault.library import add_game, edit_game, find_games, get_game, platform_matches, recommend_game, remove_game
from gamevault.models import Game, LibraryData
from gamevault.stats import calculate_stats
from gamevault.storage import StorageError, load_library, save_library


MENU = """
GameVault
1. View library
2. Add game
3. Edit game
4. Remove game
5. Search and filter
6. Library statistics
7. Recommend a game
0. Exit
"""


def ask(console: Console, label: str) -> str:
    return console.input(f"{label}: ").strip()


def confirm(console: Console, label: str) -> bool:
    answer = ask(console, label).casefold()
    if answer not in ("", "y", "yes", "n", "no"):
        raise ValueError("Enter yes or no.")
    return answer in ("y", "yes")


def read_number(value: str, label: str) -> float:
    try:
        return float(value)
    except ValueError:
        raise ValueError(f"{label} must be a number.") from None


def read_game_fields(console: Console, editing: bool = False) -> dict:
    if editing:
        console.print("Leave blank to keep a value. Use ? for unknown hours; - to clear rating or notes.")
    else:
        console.print("Optional fields can be blank. Use ? for unrecorded hours.")
    values = {}
    for name in ("title", "platform", "genre"):
        value = ask(console, name.title())
        if value or not editing:
            values[name] = value
    hours = ask(console, "Total hours played")
    if hours:
        values["hours_played"] = None if hours == "?" else read_number(hours, "Hours played")
    rating = ask(console, "Rating (1-10, decimals allowed)")
    if rating:
        values["rating"] = None if editing and rating == "-" else read_number(rating, "Rating")
    notes = ask(console, "Notes")
    if notes:
        values["notes"] = None if editing and notes == "-" else notes
    return values


def read_game_id(console: Console) -> int:
    try:
        return int(ask(console, "Game ID"))
    except ValueError:
        raise ValueError("Game ID must be a positive integer.") from None


def change_game(library: LibraryData, choice: str, console: Console) -> tuple[Game | None, str]:
    if choice == "2":
        return add_game(library, **read_game_fields(console)), "Added"

    game_id = read_game_id(console)
    game = get_game(library, game_id)
    display_games([game], console)
    if choice == "3":
        changes = read_game_fields(console, editing=True)
        if not changes:
            console.print("No changes made.")
            return None, ""
        return edit_game(library, game_id, **changes), "Updated"

    if not confirm(console, "Remove this game? (y/N)"):
        console.print("Removal canceled.")
        return None, ""
    return remove_game(library, game_id), "Removed"


def select_option(console: Console, label: str, options: list[tuple]):
    table = Table(title=label)
    table.add_column("Number")
    table.add_column("Choice")
    for number, (name, value) in enumerate(options, 1):
        table.add_row(str(number), Text(name))
    console.print(table)
    while True:
        answer = ask(console, "Choose a number (Enter for 1)")
        if not answer:
            return options[0][1]
        if answer.isdecimal() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1][1]
        console.print(f"Enter a number from 1 to {len(options)}.")


def filter_choices(games: list[Game], field: str) -> list[tuple]:
    labels = {}
    for game in games:
        value = getattr(game, field)
        labels.setdefault(value.casefold(), value)
    return [(labels[key], labels[key]) for key in sorted(labels)]


def select_filters(games: list[Game], console: Console, recommendation: bool = False) -> dict:
    if recommendation:
        platforms = [("All platforms", None), ("Xbox", "Xbox"), ("Epic", "Epic"), ("Steam", "Steam")]
    else:
        platforms = [("All platforms", None)] + filter_choices(games, "platform")
    platform = select_option(console, "Platform", platforms)
    if platform is not None:
        if recommendation:
            games = [game for game in games if platform_matches(game.platform, platform)]
        else:
            games = [game for game in games if game.platform.casefold() == platform.casefold()]
    if not games:
        return {"platform": platform}
    available = {category for game in games for category in genre_categories(game.genre)}
    options = [("All categories", None)]
    options.extend((category, category) for category in GENRE_RULES if category in available)
    options.append(("Genre contains... (enter a keyword)", "__keyword__"))
    category = select_option(console, "Genre category", options)
    filters = {"platform": platform}
    if category == "__keyword__":
        keyword = ask(console, "Genre contains")
        while not keyword:
            console.print("Enter a genre keyword.")
            keyword = ask(console, "Genre contains")
        filters["genre_contains"] = keyword
    elif category is not None:
        filters["category"] = category
    return filters


def search_library(library: LibraryData, console: Console) -> None:
    search = ask(console, "Title contains (blank for all)") or None
    candidates = find_games(library, search=search)
    if not candidates:
        display_games([], console)
        return
    filters = select_filters(candidates, console)
    display_games(find_games(library, search=search, **filters), console)


def run_menu(path: Path) -> int:
    console = Console()
    load_library(path)
    try:
        while True:
            console.print(MENU)
            choice = ask(console, "Choose an option")
            if choice == "0":
                console.print("Goodbye!")
                return 0
            if choice not in ("1", "2", "3", "4", "5", "6", "7"):
                console.print("Choose a number from 0 to 7.")
                continue

            try:
                library = load_library(path)
                if choice == "1":
                    display_games(find_games(library), console)
                elif choice in ("2", "3", "4"):
                    game, action = change_game(library, choice, console)
                    if game is not None:
                        save_library(library, path)
                        console.print(f"{action} game {game.id}: {game.title}.",
                                      markup=False, highlight=False)
                elif choice == "5":
                    search_library(library, console)
                elif choice == "6":
                    display_stats(calculate_stats(library), console)
                else:
                    candidates = find_games(library)
                    if not candidates:
                        console.print("No matching games found.")
                        continue
                    filters = select_filters(candidates, console, recommendation=True)
                    game = recommend_game(library, **filters)
                    if game is None:
                        console.print("No matching games found.")
                    else:
                        console.print("Your game pick:")
                        display_games([game], console)
            except (ValueError, StorageError) as error:
                console.print(f"Error: {error}", style="red", markup=False, highlight=False)
    except (EOFError, KeyboardInterrupt):
        console.print("\nMenu closed. Completed saves are kept; unfinished input was not saved.")
        return 0
