import json
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Section:
    level: str
    title: str
    block: bool
    files: list[str]


@dataclass
class Prompt:
    name: str
    sections: list[Section]


@dataclass
class Config:
    output: str
    active: str
    prompts: list[Prompt]


def load_config(path: Path) -> Config:
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return Config(
            output=data["output"],
            active=data["active"],
            prompts=[
                Prompt(
                    name=prompt["name"],
                    sections=[
                        Section(
                            level=section["level"],
                            title=section["title"],
                            block=section["block"],
                            files=section["files"],
                        )
                        for section in prompt["sections"]
                    ],
                )
                for prompt in data["prompts"]
            ],
        )

    except (json.JSONDecodeError, KeyError, TypeError, OSError) as error:
        raise ValueError(f"Invalid configuration file: {path}") from error


def find_active_prompt(config: Config) -> Prompt:
    for prompt in config.prompts:
        if prompt.name == config.active:
            return prompt

    raise ValueError(f"Active prompt not found: {config.active}")


def render_file(path: Path, block: bool) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Referenced file not found: {path}")

    content = path.read_text(encoding="utf-8")

    if not block:
        return content

    extension = path.suffix.lstrip(".")
    return f"`{path.name}`\n\n```{extension}\n{content.rstrip()}\n```"


def render_section(section: Section) -> str:
    if not section.level or set(section.level) != {"#"}:
        raise ValueError(f"Invalid heading level: {section.level}")

    if not section.title:
        raise ValueError("Section title cannot be empty")

    parts = [f"{section.level} {section.title}"]

    for filename in section.files:
        parts.append(render_file(Path(filename), section.block))

    return "\n\n".join(parts)


def generate_prompt(config: Config) -> str:
    prompt = find_active_prompt(config)

    return "\n\n".join(
        render_section(section)
        for section in prompt.sections
    ) + "\n"


def write_output(path: Path, content: str) -> None:
    if not path.parent.is_dir():
        raise ValueError(f"Invalid output directory: {path.parent}")

    if path.exists() and not path.is_file():
        raise ValueError(f"Invalid output path: {path}")

    path.write_text(content, encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        raise ValueError("Usage: python prompt-generator.py prompts.json")

    config = load_config(Path(sys.argv[1]))
    content = generate_prompt(config)
    write_output(Path(config.output), content)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)