"""Rich terminal output for the game library."""

from rich.console import Console
from rich.table import Table
from rich.text import Text

from gamevault.models import Game
from gamevault.stats import LibraryStats


def display_games(games: list[Game], console: Console) -> None:
    if not games:
        console.print("No games found.")
        return

    table = Table(title="GameVault Library")
    for column in ("ID", "Title", "Platform", "Genre", "Status", "Hours", "Rating", "Added", "Notes"):
        table.add_column(column)

    for game in games:
        values = (
            str(game.id), game.title, game.platform, game.genre, game.status,
            f"{game.hours_played:g}" if game.hours_played is not None else "Not recorded",
            str(game.rating) if game.rating is not None else "-",
            game.date_added, game.notes or "-",
        )
        table.add_row(*(Text(value) for value in values))
    console.print(table)


def display_stats(stats: LibraryStats, console: Console) -> None:
    table = Table(title="GameVault Statistics")
    table.add_column("Measure")
    table.add_column("Value", justify="right")
    average = f"{stats.average_rating:.2f}/10" if stats.average_rating is not None else "Not recorded"
    values = [
        ("Total games", str(stats.total_games)),
        ("Total recorded hours", f"{stats.total_hours:.2f}"),
        ("Games with recorded playtime", str(stats.recorded_playtimes)),
        ("Games with unrecorded playtime", str(stats.unknown_playtimes)),
        ("Average rating (rated games only)", average),
        ("Rated games", str(stats.rated_games)),
        ("Completion (all games)", f"{stats.completion_percent:.1f}%"),
    ]
    values.extend((f"Status: {status}", str(count)) for status, count in stats.status_counts.items())
    for label, value in values:
        table.add_row(label, value)
    console.print(table)

    for title, counts in (("Games by Platform", stats.platform_counts),
                          ("Games by Genre", stats.genre_counts)):
        breakdown = Table(title=title)
        breakdown.add_column("Category")
        breakdown.add_column("Games", justify="right")
        for label, count in counts.items():
            breakdown.add_row(Text(label), str(count))
        if counts:
            console.print(breakdown)
