"""Calculate library statistics without terminal output."""

from collections import Counter
from dataclasses import dataclass
from statistics import mean

from gamevault.models import LibraryData, STATUSES


@dataclass
class LibraryStats:
    total_games: int
    status_counts: dict[str, int]
    platform_counts: dict[str, int]
    genre_counts: dict[str, int]
    total_hours: float
    recorded_playtimes: int
    unknown_playtimes: int
    average_rating: float | None
    rated_games: int
    completion_percent: float


def count_labels(labels: list[str]) -> dict[str, int]:
    names = {}
    for label in labels:
        names.setdefault(label.casefold(), label)
    counts = Counter(label.casefold() for label in labels)
    return {names[key]: counts[key] for key in sorted(counts)}


def calculate_stats(library: LibraryData) -> LibraryStats:
    games = library.games
    hours = [game.hours_played for game in games if game.hours_played is not None]
    ratings = [game.rating for game in games if game.rating is not None]
    status_counts = {status: 0 for status in STATUSES}
    for game in games:
        status_counts[game.status] += 1

    return LibraryStats(
        total_games=len(games),
        status_counts=status_counts,
        platform_counts=count_labels([game.platform for game in games]),
        genre_counts=count_labels([game.genre for game in games]),
        total_hours=sum(hours),
        recorded_playtimes=len(hours),
        unknown_playtimes=len(games) - len(hours),
        average_rating=mean(ratings) if ratings else None,
        rated_games=len(ratings),
        completion_percent=100 * status_counts["completed"] / len(games) if games else 0,
    )
