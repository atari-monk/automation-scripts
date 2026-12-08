from pathlib import Path
from html import escape
import argparse


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>{title}</title>

    <style>
        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            padding: 40px 20px;
            font-family: system-ui, sans-serif;
            background: #111827;
            color: #e5e7eb;
        }}

        main {{
            max-width: 850px;
            margin: auto;
        }}

        h1 {{
            margin-bottom: 30px;
            color: #f9fafb;
        }}

        .folder {{
            margin-bottom: 24px;
        }}

        .folder-title {{
            padding: 12px 16px;
            background: #1f2937;
            border-left: 4px solid #60a5fa;
            border-radius: 6px;
            font-size: 17px;
            font-weight: 600;
        }}

        .file-list {{
            list-style: none;
            padding: 0;
            margin: 8px 0 0 20px;
        }}

        .file {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding: 10px 14px;
            margin-bottom: 5px;
            background: #1f2937;
            border-radius: 5px;
        }}

        .file-name {{
            overflow-wrap: anywhere;
        }}

        button {{
            flex-shrink: 0;
            padding: 6px 12px;
            border: none;
            border-radius: 5px;
            background: #2563eb;
            color: white;
            cursor: pointer;
        }}

        button:hover {{
            background: #3b82f6;
        }}

        button.copied {{
            background: #059669;
        }}

        .empty {{
            color: #9ca3af;
            padding: 10px 14px;
        }}
    </style>
</head>

<body>
    <main>
        <h1>{title}</h1>

        {content}
    </main>

    <script>
        async function copyPath(path, button) {{
            try {{
                await navigator.clipboard.writeText(path);

                button.textContent = "Copied!";
                button.classList.add("copied");

                setTimeout(() => {{
                    button.textContent = "Copy path";
                    button.classList.remove("copied");
                }}, 1500);

            }} catch (error) {{
                alert("Could not copy path: " + error);
            }}
        }}
    </script>
</body>
</html>
"""


def generate_index(directory: Path, output: Path | None = None) -> Path:
    """
    Generate an HTML index of files organized by directory.

    Each directory becomes a section containing its files.
    Each file has a button to copy its absolute Linux path.

    Args:
        directory: Root directory to traverse.
        output: Destination HTML file.

    Returns:
        Path to the generated HTML file.
    """

    directory = Path(directory).expanduser().resolve()

    if not directory.is_dir():
        raise NotADirectoryError(directory)

    if output is None:
        output = directory / "index.html"
    else:
        output = output.expanduser().resolve()

    sections: list[str] = []

    for folder in sorted(directory.rglob("*")):
        if not folder.is_dir():
            continue

        files = sorted(
            file for file in folder.iterdir()
            if file.is_file()
        )

        if not files:
            continue

        relative_folder = folder.relative_to(directory)

        items: list[str]  = []

        for file in files:
            absolute_path = str(file.resolve())

            items.append(
                f"""
                <li class="file">
                    <span class="file-name">
                        {escape(file.name)}
                    </span>

                    <button
                        onclick="copyPath(
                            '{escape(absolute_path, quote=True)}',
                            this
                        )"
                    >
                        Copy path
                    </button>
                </li>
                """
            )

        sections.append(
            f"""
            <section class="folder">
                <div class="folder-title">
                    📁 {escape(str(relative_folder))}
                </div>

                <ul class="file-list">
                    {''.join(items)}
                </ul>
            </section>
            """
        )

    # Include files directly inside the root directory.
    root_files = sorted(
        file for file in directory.iterdir()
        if file.is_file()
    )

    if root_files:
        items = []

        for file in root_files:
            absolute_path = str(file.resolve())

            items.append(
                f"""
                <li class="file">
                    <span class="file-name">
                        {escape(file.name)}
                    </span>

                    <button
                        onclick="copyPath(
                            '{escape(absolute_path, quote=True)}',
                            this
                        )"
                    >
                        Copy path
                    </button>
                </li>
                """
            )

        sections.insert(
            0,
            f"""
            <section class="folder">
                <div class="folder-title">
                    📁 .
                </div>

                <ul class="file-list">
                    {''.join(items)}
                </ul>
            </section>
            """
        )

    html = HTML_TEMPLATE.format(
        title=escape(directory.name),
        content="".join(sections)
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")

    return output


def main():
    parser = argparse.ArgumentParser(
        description="Generate an HTML directory index."
    )

    parser.add_argument(
        "directory",
        type=Path,
        help="Directory to index."
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output HTML file."
    )

    args = parser.parse_args()

    result = generate_index(args.directory, args.output)

    print(f"Generated: {result}")


if __name__ == "__main__":
    main()