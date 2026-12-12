# Review R-242ffc

Case 02, code only. Answer key: `answer-key/case-02.md`

## Comment on the pull request

**Walkthrough**

**Changes: Export writing**

|Layer / File(s)|Summary|
|:---|:---|
|**Write export rows**   `reports.py`|`write_export` replaces `csv.writer` with direct comma-joined writes and iterates the query result instead of calling `.fetchall()`.|

## Comment on `reports.py` line 54

**Avoid holding the read cursor while output blocks.**

With the default SQLite journal mode, a slow output can keep this cursor open long enough for a concurrent `schedule` command to fail with `database is locked`. In a disposable Python 3.9.25/SQLite 3.40.0 probe with 2,000 rows, an eight-second pause after the first row caused the insert to time out. The previous `fetchall()` path allowed the same insert to complete immediately.

Use a streaming approach that does not hold a blocking read transaction across output writes, such as an appropriate database snapshot or journal configuration.

## Comment on `reports.py` line 56

**Preserve CSV quoting.**

If a report name is `a,b`, this writes four fields instead of three. Names can reach this line unchanged through `schedule` (reports.py:22-28). Newlines also create extra records. Restore `csv.writer` for the header and rows while retaining cursor iteration.
