"""Fixtures shared by the tests."""

import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Create a scratch repo with the real schema and an empty index.

    Args:
        tmp_path: Empty folder supplied by pytest.

    Returns:
        The root of the scratch repo.
    """
    (tmp_path / "standards").mkdir()
    (tmp_path / "domains/a").mkdir(parents=True)
    shutil.copy(ROOT / "standards/frontmatter.yml", tmp_path / "standards")
    (tmp_path / "domains/index.md").write_text('---\nokf_version: "0.3"\n---\n')
    return tmp_path
