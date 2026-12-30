# 2. Adopt the Open Knowledge Format for domains/

Date: 2026-12-29

## Status

Proposed

## Context

`domains/` is public and meant to be read by agents, including ones I don't run.
The [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)
(OKF) v0.3 is a small open convention for this: markdown with frontmatter, where
only `type` is required.

Options:

1. **Adopt OKF, with a stricter local schema on top.**
2. **Borrow some OKF fields** in a custom schema. This suits an existing private
   knowledge base, where migration costs more than interoperability is worth.
3. **Use a custom schema only.**

## Decision

Option 1. The repo has no docs to migrate, and being readable by others is the
point of it.

- `domains/` is the bundle root. `domains/index.md` declares `okf_version`.
- OKF fields keep their OKF names and meanings.
- `standards/frontmatter.yml` is stricter than OKF: it fixes the list of types,
  requires more fields, and adds fields per type.
- Our own fields start with `x-cb-`, following OKF's `x-<producer>-<name>` rule.
- `stable` requires human review. OKF does not.

## Consequences

- Any OKF reader can use `domains/` without knowing our schema.
- OKF may make breaking changes before 1.0. We pin to 0.3 and upgrade on purpose.
- A file's path is its ID, so moving a doc means leaving a deprecated one behind.
