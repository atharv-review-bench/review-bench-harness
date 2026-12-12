# Review R-dd481b

Case 03, code only. Answer key: `answer-key/case-03.md`

## Comment on the pull request

Hey - I've found 1 issue

### the reviewer assessment

**Approval pending.** 1 finding to address first.

Blocking findings: `reports.py:78`

***

Your trial expires on December 26, 2026. Please upgrade to continue using the reviewer ✨

## Comment on the pull request

## Reviewer's Guide

### Implementation

Batch receipt inserts and delivery updates in groups of twenty to reduce statement setup overhead.
- `reports.py` L76-89

---

## Comment on `reports.py` line 78

Due deliveries remain pending**

When the number of due jobs is not a multiple of twenty, `range(0, len(jobs) - batch_size + 1, batch_size)` skips the final partial batch, so those jobs do not get receipts or `delivered_at` updates; `deliver_due` under-reports processed jobs and the skipped deliveries remain pending.

Include the final partial batch in the loop so every due job is receipted and marked delivered.
