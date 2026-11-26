import shutil
import subprocess
from pathlib import Path

from textual import work
from textual.app import App, ComposeResult
from textual.widgets import DataTable, Footer, Header

from repokit import RepoStatus, colorize, find_repos, read_status


class RepokitApp(App):
    TITLE = "repokit"
    BINDINGS = [
        ("r", "refresh", "Refresh"),
        ("o", "open", "Open in VS Code"),
        ("q", "quit", "Quit"),
    ]

    def __init__(self, root: Path) -> None:
        super().__init__()
        self.root = root

    def compose(self) -> ComposeResult:
        yield Header()
        yield DataTable(cursor_type="row", zebra_stripes=True)
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Repository", "Branch", "Changed", "↑", "↓")
        self.action_refresh()

    # --- Scan (runs in background thread) ---

    def action_refresh(self) -> None:
        self.sub_title = "Scanning ..."
        self.scan_repos()

    @work(thread=True, exclusive=True)
    def scan_repos(self) -> None:
        repos = [read_status(repo) for repo in find_repos(self.root)]
        self.call_from_thread(self.show_repos, repos)

    def show_repos(self, repos: list[RepoStatus]) -> None:
        table = self.query_one(DataTable)
        table.clear()
        for status in repos:
            table.add_row(
                f"[cyan]{status.path.relative_to(self.root)}[/cyan]",
                f"[magenta]{status.branch}[/magenta]",
                colorize(status.changed, "red"),
                colorize(status.ahead, "yellow"),
                colorize(status.behind, "red"),
                key=str(status.path),
            )
        self.sub_title = f"{len(repos)} repositories"

    # --- Actions ---

    def selected_repo(self) -> Path | None:
        table = self.query_one(DataTable)
        if table.row_count == 0:
            return None
        row_key, _ = table.coordinate_to_cell_key(table.cursor_coordinate)
        return Path(row_key.value)

    def action_open(self) -> None:
        repo = self.selected_repo()
        if repo is None:
            return
        code = shutil.which("code")
        if code is None:
            self.notify("'code' not found in PATH", severity="error")
            return
        subprocess.Popen([code, str(repo)])
        self.notify(f"Opened {repo.name}")
