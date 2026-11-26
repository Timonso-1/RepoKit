import subprocess
from dataclasses import dataclass
from pathlib import Path

DEV_DIR = Path(r"C:\Users\Timon\Documents\Dev_Stuff")


@dataclass
class RepoStatus:
    path: Path
    branch: str
    changed: int
    ahead: int
    behind: int


def main():
    print(f"Scanning {DEV_DIR} ...")

    count = 0

    for git_dir in DEV_DIR.rglob(".git"):
        repo = git_dir.parent
        status = read_status(repo)
        print(
            f"{status.path.relative_to(DEV_DIR)}  [{status.branch}]  "
            f"{status.changed} changed  ↑{status.ahead} ↓{status.behind}"
        )
        count += 1

    print(f"\nFound {count} Git repositories.")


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
