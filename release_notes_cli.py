"""Preview Doof's release notes from a local Git checkout."""

import argparse
import asyncio
import re
import sys
from pathlib import Path
from subprocess import CalledProcessError

from release import create_release_notes


def revision(value):
    """Accept simple tag and branch names for the range passed to git-release-notes."""
    if not re.fullmatch(r"[\w][\w./+-]*", value) or ".." in value:
        raise argparse.ArgumentTypeError("expected a single tag or branch name")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", type=revision, help="previous release, e.g. v1.2.3")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository path")
    parser.add_argument("--base-branch", type=revision, default="HEAD")
    parser.add_argument("--checkboxes", action="store_true", help="group by author")
    args = parser.parse_args(argv)
    version = args.version.removeprefix("v")
    if not version:
        parser.error("expected a version after v")
    try:
        notes = asyncio.run(
            create_release_notes(
                version,
                args.checkboxes,
                base_branch=args.base_branch,
                root=str(args.root),
            )
        )
    except (OSError, CalledProcessError) as exc:
        print(f"Cannot read v{version}..{args.base_branch}: {exc}", file=sys.stderr)
        return 1
    print(notes, end="" if notes.endswith("\n") else "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
