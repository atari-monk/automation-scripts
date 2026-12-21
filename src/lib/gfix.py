import subprocess
from pathlib import Path


PROJECTS_DIR = Path("/home/atari-monk/atari-monk/project")


def get_project_path(project: str | None = None) -> Path:
    """Returns the project path or detects the current Git repository."""

    if project:
        return PROJECTS_DIR / project

    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
    )

    return Path(result.stdout.strip())


def run_git(path: Path, *args: str) -> None:
    """Executes a Git command in the specified repository."""

    subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
    )


def stage_changes(path: Path) -> None:
    """Stages all changes in the repository."""

    run_git(path, "add", "-A")


def amend_commit(path: Path, message: str | None = None) -> None:
    """Amends the last commit, optionally replacing its message."""

    if message:
        run_git(path, "commit", "--amend", "-m", message)
    else:
        run_git(path, "commit", "--amend", "--no-edit")


def push_changes(path: Path) -> None:
    """Force-pushes the amended commit."""

    run_git(path, "push", "--force")


def gfix(project: str | None = None, message: str | None = None) -> None:
    """Stages changes, amends the last commit and pushes it."""

    path = get_project_path(project)

    stage_changes(path)
    amend_commit(path, message)
    push_changes(path)