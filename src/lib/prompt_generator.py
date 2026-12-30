import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast


MASTER_PROMPTS_PATH = Path(
    "/home/atari-monk/atari-monk/project/commands/data/prompts.json"
)


@dataclass(frozen=True)
class Context:
    name: str
    description: str
    files: list[str]
    source_path: Path


@dataclass(frozen=True)
class Section:
    title: str
    block: bool
    path: bool
    files: list[str]
    context: str | None


@dataclass(frozen=True)
class Prompt:
    name: str
    sections: list[Section]
    source_path: Path


@dataclass(frozen=True)
class ContextConfig:
    contexts: list[Context]


@dataclass(frozen=True)
class Config:
    output: str
    active: str
    prompt_folder: Path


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
        raise ValueError(
            f"Invalid {name}: expected a non-empty string"
        )

    return value


def require_optional_string(value: Any, name: str) -> str:
    if value is None:
        return ""

    if not isinstance(value, str):
        raise ValueError(f"Invalid {name}: expected a string")

    return value


def require_boolean(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(
            f"Invalid {name}: expected a boolean"
        )

    return value


def parse_context(data: Any, source_path: Path) -> Context:
    context = require_dict(data, "context")

    name = require_string(
        context.get("name"),
        "context name",
    )

    description = context.get("description", "")

    if not isinstance(description, str):
        raise ValueError(
            "Invalid context description: expected a string"
        )

    files = require_list(
        context.get("files"),
        "context files",
    )

    if not files:
        raise ValueError(
            f"Context has no files: {name}"
        )

    return Context(
        name=name,
        description=description,
        files=[
            require_string(filename, "context file path")
            for filename in files
        ],
        source_path=source_path,
    )


def parse_section(data: Any) -> Section:
    section = require_dict(data, "section")

    title = require_optional_string(
        section.get("title"),
        "section title",
    )

    block = require_boolean(
        section.get("block"),
        "section block",
    )

    path = require_boolean(
        section.get("path"),
        "section path",
    )

    files = require_list(
        section.get("files", []),
        "section files",
    )

    context_value = section.get("context")
    context = None

    if context_value is not None:
        context = require_string(
            context_value,
            "section context",
        )

    if not files and context is None:
        raise ValueError(
            f"Section must contain files or a context: {title}"
        )

    if files and context is not None:
        raise ValueError(
            f"Section cannot contain both files and a context: {title}"
        )

    return Section(
        title=title,
        block=block,
        path=path,
        files=[
            require_string(filename, "file path")
            for filename in files
        ],
        context=context,
    )


def parse_prompt(data: Any, source_path: Path) -> Prompt:
    prompt = require_dict(data, "prompt")

    name = require_string(
        prompt.get("name"),
        "prompt name",
    )

    sections = require_list(
        prompt.get("sections"),
        "prompt sections",
    )

    return Prompt(
        name=name,
        sections=[
            parse_section(section)
            for section in sections
        ],
        source_path=source_path,
    )


def load_json(path: Path, name: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(
            f"{name} file not found: {path}"
        )

    if not os.access(path, os.R_OK):
        raise PermissionError(
            f"{name} file is not readable: {path}"
        )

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


def resolve_prompt_folder(path: Path) -> Path:
    path = path.resolve()

    if not path.is_dir():
        raise FileNotFoundError(
            f"Prompt folder not found: {path}"
        )

    if not os.access(path, os.R_OK):
        raise PermissionError(
            f"Prompt folder is not readable: {path}"
        )

    return path


def load_config(path: Path) -> Config:
    if path.is_dir():
        prompt_folder = resolve_prompt_folder(path)
        config_path = prompt_folder / ".config.json"
    else:
        config_path = path.resolve()
        prompt_folder = resolve_prompt_folder(
            config_path.parent
        )

    data = load_json(
        config_path,
        "Configuration",
    )

    output = require_string(
        data.get("output"),
        "output path",
    )

    active = require_string(
        data.get("active"),
        "active prompt",
    )

    return Config(
        output=output,
        active=active,
        prompt_folder=prompt_folder,
    )


def load_data_file(
    path: Path,
    contexts: list[Context],
    prompts: list[Prompt],
) -> None:
    data = load_json(
        path,
        "Data",
    )

    if "contexts" in data:
        context_data = require_list(
            data["contexts"],
            "contexts",
        )

        contexts.extend(
            parse_context(context, path)
            for context in context_data
        )

    if "prompts" in data:
        prompt_data = require_list(
            data["prompts"],
            "prompts",
        )

        prompts.extend(
            parse_prompt(prompt, path)
            for prompt in prompt_data
        )


def validate_unique_names(
    contexts: list[Context],
    prompts: list[Prompt],
) -> None:
    context_names = [
        context.name
        for context in contexts
    ]

    if len(context_names) != len(set(context_names)):
        raise ValueError(
            "Configuration folders contain duplicate context names"
        )

    prompt_names = [
        prompt.name
        for prompt in prompts
    ]

    if len(prompt_names) != len(set(prompt_names)):
        raise ValueError(
            "Configuration folders contain duplicate prompt names"
        )


def load_configuration_data(
    config: Config,
) -> tuple[ContextConfig, list[Prompt]]:
    contexts: list[Context] = []
    prompts: list[Prompt] = []

    master_data = load_json(
        MASTER_PROMPTS_PATH,
        "Master prompts",
    )

    if "contexts" in master_data:
        context_data = require_list(
            master_data["contexts"],
            "master contexts",
        )

        contexts.extend(
            parse_context(context, MASTER_PROMPTS_PATH)
            for context in context_data
        )

    if "prompts" in master_data:
        prompt_data = require_list(
            master_data["prompts"],
            "master prompts",
        )

        prompts.extend(
            parse_prompt(prompt, MASTER_PROMPTS_PATH)
            for prompt in prompt_data
        )

    folder = config.prompt_folder

    if not folder.is_dir():
        raise FileNotFoundError(
            f"Configuration folder not found: {folder}"
        )

    if not os.access(folder, os.R_OK):
        raise PermissionError(
            f"Configuration folder is not readable: {folder}"
        )

    json_files = sorted(
        path
        for path in folder.rglob("*.json")
        if not path.name.startswith("_")
        and path.name != ".config.json"
        and path.is_file()
    )

    for path in json_files:
        load_data_file(
            path,
            contexts,
            prompts,
        )

    validate_unique_names(
        contexts,
        prompts,
    )

    return ContextConfig(contexts=contexts), prompts


def find_active_prompt(
    config: Config,
    prompts: list[Prompt],
) -> Prompt:
    for prompt in prompts:
        if prompt.name == config.active:
            return prompt

    raise ValueError(
        f"Active prompt not found: {config.active}"
    )


def find_context(
    contexts: ContextConfig,
    name: str,
) -> Context:
    for context in contexts.contexts:
        if context.name == name:
            return context

    raise ValueError(
        f"Context not found: {name}"
    )


def resolve_file(
    filename: str,
    source_path: Path,
) -> Path:
    path = Path(filename)

    if not path.is_absolute():
        path = source_path.parent / path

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


def add_block(
    document: Document,
    content: str,
) -> None:
    document.blocks.append(content)


def render_document(document: Document) -> str:
    blocks = [
        block.strip("\n")
        for block in document.blocks
        if block.strip("\n")
    ]

    return "\n\n".join(blocks) + "\n"


def render_heading(title: str) -> str:
    title = title.strip()

    if not title:
        return ""

    if re.match(r"^#{1,6}\s+", title):
        return title

    return f"# {title}"


def render_file(
    path: Path,
    block: bool,
    include_path: bool,
    base_path: Path,
) -> str:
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
        relative_path = os.path.relpath(
            path,
            base_path,
        )

        parts.append(f"`{relative_path}`")

    if block:
        extension = path.suffix.lstrip(".")

        fence_length = max(
            3,
            max(
                (
                    len(run)
                    for run in re.findall(
                        r"`+",
                        content,
                    )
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

    return "\n\n".join(parts)


def resolve_section_files(
    section: Section,
    contexts: ContextConfig,
) -> tuple[list[str], Path]:
    if section.context is None:
        raise ValueError(
            "Section does not reference a context"
        )

    context = find_context(
        contexts,
        section.context,
    )

    return context.files, context.source_path


def render_section(
    section: Section,
    contexts: ContextConfig,
    prompt_path: Path,
    document: Document,
) -> None:
    heading = render_heading(section.title)

    if heading:
        add_block(
            document,
            heading,
        )

    if section.context is not None:
        filenames, source_path = resolve_section_files(
            section,
            contexts,
        )
    else:
        filenames = section.files
        source_path = prompt_path

    for filename in filenames:
        path = resolve_file(
            filename,
            source_path,
        )

        content = render_file(
            path=path,
            block=section.block,
            include_path=section.path,
            base_path=source_path.parent,
        )

        add_block(
            document,
            content,
        )


def generate_prompt(
    config: Config,
    contexts: ContextConfig,
    prompts: list[Prompt],
) -> str:
    prompt = find_active_prompt(
        config,
        prompts,
    )

    document = create_document()

    for section in prompt.sections:
        render_section(
            section=section,
            contexts=contexts,
            prompt_path=prompt.source_path,
            document=document,
        )

    return render_document(document)


def resolve_output_path(
    config: Config,
) -> Path:
    path = Path(config.output)

    if not path.is_absolute():
        path = config.prompt_folder / path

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

    if not os.access(path.parent, os.W_OK):
        raise PermissionError(
            f"Output directory is not writable: {path.parent}"
        )

    if path.exists() and not path.is_file():
        raise ValueError(
            f"Invalid output path: {path}"
        )

    if path.exists() and not os.access(path, os.W_OK):
        raise PermissionError(
            f"Output file is not writable: {path}"
        )


def write_output(
    path: Path,
    content: str,
) -> None:
    validate_output_path(path)

    try:
        with path.open(
            "w",
            encoding="utf-8",
            newline="",
        ) as file:
            file.write(content)

    except OSError as error:
        raise OSError(
            f"Could not write output file: {path}: {error}"
        ) from error


def copy_to_clipboard(content: str) -> None:
    executable = shutil.which("wl-copy")

    if executable is None:
        executable = shutil.which("xclip")

        if executable is None:
            raise RuntimeError(
                "No supported clipboard utility found."
            )

        command = [
            executable,
            "-selection",
            "clipboard",
            "-i",
        ]
    else:
        command = [executable]

    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            text=True,
        )

        if process.stdin is None:
            raise RuntimeError(
                "Could not open clipboard input."
            )

        process.stdin.write(content)
        process.stdin.close()

    except OSError as error:
        raise RuntimeError(
            f"Could not copy prompt to clipboard: {error}"
        ) from error