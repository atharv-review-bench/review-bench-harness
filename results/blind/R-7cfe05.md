# Review R-7cfe05

Case 04, code only. Answer key: `answer-key/case-04.md`

## Comment on the pull request

### Outside the diff (1)

**Serialize the version check with migration execution.**

reports.py, lines 15 · **🩺 Stability & Availability** · **🏗️ Heavy lift**
If two console commands start on a version 1 database, both can read version 1 before either applies migrations/002_retire_format.sql:1. After one commits, the other fails with no such column: "legacy_format" and exits before running its command.
An isolated reproduction on SQLite 3.40.0 confirmed the failure; a later startup succeeds. Acquire the migration lock before reading the version and hold it through the migration commit.

---

## Comment on the pull request

**Walkthrough**

**Changes: Delivery schema**

|Layer / File(s)|Summary|
|:---|:---|
|**Drop legacy format column**   `migrations/002_retire_format.sql`|The migration adds an `ALTER TABLE` statement that drops `deliveries.legacy_format`.|
