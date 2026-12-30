"""Tests for the `brain` command."""

from typing import TYPE_CHECKING

import pytest

from candiedbrain import cli

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


@pytest.fixture
def brain(repo: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[..., int]:
    """Provide a function that runs `brain` on the scratch repo.

    Args:
        repo: Scratch repo to run the command on.
        monkeypatch: Pytest helper that replaces the command-line arguments.

    Returns:
        A function that takes the arguments and returns the exit code.
    """

    def run(*args: str) -> int:
        """Run `brain` with the given arguments.

        Args:
            *args: Arguments to put after `--root`.

        Returns:
            The exit code.
        """
        monkeypatch.setattr("sys.argv", ["brain", "--root", str(repo), *args])
        return cli.main()

    return run


def test_lint_reports_docs_and_makefiles(repo: Path, brain: Callable[..., int], capsys: pytest.CaptureFixture[str]) -> None:
    """Check that `brain lint` fails on both bad docs and bad Makefiles.

    Args:
        repo: Scratch repo to add the bad files to.
        brain: Function that runs the command.
        capsys: Pytest helper that captures printed output.
    """
    assert brain("lint") == 0
    (repo / "domains/a/raw.md").write_text("just notes\n")
    (repo / "Makefile").write_text("a/b:\n")
    assert brain("lint") == 1
    out = capsys.readouterr().out
    assert "error: domains/a/raw.md: no frontmatter" in out
    assert "error: Makefile: a/b: needs" in out


def test_index_check_fails_until_index_is_written(brain: Callable[..., int]) -> None:
    """Check that `brain index --check` passes only once the index is current.

    Args:
        brain: Function that runs the command.
    """
    assert brain("index", "--check") == 1
    assert brain("index") == 0
    assert brain("index", "--check") == 0


def test_verbose_lists_checked_files(repo: Path, brain: Callable[..., int], caplog: pytest.LogCaptureFixture) -> None:
    """Check that `brain lint` names the files it checks only with `--verbose`.

    Args:
        repo: Scratch repo to add files to.
        brain: Function that runs the command.
        caplog: Pytest helper that captures log messages.
    """
    (repo / "domains/a/raw.md").write_text("just notes\n")
    (repo / "Makefile").write_text("")
    brain("lint")
    assert caplog.messages == []
    brain("lint", "--verbose")
    assert "checking domains/a/raw.md" in caplog.messages
    assert "checking Makefile" in caplog.messages
