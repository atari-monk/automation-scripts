import argparse
import subprocess
from pathlib import Path

ROOT = Path("/home/atari-monk/atari-monk/project")

parser = argparse.ArgumentParser(
    prog="clip-md",
    description="Create a project file from clipboard contents, index the project, and run gfix."
)

parser.add_argument(
    "project",
    help="Project name and folder (e.g. commands/content, prompts/content, or another-project/docs)."
)

parser.add_argument(
    "file",
    help="Relative file path (e.g. agents/workflow.md)."
)

args = parser.parse_args()

BASE = ROOT / args.project
TARGET = BASE / args.file

TARGET.parent.mkdir(parents=True, exist_ok=True)

clipboard = subprocess.run(
    ["xclip", "-selection", "clipboard", "-o"],
    capture_output=True,
    check=True
)

TARGET.write_bytes(clipboard.stdout)

index_command = ["python3", "/home/atari-monk/atari-monk/project/automation-scripts/src/generate_index.py", str(BASE)]

if "docs" in Path(args.project).parts:
    index_command.append("-i")

subprocess.run(index_command, check=True)

gfix_command = ["python3", "/home/atari-monk/atari-monk/project/automation-scripts/src/gfix.py", str(args.project)]

subprocess.run(gfix_command, check=True)