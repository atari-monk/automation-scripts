import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast


@dataclass(frozen=True)
class Context:
    name: str
    description: str
    files: list[str]


@dataclass(frozen=True)
class Section:
    level: str
    title: str
    block: bool
    path: bool
    files: list[str]
    context: str | None


@dataclass(frozen=True)
class Prompt:
    name: str
    sections: list[Section]


@dataclass(frozen=True)
class ContextConfig:
    contexts: list[Context]


@dataclass(frozen=True)
class Config:
    output: str
    active: str
    prompts: list[Prompt]


@dataclass
class Document:
    blocks: list[str] = field(default_factory=list[str])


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


def parse_context(data: Any) -> Context:
    context = require_dict(data, "context")

    name = require_string(context.get("name"), "context name")
    description = context.get("description", "")

    if not isinstance(description, str):
        raise ValueError("Invalid context description: expected a string")

    files = require_list(context.get("files"), "context files")

    if not files:
        raise ValueError(f"Context has no files: {name}")

    return Context(
        name=name,
        description=description,
        files=[
            require_string(filename, "context file path")
            for filename in files
        ],
    )


def parse_section(data: Any) -> Section:
    section = require_dict(data, "section")

    level = require_string(section.get("level"), "section level")
    title = require_string(section.get("title"), "section title")
    block = require_boolean(section.get("block"), "section block")
    path = require_boolean(section.get("path"), "section path")

    if any(character != "#" for character in level):
        raise ValueError(f"Invalid heading level: {level}")

    files = require_list(
        section.get("files", []),
        "section files",
    )

    context_value = section.get("context")
    context = None

    if context_value is not None:
        context = require_string(context_value, "section context")

    if not files and context is None:
        raise ValueError(
            f"Section must contain files or a context: {title}"
        )

    if files and context is not None:
        raise ValueError(
            f"Section cannot contain both files and a context: {title}"
        )

    return Section(
        level=level,
        title=title,
        block=block,
        path=path,
        files=[
            require_string(filename, "file path")
            for filename in files
        ],
        context=context,
    )


def parse_prompt(data: Any) -> Prompt:
    prompt = require_dict(data, "prompt")

    name = require_string(prompt.get("name"), "prompt name")
    sections = require_list(prompt.get("sections"), "prompt sections")

    return Prompt(
        name=name,
        sections=[
            parse_section(section)
            for section in sections
        ],
    )


def load_json(path: Path, name: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"{name} file not found: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            return require_dict(json.load(file), name)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in {name} file: {path}: {error}"
        ) from error

    except UnicodeDecodeError as error:
        raise ValueError(
            f"Invalid encoding in {name} file: {path}"
        ) from error


def load_contexts(path: Path) -> ContextConfig:
    data = load_json(path, "Context configuration")

    contexts = require_list(
        data.get("contexts"),
        "contexts",
    )

    if not contexts:
        raise ValueError("Context configuration contains no contexts")

    parsed_contexts = [
        parse_context(context)
        for context in contexts
    ]

    names = [
        context.name
        for context in parsed_contexts
    ]

    if len(names) != len(set(names)):
        raise ValueError(
            "Context configuration contains duplicate names"
        )

    return ContextConfig(contexts=parsed_contexts)


def load_config(path: Path) -> Config:
    data = load_json(path, "Prompt configuration")

    output = require_string(data.get("output"), "output path")
    active = require_string(data.get("active"), "active prompt")
    prompts = require_list(data.get("prompts"), "prompts")

    if not prompts:
        raise ValueError("Prompt configuration contains no prompts")

    parsed_prompts = [
        parse_prompt(prompt)
        for prompt in prompts
    ]

    names = [
        prompt.name
        for prompt in parsed_prompts
    ]

    if len(names) != len(set(names)):
        raise ValueError(
            "Prompt configuration contains duplicate names"
        )

    return Config(
        output=output,
        active=active,
        prompts=parsed_prompts,
    )


def find_active_prompt(config: Config) -> Prompt:
    for prompt in config.prompts:
        if prompt.name == config.active:
            return prompt

    raise ValueError(f"Active prompt not found: {config.active}")


def find_context(
    contexts: ContextConfig,
    name: str,
) -> Context:
    for context in contexts.contexts:
        if context.name == name:
            return context

    raise ValueError(f"Context not found: {name}")


def resolve_file(filename: str, config_path: Path) -> Path:
    path = Path(filename)

    if not path.is_absolute():
        path = config_path.parent / path

    path = path.resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"Referenced file not found: {path}"
        )

    if not os.access(path, os.R_OK):
        raise PermissionError(
            f"Referenced file is not readable: {path}"
        )

    return path


def create_document() -> Document:
    return Document()


def add_block(document: Document, content: str) -> None:
    document.blocks.append(content)


def render_document(document: Document) -> str:
    blocks = [
        block.strip("\n")
        for block in document.blocks
        if block.strip("\n")
    ]

    return "\n\n".join(blocks) + "\n"


def render_file(
    path: Path,
    block: bool,
    include_path: bool,
    base_path: Path,
) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(
            f"Referenced file not found: {path}"
        )

    if not os.access(path, os.R_OK):
        raise PermissionError(
            f"Referenced file is not readable: {path}"
        )

    try:
        with path.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            content = file.read()

    except UnicodeDecodeError as error:
        raise ValueError(
            f"Referenced file is not valid UTF-8: {path}"
        ) from error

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
                    for run in re.findall(r"`+", content)
                ),
                default=0,
            ) + 1,
        )

        fence = "`" * fence_length

        content_block = (
            f"{fence}{extension}\n"
            f"{content}"
            f"{'' if content.endswith(chr(10)) else chr(10)}"
            f"{fence}"
        )

        parts.append(content_block)

    else:
        parts.append(content)

    return parts


def resolve_section_files(
    section: Section,
    contexts: ContextConfig,
) -> list[str]:
    if section.context is None:
        return section.files

    context = find_context(contexts, section.context)

    return context.files


def render_section(
    section: Section,
    contexts: ContextConfig,
    context_path: Path,
    prompt_path: Path,
    document: Document,
) -> None:
    add_block(
        document,
        f"{section.level} {section.title}",
    )

    filenames = resolve_section_files(section, contexts)

    for filename in filenames:
        source_path = (
            context_path
            if section.context is not None
            else prompt_path
        )

        base_path = (
            context_path.parent
            if section.context is not None
            else prompt_path.parent
        )

        path = resolve_file(filename, source_path)

        parts = render_file(
            path=path,
            block=section.block,
            include_path=section.path,
            base_path=base_path,
        )

        for part in parts:
            add_block(document, part)


def generate_prompt(
    config: Config,
    contexts: ContextConfig,
    prompt_path: Path,
    context_path: Path,
) -> str:
    prompt = find_active_prompt(config)
    document = create_document()

    for section in prompt.sections:
        render_section(
            section=section,
            contexts=contexts,
            context_path=context_path,
            prompt_path=prompt_path,
            document=document,
        )

    return render_document(document)


def resolve_output_path(
    config: Config,
    config_path: Path,
) -> Path:
    path = Path(config.output)

    if not path.is_absolute():
        path = config_path.parent / path

    return path.resolve()


def validate_output_path(path: Path) -> None:
    if not path.name:
        raise ValueError(
            f"Invalid output path: {path}"
        )

    if not path.parent.is_dir():
        raise ValueError(
            f"Invalid output directory: {path.parent}"
        )

    if path.exists() and not path.is_file():
        raise ValueError(
            f"Invalid output path: {path}"
        )

    if path.exists() and not os.access(path, os.W_OK):
        raise PermissionError(
            f"Output file is not writable: {path}"
        )

    if not os.access(path.parent, os.W_OK):
        raise PermissionError(
            f"Output directory is not writable: {path.parent}"
        )


def write_output(path: Path, content: str) -> None:
    validate_output_path(path)

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        file.write(content)