from pathlib import Path
import argparse

from lib.project_paths import write_project_paths


IGNORE_CONFIG_PATH = Path("/home/atari-monk/atari-monk/project/automation-scripts/data/project-paths-ignore.json")


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "recursively generates a markdown file containing "
            "all paths in a project folder"
        ),
        epilog=(
            "ignored folders and files are configured in "
            "project-paths-ignore.json"
        ),
    )

    parser.add_argument(
        "path",
        type=Path,
        help="path to the project folder",
    )

    parser.add_argument(
        "output",
        type=Path,
        help="relative path to the project-paths.md output file",
    )

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    if args.output.is_absolute():
        parser.error("output path must be relative")

    try:
        write_project_paths(
            root=args.path,
            output=args.output / "project-paths.md",
            config_path=IGNORE_CONFIG_PATH,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()