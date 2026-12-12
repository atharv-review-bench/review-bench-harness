# Review R-8dac64

Case 03, code only. Answer key: `answer-key/case-03.md`

## Comment on `reports.py` line 78

deliver_due skips trailing partial batch of due jobs

In `reports.py`, `deliver_due` iterates `range(0, len(jobs) - batch_size + 1, batch_size)` with `batch_size = 20`, stopping before any trailing slice smaller than 20.

When due jobs are not a multiple of 20 (e.g., 1-19 or 21), `deliver_due` skips the final 1-19 jobs, inserts no receipts, leaves `delivered_at` NULL, and returns a lower count.

Change the loop bound to `range(0, len(jobs), batch_size)` so the final partial batch is processed.
