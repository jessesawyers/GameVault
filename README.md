# GameVault

GameVault is an offline terminal application for organizing your video game collection across platforms. It is designed to help you manage your backlog, track what you are playing, and choose what to play next.

You will be able to add, edit, and remove games; search and filter your library; record hours played and ratings; and mark games as backlog, playing, completed, or dropped. GameVault will also display library statistics and recommend a random game from your backlog.

Your library will be saved locally in a JSON file, so no account or internet connection is needed to use the application. You will interact with it through a terminal menu or direct commands. Playtime and ratings are entered manually.

**Development status:** Game models, validation, and JSON saving/loading are implemented and tested. Application commands are not available yet. The instructions below run the initial project; the example commands describe the planned interface.

## Installation

Install Git and uv, then run:

```text
git clone https://github.com/jessesawyers/GameVault.git
cd GameVault
uv python install 3.12
uv sync --locked
```

## Running GameVault

From the project folder, run:

```text
uv run gamevault
```

Currently, this prints:

```text
Hello from gamevault!
```

An interactive menu will be added during development.

## Planned command examples

These commands are not available yet; they will be confirmed when the command interface is built.

Add a game to your backlog:

```text
uv run gamevault add --title "Hades" --platform "PC" --genre "Roguelike"
```

View your PC backlog, sorted by title:

```text
uv run gamevault list --status backlog --platform "PC" --sort title
```

Get a random recommendation from your PC backlog:

```text
uv run gamevault recommend --platform "PC"
```
