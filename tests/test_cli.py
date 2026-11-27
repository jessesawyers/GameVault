import os
import subprocess
import sys

import pytest

from gamevault.cli import main
from gamevault.storage import load_library


def add_arguments():
    return ["add", "--title", "Hades", "--platform", "PC", "--genre", "Roguelike"]


def test_add_edit_list_remove_flow(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("COLUMNS", "180")
    path = tmp_path / "library.json"
    prefix = ["--data", str(path)]
    assert main(prefix + add_arguments()) == 0
    assert "Added game 1: Hades." in capsys.readouterr().out

    assert main(prefix + ["edit", "1", "--hours", "12.5", "--rating", "9",
                          "--notes", "Continue later"]) == 0
    assert "Updated game 1" in capsys.readouterr().out
    game = load_library(path).games[0]
    assert game.hours_played == 12.5
    assert game.rating == 9
    assert game.notes == "Continue later"
    assert game.title == "Hades"

    assert main(prefix + ["list", "--search", "had", "--platform", "pc",
                          "--sort", "hours_played", "--descending"]) == 0
    output = capsys.readouterr().out
    assert "GameVault Library" in output
    assert "Hades" in output
    assert "12.5" in output
    assert "Continue later" not in output

    assert main(prefix + ["edit", "1", "--clear-rating", "--clear-notes"]) == 0
    game = load_library(path).games[0]
    assert game.rating is None
    assert game.notes is None

    assert main(prefix + ["remove", "1"]) == 0
    assert load_library(path).games == []
    assert load_library(path).next_id == 2


@pytest.mark.parametrize("arguments", [
    ["edit", "1", "--rating", "11"],
    ["edit", "1"], ["remove", "99"],
    ["add", "--title", "hades", "--platform", "pc", "--genre", "Action"],
    ["edit", "1", "--hours", "nan"],
])
def test_rejected_command_preserves_file(tmp_path, capsys, arguments):
    path = tmp_path / "library.json"
    prefix = ["--data", str(path)]
    main(prefix + add_arguments())
    original = path.read_bytes()
    capsys.readouterr()

    assert main(prefix + arguments) == 1
    assert "Error:" in capsys.readouterr().err
    assert path.read_bytes() == original


def test_empty_library_list_does_not_create_file(tmp_path, capsys):
    path = tmp_path / "library.json"
    assert main(["--data", str(path), "list"]) == 0
    assert "No games found." in capsys.readouterr().out
    assert not path.exists()


def test_corrupt_file_reports_error_without_traceback(tmp_path, capsys):
    path = tmp_path / "library.json"
    path.write_text("broken", encoding="utf-8")
    assert main(["--data", str(path)] + add_arguments()) == 1
    output = capsys.readouterr().err
    assert "Could not load" in output
    assert "Traceback" not in output
    assert path.read_text() == "broken"


def test_save_failure_does_not_report_success(tmp_path, capsys):
    path = tmp_path / "missing" / "library.json"
    assert main(["--data", str(path)] + add_arguments()) == 1
    output = capsys.readouterr()
    assert "Added game" not in output.out
    assert "Could not save" in output.err


@pytest.mark.parametrize("arguments", [
    ["add"], ["edit", "x"], ["list", "--status", "invalid"],
    ["edit", "1", "--rating", "8", "--clear-rating"],
    ["add", "--title", "Game", "--platform", "PC", "--genre", "RPG", "--hours", "abc"],
])
def test_invalid_syntax_exits_with_usage_error(arguments, capsys):
    with pytest.raises(SystemExit) as error:
        main(arguments)
    assert error.value.code == 2
    assert "usage:" in capsys.readouterr().err


def test_no_command_opens_menu(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("rich.console.Console.input", lambda self, prompt: "0")
    assert main([]) == 0
    output = capsys.readouterr()
    assert "1. View library" in output.out
    assert "Goodbye!" in output.out
    assert output.err == ""
    assert not (tmp_path / "library.json").exists()


def test_game_text_is_displayed_literally(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("COLUMNS", "180")
    prefix = ["--data", str(tmp_path / "library.json")]
    assert main(prefix + ["add", "--title", "[bold]Game[/bold]", "--platform", "PC",
                          "--genre", "RPG"]) == 0
    assert "[bold]Game[/bold]" in capsys.readouterr().out
    assert main(prefix + ["list"]) == 0
    assert "[bold]Game[/bold]" in capsys.readouterr().out


def test_module_entry_point_and_exit_codes(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "gamevault", "--data", str(tmp_path / "library.json"),
         "remove", "99"], capture_output=True, text=True, env=os.environ.copy(),
    )
    assert result.returncode == 1
    assert "No game found with ID 99" in result.stderr
    assert "Traceback" not in result.stderr


def test_decimal_rating_and_unknown_hours_round_trip(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("COLUMNS", "220")
    prefix = ["--data", str(tmp_path / "library.json")]
    assert main(prefix + add_arguments() + ["--rating", "8.1", "--unknown-hours"]) == 0
    game = load_library(tmp_path / "library.json").games[0]
    assert game.rating == 8.1
    assert game.hours_played is None
    assert main(prefix + ["list"]) == 0
    output = capsys.readouterr().out
    assert "Not recorded" in output
    assert "8.1" in output
    assert main(prefix + ["edit", "1", "--hours", "0"]) == 0
    assert load_library(tmp_path / "library.json").games[0].hours_played == 0
    assert main(prefix + ["edit", "1", "--unknown-hours"]) == 0
    assert load_library(tmp_path / "library.json").games[0].hours_played is None


def test_stats_and_recommend_are_read_only(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("COLUMNS", "200")
    path = tmp_path / "library.json"
    prefix = ["--data", str(path)]
    main(prefix + add_arguments() + ["--unknown-hours", "--rating", "8.1"])
    original = path.read_bytes()
    assert main(prefix + ["stats"]) == 0
    output = capsys.readouterr().out
    assert "GameVault Statistics" in output
    assert "Games with unrecorded playtime" in output
    assert "8.10/10" in output
    assert main(prefix + ["recommend", "--platform", "PC", "--genre", "Roguelike"]) == 0
    assert "Hades" in capsys.readouterr().out
    assert main(prefix + ["recommend", "--platform", "Xbox"]) == 0
    assert "No matching games found." in capsys.readouterr().out
    assert path.read_bytes() == original


@pytest.mark.parametrize("command", ["stats", "recommend"])
def test_read_only_commands_do_not_create_missing_library(tmp_path, capsys, command):
    path = tmp_path / "library.json"
    assert main(["--data", str(path), command]) == 0
    assert not path.exists()
