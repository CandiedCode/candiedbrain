---
domain: make
applyTo: "**/Makefile,**/Makefile.*"
status: enforced
owners: [CandiedCode]
enforced_by: make brain/lint (src/candiedbrain/makefile.py), checkmake (.pre-commit-config.yaml, checkmake.ini)
---

# Makefile

The Makefile is the front door for people, agents and CI: run `make` to see what
the repo can do. Uppercase keywords follow [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).
Rules marked † are checked by `make brain/lint`.

```makefile
.PHONY: python/test
## Run the tests
python/test:
	uv run --locked pytest -q
```

## MUST

- † Start each target with its own `.PHONY: <target>` line, then the description,
  then the target. A single list at the top drifts as targets are added. Without `.PHONY`,
  make skips a target when a file or folder has the same name.
- † Describe each target with a `## ` comment on the line directly above it. Two
  hashes, not three. Anything in between, including `.PHONY`, hides the target
  from `help`.
- † Namespace targets as `<area>/<action>`, such as `python/test`. Only `all`,
  `check`, `clean`, `help` and `test` stay at the top level.
- Define `all`, `clean` and `test`, so anyone can use the repo without reading the
  Makefile first. checkmake requires them.
- Define each target once. checkmake reports duplicates.
- Separate namespaces with `/`, never `:`, which make reads as its own syntax.
- Make `help` the default with `.DEFAULT_GOAL := help`.
- Indent recipes with tabs.

## SHOULD

- Keep recipes to 5 lines or fewer. Put logic in `src/`, where it can be tested.
  checkmake only fails above 13, the length of `help`, because it can't exempt a
  single target.
- Compose with prerequisites, such as `test: python/test`, rather than
  calling `$(MAKE)` in a recipe.
- Give variables defaults with `?=` so callers can write `make python/test ARGS=-x`.
- Avoid `$(eval ...)`. Make expands it before the recipe runs, which is confusing.
- Split a long Makefile into one file per namespace and `include` them. `help`
  reads `$(MAKEFILE_LIST)`, so it finds those targets too.
- Stay compatible with GNU Make 3.81, which macOS ships. It ignores `.SHELLFLAGS`
  and `.ONESHELL`.

## The help target

Copy `help` from this repo's [Makefile](../Makefile). It is Cloud
Posse's version, which prints each target whose previous line starts with `## `.

This standard is based on Cloud Posse's
[Makefile best practices](https://docs.cloudposse.com/best-practices/developer/makefile),
plus the `.PHONY` rule, which their guide doesn't cover.
