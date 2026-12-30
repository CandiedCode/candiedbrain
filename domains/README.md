# Domains

What I know, one idea per file, filed by **topic**. Where an idea came from is
the `x-cb-origin` field, so a leadership lesson lands in `leadership/` whether it
came from a peer call or a class.

This folder is an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format)
v0.3 bundle. Start at [index.md](index.md), which `make brain/index` generates.

## Layout

| Folder | Covers |
| --- | --- |
| `agents/` | Harnesses, self-evolving agents, context, memory, evals |
| `leadership/` | Running engineering teams, strategy, hiring |
| `security/` | AI security, privacy, supply chain |
| `cloud-native/` | CNCF and other infrastructure projects |
| `software-delivery/` | GitHub, CI/CD, code review |

Folders appear with their first doc. Add a new one when a doc fits none of these.

## Types

| `type` | Use it for | Extra required fields |
| --- | --- | --- |
| `Learning` | A lesson or insight | |
| `Practice` | How to do something well | |
| `Technology` | A project I'm tracking | `resource`, `x-cb-stance` |
| `Paper` | Notes on one paper | `resource` |
| `Research Question` | Something worth investigating | `x-cb-progress` |

Every field is described in [standards/frontmatter.yml](../standards/frontmatter.yml).

Fields starting with `x-cb-` are this repo's own (`cb` is candiedbrain). OKF asks
for custom fields to be named `x-<producer>-<name>` so they never clash with its own.

### Stance

`x-cb-stance` is my opinion of a technology, adapted from the
[Thoughtworks Technology Radar](https://www.thoughtworks.com/radar). It is separate
from `x-cb-cncf`, which is the CNCF's maturity level for the project.

| Value | Meaning |
| --- | --- |
| `watch` | On my list, no opinion yet |
| `assess` | Worth looking into |
| `trial` | Worth trying on something real, at low risk |
| `adopt` | I'd recommend it as a default |
| `hold` | Don't start anything new with it |

## Example

```markdown
---
type: Learning
title: State the claim here
description: One sentence that tells an agent when to open this.
status: draft
x-cb-origin: class
---

Lead with the claim, then the reasoning, then when it does not apply.
```

## Review

Docs start as `draft`. `stable` requires a `verified` entry from a person, dated
no earlier than `generated.at`:

```yaml
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-30T01:00:00Z" }
verified:
  - { by: "human:CandiedCode", at: "2026-12-30T09:00:00Z" }
```

If the meaning of a stable doc changes, update `generated` and review it again.
