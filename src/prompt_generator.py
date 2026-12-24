import argparse
import sys
from pathlib import Path

from lib.prompt_generator import (
    generate_prompt,
    load_config,
    load_configuration_data,
    resolve_output_path,
    write_output,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate a Markdown prompt from recursively loaded "
            "context and prompt JSON configurations."
        )
    )

    parser.add_argument(
        "config",
        type=Path,
        help="Path to config.json",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    config_path = args.config.resolve()

    config = load_config(config_path)

    contexts, prompts = load_configuration_data(config)

    content = generate_prompt(
        config=config,
        contexts=contexts,
        prompts=prompts,
    )

    output_path = resolve_output_path(
        config=config,
        config_path=config_path,
    )

    write_output(output_path, content)


if __name__ == "__main__":
    try:
        main()

    except (ValueError, FileNotFoundError, PermissionError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)