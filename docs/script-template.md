# Script Template

```py
from pathlib import Path
import argparse


# template of how to write argparse parser with help
def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "creates a file using the contents of your system clipboard"
        ),
        epilog=(
            "before running the script, copy the text you want to save "
            "to your clipboard"
        ),
    )

    parser.add_argument(
        "path",
        type=Path,
        help="path to the file where clipboard contents will be saved",
    )

    return parser


def main() -> None:
    return


if __name__ == "__main__":
    main()
```
