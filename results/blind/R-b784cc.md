# Review R-b784cc

Case 03, code only. Answer key: `answer-key/case-03.md`

## Comment on the pull request

Confidence Score: 4/5

**[Medium impact]** The change affects report queue delivery runs in this application\.

Fix the skipped partial batches before merging.

Findings

1.  **Partial batches stay undelivered** ▶

Summary

`deliver_due` now groups receipt inserts and delivery updates into batches of twenty.
- Report workers process due jobs in groups of 20.

## Comment on `reports.py` line 78

**Partial batches stay undelivered**

`deliver_due` skips every batch smaller than twenty. With 5 due jobs, it delivers none and returns 0; with 25, it delivers 20 and leaves 5 pending. Repeated runs cannot clear those remaining jobs unless more become due. Use `range(0, len(jobs), batch_size)` so the final slice is processed too.

```suggestion
        for start in range(0, len(jobs), batch_size):
```
