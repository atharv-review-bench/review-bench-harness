# Review R-db77f0

Case 08, code only. Answer key: `answer-key/case-08.md`

## Comment on the pull request

Code Review by the reviewer
🐞 Bugs (0)  📘 Rule violations (0)  📎 Requirement gaps (0)

Great, no issues found!
the reviewer reviewed your code and found no material issues that require review

## Comment on the pull request

PR Summary by the reviewer

Add total deliveries count to activity summary

✨ Enhancement 🕐 Less than 5 minutes

**AI Description**

>
>• **summary()** now returns a **total** key alongside **delivered** and **pending**.
>• **total** is computed as **sent + waiting**, which equals the row count of **deliveries**.
>• No query or schema changes; the response shape gains one field.
>

**Diagram**

```mermaid
graph TD
    Caller["Report caller"] --> Summary["summary(db)"]
    Summary --> Deliveries[(deliveries table)]
    Summary --> Response["{delivered, pending, total}"]
```

**High-Level Assessment**

>Keep the current approach. Deriving total from the two counts already fetched avoids a second query and keeps the SQL unchanged. The only alternative, adding count(*) to the SELECT, would produce the same value with a slightly more explicit query. Neither option is meaningfully better, so the change is fine as written.

**Files changed (1)  +1 / -1**

**Enhancement (1)  +1 / -1**

**reports.pyAdd total key to deliveries summary response +1/-1**

>Add total key to deliveries summary response
>
>
>• The 'summary()' function now includes '"total": sent + waiting' in its returned dict. 'sent' is the count of rows with a non-null 'delivered_at', and 'waiting' is the count of rows where it is null, so their sum equals all rows in 'deliveries'.
>
>
>reports.py
