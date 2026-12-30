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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate a Markdown prompt from JSON "
            "prompt and context definitions."
        )
    )

    parser.add_argument(
        "prompt_folder",
        type=Path,
        help=(
            "Path to the prompt folder containing "
            ".config.json and JSON data files."
        ),
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    prompt_folder = args.prompt_folder.resolve()

    config = load_config(prompt_folder)

    contexts, prompts = load_configuration_data(config)

    content = generate_prompt(
        config=config,
        contexts=contexts,
        prompts=prompts,
    )

    output_path = resolve_output_path(config)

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