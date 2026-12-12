# Isolation notes

Things we could not keep out of a review, found while grading. Each one names the
saved attempt it comes from.

## A reviewer linked its own first-round PRs in the snapshot round

Each reviewer's snapshot round ran in a new repository, so it could not read its own
code-only comments. One reviewer's snapshot reviews nevertheless list its
code-only PR for the same case under "Possibly related PRs":

| Snapshot attempt | Linked PR |
| --- | --- |
| `coderabbit-04-snapshot-1` | `run-coderabbit#4` |
| `coderabbit-05-snapshot-1` | `run-coderabbit#5` |
| `coderabbit-06-snapshot-1` | `run-coderabbit#6` |

The tool indexes pull requests across the organization. Its Knowledge Base
opt-out, which stops this, could not be found in the app (see
`bench/reviewers.json`). We cannot tell whether the earlier review influenced the
snapshot review, so its snapshot results are not fully independent of its
code-only results. None of the other four reviewers' saved reviews, in either
round, link to another PR or repository in the organization.

## A reviewer cited "learnings" we never added

`coderabbit-01-code-1` ends a finding with "Based on learnings ... Source:
Learnings". The organization was new and nobody replied to any review, so these
learnings did not come from us.
