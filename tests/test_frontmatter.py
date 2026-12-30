"""Tests for the frontmatter linter."""

from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from candiedbrain import frontmatter

if TYPE_CHECKING:
    from pathlib import Path

NOW = datetime(2027, 1, 1, tzinfo=UTC)
BASE = {"type": "Learning", "title": "T", "description": "D", "status": "draft", "x-cb-origin": "personal"}


def write(repo: Path, body: str = "Text.\n", name: str = "doc", **fields: Any) -> None:
    """Write a doc to the scratch repo, valid unless `fields` breaks it.

    Args:
        repo: Scratch repo to write docs in.
        body: Text to put after the frontmatter.
        name: File name without the extension.
        **fields: Frontmatter to add or replace. None removes a field.
    """
    data = {k: v for k, v in (BASE | fields).items() if v is not None}
    text = yaml.safe_dump(data, sort_keys=False)
    (repo / f"domains/a/{name}.md").write_text(f"---\n{text}---\n\n{body}")


def test_minimal_doc_is_clean(repo: Path) -> None:
    """Check that a doc with only the required fields has no errors or warnings.

    Args:
        repo: Scratch repo to write docs in.
    """
    write(repo)
    assert frontmatter.lint(repo, NOW) == ([], [])


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({"title": None}, "title: required"),
        ({"type": "Musing"}, "type: 'Musing' is not one of"),
        ({"type": "Technology", "resource": "https://x.io"}, "x-cb-stance: required"),
        ({"type": "Paper"}, "resource: required"),
        ({"generated": {"by": "human:me", "at": "2026-12-01"}}, "needs a time"),
        ({"generated": {"by": "human:me", "at": "2026-12-01T00:00:00"}}, "needs a UTC offset"),
        ({"generated": {"by": "me", "at": "2026-12-01T00:00:00Z"}}, "generated.by: 'me' does not match"),
        ({"stale_after": "2026-02-30"}, "stale_after"),
        ({"stale_after": date(2026, 2, 1)}, "quote it"),
        ({"sources": [{"id": "x"}]}, "sources[0].resource: required"),
        ({"superseded_by": "other.md"}, "only valid with status: deprecated"),
        ({"status": "deprecated", "superseded_by": "gone.md"}, "gone.md does not exist"),
        ({"status": "stable"}, "stable needs a human: entry"),
    ],
)
def test_errors(repo: Path, fields: dict[str, Any], expected: str) -> None:
    """Check that each invalid field is reported.

    Args:
        repo: Scratch repo to write docs in.
        fields: Frontmatter that breaks a rule.
        expected: Text that one of the errors must contain.
    """
    write(repo, **fields)
    errors, _ = frontmatter.lint(repo, NOW)
    assert any(expected in e for e in errors), errors


@pytest.mark.parametrize(("reviewed", "ok"), [("2026-12-02T00:00:00Z", True), ("2026-11-30T00:00:00Z", False)])
def test_rewriting_cancels_earlier_review(repo: Path, reviewed: str, ok: bool) -> None:
    """Check that a stable doc needs a review newer than its last rewrite.

    Args:
        repo: Scratch repo to write docs in.
        reviewed: When a person checked the doc.
        ok: Whether the doc should pass.
    """
    write(
        repo,
        status="stable",
        generated={"by": "tool/1", "at": "2026-12-01T00:00:00Z"},
        verified=[{"by": "human:me", "at": reviewed}],
    )
    assert (frontmatter.lint(repo, NOW)[0] == []) is ok


def test_warnings_do_not_fail(repo: Path) -> None:
    """Check that broken links, stale docs and unknown fields are only warnings.

    Args:
        repo: Scratch repo to write docs in.
    """
    write(repo, body="[x](missing.md) `[y](code.md)`\n", stale_after="2026-12-31", titel="oops")  # cspell:ignore titel
    errors, warnings = frontmatter.lint(repo, NOW)
    assert errors == []
    assert warnings == [
        "domains/a/doc.md: titel: not in the schema (typo?)",  # cspell:ignore titel
        "domains/a/doc.md: stale since 2026-12-31: check it again",
        "domains/a/doc.md: broken link: missing.md",
    ]


def test_footnote_needs_source(repo: Path) -> None:
    """Check that a footnote needs a source with the same id.

    Args:
        repo: Scratch repo to write docs in.
    """
    write(repo, body="Claim.[^a]\n\n[^a]: A\n")
    assert "[^a]" in frontmatter.lint(repo, NOW)[0][0]
    write(repo, body="Claim.[^a]\n\n[^a]: A\n", sources=[{"id": "a", "resource": "https://x.io"}])
    assert frontmatter.lint(repo, NOW)[0] == []


def test_missing_frontmatter(repo: Path) -> None:
    """Check that a doc without frontmatter is an error.

    Args:
        repo: Scratch repo to write docs in.
    """
    (repo / "domains/a/raw.md").write_text("just notes\n")
    assert frontmatter.lint(repo, NOW)[0] == ["domains/a/raw.md: no frontmatter"]
