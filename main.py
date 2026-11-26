import subprocess
from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.table import Table

DEV_DIR = Path(r"C:\Users\Timon\Documents\Dev_Stuff")


@dataclass
class RepoStatus:
    path: Path
    branch: str
    changed: int
    ahead: int
    behind: int


def main():
    console = Console()

    with console.status(f"Scanning {DEV_DIR} ..."):
        repos = [read_status(git_dir.parent) for git_dir in DEV_DIR.rglob(".git")]

    table = Table(title="repokit")
    table.add_column("Repository", style="cyan")
    table.add_column("Branch", style="magenta")
    table.add_column("Changed", justify="right")
    table.add_column("↑", justify="right")
    table.add_column("↓", justify="right")

    for status in repos:
        table.add_row(
            str(status.path.relative_to(DEV_DIR)),
            status.branch,
            colorize(status.changed, "red"),
            colorize(status.ahead, "yellow"),
            colorize(status.behind, "red"),
        )

    console.print(table)
    console.print(f"\nFound {len(repos)} Git repositories.")


def colorize(value: int, color: str) -> str:
    if value > 0:
        return f"[{color}]{value}[/{color}]"
    return f"[dim]{value}[/dim]"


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


if __name__ == "__main__":
    main()
