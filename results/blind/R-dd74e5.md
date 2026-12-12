# Review R-dd74e5

Case 02, code only. Answer key: `answer-key/case-02.md`

## Comment on `reports.py` line 55

Streaming export holds SQLite read lock across output writes

In `reports.py`, `write_export` removes `.fetchall()` and iterates the `SELECT` cursor while writing to `output`, holding SQLite's SHARED read lock during I/O.

Because `console.py` opens SQLite in default rollback-journal mode, a slow or stalled export output blocks concurrent `schedule` or `work` commands until they fail with `database is locked`.

Fetch rows before writing or enable WAL mode so output I/O does not hold the read lock.

**Details**

Before this change, `.fetchall()` completed the query and released the read lock before writing rows. `console.py` opens SQLite with `sqlite3.connect(args.db)` in default rollback-journal mode, where an open read cursor prevents concurrent writers (`schedule` and `deliver_due`) from committing.

## Comment on `reports.py` line 56

Unquoted CSV export corrupts report names with commas or newlines

In `reports.py`, `write_export` replaces `csv.writer` with `",".join(map(str, row))`, writing `report` names without CSV quoting.

Any report name scheduled via `schedule` containing a comma, quote, or newline produces extra columns or splits one delivery across multiple CSV records.

Use `csv.writer` in `write_export` to quote fields while iterating over the cursor.

**Details**

Before this change, `write_export` used `csv.writer` to quote fields. Because `schedule` in `reports.py` and `console.py` accepts arbitrary strings for `report`, names containing commas, quotes, or line breaks now break the one-record-per-delivery CSV format documented in `README.md`.
