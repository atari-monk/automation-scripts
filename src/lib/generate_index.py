from pathlib import Path


def generate_index(content_path: str | Path) -> None:
    content_path = Path(content_path).resolve()

    if not content_path.is_dir():
        raise NotADirectoryError(content_path)

    # The index is created in the parent directory of content.
    output_path = content_path.parent / "index.md"

    lines = ["# index", ""]

    # Process folders alphabetically.
    for folder in sorted(content_path.iterdir()):
        if not folder.is_dir():
            continue

        lines.extend([
            f"## {folder.name}",
            ""
        ])

        # Process Markdown files alphabetically.
        for file in sorted(folder.rglob("*.md")):
            relative_path = file.relative_to(content_path.parent)
            link = relative_path.as_posix()

            # Preserve the original filename (without extension).
            name = file.stem

            lines.append(f"- [{name}]({link})")

        lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")