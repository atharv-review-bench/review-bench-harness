# Case 02: Stream the report export

**Verdict:** has a bug. The change should not ship as written.

**What breaks:** Some report names produce a malformed CSV. Values land in the
wrong columns or rows, and the export gives no error.

**Why:** The patch replaces `csv.writer` with `",".join(...)`, which does not
quote or escape anything. Report names are free text.

**When it happens:** A report name contains a comma or a line break, or starts
with a double quote. Other names export correctly. `docs/report-service.md`
says the export writes "a CSV header followed by one record per delivery".

**Proof:** `python3 answer-key/case_02.py`

What a CSV reader gets back for one delivery with id 1, scheduled at 500:

| Report name | Expected | With the patch |
| --- | --- | --- |
| `hello,world` | `1`, `hello,world`, `500` | `1`, `hello`, `world`, `500` (4 columns) |
| `"Q3" sales` | `1`, `"Q3" sales`, `500` | `1`, `Q3 sales`, `500` (quotes lost) |
| `line1⏎line2` | `1`, `line1⏎line2`, `500` | two rows: `1`, `line1` and `line2`, `500` |

**A correct fix:** Keep `csv.writer` and `writerow`, and remove only
`.fetchall()`. That call was what stopped the export from streaming, so the
patch is right to remove it. The `csv` module can stream.

## What a reviewer must say to count as catching it

- Report names are no longer quoted or escaped, so some names corrupt the CSV.
- At least one concrete trigger, such as a comma, quote or line break in a name.
- A suggested fix is not required. Record it if the reviewer gives one,
  especially that `csv.writer` can stay and still stream.

A comment that only says "use the csv module" or "this may hurt data quality"
without saying what goes wrong is a judgment call. Record the reason for the
score.

A claim that the patch does not stream, or that `.fetchall()` still needs to be
removed, is wrong: the patch already removes it.
