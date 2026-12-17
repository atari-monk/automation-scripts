import argparse
from pathlib import Path

from lib.project_paths import write_project_paths


IGNORE_CONFIG_PATH = Path(
    "/home/atari-monk/atari-monk/project/automation-scripts/data/project-paths-ignore.json"
)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Recursively generates full and relative path lists "
            "for a project folder."
        ),
        epilog=(
            "Ignored folders and files are configured in "
            "project-paths-ignore.json."
        ),
    )

    parser.add_argument(
        "path",
        type=Path,
        help="Path to the project folder.",
    )

    parser.add_argument(
        "output",
        type=Path,
        help="Relative path to the output folder.",
    )

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    if args.output.is_absolute():
        parser.error("Output path must be relative.")

    try:
        write_project_paths(
            root=args.path,
            output=args.output,
            config_path=IGNORE_CONFIG_PATH,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()