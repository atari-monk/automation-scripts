import argparse
import subprocess
import sys
from pathlib import Path


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Creates a file using the contents of your system clipboard."
        ),
        epilog=(
            "Before running the script, copy the text you want to save "
            "to your clipboard."
        ),
    )

    parser.add_argument(
        "path",
        type=Path,
        help="Path to the file where clipboard contents will be saved.",
    )

    return parser


def get_clipboard() -> str:
    result = subprocess.run(
        ["xclip", "-selection", "clipboard", "-o"],
        capture_output=True,
        text=True,
        check=True,
    )

    clipboard = result.stdout

    if not clipboard.strip():
        print("Error: Clipboard is empty.")
        sys.exit(1)

    return clipboard


def create_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    clipboard = get_clipboard()
    create_file(args.path, clipboard)


if __name__ == "__main__":
    main()