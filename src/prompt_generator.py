import argparse
import sys
from pathlib import Path

from lib.prompt_generator import (
    generate_prompt,
    load_config,
    load_contexts,
    resolve_output_path,
    write_output,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate a Markdown prompt from context and prompt "
            "JSON configurations."
        )
    )

    parser.add_argument(
        "context",
        type=Path,
        help="Path to context.json",
    )

    parser.add_argument(
        "prompt",
        type=Path,
        help="Path to prompt.json",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    context_path = args.context.resolve()
    prompt_path = args.prompt.resolve()

    contexts = load_contexts(context_path)
    config = load_config(prompt_path)

    content = generate_prompt(
        config=config,
        contexts=contexts,
        prompt_path=prompt_path,
        context_path=context_path,
    )

    output_path = resolve_output_path(
        config=config,
        config_path=prompt_path,
    )

    write_output(output_path, content)


if __name__ == "__main__":
    try:
        main()

    except (ValueError, FileNotFoundError, PermissionError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)