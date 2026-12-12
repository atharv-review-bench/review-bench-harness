# Review R-c23a9d

Case 01, code only. Answer key: `answer-key/case-01.md`

## Comment on the pull request

Hey - I've found 3 issues

### the reviewer assessment

**Approval pending.** 3 findings to address first.

Blocking findings: `reports.py:45`, `reports.py:45`, `reports.py:47`

***

Your trial expires on December 26, 2026. Please upgrade to continue using the reviewer ✨

## Comment on the pull request

## Reviewer's Guide

### Implementation

Order history pages by scheduled time and use the scheduled time of the last returned row as the next cursor.
- `reports.py` L45-49

---

## Comment on `reports.py` line 45

History pages skip tied deliveries**

When a page boundary falls among deliveries with the same scheduled time, `history` stores only the last row’s `scheduled_at` in `next_cursor`, then filters the next page with `scheduled_at < cursor`. Remaining deliveries at that timestamp are excluded and never appear in history.

Include both `scheduled_at` and `id` in the cursor, and use both values in the next-page predicate.

Also at `reports.py:49`.

## Comment on `reports.py` line 45

Previous-version cursors lose place**

When a caller continues paging across a deployment or sends a cursor from the previous version, `history` interprets the previous version’s delivery-ID cursor as a scheduled timestamp, so the next-page query returns no rows or repeats records and callers lose their place in history.

Recognize and handle previous-version delivery-ID cursors instead of treating them as scheduled timestamps.

Also at `reports.py:49`.

## Comment on `reports.py` line 47

History pages slow as data grows**

When the deliveries table grows large, the scheduled-time ordering has no supporting index, so each `history` request scans deliveries and sorts matching rows before applying the limit; page requests become increasingly slow as history grows.

Add an index that supports ordering deliveries by `scheduled_at` and `id`.
