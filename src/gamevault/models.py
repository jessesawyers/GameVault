"""Game data and input validation."""

from dataclasses import dataclass, field
from datetime import date
from math import isfinite


STATUSES = ("backlog", "playing", "completed", "dropped")


def required_text(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonempty text.")
    return value.strip()


@dataclass
class Game:
    id: int
    title: str
    platform: str
    genre: str
    status: str = "backlog"
    hours_played: float | None = 0.0
    rating: float | None = None
    date_added: str = field(default_factory=lambda: date.today().isoformat())
    notes: str | None = None

    def __post_init__(self) -> None:
        if type(self.id) is not int or self.id < 1:
            raise ValueError("ID must be a positive integer.")

        self.title = required_text(self.title, "Title")
        self.platform = required_text(self.platform, "Platform")
        self.genre = required_text(self.genre, "Genre")

        if not isinstance(self.status, str) or self.status not in STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(STATUSES)}.")

        if self.hours_played is not None:
            if type(self.hours_played) not in (int, float):
                raise ValueError("Hours played must be a finite, nonnegative number or None.")
            try:
                valid_hours = isfinite(self.hours_played) and self.hours_played >= 0
            except OverflowError:
                valid_hours = False
            if not valid_hours:
                raise ValueError("Hours played must be a finite, nonnegative number or None.")

        if self.rating is not None:
            if type(self.rating) not in (int, float) or not 1 <= self.rating <= 10:
                raise ValueError("Rating must be a number from 1 to 10.")

        if not isinstance(self.date_added, str):
            raise ValueError("Date added must be a valid date in YYYY-MM-DD format.")
        try:
            parsed_date = date.fromisoformat(self.date_added)
        except ValueError:
            raise ValueError(
                "Date added must be a valid date in YYYY-MM-DD format."
            ) from None
        if parsed_date.isoformat() != self.date_added:
            raise ValueError("Date added must be a valid date in YYYY-MM-DD format.")

        if self.notes is not None:
            if not isinstance(self.notes, str):
                raise ValueError("Notes must be text or None.")
            self.notes = self.notes.strip() or None


@dataclass
class LibraryData:
    next_id: int = 1
    games: list[Game] = field(default_factory=list)

    def validate(self) -> None:
        if type(self.next_id) is not int or self.next_id < 1:
            raise ValueError("Next ID must be a positive integer.")
        if not isinstance(self.games, list):
            raise ValueError("Games must be a list.")

        ids = set()
        titles_and_platforms = set()
        for game in self.games:
            if not isinstance(game, Game):
                raise ValueError("Each library entry must be a Game.")
            if game.id in ids:
                raise ValueError("Game IDs must be unique.")
            if game.id >= self.next_id:
                raise ValueError("Next ID must be greater than every game ID.")
            key = (game.title.strip().casefold(), game.platform.strip().casefold())
            if key in titles_and_platforms:
                raise ValueError("Duplicate title and platform combination.")
            ids.add(game.id)
            titles_and_platforms.add(key)
