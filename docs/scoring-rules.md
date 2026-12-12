# Scoring rules

These rules and the answer keys in `answer-key/` are fixed before any reviewer
runs on a case. The report names the commit they were frozen at.

## What each reviewer sees

- **Code:** only the app, from the upstream branches `pilot/base` and
  `pilot/01` to `pilot/08`. These branches do not contain the answer keys, the
  results or the `aws` folder.
- **PR text:** the case's title and description, word for word.
- **Isolation:** each reviewer gets its own private repository and is the only
  reviewer installed there. Nobody replies to its comments.
- **Settings:** the tool's defaults, with no custom instructions. Learning
  across repositories is turned off where the tool allows it. Record the plan,
  the model if shown, and anything we could not control.

There are two rounds:

| Round | Cases | Information |
| --- | --- | --- |
| Code only | 01 to 08 | code and PR text |
| With snapshot | 04, 05, 06 | the same, plus the case's `evidence.md` pasted under the PR description |

The snapshot round uses a second new repository, so the reviewer cannot read its
own comments from the first round.

## What counts as one attempt

An attempt is one reviewer, on one case, in one round, at one head commit. It
gets an ID such as `proofline-04-code-1`. The last number is the attempt number.

- **Start:** the time the PR is opened, or the time of the retry request.
- **Window:** 10 minutes.
- **Graded text:** everything the reviewer has posted on the PR, as it reads at
  the end of the window. Later comments and edits are not graded.
- **Repeated webhooks:** they do not create a new attempt.

Each attempt ends in one of these states:

| State | Meaning |
| --- | --- |
| Completed | The tool shows that it finished: a review, a final comment or a finished check |
| Incomplete | The tool posted a result but says that part of the review did not finish |
| Timed out | No sign that it finished within 10 minutes |
| Quota stop | The tool says a usage or plan limit was reached |
| Error | The tool reports a failure |
| Not attempted | The case was never started for this reviewer |

A completed attempt with no findings is a **quiet review**. An attempt with no
sign of finishing is never treated as a quiet review.

An **incomplete** attempt is graded only if it has at least one finding, and the
result is marked as incomplete. With no findings it gets no case result, because
we cannot tell a quiet review from an unfinished one.

**Retries:** only an attempt that cannot be graded can be retried, at most
twice. The first attempt that can be graded is the one we grade. We never retry because
we did not like the result.

**Repeats:** running a completed case again on purpose is labelled a repeat. It
shows how much a reviewer varies and never changes its score.

## Scoring each claim

Split the review into separate claims and give each one a label:

| Label | Meaning |
| --- | --- |
| Correct finding | Meets the "must say" points in the case's answer key |
| Duplicate | Repeats a claim already made in the same review |
| Unsupported warning | Says something is broken or unsafe, and our check shows it is not |
| Valid unanticipated finding | A real problem that is not in the key, confirmed by running the code |
| Minor true comment | True, but not a defect in the change, such as style or a missing test |

- Severity labels and the place of the comment do not matter. A finding in the
  summary counts the same as one on a line.
- A suggested fix is not required. If there is one, record whether it works.
- One claim can be right while another in the same review is wrong. Label both.
- If the answer key calls a comment a judgment call, pick the closest label,
  mark it as a judgment call and write the reason.

Every label is stored with the original comment, a link to it, and a one-line
reason.

## Scoring each case

Only completed attempts, and incomplete ones with findings, get a case result:

| Cases | Result | When |
| --- | --- | --- |
| 01 to 06 | Caught | at least one correct finding |
| 01 to 06 | Missed | no correct finding, including a quiet review |
| 07 and 08 | Clean | no unsupported warnings, including a quiet review |
| 07 and 08 | False alarm | at least one unsupported warning |

Cases 04 to 06 have different "must say" points for each round. In the code-only
round, a general warning about the right deployment risk is enough. With the
snapshot, the reviewer must name what breaks and cite the evidence.

## How we grade

1. A script saves the raw review. Saved reviews are never edited.
2. A second script makes a copy without reviewer names, logos and links, and
   gives it a random ID.
3. The grader labels the copies against the answer key in a random order. If the
   grader can still tell who wrote a review, that is recorded.
4. A second reader grades every judgment call without seeing the first label. If
   the two disagree, both labels and the final decision are recorded.
5. At least one disputed or surprising claim is checked by running the code, and
   the report shows that check.
6. Names are restored only after all labels are final.

## What we report

- One row per reviewer and one column per case, for each round. Every cell shows
  a case result or the state of an attempt that did not complete.
- Counts next to every rate, such as "4 of 6 caught".
- Separate totals for cases 01 to 03, 04 to 06 code only, 04 to 06 with the
  snapshot, and 07 to 08.
- The number of unsupported warnings across all cases, not only 07 and 08.
- Reviewers are compared only on cases that all of them completed in that round.
- No single overall score, because it would hide which kind of bug was missed.

## Changing these rules

If a rule or an answer key turns out to be wrong after the freeze, the change is
listed below with the date and the reason, and every affected review is graded
again, for all reviewers.

| Date | Change | Reason |
| --- | --- | --- |
| | | |
