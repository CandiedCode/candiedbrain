"""Tests for the index generator."""

from typing import TYPE_CHECKING

from candiedbrain.index import render_index

if TYPE_CHECKING:
    from pathlib import Path


def test_index_lists_docs_and_keeps_frontmatter(repo: Path) -> None:
    """Check that the index lists docs, keeps its frontmatter and is stable when rebuilt.

    Args:
        repo: Scratch repo to write docs in.
    """
    (repo / "domains/a/doc.md").write_text("---\ntype: Learning\ntitle: T\ndescription: D\nstatus: draft\n---\n")
    text = render_index(repo)
    assert text.startswith('---\nokf_version: "0.3"\n---\n')
    assert "# a\n\n* [T](a/doc.md) - D (Learning, draft)" in text
    (repo / "domains/index.md").write_text(text)
    assert render_index(repo) == text
