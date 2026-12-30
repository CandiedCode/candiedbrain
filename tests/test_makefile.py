"""Tests for the Makefile linter."""

import pytest

from candiedbrain import makefile


def test_makefile_conventions() -> None:
    """Check that a Makefile that follows the rules has no errors."""
    good = "X := 1\n.PHONY: a/b\n## Do it\na/b:\n\techo hi: there\na/b: a/c\n"
    assert makefile.check_makefile(good) == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("## Do it\na/b:\n", "needs `.PHONY: a/b`"),
        (".PHONY: a/b a/c\n## Do it\na/b:\n", "needs `.PHONY: a/b`"),
        (".PHONY: a/b\na/b:\n", "description"),
        ("## Do it\n.PHONY: a/b\na/b:\n", "description"),
        (".PHONY: a/b\n### Do it\na/b:\n", "description"),
        (".PHONY: b\n## Do it\nb:\n", "namespace"),
    ],
)
def test_makefile_errors(text: str, expected: str) -> None:
    """Check that each broken rule gives exactly one error.

    Args:
        text: Contents of the Makefile.
        expected: Text that the error must contain.
    """
    errors = makefile.check_makefile(text)
    assert len(errors) == 1
    assert expected in errors[0]
