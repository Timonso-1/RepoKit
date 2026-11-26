from pathlib import Path

DEV_DIR = Path(r"C:\Users\Timon\Documents\Dev_Stuff")


def main():
    print(f"Scanne {DEV_DIR} ...")

    anzahl = 0

    for git_ordner in DEV_DIR.rglob("*.git"):
        repo = git_ordner.parent
        print(repo.relative_to(DEV_DIR))
        anzahl += 1

    print(f"Found {anzahl} Git repositories.")


if __name__ == "__main__":
    main()
