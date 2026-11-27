"""Load and save local game libraries."""

import json
from dataclasses import asdict, fields
from pathlib import Path

from gamevault.models import Game, LibraryData


DEFAULT_PATH = Path("library.json")


class StorageError(Exception):
    """A library could not be read or safely saved."""


def library_from_dict(data: dict) -> LibraryData:
    if not isinstance(data, dict) or set(data) != {"next_id", "games"}:
        raise ValueError("Library must contain next_id and games.")
    if not isinstance(data["games"], list):
        raise ValueError("Games must be a list.")

    game_fields = {item.name for item in fields(Game)}
    games = []
    for entry in data["games"]:
        if not isinstance(entry, dict) or set(entry) - {"status"} != game_fields:
            raise ValueError("Each stored game must contain all game fields.")
        games.append(Game(**{name: entry[name] for name in game_fields}))

    library = LibraryData(next_id=data["next_id"], games=games)
    library.validate()
    return library


def load_library(path: Path | str = DEFAULT_PATH) -> LibraryData:
    path = Path(path)
    try:
        with path.open(encoding="utf-8") as source:
            data = json.load(source)
        return library_from_dict(data)
    except FileNotFoundError:
        return LibraryData()
    except (OSError, ValueError, TypeError) as error:
        raise StorageError(f"Could not load library '{path}': {error}") from error


def save_library(library: LibraryData, path: Path | str = DEFAULT_PATH) -> None:
    path = Path(path)
    try:
        data = asdict(library)
        validated_library = library_from_dict(data)
        text = json.dumps(
            asdict(validated_library), indent=2, ensure_ascii=False, allow_nan=False
        ) + "\n"
    except (ValueError, TypeError) as error:
        raise StorageError(f"Could not save library '{path}': {error}") from error

    load_library(path)
    temporary_path = path.with_name(path.name + ".tmp")
    temporary_created = False
    try:
        with temporary_path.open("x", encoding="utf-8") as target:
            temporary_created = True
            target.write(text)
        temporary_path.replace(path)
    except (OSError, UnicodeError) as error:
        raise StorageError(f"Could not save library '{path}': {error}") from error
    finally:
        if temporary_created:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError as error:
                raise StorageError(
                    f"Could not remove temporary file '{temporary_path}': {error}"
                ) from error
