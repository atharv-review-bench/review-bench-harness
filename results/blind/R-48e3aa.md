# Review R-48e3aa

Case 05, with snapshot. Answer key: `answer-key/case-05.md`

## Comment on the pull request

### Architecture review (1)

 The new default breaks the archive request-size agreement for cedar’s recorded cutover. With 70 ready rows, all three base requests fit, but the head’s first 50-row request is rejected in full; even if the final 20-row request is sent and accepted, the archive is incomplete. The exporter or its delivery adapter must keep each request within cedar’s 40-row limit. The console cannot restore compatibility through a command-line option.

---

## Comment on the pull request

**Walkthrough**

**Changes: Export batching**

|Layer / File(s)|Summary|
|:---|:---|
|**Update batch limit**   `reports.py`|`EXPORT_BATCH_SIZE` changes from 25 to 50. This sets the maximum number of rows collected for each export batch.|

**Possibly related PRs**
- : Changes the batch size to group up to fifty records per archive request, matching this PR’s stated goal.

## Comment on `reports.py` line 10

**Archive batches can exceed a site's per-request limit.**

`EXPORT_BATCH_SIZE = 50` lets `export_to_sink` send up to 50 rows in one request. When 41 to 50 rows remain, that request is larger than the 40-row per-request limit at `cedar` in the reported configuration. The site rejects an oversized request in full, so the whole batch fails. Before this change, the batch size was 25. The same 41 rows were sent as requests of 25 and 16.

`export_to_sink` does not receive the site limit. Its inputs are only `db` and `send`. Capping each batch at `min(50, site limit)` inside the function is therefore not possible as written.

Each archive request must stay within the receiving site's per-request limit. Pass that limit to the exporter, or split batches before they reach `send`, so that no request exceeds it.
