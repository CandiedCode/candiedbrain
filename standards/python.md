---
domain: python
applyTo: "**/*.py"
status: proposed
owners: [CandiedCode]
enforced_by: pre-commit (ruff, pytest and bandit hooks in .pre-commit-config.yaml, rules in .ruff.toml)
---

# Python

How Python is written in this repo. Uppercase keywords follow
[RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119). Rules marked † are checked
by ruff on every commit. For anything not covered here, follow the
[Google Python Style Guide](https://google.github.io/styleguide/pyguide.html).

```python
"""Find docs that need another look."""

import logging
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

LOGGER: Final = logging.getLogger(__name__)


def find_stale(reviews: Mapping[str, date], today: date) -> list[str]:
    """List the docs whose review date has passed.

    Args:
        reviews: Review date by doc path.
        today: The date to compare with.

    Returns:
        Paths of the stale docs, sorted.

    Raises:
        ValueError: If there are no docs to check.
    """
    if not reviews:
        raise ValueError("no docs to check")
    LOGGER.info("checking %d docs", len(reviews))
    return sorted(path for path, due in reviews.items() if due <= today)
```

## Setup

- Manage Python and packages with uv. Commit `uv.lock`, and pass `--locked` in
  scripts and hooks so an outdated lockfile fails.
- Pin dev tools to exact versions. Dependabot updates them.
- Give each tool its own config file, such as `.ruff.toml`, when it supports one.

## MUST

**Style**

- † Format with `ruff format` and pass `ruff check`. Lines are at most 140
  characters.
- † Use absolute imports, never relative ones.
- † Put imports that only annotations use under `if TYPE_CHECKING:`.
- † Name the rule in every `noqa`. Add a comment that says why when it isn't obvious.

**Types**

- † Annotate every parameter and return value, including `-> None` and in tests.
- Fill in generic types: `dict[str, int]`, not `dict`.

**Docstrings**

- Give every module, class and function a Google-style docstring, tests included.
  † Ruff checks these, except in functions defined inside other functions.
- Describe every parameter under `Args`. Ruff notices a missing parameter, but not a
  missing `Args` section.
- † Add `Returns`, `Yields` and `Raises` where they apply.
- † Start a function's docstring with a command: "Return the path", not "Returns the
  path".
- Leave types out of docstrings. The annotations already have them, and copies go
  out of date.

**Errors and output**

- † Never raise a plain `Exception`, and never catch every exception. Use the most
  precise type that fits.
- Print only in `cli.py`. Everywhere else, return the result or log it.
- Create loggers with `logging.getLogger(__name__)`.

**Dates**

- † Give every `datetime` a timezone.

## SHOULD

- Keep `cli.py` to parsing arguments, calling other modules and printing results.
  Give each other module one job.
- Accept the most general type the code needs, and return the exact type it builds:

  | What the function does with the argument | Annotate it as |
  | --- | --- |
  | Loops over it once | `Iterable[T]` |
  | Loops more than once, indexes it or needs its length | `Sequence[T]` |
  | Looks up keys | `Mapping[K, V]` |
  | Changes it | `list[T]`, `dict[K, V]`, and say so in the docstring |

  Don't use `Iterable` for something you loop over twice. A generator is empty the
  second time, and nothing warns you.
- Mark module constants with `Final`.
- Start the name of a helper with `_` when only its own module uses it.
- Write short error messages where they're raised. A constant for each message makes
  the code harder to follow.
- † Use `pathlib` rather than `os.path`.

## Tests

- Name each test file after its module: `frontmatter.py` has `test_frontmatter.py`.
  Put shared fixtures in `conftest.py`.
- Test real functions on real files in `tmp_path`. Mock only what a test can't run,
  such as the network or the clock. Passing the time in as an argument is better
  than mocking it.
- Use `pytest.mark.parametrize` when the same check runs on several inputs.
- Compare the exact result where you can. A count passes even when the contents are
  wrong.
- Add a test that fails without your change when you fix a bug.

## Checking it

Run `make check` for everything, or one tool at a time:

```bash
uv run ruff check --fix
uv run ruff format
make python/test
```
