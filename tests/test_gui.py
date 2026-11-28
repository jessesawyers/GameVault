import tkinter as tk

import pytest

from gamevault.gui import ALL_CATEGORIES, GameEditor, GameVaultApp, RecommendationDialog, form_values, game_row
from gamevault.library import add_game
from gamevault.models import Game, LibraryData
from gamevault.storage import StorageError, load_library, save_library


def test_form_values_preserve_decimal_rating_and_unknown_hours():
    values = form_values(" Hades ", "PC", "RPG", "ignored", "8.1", True)
    assert values["rating"] == 8.1
    assert values["hours_played"] is None
    game = Game(id=1, **values)
    assert game.title == "Hades"
    assert game_row(game) == (1, "Hades", "PC", "RPG", "Not recorded", "8.1")


@pytest.mark.parametrize("hours,rating", [("bad", "8"), ("0", "bad"), ("-1", "8"), ("0", "11"), ("nan", "8")])
def test_form_invalid_values_are_rejected(hours, rating):
    with pytest.raises(ValueError):
        form_values("Title", "PC", "RPG", hours, rating, False)


@pytest.fixture(scope="module")
def desktop_root():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"A desktop display with Tk is required for widget tests: {error}")
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def app(tmp_path, desktop_root):
    root = desktop_root
    library = LibraryData()
    add_game(library, "Zebra", "Xbox", "Co-op survival horror", hours_played=None)
    add_game(library, "Alpha", "Steam / Xbox", "Action RPG", rating=8.1, notes="Keep this annotation")
    add_game(library, "Middle", "Steam", "Tactical FPS", hours_played=10)
    path = tmp_path / "library.json"
    save_library(library, path)
    instance = GameVaultApp(root, path)
    yield instance
    if instance.pending_refresh is not None:
        root.after_cancel(instance.pending_refresh)
    for widget in root.winfo_children():
        widget.destroy()


def test_desktop_filtering_and_clear_filters_are_read_only(app):
    original = app.path.read_bytes()
    assert app.table.get_children() == ("2", "3", "1")
    app.platform.set("Xbox")
    app.category.set("RPG")
    app.refresh()
    assert app.table.get_children() == ("2",)
    app.keyword.set("unmatched")
    app.refresh()
    assert not app.table.get_children()
    app.clear_filters()
    assert app.table.get_children() == ("2", "3", "1")
    assert app.path.read_bytes() == original


def test_desktop_form_saves_and_preserves_hidden_details(app):
    editor = GameEditor(app, app.library.games[1])
    editor.window.withdraw()
    editor.values["title"].set("Edited Alpha")
    editor.values["rating"].set("9.2")
    editor.unknown.set(True)
    editor.save()
    game = load_library(app.path).games[1]
    assert game.title == "Edited Alpha"
    assert game.rating == 9.2
    assert game.hours_played is None
    assert game.notes == "Keep this annotation"


def test_desktop_invalid_form_stays_open_and_does_not_save(app):
    original = app.path.read_bytes()
    editor = GameEditor(app, None)
    editor.window.withdraw()
    editor.values["title"].set("New game")
    editor.values["genre"].set("Puzzle")
    editor.values["rating"].set("11")
    editor.save()
    assert editor.window.winfo_exists()
    assert "Rating" in editor.error.get()
    assert app.path.read_bytes() == original
    editor.window.destroy()


def test_desktop_save_failure_keeps_cache_and_file_unchanged(app, monkeypatch):
    original = app.path.read_bytes()
    previous_ids = app.table.get_children()

    def fail_save(*args):
        raise StorageError("Save denied")

    monkeypatch.setattr("gamevault.gui.save_library", fail_save)
    with pytest.raises(StorageError):
        app.save_game(form_values("New", "Steam", "RPG", "0", "", False))
    assert app.table.get_children() == previous_ids
    assert len(app.library.games) == 3
    assert app.path.read_bytes() == original


def test_desktop_remove_confirms_then_saves(app, monkeypatch):
    app.table.selection_set("2")
    monkeypatch.setattr("gamevault.gui.messagebox.askyesno", lambda *args, **kwargs: False)
    app.remove_selected()
    assert len(load_library(app.path).games) == 3
    monkeypatch.setattr("gamevault.gui.messagebox.askyesno", lambda *args, **kwargs: True)
    app.remove_selected()
    assert [game.id for game in load_library(app.path).games] == [1, 3]
    assert load_library(app.path).next_id == 4


def test_recommendation_dialog_matches_hybrid_platform_and_categories(app):
    original = app.path.read_bytes()
    dialog = RecommendationDialog(app)
    dialog.window.withdraw()
    dialog.platform.set("Xbox")
    assert "RPG" in dialog.category_box.cget("values")
    assert "FPS" not in dialog.category_box.cget("values")
    dialog.category.set("RPG")
    dialog.pick()
    assert "Alpha" in dialog.result.get()
    dialog.category.set(ALL_CATEGORIES)
    dialog.keyword.set("unmatched")
    dialog.pick()
    assert "No matching games" in dialog.result.get()
    assert app.path.read_bytes() == original
    dialog.window.destroy()


@pytest.mark.parametrize("platform,expected_ids", [("Xbox", ("2", "1")), ("Steam", ("2", "3")), ("Epic", ())])
def test_desktop_platform_filters_include_combined_launchers(app, platform, expected_ids):
    original = app.path.read_bytes()
    assert app.platform_box.cget("values") == ("All platforms", "Xbox", "Epic", "Steam")
    app.platform.set(platform)
    app.refresh()
    assert app.table.get_children() == expected_ids
    assert app.path.read_bytes() == original


@pytest.mark.parametrize("selection, expected_ids", [
    ("Platform (Z–A)", ("1", "2", "3")),
    ("Rating (highest)", ("2", "1", "3")),
    ("Hours played (highest)", ("3", "2", "1")),
])
def test_desktop_sorting_is_descending_with_missing_values_last(app, selection, expected_ids):
    original = app.path.read_bytes()
    app.sort_by.set(selection)
    app.refresh()
    assert app.table.get_children() == expected_ids
    app.clear_filters()
    assert app.sort_by.get() == "Title (A–Z)"
    assert app.table.get_children() == ("2", "3", "1")
    assert app.path.read_bytes() == original


def test_desktop_sorting_combines_with_launcher_filter(app):
    app.platform.set("Steam")
    app.sort_by.set("Hours played (highest)")
    app.refresh()
    assert app.table.get_children() == ("3", "2")


@pytest.mark.parametrize("field,descending_ids,ascending_ids", [
    ("title", ("1", "3", "2"), ("2", "3", "1")),
    ("platform", ("1", "2", "3"), ("3", "2", "1")),
    ("genre", ("3", "1", "2"), ("2", "1", "3")),
    ("hours_played", ("3", "2", "1"), ("2", "3", "1")),
    ("rating", ("2", "1", "3"), ("1", "2", "3")),
])
def test_column_click_sorts_descending_then_toggles(app, field, descending_ids, ascending_ids):
    original = app.path.read_bytes()
    app.library.games[0].rating = 5
    column = "hours" if field == "hours_played" else field
    command = app.table.heading(column, "command")
    app.root.tk.call(command)
    assert app.table.get_children() == descending_ids
    assert app.table.heading(column, "text").endswith("▼")
    app.root.tk.call(command)
    assert app.table.get_children() == ascending_ids
    assert app.table.heading(column, "text").endswith("▲")
    assert app.path.read_bytes() == original


def test_heading_sort_keeps_filters_and_new_column_starts_descending(app):
    app.platform.set("Steam")
    app.sort_column("title")
    assert app.table.get_children() == ("3", "2")
    app.sort_column("title")
    app.sort_column("hours_played")
    assert app.table.get_children() == ("3", "2")
    assert app.platform.get() == "Steam"


def test_id_heading_restores_original_order_then_toggles(app):
    original = app.path.read_bytes()
    command = app.table.heading("id", "command")
    app.root.tk.call(command)
    assert app.table.get_children() == ("1", "2", "3")
    assert app.table.heading("id", "text").endswith("▲")
    app.root.tk.call(command)
    assert app.table.get_children() == ("3", "2", "1")
    assert app.table.heading("id", "text").endswith("▼")
    assert app.path.read_bytes() == original
