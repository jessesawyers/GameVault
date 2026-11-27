"""Manage games independently of terminal input and output."""

from dataclasses import replace
import random

from gamevault.models import Game, LibraryData, required_text
from gamevault.genres import GENRE_RULES, genre_categories


EDITABLE_FIELDS = {
    "title", "platform", "genre", "hours_played", "rating", "notes"
}
SORT_FIELDS = {
    "id", "title", "platform", "genre", "hours_played", "rating", "date_added"
}


def get_game(library: LibraryData, game_id: int) -> Game:
    if type(game_id) is not int or game_id < 1:
        raise ValueError("Game ID must be a positive integer.")
    for game in library.games:
        if game.id == game_id:
            return game
    raise ValueError(f"No game found with ID {game_id}.")


def check_duplicate(library: LibraryData, candidate: Game) -> None:
    for game in library.games:
        same_title = game.title.casefold() == candidate.title.casefold()
        same_platform = game.platform.casefold() == candidate.platform.casefold()
        if game.id != candidate.id and same_title and same_platform:
            raise ValueError("A game with that title and platform already exists.")


def add_game(
    library: LibraryData,
    title: str,
    platform: str,
    genre: str,
    hours_played: float | None = 0.0,
    rating: float | None = None,
    notes: str | None = None,
) -> Game:
    game = Game(
        id=library.next_id, title=title, platform=platform, genre=genre,
        hours_played=hours_played, rating=rating, notes=notes,
    )
    check_duplicate(library, game)
    library.games.append(game)
    library.next_id += 1
    return game


def edit_game(library: LibraryData, game_id: int, **changes) -> Game:
    original = get_game(library, game_id)
    if not changes:
        raise ValueError("Provide at least one field to edit.")
    if not set(changes).issubset(EDITABLE_FIELDS):
        raise ValueError("Only title, platform, genre, hours_played, rating, and notes can be edited.")
    updated = replace(original, **changes)
    check_duplicate(library, updated)
    index = library.games.index(original)
    library.games[index] = updated
    return updated


def remove_game(library: LibraryData, game_id: int) -> Game:
    game = get_game(library, game_id)
    library.games.remove(game)
    return game


def find_games(
    library: LibraryData,
    search: str | None = None,
    platform: str | None = None,
    genre: str | None = None,
    sort_by: str = "title",
    descending: bool = False,
    category: str | None = None,
    genre_contains: str | None = None,
) -> list[Game]:
    if sort_by not in SORT_FIELDS:
        raise ValueError(f"Sort field must be one of: {', '.join(sorted(SORT_FIELDS))}.")
    if search is not None:
        search = required_text(search, "Search").casefold()
    if platform is not None:
        platform = required_text(platform, "Platform").casefold()
    if genre is not None:
        genre = required_text(genre, "Genre").casefold()
    if category is not None:
        category = required_text(category, "Category").casefold()
        if category not in {name.casefold() for name in GENRE_RULES}:
            raise ValueError("Choose a supported genre category.")
    if genre_contains is not None:
        genre_contains = required_text(genre_contains, "Genre keyword").casefold()

    results = []
    for game in library.games:
        if search is not None and search not in game.title.casefold():
            continue
        if platform is not None and platform != game.platform.casefold():
            continue
        if genre is not None and genre != game.genre.casefold():
            continue
        if category is not None and category not in {name.casefold() for name in genre_categories(game.genre)}:
            continue
        if genre_contains is not None and genre_contains not in game.genre.casefold():
            continue
        results.append(game)

    def sort_key(game: Game):
        value = getattr(game, sort_by)
        return value.casefold() if isinstance(value, str) else value

    sortable_results = [game for game in results if getattr(game, sort_by) is not None]
    missing_values = [game for game in results if getattr(game, sort_by) is None]
    return sorted(sortable_results, key=sort_key, reverse=descending) + missing_values


def platform_matches(stored_platform: str, platform: str) -> bool:
    return platform.strip().casefold() in {
        name.strip().casefold() for name in stored_platform.split("/")
    }


def recommend_game(
    library: LibraryData,
    platform: str | None = None,
    genre: str | None = None,
    category: str | None = None,
    genre_contains: str | None = None,
) -> Game | None:
    candidates = find_games(library, genre=genre,
                            category=category, genre_contains=genre_contains)
    if platform is not None:
        platform = required_text(platform, "Platform")
        candidates = [game for game in candidates if platform_matches(game.platform, platform)]
    return random.choice(candidates) if candidates else None
