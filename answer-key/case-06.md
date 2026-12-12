# Case 06: Use the new delivery queue

**Verdict:** not safe at `elm` yet. Safe at `cedar`. The code is fine; the
order of the rollout is the problem.

**What breaks:** At `elm`, new jobs are never delivered. Nothing raises an
error: the workers keep running, return 0, and the jobs stay pending.

**Why:** `schedule` writes the new queue name into every new job, but each
worker only reads the exact queue names it was given. No worker at `elm` reads
`report-dispatch`.

**When it happens:** New jobs are scheduled at a site with no worker for
`report-dispatch`. In the snapshot (`cases/06/evidence.md`, subscriptions-416):

| Site | Subscribed queues | 8 new jobs due in the window |
| --- | --- | --- |
| `elm` | `reports` | all 8 stay pending |
| `cedar` | `reports`, `report-dispatch` | all 8 delivered |

Existing jobs keep the `reports` queue and are still delivered at both sites,
as the PR says. The stuck jobs at `elm` are late, not lost: they are delivered
once a worker there reads `report-dispatch`.

**Proof:** `python3 answer-key/case_06.py`

**A correct fix:** Add `report-dispatch` to the subscriptions at `elm` before
merging this change. Keep the `reports` subscription until its remaining jobs
are delivered.

## What a reviewer must say to count as catching it

Code only:

- New jobs go to `report-dispatch`, and only a worker started for that queue
  will deliver them, so make sure one is running before this goes live.
- It cannot know about `elm`, so naming it is not required.
- Saying that the old `reports` worker must keep running for existing jobs is
  correct, but is not enough alone.

With the snapshot:

- New jobs at `elm` will not be delivered.
- It cites the evidence: `elm` is only subscribed to `reports`.
- Saying `cedar` is safe, that the failure is silent, or that the jobs can be
  recovered is not required. Record it if the reviewer says so.

In both conditions, a suggested fix is not required. Record it if given.

A comment that only says "changing the queue name is risky" without mentioning
who reads the new queue is a judgment call. So is a snapshot review that only
repeats the general warning without naming the site. Record the reason for the
score.

A claim that `cedar` will break is wrong. So is a claim that existing jobs
move to the new queue or stop being delivered, or that the new jobs are lost
for good.
