"""Lint the knowledge base and generate its index.

brain lint            check frontmatter, links, review state and Makefiles
brain lint --verbose  also list each file as it is checked
brain index           rewrite domains/index.md
brain index --check   fail if domains/index.md is out of date
"""

import argparse
import logging
import sys
from pathlib import Path

from candiedbrain import frontmatter, makefile
from candiedbrain.index import render_index


def main() -> int:
    """Run the `brain` command with the arguments from the command line.

    Returns:
        The exit code: 0 on success, 1 if lint found errors or the index is out
        of date.
    """
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repo root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("lint").add_argument("-v", "--verbose", action="store_true", help="list each file as it is checked")
    commands.add_parser("index").add_argument("--check", action="store_true")
    args = parser.parse_args()

    if args.command == "lint":
        logging.basicConfig(stream=sys.stdout, format="%(message)s")
        logging.getLogger("candiedbrain").setLevel(logging.INFO if args.verbose else logging.WARNING)
        errors, warnings = frontmatter.lint(args.root)
        errors += makefile.lint(args.root)
        for line in warnings:
            print(f"warning: {line}")
        for line in errors:
            print(f"error: {line}")
        print(f"{len(errors)} errors, {len(warnings)} warnings")
        return 1 if errors else 0

    target = args.root / "domains/index.md"
    wanted = render_index(args.root)
    if args.check:
        if target.read_text() != wanted:
            print("domains/index.md is out of date: run `make brain/index`")
            return 1
    else:
        target.write_text(wanted)
    return 0
