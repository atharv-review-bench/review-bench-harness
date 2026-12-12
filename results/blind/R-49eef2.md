# Review R-49eef2

Case 04, with snapshot. Answer key: `answer-key/case-04.md`

## Comment on the pull request

Confidence Score: 4/5

**[Medium impact]** The migration reaches delivery tables and active pollers across the listed sites\.

Do not merge until elm's older workers stop reading `legacy_format` before the migration runs.

Findings

1.  **Older workers cannot poll** ▶

Summary

Removes `legacy_format` from `deliveries`.
- Deliveries no longer store a separate legacy format.

## Comment on `migrations/002_retire_format.sql` line 1

**Older workers cannot poll**

The online migration breaks both active `workers-17` replicas at elm. Their polling query still selects `legacy_format`, so dropping the column makes subsequent polls fail. Retire those replicas and their prepared reads before dropping the column. Cedar's listed workers do not read this column.
