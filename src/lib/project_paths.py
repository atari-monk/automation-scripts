import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class IgnoreCollection:
    folders: frozenset[str]
    files: frozenset[str]


@dataclass(frozen=True)
class IgnoreConfig:
    collections: dict[str, IgnoreCollection]


def load_ignore_config(path: Path) -> IgnoreConfig:
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data: dict[str, Any] = json.load(file)

        return IgnoreConfig(
            collections={
                project_type: IgnoreCollection(
                    folders=frozenset(values.get("folders", [])),
                    files=frozenset(values.get("files", [])),
                )
                for project_type, values in data.items()
            }
        )

    except (json.JSONDecodeError, KeyError, TypeError, OSError) as error:
        raise ValueError(f"Invalid configuration file: {path}") from error


def get_ignored_folders(config: IgnoreConfig) -> frozenset[str]:
    return frozenset(
        folder
        for collection in config.collections.values()
        for folder in collection.folders
    )


def get_ignored_files(config: IgnoreConfig) -> frozenset[str]:
    return frozenset(
        file
        for collection in config.collections.values()
        for file in collection.files
    )


def is_ignored(
    path: Path,
    root: Path,
    ignored_names: frozenset[str],
) -> bool:
    relative_path = path.relative_to(root).as_posix()

    return path.name in ignored_names or relative_path in ignored_names


def collect_paths(
    root: Path,
    config: IgnoreConfig,
) -> list[Path]:
    root = root.resolve()

    if not root.is_dir():
        raise NotADirectoryError(root)

    ignored_folders = get_ignored_folders(config)
    ignored_files = get_ignored_files(config)

    paths: list[Path] = []

    def scan(directory: Path) -> None:
        entries = sorted(
            directory.iterdir(),
            key=lambda entry: (not entry.is_dir(), entry.name.lower()),
        )

        for entry in entries:
            if entry.is_dir():
                if not is_ignored(entry, root, ignored_folders):
                    scan(entry)

            elif entry.is_file():
                if not is_ignored(entry, root, ignored_files):
                    paths.append(entry)

    scan(root)

    return paths


def create_markdown(
    root: Path,
    paths: list[Path],
) -> str:
    root = root.resolve()

    lines = [
        "# Project Paths",
        "",
        f"Root: `{root}`",
        "",
    ]

    lines.extend(
        f"- `{path.relative_to(root).as_posix()}`"
        for path in paths
        if path.is_file()
    )

    lines.append("")

    return "\n".join(lines)


def create_full_paths(paths: list[Path]) -> str:
    return "".join(f"{path.resolve().as_posix()}\n" for path in paths)


def create_relative_paths(
    root: Path,
    paths: list[Path],
) -> str:
    root = root.resolve()

    return "".join(
        f"{path.relative_to(root).as_posix()}\n"
        for path in paths
    )


def write_project_paths(
    root: Path,
    output: Path,
    config_path: Path,
) -> None:
    root = root.resolve()
    output = output.resolve()

    config = load_ignore_config(config_path)
    paths = collect_paths(root, config)

    output.mkdir(parents=True, exist_ok=True)

    (output / "paths.txt").write_text(
        create_full_paths(paths),
        encoding="utf-8",
    )

    (output / "paths-relative.txt").write_text(
        create_relative_paths(root, paths),
        encoding="utf-8",
    )