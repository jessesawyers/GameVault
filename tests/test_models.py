from dataclasses import replace
from datetime import date

import pytest

from gamevault.models import Game


def test_new_game_has_backlog_defaults():
    game = Game(id=1, title="Hades", platform="PC", genre="Roguelike")

    assert game.id == 1
    assert game.title == "Hades"
    assert game.platform == "PC"
    assert game.genre == "Roguelike"
    assert game.status == "backlog"
    assert game.hours_played == 0
    assert game.rating is None
    assert game.date_added == date.today().isoformat()
    assert game.notes is None


def test_game_preserves_supplied_details_and_trims_text():
    game = Game(
        id=7,
        title="  Pokémon Violet  ",
        platform=" Switch ",
        genre=" RPG ",
        status="completed",
        hours_played=42.5,
        rating=10,
        date_added="2024-02-29",
        notes="  Finished the main story.  ",
    )

    assert game.id == 7
    assert game.title == "Pokémon Violet"
    assert game.platform == "Switch"
    assert game.genre == "RPG"
    assert game.status == "completed"
    assert game.hours_played == 42.5
    assert game.rating == 10
    assert game.date_added == "2024-02-29"
    assert game.notes == "Finished the main story."


@pytest.mark.parametrize("status", ["backlog", "playing", "completed", "dropped"])
def test_each_supported_status_is_accepted(status):
    game = Game(1, "Hades", "PC", "Roguelike", status=status)
    assert game.status == status


@pytest.mark.parametrize("rating", [None, 1, 8.1, 10])
def test_rating_boundaries_are_accepted(rating):
    game = Game(1, "Hades", "PC", "Roguelike", rating=rating)
    assert game.rating == rating


@pytest.mark.parametrize("notes", [None, "", "   "])
def test_empty_notes_are_optional(notes):
    game = Game(1, "Hades", "PC", "Roguelike", notes=notes)
    assert game.notes is None


@pytest.mark.parametrize(
    ("field_name", "value", "message"),
    [
        ("id", 0, "ID"),
        ("id", -1, "ID"),
        ("id", True, "ID"),
        ("id", 1.5, "ID"),
        ("title", "  ", "Title"),
        ("title", None, "Title"),
        ("platform", "", "Platform"),
        ("platform", 123, "Platform"),
        ("genre", "\t", "Genre"),
        ("genre", None, "Genre"),
        ("status", "finished", "Status"),
        ("status", None, "Status"),
        ("hours_played", -0.5, "Hours played"),
        ("hours_played", float("nan"), "Hours played"),
        ("hours_played", float("inf"), "Hours played"),
        ("hours_played", "12", "Hours played"),
        ("hours_played", True, "Hours played"),
        ("hours_played", 10**400, "Hours played"),
        ("rating", 0, "Rating"),
        ("rating", 11, "Rating"),
        ("rating", float("nan"), "Rating"),
        ("rating", float("inf"), "Rating"),
        ("rating", True, "Rating"),
        ("rating", "5", "Rating"),
        ("date_added", "2025-02-29", "Date added"),
        ("date_added", "20240101", "Date added"),
        ("date_added", "not a date", "Date added"),
        ("date_added", None, "Date added"),
        ("notes", 123, "Notes"),
    ],
)
def test_invalid_game_data_is_rejected(field_name, value, message):
    details = {"id": 1, "title": "Hades", "platform": "PC", "genre": "Roguelike"}
    details[field_name] = value

    with pytest.raises(ValueError, match=message):
        Game(**details)


def test_invalid_replacement_leaves_original_game_unchanged():
    game = Game(1, "Hades", "PC", "Roguelike", rating=8)

    with pytest.raises(ValueError, match="Rating"):
        replace(game, title="Changed title", rating=11)

    assert game.title == "Hades"
    assert game.rating == 8
