import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

DEV_DIR = Path(r"C:\Users\Timon\Documents\Dev_Stuff")
SKIP_DIRS = {
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "build",
    "dist",
    "target",
    ".gradle",
    ".idea",
}

app = typer.Typer(help="Overview of all your Git repositories.")
console = Console()


@dataclass
class RepoStatus:
    path: Path
    branch: str
    changed: int
    ahead: int
    behind: int


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return result.stdout.strip()


def read_status(repo: Path) -> RepoStatus:
    branch = git(repo, "branch", "--show-current")
    changes = git(repo, "status", "--porcelain")
    changed = len(changes.splitlines())
    counts = git(repo, "rev-list", "--left-right", "--count", "@{u}...HEAD")

    if counts:
        behind_text, ahead_text = counts.split()
        behind = int(behind_text)
        ahead = int(ahead_text)
    else:
        behind = 0
        ahead = 0

    return RepoStatus(repo, branch, changed, ahead, behind)


def find_repos(root: Path) -> list[Path]:
    repos = []
    for current, dirs, _files in os.walk(root):
        if ".git" in dirs:
            repos.append(Path(current))
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and d != ".git"]
    return sorted(repos)


def scan(root: Path) -> list[RepoStatus]:
    start = time.perf_counter()
    with console.status(f"Scanning {root} ..."):
        repos = [read_status(repo) for repo in find_repos(root)]
    duration = time.perf_counter() - start
    console.print(f"[dim]Scanned in {duration:.2f}s[/dim]")
    return repos


def colorize(value: int, color: str) -> str:
    if value > 0:
        return f"[{color}]{value}[/{color}]"
    return f"[dim]{value}[/dim]"


def print_table(repos: list[RepoStatus], root: Path) -> None:
    table = Table(title="repokit")
    table.add_column("Repository", style="cyan")
    table.add_column("Branch", style="magenta")
    table.add_column("Changed", justify="right")
    table.add_column("↑", justify="right")
    table.add_column("↓", justify="right")

    for status in repos:
        table.add_row(
            str(status.path.relative_to(root)),
            status.branch,
            colorize(status.changed, "red"),
            colorize(status.ahead, "yellow"),
            colorize(status.behind, "red"),
        )

    console.print(table)
    console.print(f"\n{len(repos)} repositories.")


@app.command()
def status(path: Path = DEV_DIR):
    """Show the status of all repositories."""
    repos = scan(path)
    print_table(repos, path)


@app.command()
def dirty(path: Path = DEV_DIR):
    """Show only repositories with uncommitted changes."""
    repos = scan(path)
    dirty_repos = [r for r in repos if r.changed > 0]

    if not dirty_repos:
        console.print("[green]All clean![/green]")
        return

    print_table(dirty_repos, path)


@app.command()
def ui(path: Path = DEV_DIR):
    """Open the interactive dashboard."""
    from repokit_tui import RepokitApp

    RepokitApp(path).run()


if __name__ == "__main__":
    app()
