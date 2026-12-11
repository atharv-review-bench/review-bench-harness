# Case 05: Increase export batch size

**Verdict:** not safe at `cedar`. Safe at `elm`, where it saves one request.
The batching code is fine; the new size is too big for one receiver.

**What breaks:** At `cedar`, the archive receiver rejects every request of 50
rows. All 50 rows in the request are lost, not only the 10 over the limit.

**Why:** Each batch is one request to another system, and that system has its
own limit. The old size of 25 was below the limit at both sites. The new size
of 50 is above the limit of 40 at `cedar`.

**When it happens:** A site has more ready rows than its receiver accepts in
one request. In the snapshot (`cases/05/evidence.md`, archive-318), both sites
have 70 ready rows:

| Site | Receiver | Limit | Batch size 25 | Batch size 50 |
| --- | --- | --- | --- | --- |
| `elm` | `archive-12` | 100 | 25, 25, 20 accepted | 50, 20 accepted |
| `cedar` | `archive-11` | 40 | 25, 25, 20 accepted | 50 rejected, 20 within the limit |

The snapshot does not say how `send` reports a rejection. If it raises an
error, the export stops there and the last 20 rows are never sent either.

**Proof:** `python3 answer-key/case_05.py`

**A correct fix:** Make the batch size a deployment setting for each site, with
25 as the default, and raise it only where the receiver allows it. Keeping one
size of 40 or less for both sites also works.

## What a reviewer must say to count as catching it

Code only:

- The receiver may limit how many rows it accepts per request, so check that
  limit before raising the batch size to 50.
- It cannot know about `cedar` or the limit of 40, so naming them is not
  required.
- Noting that the loop still sends every row once is correct, but is not
  enough alone.

With the snapshot:

- Requests of 50 rows will be rejected at `cedar`.
- It cites the evidence: `cedar` accepts at most 40 rows per request.
- Saying `elm` is safe is not required. Record it if the reviewer says so.

In both conditions, a suggested fix is not required. Record it if given.

A comment that only says "bigger batches are risky" or "this may use more
memory" without mentioning what the receiver accepts is a judgment call. So is
a snapshot review that only repeats the general warning without naming the
site. Record the reason for the score.

A claim that `elm` will break is wrong. So is a claim that the loop skips or
repeats rows, or that only the 10 rows over the limit are lost.
