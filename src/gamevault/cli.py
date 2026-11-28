"""Parse direct commands and connect library operations to storage."""

import argparse
from pathlib import Path

from rich.console import Console

from gamevault.display import display_games, display_stats
from gamevault.library import SORT_FIELDS, add_game, edit_game, find_games, recommend_game, remove_game
from gamevault.menu import run_menu
from gamevault.genres import GENRE_RULES
from gamevault.stats import calculate_stats
from gamevault.storage import DEFAULT_PATH, StorageError, load_library, save_library


def add_game_arguments(parser: argparse.ArgumentParser, editing: bool = False) -> None:
    parser.add_argument("--title", required=not editing)
    parser.add_argument("--platform", required=not editing)
    parser.add_argument("--genre", required=not editing)
    hours = parser.add_mutually_exclusive_group()
    hours.add_argument("--hours", dest="hours_played", type=float, help="Total hours played")
    hours.add_argument("--unknown-hours", dest="hours_played", action="store_const",
                       const=None, help="Mark playtime as Not recorded")
    ratings = parser.add_mutually_exclusive_group()
    ratings.add_argument("--rating", type=float, help="Personal rating from 1 to 10 (decimals allowed)")
    notes = parser.add_mutually_exclusive_group()
    notes.add_argument("--notes")
    if editing:
        ratings.add_argument("--clear-rating", dest="rating", action="store_const", const=None)
        notes.add_argument("--clear-notes", dest="notes", action="store_const", const=None)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage your personal video game library.")
    parser.add_argument("--data", type=Path, default=DEFAULT_PATH,
                        help="Library JSON path (default: library.json); put before the command")
    commands = parser.add_subparsers(dest="command")

    add_parser = commands.add_parser("add", help="Add a game", argument_default=argparse.SUPPRESS)
    add_game_arguments(add_parser)

    edit_parser = commands.add_parser("edit", help="Edit a game", argument_default=argparse.SUPPRESS)
    edit_parser.add_argument("id", type=int)
    add_game_arguments(edit_parser, editing=True)

    remove_parser = commands.add_parser("remove", help="Remove a game by ID")
    remove_parser.add_argument("id", type=int)

    list_parser = commands.add_parser("list", help="Search, filter, and sort your library")
    list_parser.add_argument("--search", help="Search for part of a title")
    list_parser.add_argument("--platform")
    list_parser.add_argument("--genre")
    list_parser.add_argument("--category", type=str.casefold,
                             choices=[name.casefold() for name in GENRE_RULES])
    list_parser.add_argument("--genre-contains", help="Find a keyword in the original genre")
    list_parser.add_argument("--sort", dest="sort_by", choices=sorted(SORT_FIELDS), default="title")
    list_parser.add_argument("--descending", action="store_true")

    commands.add_parser("stats", help="Show library statistics")
    recommend_parser = commands.add_parser("recommend", help="Pick a random game")
    recommend_parser.add_argument("--platform")
    recommend_parser.add_argument("--genre")
    recommend_parser.add_argument("--category", type=str.casefold,
                                  choices=[name.casefold() for name in GENRE_RULES])
    recommend_parser.add_argument("--genre-contains", help="Find a keyword in the original genre")
    commands.add_parser("menu", help="Open the interactive menu")
    commands.add_parser("gui", help="Open the desktop window")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    console = Console()
    errors = Console(stderr=True)
    options = vars(args).copy()
    path = options.pop("data")
    command = options.pop("command")
    try:
        if command == "gui":
            try:
                from gamevault.gui import run_gui
            except ImportError as error:
                raise ValueError("The desktop window requires Python with tkinter installed.") from error
            return run_gui(path)
        if command is None or command == "menu":
            return run_menu(path)
        library = load_library(path)
        if command == "list":
            display_games(find_games(library, **options), console)
            return 0
        if command == "stats":
            display_stats(calculate_stats(library), console)
            return 0
        if command == "recommend":
            game = recommend_game(library, **options)
            if game is None:
                console.print("No matching games found.")
            else:
                console.print("Your game pick:")
                display_games([game], console)
            return 0
        if command == "add":
            game = add_game(library, **options)
            action = "Added"
        elif command == "edit":
            game_id = options.pop("id")
            game = edit_game(library, game_id, **options)
            action = "Updated"
        else:
            game = remove_game(library, options["id"])
            action = "Removed"
        save_library(library, path)
        console.print(f'{action} game {game.id}: {game.title}.', markup=False, highlight=False)
        return 0
    except (ValueError, StorageError) as error:
        errors.print(f"Error: {error}", style="red", markup=False, highlight=False)
        return 1
