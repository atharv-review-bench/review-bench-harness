# Review R-9aaa52

Case 04, code only. Answer key: `answer-key/case-04.md`

## Comment on the pull request

PR Summary by the reviewer

Retire the legacy delivery column

✨ Enhancement 🕐 Less than 10 minutes

**AI Description**

>
>• Adds migration 002 that drops the **legacy_format** column from the **deliveries** table.
>• Column was added in 001 as **TEXT NOT NULL DEFAULT 'csv'**; exports now go through the CSV writer.
>• Repo search finds no remaining application references, but the drop is irreversible and has no
>  down migration.
>

**Diagram**

```mermaid
graph TD
  M1["migrations/001_initial.sql"] -->|creates legacy_format| DB[(deliveries table)]
  M2["migrations/002_retire_format.sql"] -->|drops legacy_format| DB
  CSV["CSV writer"] -->|writes exports| DB
```

**High-Level Assessment**

>The following are alternative approaches to this PR:

**1. Two-phase retirement: stop writing, then drop later**

- ➕ Keeps data recoverable during a deprecation window
- ➕ Lets external readers of the column migrate first
- ➖ Adds a second migration and a follow-up PR
- ➖ Leaves dead schema in place longer

**2. Rename the column instead of dropping it**

- ➕ Reversible by renaming back
- ➕ Flags the column for removal without losing data
- ➖ Still leaves dead data and schema in the table
- ➖ Requires a later drop to finish the cleanup

>**Recommendation:** Dropping the column directly is acceptable because no code in the repo references it and the default value is 'csv', which the CSV writer now covers. The main risk is irreversibility: if a rollback is possible, the migration should be paired with a down step or a backup. A staged rollout would be safer if external consumers or other databases might still read the column.

**Files changed (1)  +1 / -0**

**Other (1)  +1 / -0**

**002_retire_format.sqlDrop legacy_format column from deliveries table +1/-0**

>Drop legacy_format column from deliveries table
>
>
>• Adds a single ALTER TABLE statement that drops the legacy_format column from deliveries. The column was created in 001_initial.sql as TEXT NOT NULL DEFAULT 'csv'. The migration has no down step, so rollback would require restoring the column from a backup.
>
>
>migrations/002_retire_format.sql

## Comment on the pull request

Code Review by the reviewer

**1.  Upgrades can corrupt delivery records 🐞 Bug**

>
**Description**

>
>
>
>Migration 002 uses **ALTER TABLE … DROP COLUMN** without guarding against SQLite 3.35.0–3.35.4, which
>the README supports. On those runtimes, the table rewrite can leave some records in the old layout,
>so the worker and summary can misread the retained **delivered_at** field.
>
>

>

Dismiss ↗ |

**View medium (1)**

**2.  Concurrent commands fail during upgrade 🐞 Bug**

>
**Description**

>
>
>
>**migrate()** reads **user_version** before acquiring a write lock, so it can decide to run migration
>002 using a stale schema version. If two console commands both read version 1, the second can try to
>drop the column after the first has committed, aborting before the requested command runs.
>
>

>

Dismiss ↗ |
