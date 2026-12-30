---
domain: documentation
applyTo: "domains/**/*.md,standards/*.md,.claude/skills/**/SKILL.md,plugins/*/skills/**/SKILL.md"
status: enforced
owners: [CandiedCode]
enforced_by: make brain/lint (src/candiedbrain/frontmatter.py)
---

# Frontmatter

Frontmatter is the YAML block between `---` lines at the top of a markdown file.
Agents use it to decide which docs to open and how far to trust them. Mistakes in
it are silent: the page still reads fine, but a doc goes missing from the index or
an unreviewed note passes for a reviewed one. So it is checked like code.

[frontmatter.yml](frontmatter.yml) is the registry of what each kind of file needs.
This page explains how it works. Uppercase keywords follow
[RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

## MUST

- Every file covered by the registry MUST start with a valid frontmatter block.
- Required fields MUST be present and not empty.
- Any declared field that is present MUST satisfy its rules, even an optional one.
- Dates and times MUST be quoted, or YAML turns them into something other than text.
- New fields on docs in `domains/` that OKF doesn't define MUST start with `x-cb-`.

## SHOULD

- Extend an existing schema before adding a new one.
- Give each new field a `description` saying what it is for, not only its type.
- Keep required fields few. Each one makes a note slower to write down.
- When a new rule breaks existing files, fix them in the same change.

## What is covered

| Schema | Files | Adds |
| --- | --- | --- |
| `concept` | `domains/**/*.md`, except `README.md`, `index.md` and `log.md` | Fields every knowledge doc shares |
| `technology` | Concepts with `type: Technology` | `resource`, `x-cb-stance`, `x-cb-cncf` |
| `paper` | Concepts with `type: Paper` | `resource` becomes required |
| `research-question` | Concepts with `type: Research Question` | `x-cb-progress` |
| `standards-doc` | `standards/*.md`, except `README.md` | Who owns a rule and how it is enforced |
| `skill` | `SKILL.md` in `.claude/skills/` and `plugins/*/skills/` | Claude Code's skill fields |

Fields in `domains/` follow the
[Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)
v0.3. [ADR 2](../docs/adr/0002-adopt-open-knowledge-format.md) explains why, and
[domains/README.md](../domains/README.md) shows how to write a doc.

## How the registry works

```yaml
- id: technology
  description: An open-source project or tool being tracked.
  match: ["domains/**/*.md"]
  when: { type: Technology }
  fields:
    x-cb-stance:
      description: My position, in Technology Radar terms.
      required: true
      type: string
      enum: [watch, assess, trial, adopt, hold]
```

| Schema key | Meaning |
| --- | --- |
| `id` | Unique name |
| `match` | Globs from the repo root |
| `exclude` | Globs to leave out of `match` |
| `when` | Apply only if the frontmatter has these values |
| `fields` | The fields and their rules |

A file is checked against **every** schema that fits it, so a Technology doc gets
the `concept` rules and the `technology` rules. A schema with `when` only adds to
files that another schema already covers.

| Field key | Meaning |
| --- | --- |
| `required` | Must be present and not empty. Default: false |
| `type` | `string`, `integer`, `boolean`, `list` or `object` |
| `enum` | The allowed values |
| `pattern` | A regex that must match the whole value |
| `format` | `date-time` (needs a time and UTC offset) or `date-or-date-time` |
| `items` | The type of each entry in a list |
| `fields` | Rules for the keys inside an object, or inside each object in a list |

## Adding to it

- **A field:** add it under `fields` in the schema it belongs to.
- **A concept type:** add it to the `type` enum in `concept`. If it needs its own
  fields, add a schema with `when: { type: <name> }`. Then add it to the table in
  `domains/README.md`.
- **A new kind of file:** add a schema with `match` and `fields`.

None of these need a code change. Run `make brain/lint` afterwards.

## What the linter reports

Errors fail the check. Warnings don't.

| Error | Warning |
| --- | --- |
| Missing or invalid frontmatter | A field the schema doesn't list, often a typo |
| A field that breaks its rules | A doc past its `stale_after` date |
| `stable` without a current human review | A relative link to a missing file |
| `superseded_by` on a doc that isn't deprecated, or pointing nowhere | |
| A footnote with no matching `sources` id | |

Bad or missing frontmatter, broken field rules and unlisted fields are reported for
every covered file. The rest apply only to `domains/`, and run once a doc's fields
are valid. They live in `src/candiedbrain/frontmatter.py` because they compare several
fields or files.
