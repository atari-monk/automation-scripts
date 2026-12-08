import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict


class SourceData(TypedDict):
    source_folder: str
    files: list[str]


class ConfigData(TypedDict):
    sources: list[SourceData]
    output_path: str


@dataclass(frozen=True)
class Source:
    source_folder: Path
    files: list[Path]


@dataclass(frozen=True)
class Config:
    sources: list[Source]
    output_path: Path


@dataclass(frozen=True)
class SourceFile:
    name: str
    extension: str
    content: str


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Combines multiple source files into a single Markdown document. "
            "File contents are wrapped in language-specific code blocks."
        ),
        epilog=(
            "The JSON configuration must contain:\n"
            '  - "sources": list of source objects containing:\n'
            '      - "source_folder": directory containing source files\n'
            '      - "files": list of relative file paths\n'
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
        sources=[
            Source(
                source_folder=Path(source["source_folder"]),
                files=[Path(file) for file in source["files"]],
            )
            for source in data["sources"]
        ],
        output_path=Path(data["output_path"]),
    )


def read_source_files(config: Config) -> list[SourceFile]:
    source_files: list[SourceFile] = []

    for source in config.sources:
        for relative_path in source.files:
            path = source.source_folder / relative_path

            if not path.is_file():
                raise FileNotFoundError(
                    f"File does not exist or is not a regular file: {path}"
                )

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
        "mjs": "javascript",
        "cjs": "javascript",
        "ts": "typescript",
        "tsx": "tsx",
        "html": "html",
        "htm": "html",
        "css": "css",
        "scss": "scss",
        "sass": "sass",
        "less": "less",
        "json": "json",
        "md": "markdown",
        "yml": "yaml",
        "yaml": "yaml",
        "xml": "xml",
        "svg": "xml",
        "sh": "bash",
        "bash": "bash",
        "zsh": "bash",
        "c": "c",
        "h": "c",
        "cpp": "cpp",
        "cc": "cpp",
        "cxx": "cpp",
        "hpp": "cpp",
        "hh": "cpp",
        "hxx": "cpp",
        "rs": "rust",
        "go": "go",
        "java": "java",
        "kt": "kotlin",
        "kts": "kotlin",
        "swift": "swift",
        "rb": "ruby",
        "php": "php",
        "sql": "sql",
        "toml": "toml",
        "ini": "ini",
        "cfg": "ini",
        "txt": "text",
        "dockerfile": "dockerfile",
        "vue": "vue",
        "svelte": "svelte",
        "graphql": "graphql",
        "gql": "graphql",
        "proto": "protobuf",
        "lua": "lua",
        "pl": "perl",
        "r": "r",
        "dart": "dart",
        "ex": "elixir",
        "exs": "elixir",
        "erl": "erlang",
        "hrl": "erlang",
        "hs": "haskell",
        "lhs": "haskell",
        "scala": "scala",
        "sc": "scala",
        "clj": "clojure",
        "cljs": "clojure",
        "groovy": "groovy",
        "gradle": "groovy",
        "ps1": "powershell",
        "psm1": "powershell",
        "bat": "batch",
        "cmd": "batch",
        "makefile": "makefile",
        "mk": "makefile",
        "cmake": "cmake",
        "tf": "hcl",
        "hcl": "hcl",
        "lock": "text",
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

    try:
        config = parse_config(args.config)
        source_files = read_source_files(config)
        markdown = generate_markdown(source_files)
        write_markdown(config.output_path, markdown)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()