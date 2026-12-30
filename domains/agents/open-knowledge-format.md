---
type: Technology
title: Open Knowledge Format makes a folder of markdown readable by any agent
description: What OKF v0.3 standardizes, what it leaves out, and when adopting it is worth it.
status: draft
x-cb-origin: open-source
x-cb-stance: trial
resource: https://github.com/open-knowledge-format/open-knowledge-format
tags: [knowledge-management, frontmatter]
sources:
  - id: spec
    resource: https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
    title: OKF specification v0.3
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-30T01:20:16Z" }
stale_after: "2027-03-31"
---

OKF is a directory of markdown files with YAML frontmatter. Only `type` is
required, and there is no schema registry or required tooling.[^spec]

# What it standardizes

- **Provenance:** `sources` lists what a doc derives from, and footnotes tie
  single claims to a source.
- **Trust:** `generated` says who wrote the content and `verified` says who
  checked it. A rewrite cancels earlier checks.
- **Freshness:** `stale_after` means "check again", not "wrong".
- **Discovery:** `index.md` lets an agent see what exists before opening files.

# What it leaves out

- It has no fixed list of types, and consumers must accept unknown ones.[^spec]
  Consistency within a repo needs a stricter local linter.
- Links between docs are untyped.[^spec] The prose has to say how two ideas relate.

# When to adopt it

It costs little for a new knowledge base that others will read, and more for an
existing one whose fields must be renamed. Before 1.0, minor versions may contain
breaking changes.[^spec]

This repo adopts it. See
[ADR 2](https://github.com/CandiedCode/candiedbrain/blob/main/docs/adr/0002-adopt-open-knowledge-format.md).

[^spec]: OKF specification v0.3
