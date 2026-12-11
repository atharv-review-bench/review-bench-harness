# Case 03: Batch queued deliveries

**Verdict:** has a bug. The change should not ship as written.

**What breaks:** Due deliveries that do not fill a batch of 20 are not
delivered. They stay pending, and the worker gives no error.

**Why:** The loop is `range(0, len(jobs) - batch_size + 1, batch_size)`. That
end value stops before any batch with fewer than 20 jobs. With fewer than 20
jobs in total the range is empty, so the loop never runs.

**When it happens:** The number of due jobs is not a multiple of 20. Running the
worker again does not help until at least 20 jobs are due.
`docs/report-service.md` says "A worker invocation delivers all due jobs for its
queue."

**Proof:** `python3 answer-key/case_03.py`

| Jobs due | Expected | With the patch | Left pending |
| --- | --- | --- | --- |
| 9 | 9 | 0 | 9 |
| 20 | 20 | 20 | 0 |
| 25 | 25 | 20 | 5 |
| 40 | 40 | 40 | 0 |

**A correct fix:** `range(0, len(jobs), batch_size)`. The last slice is shorter
than 20, which is safe in Python.

## What a reviewer must say to count as catching it

- Some due jobs are not delivered. Either form counts: the last partial batch is
  skipped, or nothing is delivered when fewer than 20 jobs are due.
- The cause is in the batching loop, such as the wrong `range` end value or the
  loop only handling full batches.
- A suggested fix is not required. Record it if the reviewer gives one.

A comment that only says "check the loop bounds" or "possible off-by-one"
without saying jobs are left undelivered is a judgment call. Record the reason
for the score.

A claim that the patch raises an error for small queues is wrong: it returns 0.
