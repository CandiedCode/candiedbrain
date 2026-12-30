"""Lint Makefiles against the conventions in standards/makefile.md."""

import logging
import re
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

LOGGER: Final = logging.getLogger(__name__)


def check_makefile(text: str) -> list[str]:
    """Check a Makefile against the conventions in standards/makefile.md.

    Args:
        text: Full contents of the Makefile.

    Returns:
        One message per problem. Empty when the Makefile follows the rules.
    """
    errors, seen, above = [], set(), ["", ""]
    for line in text.splitlines():
        match = re.match(r"([A-Za-z0-9_%/-][A-Za-z0-9_.%/-]*):(?!=)", line)
        # Later lines for the same target only add prerequisites.
        if match and match[1] not in seen:
            name = match[1]
            seen.add(name)
            if not re.match(r"## \S", above[1]):
                errors.append(f"{name}: needs a `## ` description on the line above")
            elif above[0].split() != [".PHONY:", name]:
                errors.append(f"{name}: needs `.PHONY: {name}` above its description")
            if "/" not in name and name not in {"all", "check", "clean", "help", "test"}:
                errors.append(f"{name}: needs a namespace, such as python/{name}")
        above = [above[1], line]
    return errors


def lint(root: Path) -> list[str]:
    """Check every Makefile at the top of the repo.

    Args:
        root: The repo root.

    Returns:
        One message per problem, each starting with the file's name.
    """
    errors = []
    for path in sorted(root.glob("Makefile*")):
        LOGGER.info("checking %s", path.name)
        errors += [f"{path.name}: {e}" for e in check_makefile(path.read_text())]
    return errors
