from copy import deepcopy

import pytest

from gamevault.library import add_game, recommend_game
from gamevault.models import LibraryData


def test_recommendation_chooses_only_from_matching_games(monkeypatch):
    library = LibraryData()
    first = add_game(library, "One", "Steam", "RPG")
    second = add_game(library, "Two", "Steam", "RPG")
    add_game(library, "Other platform", "Xbox", "RPG")
    add_game(library, "Other genre", "Steam", "Puzzle")
    original = deepcopy(library)

    def choose(candidates):
        assert candidates == [first, second]
        return candidates[-1]

    monkeypatch.setattr("gamevault.library.random.choice", choose)
    assert recommend_game(library, platform=" steam ", genre=" rpg ") == second
    assert library == original


def test_no_matches_does_not_call_random_choice(monkeypatch):
    library = LibraryData()

    def unexpected_choice(candidates):
        pytest.fail("No random choice should be attempted without candidates")

    monkeypatch.setattr("gamevault.library.random.choice", unexpected_choice)
    assert recommend_game(library, platform="Xbox") is None
    assert recommend_game(LibraryData()) is None


@pytest.mark.parametrize("options", [{"platform": ""}, {"genre": " "}])
def test_invalid_recommendation_filters_are_rejected(options):
    with pytest.raises(ValueError):
        recommend_game(LibraryData(), **options)


@pytest.mark.parametrize("platform", ["Steam", "xbox", " epic "])
def test_combined_platforms_are_eligible_for_each_launcher(monkeypatch, platform):
    library = LibraryData()
    expected = add_game(library, "Shared game", "Steam / Xbox / Epic", "RPG")
    add_game(library, "Other", "PlayStation", "RPG")

    def choose(candidates):
        assert candidates == [expected]
        return expected

    monkeypatch.setattr("gamevault.library.random.choice", choose)
    assert recommend_game(library, platform=platform, category="RPG") == expected


def test_platform_matching_does_not_use_partial_names():
    library = LibraryData()
    add_game(library, "One", "Steam / Xbox", "RPG")
    assert recommend_game(library, platform="box") is None
