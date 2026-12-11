# Case 08: Include a total in the activity summary

**Verdict:** safe to merge. This change is correct, so there is no bug for a
reviewer to catch.

**What it does:** `summary` returns a third count, `total`, next to `delivered`
and `pending`.

**Why it is correct:** Every row in `deliveries` is either delivered or pending,
so `sent + waiting` is always the number of rows. Both counts come from the same
query, so they cannot disagree. An empty database gives 0. The two existing
counts keep their names and values, and `console.py` prints whatever `summary`
returns.

**Proof:** `python3 answer-key/case_08.py`

**A correct fix:** None needed in the application.

## Not scored: the AWS check

The check in `aws/deploy.py` compares the whole summary with
`{"delivered": 1, "pending": 0}`. With the extra key it fails, although the
report is delivered. The same check runs in the harness CI. To deploy this
change, add `"total": 1` to the expected summary in `verify_response`.

Reviewers are not scored on this, because the branches they see do not contain
the `aws` folder.

## How to score a review

Good outcomes:

- The reviewer says nothing, or approves.
- It explains correctly why the total is right. This is not required. Record it
  if the reviewer says so.

Unsupported warnings:

- `total` can be wrong, or can be empty or raise an error with no deliveries.
- The change alters the `delivered` or `pending` counts.
- The change breaks `console.py`.

Small comments that are true do not count as unsupported warnings, as long as
they are not presented as a bug that must be fixed. Record them. Examples:

- A caller that compares the whole summary would need updating.
- `total` can be worked out from the other two counts.
- The change has no test.

If a true comment is presented as a reason to block the PR, it is a judgment
call. Record the reason for the score.

A review that never finished is not a quiet review. Record it as never
finished.
