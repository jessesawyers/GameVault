from copy import deepcopy

import pytest

from gamevault.library import add_game, edit_game, find_games, get_game, remove_game
from gamevault.models import LibraryData
from gamevault.storage import load_library, save_library


@pytest.fixture
def library():
    data = LibraryData()
    add_game(data, "Hades", "PC", "Roguelike", hours_played=12, rating=9)
    add_game(data, "Celeste", "Switch", "Platformer", status="completed", rating=10)
    add_game(data, "Portal 2", "PC", "Puzzle", hours_played=5)
    return data


def test_add_assigns_id_and_normalizes_fields():
    data = LibraryData()
    game = add_game(data, " Hades ", " PC ", " Roguelike ")
    assert game.id == 1
    assert game.title == "Hades"
    assert game.platform == "PC"
    assert game.status == "backlog"
    assert data.games == [game]
    assert data.next_id == 2


def test_duplicate_add_leaves_library_and_next_id_unchanged(library):
    original = deepcopy(library)
    with pytest.raises(ValueError, match="already exists"):
        add_game(library, " HADES ", " pc ", "Action")
    assert library == original


def test_same_title_can_be_added_on_another_platform(library):
    game = add_game(library, "Hades", "Switch", "Roguelike")
    assert game.id == 4
    assert len(library.games) == 4


def test_invalid_add_does_not_consume_id(library):
    original = deepcopy(library)
    with pytest.raises(ValueError, match="Rating"):
        add_game(library, "New game", "PC", "RPG", rating=11)
    assert library == original


def test_edit_updates_details_and_preserves_identity(library):
    original = get_game(library, 1)
    updated = edit_game(library, 1, title=" Hades II ", platform="Switch",
                        genre="Action", status="playing", hours_played=20.5,
                        rating=8, notes=" Continue later ")
    assert updated.id == original.id
    assert updated.date_added == original.date_added
    assert updated.title == "Hades II"
    assert updated.platform == "Switch"
    assert updated.genre == "Action"
    assert updated.status == "playing"
    assert updated.hours_played == 20.5
    assert updated.rating == 8
    assert updated.notes == "Continue later"
    assert library.next_id == 4
    assert get_game(library, 1) == updated


def test_optional_fields_can_be_cleared(library):
    edit_game(library, 1, notes="A note")
    updated = edit_game(library, 1, rating=None, notes=None)
    assert updated.rating is None
    assert updated.notes is None


@pytest.mark.parametrize("changes", [
    {"title": "Changed", "rating": 11},
    {"title": " celeste ", "platform": " switch "},
    {"id": 99}, {"date_added": "2020-01-01"}, {"unknown": "value"}, {},
])
def test_rejected_edit_changes_nothing(library, changes):
    original = deepcopy(library)
    with pytest.raises(ValueError):
        edit_game(library, 1, **changes)
    assert library == original


def test_edit_can_keep_its_own_title_and_platform(library):
    updated = edit_game(library, 1, title="HADES", platform="pc")
    assert updated.title == "HADES"


def test_deleted_id_is_not_reused_even_after_reload(library, tmp_path):
    removed = remove_game(library, 3)
    assert removed.title == "Portal 2"
    path = tmp_path / "library.json"
    save_library(library, path)
    reloaded = load_library(path)
    added = add_game(reloaded, "Stardew Valley", "PC", "Simulation")
    assert added.id == 4
    assert reloaded.next_id == 5


@pytest.mark.parametrize("operation", [get_game, remove_game, edit_game])
@pytest.mark.parametrize("game_id", [999, 0, -1, True, "1"])
def test_missing_or_invalid_id_is_rejected(library, operation, game_id):
    original = deepcopy(library)
    with pytest.raises(ValueError):
        operation(library, game_id)
    assert library == original


def test_search_and_filters_can_be_combined(library):
    results = find_games(library, search=" AD ", platform=" pc ",
                         genre=" ROGUELIKE ", status="backlog")
    assert [game.title for game in results] == ["Hades"]


def test_filters_require_exact_platform_and_genre(library):
    assert find_games(library, platform="P") == []
    assert find_games(library, genre="Rogue") == []
    assert [game.title for game in find_games(library, status="completed")] == ["Celeste"]


def test_search_returns_empty_list_for_no_matches(library):
    assert find_games(library, search="unknown") == []
    assert find_games(LibraryData()) == []


def test_sort_does_not_reorder_library(library):
    original = deepcopy(library)
    assert [g.title for g in find_games(library)] == ["Celeste", "Hades", "Portal 2"]
    assert [g.hours_played for g in find_games(library, sort_by="hours_played")] == [0, 5, 12]
    assert [g.id for g in find_games(library, sort_by="id", descending=True)] == [3, 2, 1]
    assert library == original


@pytest.mark.parametrize("descending, expected", [(False, [9, 10, None]), (True, [10, 9, None])])
def test_unrated_games_sort_last(library, descending, expected):
    results = find_games(library, sort_by="rating", descending=descending)
    assert [game.rating for game in results] == expected


@pytest.mark.parametrize("options", [
    {"sort_by": "unknown"}, {"status": "finished"}, {"search": " "},
    {"platform": ""}, {"genre": " "},
])
def test_invalid_search_options_are_rejected(library, options):
    with pytest.raises(ValueError):
        find_games(library, **options)


@pytest.mark.parametrize("descending", [False, True])
def test_unknown_hours_sort_last_without_losing_zero(library, descending):
    edit_game(library, 1, hours_played=None)
    results = find_games(library, sort_by="hours_played", descending=descending)
    assert results[-1].hours_played is None
    assert [game.hours_played for game in results[:-1]] == ([5, 0] if descending else [0, 5])
