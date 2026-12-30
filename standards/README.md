# Standards

Rules this repo holds itself to, written for people and agents. What I've learned
about a topic goes in [domains/](../domains/README.md) instead.

| Standard | Read it before you |
| --- | --- |
| [frontmatter.md](frontmatter.md) | Write a doc, or change the schema in [frontmatter.yml](frontmatter.yml) |
| [makefile.md](makefile.md) | Add or change a make target |
| [python.md](python.md) | Change anything in `src/` or `tests/` |

## How to read a rule

Uppercase keywords follow [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119):

| Keyword | Meaning |
| --- | --- |
| **MUST** | Required. No exceptions without changing the standard |
| **SHOULD** | The default. If you do something else, say why in the pull request |
| **MAY** | Your choice |

A keyword in a heading applies to every rule under it. In lowercase, these are
ordinary words. Text that only explains or gives an example is not a rule.

† marks a rule that a tool checks. Each standard says which tool.

## Status

Each standard has a `status` in its frontmatter:

| Status | Meaning |
| --- | --- |
| `proposed` | Written, but the owner hasn't agreed to it yet |
| `feedback` | Open for comments, and may change |
| `approved` | Agreed. Follow it, even though nothing checks it yet |
| `enforced` | Agreed, and checked by a tool or in review |

Only the owner moves a standard to `approved` or `enforced`. An agent that writes one
leaves it at `proposed`.

A tool can already be checking some rules in a `proposed` standard. Those checks still
have to pass.

## Adding a standard

1. Create one file per topic, such as `standards/github-actions.md`.
2. Start it with this frontmatter. [frontmatter.yml](frontmatter.yml) describes every
   field.

   ```yaml
   ---
   domain: github-actions
   applyTo: ".github/workflows/*.yml"
   status: proposed
   owners: [CandiedCode]
   ---
   ```

3. Say why the standard exists, show a short example that follows it, then list the
   rules by keyword.
4. If a tool checks it, name the tool and its config in `enforced_by`, and mark those
   rules with †.
5. Add it to the table at the top of this page.
6. Run `make check`.

`applyTo` tells readers which files a standard covers. No tool acts on it, so leave it
out when the standard isn't about particular files.
