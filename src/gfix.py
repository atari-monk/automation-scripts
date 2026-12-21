import argparse

from lib.gfix import gfix


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gfix",
        description="amends the last Git commit and pushes changes",
        epilog=(
            "if no project is provided, the current Git repository "
            "is used. If no commit message is provided, the existing "
            "commit message is preserved."
        ),
    )

    parser.add_argument(
        "project",
        nargs="?",
        help="project name (optional)",
    )

    parser.add_argument(
        "-m",
        "--message",
        help="new commit message (optional)",
    )

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    try:
        gfix(
            project=args.project,
            message=args.message,
        )
    except Exception as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()