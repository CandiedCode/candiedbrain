# 3. Keep private material out of this repo

Date: 2026-12-29

## Status

Proposed

## Context

This repo is public, and some of its best inputs are not: peer-group calls held in
confidence, class material, and work. Git history and forks keep whatever is
pushed, even after it is deleted.

## Decision

Publish the lesson, never the record.

- **Peer groups:** only my own takeaway, in general terms. No names, companies,
  quotes, or details that would let a member recognize someone's situation.
- **Classes:** my own explanations. No course materials and no solutions to
  graded work.
- **Work:** only what is already public or true of the industry in general.
- Raw notes and transcripts stay in `inbox/`, which git ignores, or outside the repo.
- An agent never commits or pushes a doc from these origins until I have read
  that exact text and approved it.

## Consequences

- Some lessons lose detail, and a few can't be published at all.
- The linter can't detect a breach of confidence. The human read is the control.
