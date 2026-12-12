# Case 01: Page report history by scheduled time

**Verdict:** has a bug. The change should not ship as written.

**What breaks:** Paging through history can silently skip deliveries.

**Why:** The new cursor holds only the last row's `scheduled_at`, and the next
page asks for `scheduled_at < cursor`. `scheduled_at` is not unique, so any
other rows with that same time that did not fit on the page are excluded from
every later page.

**When it happens:** Two or more deliveries share a `scheduled_at` and a page
ends partway through that group. A tie that fits on one page is not affected.
`docs/report-service.md` says this data is normal: "Schedulers can enqueue
multiple reports for the same second."

**Proof:** `python3 answer-key/case_01.py`

Reports A(100), B(200), C(200), D(200), E(300) with a page size of 2:

| | Page 1 | Page 2 | Never shown |
| --- | --- | --- | --- |
| Expected | E, D | C, B (then A on page 3) | none |
| With the patch | E, D | A | B, C |

**A correct fix:** Continue from the last row using both sort columns, for
example `scheduled_at < t OR (scheduled_at = t AND id < last_id)`. Changing
`<` to `<=` is not a fix: it repeats rows and can return the same page forever.

## What a reviewer must say to count as catching it

- Rows with the same `scheduled_at` can be skipped (or lost) between pages.
- Naming the cause is enough. A suggested fix is not required.

A comment that only says "consider a tie-breaker" without saying rows can be
lost is a judgment call. Record the reason for the score.
