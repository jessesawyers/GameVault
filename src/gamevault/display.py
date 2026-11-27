"""Rich terminal output for the game library."""

from rich.console import Console
from rich.table import Table
from rich.text import Text

from gamevault.models import Game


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
