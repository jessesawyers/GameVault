from io import StringIO

from rich.console import Console

from gamevault.display import display_games, display_stats
from gamevault.models import Game, LibraryData
from gamevault.stats import calculate_stats


def test_output_omits_status_and_completion_sections():
    stream = StringIO()
    console = Console(file=stream, width=220)
    game = Game(1, "Example", "PC", "RPG", notes="Private note")
    display_games([game], console)
    display_stats(calculate_stats(LibraryData(next_id=2, games=[game])), console)
    output = stream.getvalue()
    assert "Example" in output
    assert "Status" not in output
    assert "playing" not in output
    assert "Completion" not in output
    assert "Notes" not in output
    assert "Added" not in output
    assert "Private note" not in output
