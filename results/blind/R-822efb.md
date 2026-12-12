# Review R-822efb

Case 01, code only. Answer key: `answer-key/case-01.md`

## Comment on the pull request

PR Summary by the reviewer

Order report history by scheduled_at with keyset-style cursor

✨ Enhancement 🕐 10-20 Minutes

**AI Description**

>
>• Report history now sorts by most recently scheduled delivery, then by id.
>• Pagination cursor switches from **id** to **scheduled_at**, so cursor values change meaning.
>• Pagination can skip rows that share the same **scheduled_at** value at a page boundary.
>

**Diagram**

```mermaid
graph TD
  Console["Console client"] --> Hist["history()"]
  Hist --> Query["ORDER BY scheduled_at DESC, id DESC"]
  Query --> DB[(deliveries table)]
  DB --> Page["HistoryPage + next cursor"]
  Page --> Console
```

**High-Level Assessment**

>The following are alternative approaches to this PR:

**1. Keyset cursor on (scheduled_at, id)**

- ➕ Stable pagination when many deliveries share the same scheduled_at
- ➕ No rows skipped or repeated at page boundaries
- ➕ Keeps the ORDER BY deterministic
- ➖ Cursor must encode two values, so the opaque token is slightly larger
- ➖ Slightly more complex WHERE clause

**2. Keep id cursor and order by id**

- ➕ No change to cursor meaning, so existing cursors keep working
- ➕ Simplest change with no tie-handling issues
- ➖ Does not deliver the requested scheduled-time ordering
- ➖ Only correct if id and scheduled_at ordering agree

>**Recommendation:** The PR delivers the requested ordering, but its single-column cursor on scheduled_at is unsafe. When several rows share a scheduled_at at a page boundary, `WHERE scheduled_at < ?` skips the remaining tied rows, and the same applies to rows with NULL scheduled_at. Use a composite cursor of (scheduled_at, id) with a WHERE clause of the form `scheduled_at < ? OR (scheduled_at = ? AND id < ?)`, and handle NULLs explicitly. Also treat cursors issued before this change, which hold ids, as invalid or migrate them, since they will now be read as timestamps. No tests are included in the diff; add tests for tied timestamps and page boundaries.

**Files changed (1)  +3 / -3**

**Enhancement (1)  +3 / -3**

**reports.pySwitch report history paging from id to scheduled_at ordering +3/-3**

>Switch report history paging from id to scheduled_at ordering
>
>
>• The history query now filters with 'scheduled_at < ?' and orders by 'scheduled_at DESC, id DESC'. The next cursor is read from column index 2 (scheduled_at) instead of the id. Tied timestamps at page boundaries can be skipped, and cursors issued by the old code are misinterpreted.
>
>
>reports.py

## Comment on the pull request

Code Review by the reviewer

**1.  History skips same-second deliveries 🐞 Bug**

>
**Description**

>
>
>
>**history()** sorts ties by delivery ID but stores only the scheduled timestamp in **next_cursor** and
>uses a strict timestamp comparison to resume. When a page ends partway through a group scheduled for
>the same second, all remaining deliveries in that group are excluded from the next page.
>
>

>

Dismiss ↗ |

**View medium (2)**

**2.  Saved cursors resume at the wrong time 🐞 Bug**

>
**Description**

>
>
>
>**history()** interprets the same integer cursor input as a Unix timestamp instead of a delivery ID,
>with no way to distinguish the two formats. When an operator resumes a history scan started before
>deployment, the console accepts the saved ID and can return an empty page even though older
>deliveries remain.
>
>

>

Dismiss ↗ |

**3.  History scans grow with delivery volume 🐞 Bug**

>
**Description**

>
>
>
>**history()** now filters and orders by **scheduled_at**, which has no supporting index in the database
>schema. As deliveries accumulate, SQLite must scan the table and sort matching rows even for a small
>page, instead of seeking to the cursor and reading the next few rows in primary-key order.
>
>

>

Dismiss ↗ |
