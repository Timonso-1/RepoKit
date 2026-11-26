from pathlib import Path

DEV_DIR = Path(r"C:\Users\Timon\Documents\Dev_Stuff")


def main():
    print(f"Scanne {DEV_DIR} ...")

    for git_ordner in DEV_DIR.rglob("*.git"):
        repo = git_ordner.parent
        print(repo.relative_to(DEV_DIR))


if __name__ == "__main__":
    main()
