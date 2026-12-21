from pathlib import Path
import argparse

from lib.generate_index import generate_index


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="index",
        description=(
            "generates an index.md file based on the directory "
            "structure and Markdown files inside a content directory"
        ),
        epilog=(
            "example: python generate_index.py ./content -d\n"
            "the generated index.md file will be placed according "
            "to the docs flag"
        ),
    )

    parser.add_argument(
        "path",
        type=Path,
        help="path to the content directory to generate an index from",
    )

    parser.add_argument(
        "-i",
        "--inside",
        action="store_true",
        help="generate index.md inside the content directory",
    )

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    try:
        generate_index(args.path, inside=args.inside)
    except (NotADirectoryError, PermissionError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()