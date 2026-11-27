import subprocess
import sys

import pytest

from gamevault.cli import main
from gamevault.library import add_game
from gamevault.models import LibraryData
from gamevault.storage import StorageError, load_library, save_library


def set_answers(monkeypatch, answers):
    responses = iter(answers)

    def answer(self, prompt):
        value = next(responses)
        if isinstance(value, BaseException):
            raise value
        return value

    monkeypatch.setattr("rich.console.Console.input", answer)


def test_menu_add_edit_remove_and_persistence(tmp_path, monkeypatch, capsys):
    path = tmp_path / "library.json"
    set_answers(monkeypatch, [
        "2", "Hades", "PC", "Roguelike", "?", "8.1", "A note", "0",
    ])
    assert main(["--data", str(path)]) == 0
    game = load_library(path).games[0]
    assert game.hours_played is None
    assert game.rating == 8.1
    assert game.notes == "A note"
    assert "Added game 1: Hades." in capsys.readouterr().out

    set_answers(monkeypatch, ["3", "1", "", "", "", "12.5", "-", "-", "0"])
    assert main(["--data", str(path), "menu"]) == 0
    game = load_library(path).games[0]
    assert game.title == "Hades"
    assert game.hours_played == 12.5
    assert game.rating is None
    assert game.notes is None

    set_answers(monkeypatch, ["4", "1", "yes", "0"])
    assert main(["--data", str(path)]) == 0
    assert load_library(path).games == []
    assert load_library(path).next_id == 2


def test_invalid_choice_and_invalid_add_return_to_menu(tmp_path, monkeypatch, capsys):
    path = tmp_path / "library.json"
    set_answers(monkeypatch, ["invalid", "2", "Game", "PC", "RPG", "", "11", "", "0"])
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    assert "Choose a number from 0 to 7" in output
    assert "Rating must be a number from 1 to 10" in output
    assert not path.exists()


def test_read_only_actions_leave_library_unchanged(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "200")
    library = LibraryData()
    add_game(library, "Hades", "PC", "Roguelike", rating=8.1)
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    set_answers(monkeypatch, [
        "1", "5", "had", "2", "2",
        "6", "7", "", "2", "0",
    ])
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    assert "Hades" in output
    assert "GameVault Statistics" in output
    assert "Your game pick" in output
    assert path.read_bytes() == original


@pytest.mark.parametrize("answers", [
    ["4", "1", "n", "0"],
    ["3", "1", "", "", "", "", "", "", "0"],
    ["3", "1", "Changed", "", "", "", "11", "", "0"],
    ["4", "not-an-id", "0"],
    ["4", "999", "0"],
])
def test_canceled_or_invalid_changes_preserve_library(tmp_path, monkeypatch, answers):
    library = LibraryData()
    add_game(library, "Hades", "PC", "Roguelike")
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    set_answers(monkeypatch, answers)
    assert main(["--data", str(path)]) == 0
    assert path.read_bytes() == original


@pytest.mark.parametrize("interruption", [EOFError(), KeyboardInterrupt()])
def test_interrupted_entry_is_not_saved(tmp_path, monkeypatch, interruption, capsys):
    path = tmp_path / "library.json"
    set_answers(monkeypatch, ["2", "Unfinished game", interruption])
    assert main(["--data", str(path)]) == 0
    assert not path.exists()
    assert "unfinished input was not saved" in capsys.readouterr().out


def test_failed_save_does_not_leave_unsaved_game_in_menu(tmp_path, monkeypatch, capsys):
    path = tmp_path / "library.json"

    def fail_save(*args):
        raise StorageError("Save denied")

    monkeypatch.setattr("gamevault.menu.save_library", fail_save)
    set_answers(monkeypatch, ["2", "Hades", "PC", "RPG", "", "", "", "1", "0"])
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    assert "Save denied" in output
    assert "Added game" not in output
    assert "No games found" in output
    assert not path.exists()


def test_corrupted_library_reports_error_without_opening_menu(tmp_path, capsys):
    path = tmp_path / "library.json"
    path.write_text("broken", encoding="utf-8")
    assert main(["--data", str(path), "menu"]) == 1
    assert "Could not load" in capsys.readouterr().err
    assert path.read_text() == "broken"


def test_menu_works_through_real_module_entry_point(tmp_path):
    path = tmp_path / "library.json"
    result = subprocess.run(
        [sys.executable, "-m", "gamevault", "--data", str(path)],
        input="2\nHades\nPC\nRoguelike\n?\n8.1\n\n1\n6\n7\n\n\n0\n",
        capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 0
    assert "Added game 1: Hades." in result.stdout
    assert "GameVault Statistics" in result.stdout
    assert "Your game pick" in result.stdout
    assert load_library(path).games[0].rating == 8.1


def test_numbered_filters_narrow_genres_and_reprompt_invalid_choice(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "220")
    library = LibraryData()
    add_game(library, "Chosen game", "PC", "RPG", rating=8.1)
    add_game(library, "Other PC game", "pc", "Puzzle")
    add_game(library, "Xbox game", "Xbox", "Adventure")
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    set_answers(monkeypatch, ["5", "", "bad", "99", "2", "2", "0"])
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    assert "Enter a number from 1 to 3" in output
    assert "Chosen game" in output
    assert "Other PC game" not in output
    assert "Xbox game" not in output
    assert "Adventure" not in output
    assert path.read_bytes() == original


def test_blank_filter_choices_use_defaults(tmp_path, monkeypatch, capsys):
    library = LibraryData()
    add_game(library, "Test game", "PC", "RPG")
    path = tmp_path / "library.json"
    save_library(library, path)
    set_answers(monkeypatch, ["5", "", "", "", "0"])
    assert main(["--data", str(path)]) == 0
    assert "GameVault Library" in capsys.readouterr().out


def test_no_title_matches_skips_filter_prompts(tmp_path, monkeypatch, capsys):
    set_answers(monkeypatch, ["5", "unmatched", "0"])
    assert main(["--data", str(tmp_path / "library.json")]) == 0
    assert "No games found" in capsys.readouterr().out


def test_keyword_filter_in_search_and_recommendation(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "220")
    library = LibraryData()
    add_game(library, "Chosen title", "PC", "Turn-based RPG")
    add_game(library, "Other title", "PC", "Action RPG")
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    set_answers(monkeypatch, [
        "5", "", "", "4", "", "turn-based",
        "7", "", "4", "turn-based", "0",
    ])
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    assert "Genre contains" in output
    assert "Enter a genre keyword" in output
    assert output.count("Chosen title") == 2
    assert "Other title" not in output
    assert path.read_bytes() == original


@pytest.mark.parametrize("answers", [["1", "0"], ["5", "", "", "", "0"]])
def test_interactive_results_are_alphabetical_without_sort_prompts(tmp_path, monkeypatch, capsys, answers):
    monkeypatch.setenv("COLUMNS", "220")
    library = LibraryData()
    add_game(library, "Zebra game", "PC", "RPG", rating=9)
    add_game(library, "alpha game", "PC", "RPG", rating=5)
    add_game(library, "Middle game", "PC", "RPG")
    path = tmp_path / "library.json"
    save_library(library, path)
    set_answers(monkeypatch, answers)
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    assert output.index("alpha game") < output.index("Middle game") < output.index("Zebra game")
    assert "Sort by" not in output
    assert "Ascending" not in output
    assert "Descending" not in output


@pytest.mark.parametrize("selection", ["2", "3", "4"])
def test_recommendation_platform_choices_have_no_hybrids(tmp_path, monkeypatch, capsys, selection):
    monkeypatch.setenv("COLUMNS", "220")
    library = LibraryData()
    add_game(library, "Shared game", "Steam / Xbox / Epic", "RPG")
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    set_answers(monkeypatch, ["7", selection, "", "0"])
    assert main(["--data", str(path)]) == 0
    output = capsys.readouterr().out
    platform_choices = output.split("Genre category")[0]
    assert "All platforms" in platform_choices
    assert all(name in platform_choices for name in ("Xbox", "Epic", "Steam"))
    assert "Steam / Xbox / Epic" not in platform_choices
    assert "Shared game" in output
    assert path.read_bytes() == original
