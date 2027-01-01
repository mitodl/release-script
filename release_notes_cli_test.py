"""Exercise the read-only entry point against the same Git fixture as Doof."""

import subprocess
import sys
from pathlib import Path

import pytest


def preview(repo, *args):
    return subprocess.run(
        [sys.executable, str(Path(__file__).with_name("release_notes_cli.py")), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("tag", ["0.0.1", "v0.0.1"])
def test_preview_release_notes(test_repo_directory, tag):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=test_repo_directory)

    git("tag", "v0.0.1")
    empty = preview(test_repo_directory, tag)
    assert empty.returncode == 0, empty.stderr
    assert empty.stdout == "No new commits\n"

    git("config", "user.email", "pat@example.org")
    git("config", "user.name", "Pat")
    git("commit", "--allow-empty", "-m", "Show totals")
    before = git("rev-parse", "HEAD")
    result = preview(test_repo_directory, tag)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "- Show totals\n"
    result = preview(test_repo_directory, tag, "--checkboxes", "--base-branch", "HEAD")
    assert result.returncode == 0, result.stderr
    assert "  - [ ] Show totals" in result.stdout
    assert git("rev-parse", "HEAD") == before
    assert not git("status", "--porcelain")


def test_missing_release_tag(test_repo_directory):
    result = preview(test_repo_directory, "99.99.99")
    assert result.returncode != 0
    assert not result.stdout
    assert "v99.99.99" in result.stderr
