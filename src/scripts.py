import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Group:
    name: str
    scripts: list[str]


@dataclass
class Configuration:
    groups: list[Group]


def load_configuration(path: Path) -> Configuration:
    try:
        with path.open(encoding="utf-8") as file:
            data: Any = json.load(file)
    except OSError as error:
        raise ValueError(f"Cannot read configuration file: {error}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON: {error}") from error

    return Configuration(
        groups=[
            Group(
                name=group["name"],
                scripts=group["scripts"],
            )
            for group in data["groups"]
        ]
    )


def print_groups(groups: list[Group]) -> None:
    for group in groups:
        print(group.name)

        for script in group.scripts:
            print(f"  - {script}")


def print_group_names(groups: list[Group]) -> None:
    for group in groups:
        print(group.name)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="List available scripts organized by groups."
    )

    parser.add_argument(
        "--config",
        type=Path,
        default=Path("/home/atari-monk/atari-monk/project/automation-scripts/data/scripts.json"),
        help="Path to the JSON configuration file.",
    )

    parser.add_argument(
        "--group",
        type=str,
        help="List scripts belonging to a specific group.",
    )

    parser.add_argument(
        "--groups",
        action="store_true",
        help="List all group names without their scripts.",
    )

    args = parser.parse_args()

    try:
        configuration = load_configuration(args.config)
    except (ValueError, KeyError, TypeError) as error:
        print(f"Error: Invalid configuration: {error}", file=sys.stderr)
        return 1

    groups = configuration.groups

    names = [group.name for group in groups]

    if len(names) != len(set(names)):
        print("Error: Duplicate group names.", file=sys.stderr)
        return 1

    if args.groups:
        print_group_names(groups)
        return 0

    if args.group is not None:
        selected_group = next(
            (group for group in groups if group.name == args.group),
            None,
        )

        if selected_group is None:
            print(f"Error: Unknown group '{args.group}'", file=sys.stderr)
            return 1

        print_groups([selected_group])
        return 0

    print_groups(groups)
    return 0


if __name__ == "__main__":
    sys.exit(main())