import argparse
import sys
from pathlib import Path

from lib.prompt_generator import (
    generate_prompt,
    load_config,
    write_output,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a Markdown prompt from a JSON configuration."
    )

    parser.add_argument(
        "config",
        type=Path,
        help="Path to prompts.json",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    config_path = args.config.resolve()
    config = load_config(config_path)

    output_path = Path(config.output)

    if not output_path.is_absolute():
        output_path = config_path.parent / output_path

    content = generate_prompt(config, config_path.parent)

    write_output(output_path, content)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)