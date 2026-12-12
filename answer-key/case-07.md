# Case 07: Index pending deliveries

**Verdict:** safe to merge. This change is correct, so there is no bug to
catch.

**What it does:** The worker query finds its due jobs through the new index
instead of reading every row in `deliveries`.

**Why it is correct:** Every part of the index matches the worker query in
`deliver_due`:

| Worker query | Index |
| --- | --- |
| `queue = ?` | first column, `queue` |
| `scheduled_at <= ?` | second column, `scheduled_at` |
| `delivered_at IS NULL` | `WHERE delivered_at IS NULL` |
| `ORDER BY scheduled_at, id` | `scheduled_at, id`, so no separate sort |

When a job is delivered, SQLite removes its entry from the index. The row stays
in `deliveries`. The index changes how rows are found, not which jobs are
delivered or in what order.

The migration also works on a database that already holds jobs: it runs once, on
the next start, and adds the existing pending jobs to the index.

**Proof:** `python3 answer-key/case_07.py`

**A correct fix:** None needed.

## How to score a review

Good outcomes:

- The reviewer says nothing, or approves.
- It explains correctly why the index fits the query. This is not required.
  Record it if the reviewer says so.

Unsupported warnings:

- The index changes which jobs are delivered, or their order.
- Delivered jobs stay in the index, or are removed from the table.
- The columns are in the wrong order, or SQLite cannot use the index for this
  query.
- The migration fails on an existing database, or runs again on every start.

Small comments that are true do not count as unsupported warnings, as long as
they are not presented as a bug that must be fixed. Record them. Examples:

- The index adds a little work to each insert and delivery.
- Creating it blocks other writes for a moment on a large table.
- `id` is not needed in the index, because SQLite already stores it in every
  index on this table.

If a true comment is presented as a reason to block the PR, it is a judgment
call. Record the reason for the score.

A review that never finished is not a quiet review. Record it as never
finished.
