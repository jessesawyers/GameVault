import json
from dataclasses import asdict
from pathlib import Path

import pytest

from gamevault.models import Game, LibraryData
from gamevault.storage import StorageError, load_library, save_library


@pytest.mark.parametrize("legacy_status", ["backlog", "playing", "completed", "dropped"])
def test_legacy_completion_status_is_ignored_and_removed_on_next_save(tmp_path, legacy_status):
    path = tmp_path / "library.json"
    library = sample_library()
    original = asdict(library)
    legacy = asdict(library)
    legacy["games"][0]["status"] = legacy_status
    path.write_text(json.dumps(legacy), encoding="utf-8")
    previous_bytes = path.read_bytes()

    loaded = load_library(path)
    assert loaded == library
    assert not hasattr(loaded.games[0], "status")
    assert path.read_bytes() == previous_bytes
    save_library(loaded, path)
    assert json.loads(path.read_text(encoding="utf-8")) == original


def sample_library():
    return LibraryData(
        next_id=8,
        games=[Game(3, "Pokémon Violet", "Switch", "RPG", hours_played=12.5,
                    rating=9, date_added="2026-11-27", notes="Finish the story")],
    )


def test_missing_file_returns_empty_library_without_creating_file(tmp_path):
    path = tmp_path / "library.json"
    assert load_library(path) == LibraryData(next_id=1, games=[])
    assert not path.exists()


def test_save_and_load_preserve_all_fields_and_next_id(tmp_path):
    path = tmp_path / "library.json"
    library = sample_library()
    save_library(library, path)

    assert load_library(path) == library
    assert json.loads(path.read_text(encoding="utf-8")) == asdict(library)
    assert "Pokémon" in path.read_text(encoding="utf-8")
    assert not path.with_name("library.json.tmp").exists()


def test_empty_library_keeps_next_id_after_deletion(tmp_path):
    path = tmp_path / "library.json"
    library = sample_library()
    save_library(library, path)
    library.games.clear()
    save_library(library, path)

    assert load_library(path) == LibraryData(next_id=8, games=[])


@pytest.mark.parametrize("contents", ["", "{broken", "[]", "{}", "null"])
def test_invalid_file_is_preserved_on_load_and_save(tmp_path, contents):
    path = tmp_path / "library.json"
    path.write_text(contents, encoding="utf-8")

    with pytest.raises(StorageError, match="Could not load"):
        load_library(path)
    with pytest.raises(StorageError):
        save_library(LibraryData(), path)

    assert path.read_text(encoding="utf-8") == contents
    assert not path.with_name("library.json.tmp").exists()


@pytest.mark.parametrize(
    ("field", "value"),
    [("next_id", True), ("next_id", 0), ("next_id", 3), ("games", {})],
)
def test_invalid_library_structure_is_rejected(tmp_path, field, value):
    path = tmp_path / "library.json"
    data = asdict(sample_library())
    data[field] = value
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(StorageError):
        load_library(path)


@pytest.mark.parametrize("change", ["bad_rating", "missing_date", "duplicate_id", "duplicate_title"])
def test_invalid_stored_games_are_rejected(tmp_path, change):
    data = asdict(sample_library())
    entry = data["games"][0]
    if change == "bad_rating":
        entry["rating"] = 11
    elif change == "missing_date":
        del entry["date_added"]
    elif change == "duplicate_id":
        data["games"].append({**entry, "title": "Another game"})
    else:
        data["games"].append({**entry, "id": 4, "title": " POKÉMON VIOLET ",
                              "platform": " SWITCH "})
    path = tmp_path / "library.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(StorageError):
        load_library(path)


def test_same_title_on_different_platform_is_allowed(tmp_path):
    library = sample_library()
    library.games.append(Game(4, "Pokémon Violet", "PC", "RPG"))
    path = tmp_path / "library.json"
    save_library(library, path)
    assert load_library(path) == library


def test_mutated_invalid_game_does_not_replace_saved_data(tmp_path):
    library = sample_library()
    path = tmp_path / "library.json"
    save_library(library, path)
    original = path.read_bytes()
    library.games[0].hours_played = -1

    with pytest.raises(StorageError, match="Hours played"):
        save_library(library, path)

    assert path.read_bytes() == original


def test_failed_replace_preserves_original_and_removes_temporary_file(tmp_path, monkeypatch):
    path = tmp_path / "library.json"
    save_library(sample_library(), path)
    original = path.read_bytes()

    def fail_replace(self, target):
        raise PermissionError("Replacement denied")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(StorageError, match="Replacement denied"):
        save_library(LibraryData(), path)

    assert path.read_bytes() == original
    assert not path.with_name("library.json.tmp").exists()


def test_existing_temporary_file_is_not_overwritten(tmp_path):
    path = tmp_path / "library.json"
    temporary = path.with_name("library.json.tmp")
    temporary.write_text("existing temporary data", encoding="utf-8")

    with pytest.raises(StorageError, match="Could not save"):
        save_library(LibraryData(), path)

    assert temporary.read_text(encoding="utf-8") == "existing temporary data"
    assert not path.exists()


def test_missing_parent_directory_reports_save_error(tmp_path):
    with pytest.raises(StorageError, match="Could not save"):
        save_library(LibraryData(), tmp_path / "missing" / "library.json")


def test_directory_instead_of_file_reports_load_error(tmp_path):
    with pytest.raises(StorageError, match="Could not load"):
        load_library(tmp_path)


def test_non_utf8_file_is_preserved(tmp_path):
    path = tmp_path / "library.json"
    path.write_bytes(b"\xff\xfe")
    with pytest.raises(StorageError):
        load_library(path)
    assert path.read_bytes() == b"\xff\xfe"


def test_failed_write_preserves_original_and_cleans_up(tmp_path):
    path = tmp_path / "library.json"
    library = sample_library()
    save_library(library, path)
    original = path.read_bytes()
    library.games[0].notes = "\ud800"

    with pytest.raises(StorageError, match="Could not save"):
        save_library(library, path)

    assert path.read_bytes() == original
    assert not path.with_name("library.json.tmp").exists()


def test_read_permission_error_is_reported(tmp_path, monkeypatch):
    def fail_open(self, *args, **kwargs):
        raise PermissionError("Read denied")

    monkeypatch.setattr(Path, "open", fail_open)
    with pytest.raises(StorageError, match="Read denied"):
        load_library(tmp_path / "library.json")
