import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict


class ConfigData(TypedDict):
    source_folder: str
    files: list[str]
    output_path: str


@dataclass(frozen=True)
class Config:
    source_folder: Path
    files: list[Path]
    output_path: Path


@dataclass(frozen=True)
class SourceFile:
    name: str
    extension: str
    content: str


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Combines multiple source files into a single Markdown file. "
            "File contents are wrapped in language-specific code blocks."
        ),
        epilog=(
            "The JSON configuration must contain:\n"
            '  - "source_folder": directory containing source files\n'
            '  - "files": list of relative file paths inside source_folder\n'
            '  - "output_path": destination Markdown file path'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "config",
        type=Path,
        help="Path to the JSON configuration file.",
    )

    return parser


def parse_config(json_path: Path) -> Config:
    with json_path.open("r", encoding="utf-8") as file:
        data: ConfigData = json.load(file)

    return Config(
        source_folder=Path(data["source_folder"]),
        files=[Path(file) for file in data["files"]],
        output_path=Path(data["output_path"]),
    )


def read_source_files(config: Config) -> list[SourceFile]:
    source_files: list[SourceFile] = []

    for relative_path in config.files:
        path = config.source_folder / relative_path

        if not path.is_file():
            raise FileNotFoundError(f"File not found: {path}")

        source_files.append(
            SourceFile(
                name=relative_path.as_posix(),
                extension=path.suffix.lstrip("."),
                content=path.read_text(encoding="utf-8"),
            )
        )

    return source_files


def get_language(extension: str) -> str:
    languages: dict[str, str] = {
        "py": "python",
        "js": "javascript",
        "jsx": "jsx",
        "ts": "typescript",
        "tsx": "tsx",
        "html": "html",
        "css": "css",
        "scss": "scss",
        "json": "json",
        "md": "markdown",
        "yml": "yaml",
        "yaml": "yaml",
        "xml": "xml",
        "sh": "bash",
        "bash": "bash",
        "c": "c",
        "h": "c",
        "cpp": "cpp",
        "hpp": "cpp",
        "rs": "rust",
        "go": "go",
        "java": "java",
        "kt": "kotlin",
        "swift": "swift",
        "rb": "ruby",
        "php": "php",
        "sql": "sql",
        "toml": "toml",
        "ini": "ini",
        "txt": "text",
    }

    return languages.get(extension.lower(), "")


def get_fence(content: str) -> str:
    longest = 0
    current = 0

    for character in content:
        if character == "`":
            current += 1
            longest = max(longest, current)
        else:
            current = 0

    return "`" * max(3, longest + 1)


def generate_markdown(source_files: list[SourceFile]) -> str:
    sections: list[str] = []

    for source_file in source_files:
        language = get_language(source_file.extension)
        fence = get_fence(source_file.content)

        sections.append(
            f"## {source_file.name}\n\n"
            f"{fence}{language}\n"
            f"{source_file.content}"
            f"{'' if source_file.content.endswith(chr(10)) else chr(10)}"
            f"{fence}"
        )

    return "\n\n".join(sections) + "\n"


def write_markdown(output_path: Path, content: str) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    config = parse_config(args.config)
    source_files = read_source_files(config)
    markdown = generate_markdown(source_files)

    write_markdown(config.output_path, markdown)


if __name__ == "__main__":
    main()