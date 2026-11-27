from copy import deepcopy

import pytest

from gamevault.library import add_game
from gamevault.models import LibraryData
from gamevault.stats import calculate_stats


def test_statistics_use_recorded_values():
    library = LibraryData()
    add_game(library, "One", "Steam", "RPG", hours_played=12.5, rating=8.1)
    add_game(library, "Two", "steam", "rpg", hours_played=0)
    add_game(library, "Three", "Xbox", "Puzzle", hours_played=None, rating=9.5)
    add_game(library, "Four", "Steam / Xbox", "Puzzle", hours_played=2)
    original = deepcopy(library)

    stats = calculate_stats(library)

    assert stats.total_games == 4
    assert stats.total_hours == 14.5
    assert stats.recorded_playtimes == 3
    assert stats.unknown_playtimes == 1
    assert stats.average_rating == pytest.approx(8.8)
    assert stats.rated_games == 2
    assert stats.platform_counts == {"Steam": 2, "Steam / Xbox": 1, "Xbox": 1}
    assert stats.genre_counts == {"Puzzle": 2, "RPG": 2}
    assert library == original


def test_empty_library_statistics():
    stats = calculate_stats(LibraryData())
    assert stats.total_games == 0
    assert stats.total_hours == 0
    assert stats.recorded_playtimes == 0
    assert stats.unknown_playtimes == 0
    assert stats.average_rating is None
    assert stats.rated_games == 0
    assert stats.platform_counts == {}
    assert stats.genre_counts == {}


def test_all_unknown_playtime_is_not_reported_as_recorded_zero():
    library = LibraryData()
    add_game(library, "One", "PC", "RPG", hours_played=None)
    stats = calculate_stats(library)
    assert stats.recorded_playtimes == 0
    assert stats.unknown_playtimes == 1
    assert stats.average_rating is None


def test_genre_statistics_share_filter_categories_and_preserve_originals():
    library = LibraryData()
    add_game(library, "One", "PC", "Co-op survival horror")
    add_game(library, "Two", "PC", "Action RPG / dungeon crawler")
    add_game(library, "Three", "PC", "Desktop software")
    original = deepcopy(library)
    stats = calculate_stats(library)
    assert stats.genre_counts == {
        "Action": 1, "Co-op": 1, "Horror": 1, "RPG": 1, "Survival": 1, "Uncategorized": 1,
    }
    assert stats.total_games == 3
    assert library == original
