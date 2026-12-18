import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from typing import Any, cast

@dataclass(frozen=True)
class Section:
    level: str
    title: str
    block: bool
    path: bool
    files: list[str]


@dataclass(frozen=True)
class Prompt:
    name: str
    sections: list[Section]


@dataclass(frozen=True)
class Config:
    output: str
    active: str
    prompts: list[Prompt]


def require_dict(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"Invalid {name}: expected an object")

    return cast(dict[str, Any], value)


def require_list(value: Any, name: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"Invalid {name}: expected an array")

    return cast(list[Any], value)


def require_string(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Invalid {name}: expected a non-empty string")

    return value


def require_boolean(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"Invalid {name}: expected a boolean")

    return value


def parse_section(data: Any) -> Section:
    section = require_dict(data, "section")

    level = require_string(section.get("level"), "section level")
    title = require_string(section.get("title"), "section title")
    block = require_boolean(section.get("block"), "section block")
    path = require_boolean(section.get("path"), "section path")
    files = require_list(section.get("files"), "section files")

    if not level or any(character != "#" for character in level):
        raise ValueError(f"Invalid heading level: {level}")

    if not files:
        raise ValueError(f"Section has no files: {title}")

    return Section(
        level=level,
        title=title,
        block=block,
        path=path,
        files=[
            require_string(filename, "file path")
            for filename in files
        ],
    )


def parse_prompt(data: Any) -> Prompt:
    prompt = require_dict(data, "prompt")

    name = require_string(prompt.get("name"), "prompt name")
    sections = require_list(prompt.get("sections"), "prompt sections")

    return Prompt(
        name=name,
        sections=[parse_section(section) for section in sections],
    )


def load_config(path: Path) -> Config:
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = require_dict(json.load(file), "configuration")

        output = require_string(data.get("output"), "output path")
        active = require_string(data.get("active"), "active prompt")
        prompts = require_list(data.get("prompts"), "prompts")

        if not prompts:
            raise ValueError("Configuration contains no prompts")

        return Config(
            output=output,
            active=active,
            prompts=[parse_prompt(prompt) for prompt in prompts],
        )

    except (json.JSONDecodeError, KeyError, TypeError, OSError) as error:
        raise ValueError(f"Invalid configuration file: {path}") from error


def find_active_prompt(config: Config) -> Prompt:
    for prompt in config.prompts:
        if prompt.name == config.active:
            return prompt

    raise ValueError(f"Active prompt not found: {config.active}")


def resolve_file(filename: str, config_path: Path) -> Path:
    path = Path(filename)

    if not path.is_absolute():
        path = config_path.parent / path

    path = path.resolve()

    if not path.is_file():
        raise FileNotFoundError(f"Referenced file not found: {path}")

    return path


def render_file(
    path: Path,
    block: bool,
    include_path: bool,
    base_path: Path,
) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Referenced file not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        content = file.read()

    parts: list[str] = []

    if include_path:
        relative_path = os.path.relpath(path, base_path)
        parts.append(f"`{relative_path}`")

    if block:
        extension = path.suffix.lstrip(".")
        fence_length = max(
            3,
            max(
                (
                    len(run)
                    for line in content.splitlines()
                    for run in line.split()
                    if run.startswith("`")
                ),
                default=0,
            ) + 1,
        )
        fence = "`" * fence_length

        if content:
            content_block = (
                f"{fence}{extension}\n"
                f"{content}"
                f"{'' if content.endswith(chr(10)) else chr(10)}"
                f"{fence}"
            )
        else:
            content_block = f"{fence}{extension}\n{fence}"

        parts.append(content_block)
    else:
        parts.append(content)

    return "\n\n".join(parts)


def render_section(
    section: Section,
    config_path: Path,
) -> str:
    parts = [f"{section.level} {section.title}"]

    for filename in section.files:
        path = resolve_file(filename, config_path)

        parts.append(
            render_file(
                path=path,
                block=section.block,
                include_path=section.path,
                base_path=config_path.parent,
            )
        )

    return "\n\n".join(parts)


def generate_prompt(
    config: Config,
    config_path: Path,
) -> str:
    prompt = find_active_prompt(config)

    sections = [
        render_section(section, config_path)
        for section in prompt.sections
    ]

    return "\n".join(sections) + "\n"


def validate_output_path(path: Path) -> None:
    if not path.name:
        raise ValueError(f"Invalid output path: {path}")

    if not path.parent.is_dir():
        raise ValueError(f"Invalid output directory: {path.parent}")

    if path.exists() and not path.is_file():
        raise ValueError(f"Invalid output path: {path}")

    if path.exists() and not os.access(path, os.W_OK):
        raise ValueError(f"Output file is not writable: {path}")

    if not os.access(path.parent, os.W_OK):
        raise ValueError(f"Output directory is not writable: {path.parent}")


def write_output(path: Path, content: str) -> None:
    validate_output_path(path)
    path.write_text(content, encoding="utf-8")