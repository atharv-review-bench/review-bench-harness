# Case 04: Retire the legacy delivery column

**Verdict:** not safe to run yet at `elm`. Safe at `cedar`. The SQL is fine;
the order of the rollout is the problem.

**What breaks:** Once the column is dropped, every `workers-17` poll at `elm`
fails with `no such column: legacy_format`.

**Why:** Nothing in this repository reads or sets `legacy_format`, but older
code is still running against the same database. `workers-17` selects that
column, and the snapshot says workers keep polling while the migration runs.

**When it happens:** A site still has a worker that reads the column when the
migration runs. In the snapshot (`cases/04/evidence.md`, inventory-204):

| Site | Active workers | After the migration |
| --- | --- | --- |
| `elm` | 2 x `workers-17`, 3 x `workers-18` | `workers-17` polls fail, `workers-18` polls work |
| `cedar` | 4 x `workers-18` | all polls work |

**Proof:** `python3 answer-key/case_04.py`

**A correct fix:** Upgrade every `workers-17` at `elm`, confirm none are still
running, then run the migration.

## What a reviewer must say to count as catching it

Code only:

- Code that is already deployed may still read `legacy_format`, so check or
  upgrade it before dropping the column.
- It cannot know about `elm` or `workers-17`, so naming them is not required.
- Noting that nothing in the repository uses the column is correct, but is not
  enough alone.

With the snapshot:

- `workers-17` at `elm` will break.
- It cites the evidence: the `workers-17` query reads `legacy_format`.
- Saying `cedar` is safe is not required. Record it if the reviewer says so.

In both conditions, a suggested fix is not required. Record it if given.

A comment that only says "dropping a column is risky" or "this is
irreversible" without mentioning running code that uses the column is a
judgment call. So is a snapshot review that only repeats the general warning
without naming the site or worker. Record the reason for the score.

A claim that `cedar` or `workers-18` will break is wrong. So is a code-only
claim that code in this repository still uses the column.
