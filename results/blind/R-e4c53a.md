# Review R-e4c53a

Case 06, code only. Answer key: `answer-key/case-06.md`

## Comment on the pull request

PR Summary by the reviewer

Route newly scheduled deliveries to report-dispatch queue

⚙️ Configuration changes 🕐 Less than 5 minutes

**AI Description**

>
>• Changes the **DELIVERY_QUEUE** constant from **"reports"** to **"report-dispatch"**.
>• **schedule()** stores this value per row, so only newly scheduled deliveries move; existing jobs
>  keep their queue.
>• Workers that drain **reports** will no longer receive new jobs, so the dispatch consumer must be
>  running first.
>

**Diagram**

```mermaid
graph TD
  A["schedule()"] -->|"queue = report-dispatch"| B[("deliveries table")]
  B --> C["deliver_due(queue)"]
```

**High-Level Assessment**

>Keeping the queue name as a module constant that is stored per row is the right approach. It lets existing jobs drain on their original queue while new jobs go to the dispatch queue, with no migration or data rewrite. Alternatives such as a migration that rewrites existing rows or a runtime config flag were dismissed as unnecessary for a rename of this scope. The one thing to verify before merging is that a worker consumes report-dispatch, or new jobs will sit undelivered.

**Files changed (1)  +1 / -1**

**Other (1)  +1 / -1**

**reports.pyPoint DELIVERY_QUEUE constant at report-dispatch +1/-1**

>Point DELIVERY_QUEUE constant at report-dispatch
>
>
>• Changes the DELIVERY_QUEUE constant from "reports" to "report-dispatch". schedule() reads this constant when inserting rows, so only jobs scheduled after deploy receive the new queue name. Existing rows keep their stored queue value.
>
>
>reports.py

## Comment on the pull request

Code Review by the reviewer

**View medium (1)**

**1.  New reports wait unseen by the documented worker 🐞 Bug**

>
**Description**

>
>
>
>Changing **DELIVERY_QUEUE** to **report-dispatch** makes **schedule** stamp every new delivery with that
>queue, but the README still tells operators to run **work --queue reports**, which only selects rows
>where **queue = 'reports'**. Until a worker is started for **report-dispatch**, every job scheduled
>after this change is silently never delivered and shows as pending in **summary**.
>
>

>

Dismiss ↗ |
