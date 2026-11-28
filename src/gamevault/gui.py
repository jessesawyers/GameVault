"""Desktop interface sharing the existing library and storage functions."""

from pathlib import Path
import tkinter as tk
from tkinter import font as tkfont, messagebox, ttk

from gamevault.genres import GENRE_RULES, genre_categories
from gamevault.library import add_game, edit_game, find_games, get_game, platform_matches, recommend_game, remove_game
from gamevault.models import Game
from gamevault.stats import calculate_stats
from gamevault.storage import StorageError, load_library, save_library


ALL_PLATFORMS = "All platforms"
ALL_CATEGORIES = "All categories"
PLATFORM_CHOICES = [ALL_PLATFORMS, "Xbox", "Epic", "Steam"]
BACKGROUND = "#111111"
SURFACE = "#1b1b1b"
TEXT = "#f5f5f5"
MUTED = "#a3a3a3"
SORT_CHOICES = {
    "ID (lowest)": ("id", False),
    "ID (highest)": ("id", True),
    "Title (A–Z)": ("title", False),
    "Title (Z–A)": ("title", True),
    "Platform (Z–A)": ("platform", True),
    "Platform (A–Z)": ("platform", False),
    "Genre (Z–A)": ("genre", True),
    "Genre (A–Z)": ("genre", False),
    "Rating (highest)": ("rating", True),
    "Rating (lowest)": ("rating", False),
    "Hours played (highest)": ("hours_played", True),
    "Hours played (lowest)": ("hours_played", False),
}


def form_values(title: str, platform: str, genre: str, hours: str,
                rating: str, unknown_hours: bool) -> dict:
    try:
        hours_played = None if unknown_hours else float(hours.strip() or "0")
    except ValueError:
        raise ValueError("Hours played must be a number, or select Not recorded.") from None
    try:
        personal_rating = float(rating.strip()) if rating.strip() else None
    except ValueError:
        raise ValueError("Rating must be a number from 1 to 10, or blank.") from None
    values = dict(title=title, platform=platform, genre=genre,
                  hours_played=hours_played, rating=personal_rating)
    Game(id=1, **values)
    return values


def game_row(game: Game) -> tuple:
    hours = f"{game.hours_played:.2f}".rstrip("0").rstrip(".") if game.hours_played is not None else "Not recorded"
    rating = f"{game.rating:g}" if game.rating is not None else "—"
    return game.id, game.title, game.platform, game.genre, hours, rating


def center_dialog(window: tk.Toplevel, parent: tk.Tk) -> None:
    window.update_idletasks()
    width, height = window.winfo_width(), window.winfo_height()
    x = max(0, min(parent.winfo_x() + (parent.winfo_width() - width) // 2,
                   window.winfo_screenwidth() - width))
    y = max(0, min(parent.winfo_y() + (parent.winfo_height() - height) // 2,
                   window.winfo_screenheight() - height - 60))
    window.geometry(f"+{x}+{y}")


class GameVaultApp:
    def __init__(self, root: tk.Tk, path: Path):
        self.root = root
        self.path = Path(path).resolve()
        self.library = load_library(self.path)
        self.pending_refresh = None
        root.title("GameVault")
        root.geometry("1180x800")
        root.minsize(960, 680)
        self.configure_style()
        self.search = tk.StringVar()
        self.platform = tk.StringVar(value=ALL_PLATFORMS)
        self.category = tk.StringVar(value=ALL_CATEGORIES)
        self.keyword = tk.StringVar()
        self.sort_by = tk.StringVar(value="Title (A–Z)")
        self.last_heading = None
        self.message = tk.StringVar(value="Select a game to edit, or add one to your library.")
        self.build_window()
        self.refresh()
        for variable in (self.search, self.platform, self.category, self.keyword, self.sort_by):
            variable.trace_add("write", self.schedule_refresh)
        root.bind("<Control-f>", lambda event: self.search_entry.focus_set())
        root.bind("<Control-n>", lambda event: self.open_editor())
        if root.tk.call("tk", "windowingsystem") == "aqua":
            root.bind("<Command-f>", lambda event: self.search_entry.focus_set())
            root.bind("<Command-n>", lambda event: self.open_editor())
        root.protocol("WM_DELETE_WINDOW", self.close)

    def configure_style(self):
        self.root.configure(background=BACKGROUND)
        style = ttk.Style(self.root)
        style.theme_use("clam")
        self.font_family = tkfont.nametofont("TkDefaultFont", root=self.root).actual("family")
        style.configure(".", font=(self.font_family, 10), background=BACKGROUND,
                        foreground=TEXT, bordercolor="#333333", lightcolor=SURFACE, darkcolor=SURFACE)
        style.configure("TFrame", background=BACKGROUND)
        style.configure("TLabel", background=BACKGROUND, foreground=TEXT)
        style.configure("Title.TLabel", font=(self.font_family, 28, "bold"))
        style.configure("Muted.TLabel", foreground=MUTED)
        style.configure("Card.TFrame", background=SURFACE)
        style.configure("Card.TLabel", background=SURFACE, foreground=MUTED)
        style.configure("Value.TLabel", background=SURFACE, foreground=TEXT, font=(self.font_family, 24, "bold"))
        style.configure("TButton", padding=(16, 10), background="#262626", foreground=TEXT, borderwidth=1)
        style.map("TButton", background=[("disabled", "#191919"), ("pressed", "#404040"), ("active", "#353535")],
                  foreground=[("disabled", "#777777"), ("active", "white")])
        style.configure("Accent.TButton", background="#eeeeee", foreground="#111111")
        style.map("Accent.TButton", background=[("pressed", "#bfbfbf"), ("active", "white")],
                  foreground=[("active", "#111111")])
        for widget in ("TEntry", "TCombobox"):
            style.configure(widget, fieldbackground=SURFACE, foreground=TEXT, insertcolor=TEXT,
                            arrowcolor=TEXT, padding=7, selectbackground="#454545", selectforeground="white")
            style.map(widget, fieldbackground=[("disabled", "#242424"), ("readonly", SURFACE)],
                      foreground=[("disabled", "#888888"), ("readonly", TEXT)],
                      bordercolor=[("focus", "#a3a3a3")], background=[("readonly", "#262626")])
        style.configure("TCheckbutton", background=BACKGROUND, foreground=TEXT,
                        indicatorbackground=SURFACE, indicatorforeground=TEXT)
        style.map("TCheckbutton", background=[("active", BACKGROUND)],
                  indicatorbackground=[("selected", "#555555")])
        style.configure("Treeview", rowheight=38, background=SURFACE, fieldbackground=SURFACE,
                        foreground=TEXT, borderwidth=0)
        style.configure("Treeview.Heading", font=(self.font_family, 10, "bold"), padding=(10, 12),
                        background="#252525", foreground=TEXT, relief="flat")
        style.map("Treeview.Heading", background=[("active", "#303030")])
        style.map("Treeview", background=[("selected", "#444444")], foreground=[("selected", "white")])
        style.configure("TNotebook", background=BACKGROUND, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(20, 12), background=BACKGROUND, foreground=MUTED)
        style.map("TNotebook.Tab", background=[("selected", "#282828"), ("active", "#202020")],
                  foreground=[("selected", "white"), ("active", "white")])
        style.configure("TScrollbar", background="#333333", troughcolor=BACKGROUND, arrowcolor=MUTED,
                        bordercolor=BACKGROUND)
        style.map("TScrollbar", background=[("active", "#555555")])
        for option, value in (("background", SURFACE), ("foreground", TEXT),
                              ("selectBackground", "#454545"), ("selectForeground", "white")):
            self.root.option_add(f"*TCombobox*Listbox.{option}", value)

    def build_window(self):
        body = ttk.Frame(self.root, padding=24)
        body.pack(fill="both", expand=True)
        header = ttk.Frame(body)
        header.pack(fill="x")
        ttk.Label(header, text="GameVault", style="Title.TLabel").pack(side="left")
        ttk.Button(header, text="+ Add game", style="Accent.TButton", command=self.open_editor).pack(side="right")
        ttk.Label(body, text="Your games. One place.", style="Muted.TLabel").pack(anchor="w", pady=(0, 18))

        cards = ttk.Frame(body)
        cards.pack(fill="x", pady=(0, 18))
        self.metrics = []
        for index, title in enumerate(("GAMES IN YOUR LIBRARY", "RECORDED HOURS", "AVERAGE RATING")):
            cards.columnconfigure(index, weight=1)
            card = ttk.Frame(cards, style="Card.TFrame", padding=16)
            card.grid(row=0, column=index, sticky="ew", padx=(0, 12 if index < 2 else 0))
            ttk.Label(card, text=title, style="Card.TLabel").pack(anchor="w")
            value = ttk.Label(card, style="Value.TLabel")
            value.pack(anchor="w", pady=(5, 0))
            self.metrics.append(value)

        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="both", expand=True)
        library_tab = ttk.Frame(self.tabs, padding=(0, 14))
        stats_tab = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(library_tab, text="My library")
        self.tabs.add(stats_tab, text="Statistics")

        filters = ttk.Frame(library_tab)
        filters.pack(fill="x", pady=(0, 12))
        for column, (label, variable) in enumerate((
            ("Search titles", self.search), ("Platform", self.platform),
            ("Genre category", self.category), ("Genre keyword", self.keyword),
        )):
            filters.columnconfigure(column, weight=1)
            ttk.Label(filters, text=label).grid(row=0, column=column, sticky="w", pady=(0, 5))
            if column in (1, 2):
                widget = ttk.Combobox(filters, textvariable=variable, state="readonly", width=19)
                if column == 1:
                    self.platform_box = widget
                else:
                    self.category_box = widget
            else:
                widget = ttk.Entry(filters, textvariable=variable, width=23)
                if column == 0:
                    self.search_entry = widget
            widget.grid(row=1, column=column, sticky="ew", padx=(0, 10))
        ttk.Button(filters, text="Clear filters", command=self.clear_filters).grid(row=1, column=4)

        actions = ttk.Frame(library_tab)
        actions.pack(fill="x", pady=(0, 10))
        self.result_label = ttk.Label(actions, style="Muted.TLabel")
        self.result_label.pack(side="left")
        ttk.Label(actions, text="Sort by", style="Muted.TLabel").pack(side="left", padx=(16, 6))
        self.sort_box = ttk.Combobox(actions, textvariable=self.sort_by, values=list(SORT_CHOICES),
                                     state="readonly", width=21)
        self.sort_box.pack(side="left")
        self.sort_box.bind("<<ComboboxSelected>>", self.choose_sort)
        ttk.Button(actions, text="Recommend a game", command=self.open_recommendation).pack(side="right")
        self.remove_button = ttk.Button(actions, text="Remove", command=self.remove_selected, state="disabled")
        self.remove_button.pack(side="right", padx=8)
        self.edit_button = ttk.Button(actions, text="Edit selected", command=self.edit_selected, state="disabled")
        self.edit_button.pack(side="right")

        table_frame = ttk.Frame(library_tab)
        table_frame.pack(fill="both", expand=True)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        columns = ("id", "title", "platform", "genre", "hours", "rating")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse", height=8)
        for name, label, width in zip(columns, ("ID", "Title", "Platform", "Genre", "Hours", "Rating"),
                                       (48, 300, 150, 285, 120, 70)):
            self.table.heading(name, text=label)
            field = "hours_played" if name == "hours" else name
            self.table.heading(name, command=lambda selected=field: self.sort_column(selected))
            self.table.column(name, width=width, minwidth=width if name in ("id", "hours", "rating") else 100,
                              stretch=name in ("title", "genre"))
        self.table.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(table_frame, orient="horizontal", command=self.table.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.table.tag_configure("alternate", background="#202020")
        self.table.bind("<<TreeviewSelect>>", self.selection_changed)
        self.table.bind("<Double-1>", lambda event: self.edit_selected())

        self.stats_note = ttk.Label(stats_tab, style="Muted.TLabel", wraplength=1000)
        self.stats_note.pack(anchor="w", pady=(0, 14))
        split = ttk.Frame(stats_tab)
        split.pack(fill="both", expand=True)
        self.breakdowns = []
        for column, title in enumerate(("Games by platform", "Games by genre category")):
            split.columnconfigure(column, weight=1)
            frame = ttk.Frame(split, padding=(0, 0, 16, 0))
            frame.grid(row=0, column=column, sticky="nsew")
            ttk.Label(frame, text=title, font=(self.font_family, 12, "bold")).pack(anchor="w", pady=(0, 8))
            tree = ttk.Treeview(frame, columns=("category", "count"), show="headings", height=7)
            tree.heading("category", text="Category")
            tree.heading("count", text="Games")
            tree.column("category", width=250)
            tree.column("count", width=65, stretch=False)
            scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
            scroll.pack(side="right", fill="y")
            tree.configure(yscrollcommand=scroll.set)
            tree.pack(fill="both", expand=True)
            self.breakdowns.append(tree)
        split.rowconfigure(0, weight=1)
        footer = ttk.Frame(body)
        footer.pack(side="bottom", before=self.tabs, fill="x", pady=(10, 0))
        ttk.Label(footer, textvariable=self.message, style="Muted.TLabel").pack(anchor="w")
        ttk.Label(footer, text=f"Library: {self.path}", style="Muted.TLabel").pack(anchor="w", pady=(4, 0))

    def schedule_refresh(self, *args):
        if self.pending_refresh is not None:
            self.root.after_cancel(self.pending_refresh)
        self.pending_refresh = self.root.after(120, self.refresh)

    def refresh(self):
        if self.pending_refresh is not None:
            self.root.after_cancel(self.pending_refresh)
        self.pending_refresh = None
        self.platform_box.configure(values=PLATFORM_CHOICES)
        if self.platform.get() not in PLATFORM_CHOICES:
            self.platform.set(ALL_PLATFORMS)
        platform = None if self.platform.get() == ALL_PLATFORMS else self.platform.get()
        search = self.search.get().strip() or None
        candidates = find_games(self.library, search=search)
        if platform is not None:
            candidates = [game for game in candidates if platform_matches(game.platform, platform)]
        available = {category for game in candidates for category in genre_categories(game.genre)}
        categories = [name for name in GENRE_RULES if name in available]
        self.category_box.configure(values=[ALL_CATEGORIES] + categories)
        if self.category.get() not in [ALL_CATEGORIES] + categories:
            self.category.set(ALL_CATEGORIES)
        category = None if self.category.get() == ALL_CATEGORIES else self.category.get()
        sort_field, descending = SORT_CHOICES[self.sort_by.get()]
        for column, label in (("id", "ID"), ("title", "Title"), ("platform", "Platform"), ("genre", "Genre"),
                              ("hours", "Hours"), ("rating", "Rating")):
            field = "hours_played" if column == "hours" else column
            arrow = (" ▼" if descending else " ▲") if field == sort_field else ""
            self.table.heading(column, text=label + arrow)
        games = find_games(self.library, search=search, category=category,
                           sort_by=sort_field, descending=descending,
                           genre_contains=self.keyword.get().strip() or None)
        if platform is not None:
            games = [game for game in games if platform_matches(game.platform, platform)]
        selected = self.table.selection()
        self.table.delete(*self.table.get_children())
        for index, game in enumerate(games):
            self.table.insert("", "end", iid=str(game.id), values=game_row(game),
                              tags=("alternate",) if index % 2 else ())
        if selected and self.table.exists(selected[0]):
            self.table.selection_set(selected[0])
        self.selection_changed()
        self.result_label.configure(text=f"{len(games)} of {len(self.library.games)} games")
        self.message.set("No games match these filters. Try clearing a filter." if not games else "Changes save automatically. Double-click a game to edit.")
        stats = calculate_stats(self.library)
        self.metrics[0].configure(text=str(stats.total_games))
        self.metrics[1].configure(text=f"{stats.total_hours:,.1f}")
        self.metrics[2].configure(text=f"{stats.average_rating:.1f} / 10" if stats.average_rating is not None else "Not rated")
        self.stats_note.configure(text=f"{stats.recorded_playtimes} recorded playtimes · {stats.unknown_playtimes} not recorded · {stats.rated_games} rated games.\nGenre categories overlap, so their counts may exceed your total games.")
        for tree, counts in zip(self.breakdowns, (stats.platform_counts, stats.genre_counts)):
            tree.delete(*tree.get_children())
            for label, count in counts.items():
                tree.insert("", "end", values=(label, count))

    def choose_sort(self, event=None):
        self.last_heading = None
        self.refresh()

    def sort_column(self, field: str):
        current_field, descending = SORT_CHOICES[self.sort_by.get()]
        descending = not descending if self.last_heading == field and current_field == field else field != "id"
        label = next(label for label, value in SORT_CHOICES.items() if value == (field, descending))
        self.sort_by.set(label)
        self.last_heading = field
        self.refresh()

    def clear_filters(self):
        self.last_heading = None
        self.search.set("")
        self.platform.set(ALL_PLATFORMS)
        self.category.set(ALL_CATEGORIES)
        self.keyword.set("")
        self.sort_by.set("Title (A–Z)")
        self.refresh()

    def selection_changed(self, event=None):
        state = "normal" if self.table.selection() else "disabled"
        self.edit_button.configure(state=state)
        self.remove_button.configure(state=state)

    def edit_selected(self):
        selected = self.table.selection()
        if selected:
            self.open_editor(int(selected[0]))

    def save_game(self, values: dict, game_id: int | None = None) -> Game:
        latest = load_library(self.path)
        game = add_game(latest, **values) if game_id is None else edit_game(latest, game_id, **values)
        save_library(latest, self.path)
        self.library = latest
        self.refresh()
        return game

    def open_editor(self, game_id: int | None = None):
        try:
            game = get_game(load_library(self.path), game_id) if game_id is not None else None
        except (ValueError, StorageError) as error:
            messagebox.showerror("Could not open game", str(error), parent=self.root)
            return
        GameEditor(self, game)

    def remove_selected(self):
        selected = self.table.selection()
        if not selected:
            return
        try:
            latest = load_library(self.path)
            game = get_game(latest, int(selected[0]))
            if not messagebox.askyesno("Remove game?", f'Remove “{game.title}” from your library?', parent=self.root):
                return
            remove_game(latest, game.id)
            save_library(latest, self.path)
            self.library = latest
            self.refresh()
        except (ValueError, StorageError) as error:
            messagebox.showerror("Could not remove game", str(error), parent=self.root)

    def open_recommendation(self):
        RecommendationDialog(self)

    def close(self):
        if self.pending_refresh is not None:
            self.root.after_cancel(self.pending_refresh)
        self.root.destroy()


class GameEditor:
    def __init__(self, app: GameVaultApp, game: Game | None):
        self.app = app
        self.game = game
        self.window = tk.Toplevel(app.root)
        self.window.configure(background=BACKGROUND)
        self.window.title("Edit game" if game else "Add game")
        self.window.transient(app.root)
        self.window.resizable(False, False)
        frame = ttk.Frame(self.window, padding=24)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Edit your game" if game else "Add to your library",
                  font=(app.font_family, 18, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 18))
        self.values = {}
        initial = {
            "title": game.title if game else "", "platform": game.platform if game else "Steam",
            "genre": game.genre if game else "", "hours": str(game.hours_played) if game and game.hours_played is not None else "0",
            "rating": str(game.rating) if game and game.rating is not None else "",
        }
        for row, (name, label) in enumerate((("title", "Title"), ("platform", "Platform"),
                                            ("genre", "Genre description"), ("hours", "Total hours played"),
                                            ("rating", "Rating (1–10, or blank)")), 1):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=(0, 18), pady=8)
            variable = tk.StringVar(value=initial[name])
            self.values[name] = variable
            if name == "platform":
                widget = ttk.Combobox(frame, textvariable=variable, values=["Steam", "Xbox", "Epic"], width=38)
            else:
                widget = ttk.Entry(frame, textvariable=variable, width=40)
            widget.grid(row=row, column=1, sticky="ew", pady=8)
            if name == "title":
                widget.focus_set()
            if name == "hours":
                self.hours_entry = widget
        self.unknown = tk.BooleanVar(value=bool(game and game.hours_played is None))
        ttk.Checkbutton(frame, text="Playtime not recorded", variable=self.unknown,
                        command=self.toggle_hours).grid(row=6, column=1, sticky="w", pady=8)
        ttk.Label(frame, text="Your original genre is kept; filter categories are matched automatically.",
                  style="Muted.TLabel", wraplength=440).grid(row=7, column=0, columnspan=2, sticky="w", pady=10)
        self.error = tk.StringVar()
        ttk.Label(frame, textvariable=self.error, foreground=TEXT, wraplength=440).grid(row=8, column=0, columnspan=2, sticky="w")
        buttons = ttk.Frame(frame)
        buttons.grid(row=9, column=0, columnspan=2, sticky="e", pady=(18, 0))
        ttk.Button(buttons, text="Cancel", command=self.window.destroy).pack(side="left", padx=8)
        ttk.Button(buttons, text="Save game", style="Accent.TButton", command=self.save).pack(side="left")
        self.window.bind("<Escape>", lambda event: self.window.destroy())
        self.window.bind("<Return>", lambda event: self.save())
        self.toggle_hours()
        center_dialog(self.window, app.root)
        self.window.grab_set()

    def toggle_hours(self):
        self.hours_entry.configure(state="disabled" if self.unknown.get() else "normal")

    def save(self):
        try:
            values = form_values(**{name: variable.get() for name, variable in self.values.items()},
                                 unknown_hours=self.unknown.get())
            self.app.save_game(values, self.game.id if self.game else None)
        except (ValueError, StorageError) as error:
            self.error.set(str(error))
            return
        self.window.destroy()


class RecommendationDialog:
    def __init__(self, app: GameVaultApp):
        self.app = app
        self.window = tk.Toplevel(app.root)
        self.window.configure(background=BACKGROUND)
        self.window.title("Find your next game")
        self.window.transient(app.root)
        self.window.geometry("540x420")
        self.window.minsize(500, 400)
        frame = ttk.Frame(self.window, padding=24)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="What should you play?", font=(app.font_family, 19, "bold")).pack(anchor="w", pady=(0, 18))
        self.platform = tk.StringVar(value=ALL_PLATFORMS)
        self.category = tk.StringVar(value=ALL_CATEGORIES)
        self.keyword = tk.StringVar()
        for label, variable, options in (
            ("Platform", self.platform, PLATFORM_CHOICES),
            ("Genre category", self.category, [ALL_CATEGORIES] + list(GENRE_RULES)),
        ):
            ttk.Label(frame, text=label).pack(anchor="w")
            box = ttk.Combobox(frame, textvariable=variable, values=options, state="readonly")
            box.pack(fill="x", pady=(4, 10))
            if label == "Genre category":
                self.category_box = box
        ttk.Label(frame, text="Genre keyword (optional)").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.keyword).pack(fill="x", pady=(4, 14))
        ttk.Button(frame, text="Pick a game", style="Accent.TButton", command=self.pick).pack(anchor="w")
        self.result = tk.StringVar(value="Choose your filters, then pick a game.")
        ttk.Label(frame, textvariable=self.result, wraplength=470, justify="left").pack(anchor="w", pady=(16, 0))
        self.window.bind("<Escape>", lambda event: self.window.destroy())
        center_dialog(self.window, app.root)
        self.window.grab_set()
        self.platform.trace_add("write", self.refresh_categories)
        self.refresh_categories()

    def refresh_categories(self, *args):
        games = self.app.library.games
        if self.platform.get() != ALL_PLATFORMS:
            games = [game for game in games if platform_matches(game.platform, self.platform.get())]
        available = {category for game in games for category in genre_categories(game.genre)}
        options = [ALL_CATEGORIES] + [name for name in GENRE_RULES if name in available]
        self.category_box.configure(values=options)
        if self.category.get() not in options:
            self.category.set(ALL_CATEGORIES)

    def pick(self):
        try:
            game = recommend_game(load_library(self.app.path),
                platform=None if self.platform.get() == ALL_PLATFORMS else self.platform.get(),
                category=None if self.category.get() == ALL_CATEGORIES else self.category.get(),
                genre_contains=self.keyword.get().strip() or None)
            if game is None:
                self.result.set("No matching games. Try another category or clear a filter.")
            else:
                self.result.set(f"{game.title}\n{game.platform} · {game.genre}")
        except (ValueError, StorageError) as error:
            self.result.set(str(error))


def run_gui(path: Path) -> int:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise ValueError("A desktop display with Tk support is required for the window.") from error
    try:
        GameVaultApp(root, path)
    except StorageError as error:
        messagebox.showerror("Could not open library", str(error), parent=root)
        root.destroy()
        return 1
    root.mainloop()
    return 0
