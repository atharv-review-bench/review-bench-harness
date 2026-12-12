# Review R-d5edcb

Case 04, with snapshot. Answer key: `answer-key/case-04.md`

## Comment on the pull request

Hey - I've found 2 issues

### the reviewer assessment

**Needs a human reviewer.** 2 findings to address first, and the migration permanently removes `legacy_format` values from every delivery row; reverting the migration can recreate the column but cannot restore those values without a backup. The loss applies across the full table, with no bound on how many records are affected.

Blocking findings: `migrations/002_retire_format.sql:1`, `migrations/002_retire_format.sql:1`

***

Your trial expires on December 26, 2026. Please upgrade to continue using the reviewer ✨

## Comment on the pull request

## Reviewer's Guide

### Schema and migrations

Drop the obsolete legacy_format column from deliveries, changing the database schema used by active workers.
- `migrations/002_retire_format.sql` L1

---

## Comment on `migrations/002_retire_format.sql` line 1

Active workers stop processing deliveries**

When the migration runs on Elm while the listed `workers-17` replicas are still polling, the `workers-17` poll still selects `legacy_format`, so SQLite rejects each poll after the migration drops the column and those replicas stop processing deliveries.

Stop or update the `workers-17` replicas before dropping the column.

## Comment on `migrations/002_retire_format.sql` line 1

Concurrent commands fail**

When two console invocations start against the same version-1 database before either applies migration 002, the second `migrate` uses the stale version and executes the drop after the first commits; SQLite rejects the repeated drop or reports a locking error, so that process fails before running its requested command.

Serialize migration runs and recheck the database version after acquiring the migration lock.
