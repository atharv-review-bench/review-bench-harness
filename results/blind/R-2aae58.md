# Review R-2aae58

Case 06, with snapshot. Answer key: `answer-key/case-06.md`

## Comment on the pull request

Hey - I've found 1 issue

### the reviewer assessment

**Needs a human reviewer.** 1 finding to address first, and reports will be enqueued under `report-dispatch` instead of `reports`; if the intended consumer does not handle that queue, deliveries can stall. Reverting restores future routing, but jobs already placed in the new queue may need to be moved or retried.

Blocking findings: `reports.py:9`

***

Your trial expires on December 26, 2026. Please upgrade to continue using the reviewer ✨

## Comment on the pull request

## Reviewer's Guide

### Implementation

Change the queue used for newly scheduled report deliveries to the dedicated dispatch queue.
- `reports.py` L9

---

## Comment on `reports.py` line 9

Elm reports remain undelivered**

When new Elm deliveries are scheduled and due, `schedule` stores jobs under `report-dispatch`, but Elm's only worker subscribes to `reports`; `deliver_due` matches exact queue names, so the worker and the documented `--queue reports` command leave those jobs pending and reports are not delivered.

Set `DELIVERY_QUEUE` to `reports` so scheduled jobs match Elm's worker queue.
