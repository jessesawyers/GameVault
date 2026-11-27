"""Broad filter categories derived from the original genre text."""

import re


GENRE_RULES = {
    "Action": ("action", "fighting", "brawler", "beat em up", "hack and slash"),
    "Adventure": ("adventure", "exploration", "narrative", "interactive drama"),
    "RPG": ("rpg", "mmorpg", "role playing"),
    "Shooter": ("shooter", "fps", "bullet hell"),
    "FPS": ("fps", "first person shooter"),
    "Platformer": ("platformer", "platforming", "platform"),
    "Puzzle": ("puzzle", "escape room"),
    "Strategy": ("strategy", "4x", "tower defense", "auto battler", "deckbuilder"),
    "Simulation": ("simulation", "management", "tycoon", "simulator"),
    "Survival": ("survival",),
    "Horror": ("horror",),
    "Sports/Racing": ("sports", "racing", "soccer", "football", "golf", "skateboarding", "fishing"),
    "Party": ("party", "trivia", "quiz", "social deduction", "minigames"),
    "Roguelike": ("roguelike", "roguelite"),
    "Co-op": ("co op", "cooperative"),
}


def genre_categories(genre: str) -> list[str]:
    normalized = re.sub(r"[^a-z0-9]+", " ", genre.casefold()).strip()
    return [
        category for category, keywords in GENRE_RULES.items()
        if any(re.search(r"\b" + re.escape(keyword) + r"\b", normalized) for keyword in keywords)
    ]
