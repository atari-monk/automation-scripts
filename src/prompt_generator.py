import argparse
import sys
from pathlib import Path

from lib.prompt_generator import (
    copy_to_clipboard,
    generate_prompt,
    load_config,
    load_configuration_data,
    resolve_output_path,
    write_output,
)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Generate a Markdown prompt from JSON "
            "prompt and context definitions."
        )
    )

    parser.add_argument(
        "project_folder",
        type=Path,
        help=(
            "Path to the project folder containing "
            "the prompts directory."
        ),
    )

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    config = load_config(
        args.project_folder
    )

    contexts, prompts = load_configuration_data(
        config
    )

    content = generate_prompt(
        config=config,
        contexts=contexts,
        prompts=prompts,
    )

    output_path = resolve_output_path(
        config
    )

    write_output(
        output_path,
        content,
    )

    copy_to_clipboard(content)

    print(f"Prompt generated: {output_path}")
    print("Prompt copied to clipboard.")


if __name__ == "__main__":
    try:
        main()

    except (
        ValueError,
        FileNotFoundError,
        PermissionError,
        OSError,
        RuntimeError,
    ) as error:
        print(
            error,
            file=sys.stderr,
        )
        sys.exit(1)