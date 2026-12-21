from pathlib import Path


def generate_index(content_path: str | Path, inside: bool = False) -> None:
    content_path = Path(content_path).resolve()

    if not content_path.is_dir():
        raise NotADirectoryError(content_path)

    output_path = (
        content_path / "index.md"
        if inside
        else content_path.parent / "index.md"
    )

    link_root = content_path if inside else content_path.parent

    lines = ["# index", ""]

    # Process Markdown files directly inside content.
    for file in sorted(content_path.glob("*.md")):
        if file == output_path:
            continue

        relative_path = file.relative_to(link_root)
        lines.append(f"- [{file.stem}]({relative_path.as_posix()})")

    if lines[-1] != "":
        lines.append("")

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
            relative_path = file.relative_to(link_root)
            lines.append(f"- [{file.stem}]({relative_path.as_posix()})")

        lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")