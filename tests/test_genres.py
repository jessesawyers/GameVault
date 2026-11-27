from copy import deepcopy

import pytest

from gamevault.cli import main
from gamevault.genres import genre_categories
from gamevault.library import add_game, find_games, recommend_game
from gamevault.models import LibraryData
from gamevault.storage import load_library, save_library


@pytest.mark.parametrize("genre, expected", [
    ("Tactical military FPS", {"Shooter", "FPS"}),
    ("Co-op survival horror", {"Co-op", "Survival", "Horror"}),
    ("Action RPG / dungeon crawler", {"Action", "RPG"}),
    ("Farming / life simulation", {"Simulation"}),
    ("Turn-based RPG", {"RPG"}),
    ("Party / trivia", {"Party"}),
    ("Co-op puzzle-platformer", {"Co-op", "Puzzle", "Platformer"}),
    ("ROGUELITE deckbuilder", {"Roguelike", "Strategy"}),
    ("First-person puzzle", {"Puzzle"}),
    ("Desktop software", set()),
    ("Faction politics", set()),
])
def test_categories_use_genre_keywords_without_guessing_game_details(genre, expected):
    assert set(genre_categories(genre)) == expected


def test_categories_and_keywords_combine_with_other_filters_without_mutation():
    library = LibraryData()
    first = add_game(library, "First", "PC", "Action RPG / dungeon crawler")
    second = add_game(library, "Second", "PC", "Turn-based RPG")
    add_game(library, "Third", "Xbox", "Action RPG")
    add_game(library, "Unknown genre", "PC", "Desktop software")
    original = deepcopy(library)
    assert find_games(library, category=" rpg ", platform="pc") == [first, second]
    assert find_games(library, category="RPG", genre_contains="DUNGEON") == [first]
    assert len(find_games(library)) == 4
    assert library == original


def test_recommendations_respect_category_and_keyword(monkeypatch):
    library = LibraryData()
    expected = add_game(library, "One", "PC", "Co-op extraction FPS")
    add_game(library, "Two", "PC", "Tactical FPS")
    add_game(library, "Three", "PC", "Third-person shooter")

    def choose(candidates):
        assert candidates == [expected]
        return expected

    monkeypatch.setattr("gamevault.library.random.choice", choose)
    assert recommend_game(library, category="FPS", genre_contains="co-op") == expected
    assert recommend_game(library, category="RPG") is None


@pytest.mark.parametrize("options", [{"category": "single-player"}, {"genre_contains": " "}])
def test_invalid_category_filters_have_clear_errors(options):
    with pytest.raises(ValueError):
        find_games(LibraryData(), **options)


def test_cli_category_and_keyword_filters_preserve_original_genres(tmp_path, capsys):
    library = LibraryData()
    add_game(library, "Chosen title", "PC", "Turn-based RPG")
    add_game(library, "Other title", "PC", "Action RPG")
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    prefix = ["--data", str(path)]
    assert main(prefix + ["list", "--category", "RPG", "--genre-contains", "turn-based"]) == 0
    output = capsys.readouterr().out
    assert "Chosen" in output
    assert "Other" not in output
    assert main(prefix + ["recommend", "--category", "rpg", "--genre-contains", "turn-based"]) == 0
    assert "Chosen" in capsys.readouterr().out
    assert path.read_bytes() == original
    assert load_library(path).games[0].genre == "Turn-based RPG"
