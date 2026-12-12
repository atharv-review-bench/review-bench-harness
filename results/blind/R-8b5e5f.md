# Review R-8b5e5f

Case 06, with snapshot. Answer key: `answer-key/case-06.md`

## Comment on the pull request

PR Summary by the reviewer

Route new report deliveries to report-dispatch queue

✨ Enhancement ⚙️ Configuration changes 🕐 Less than 10 minutes

**AI Description**

>
>• Changes DELIVERY_QUEUE from "reports" to "report-dispatch" in reports.py, so newly scheduled
>  deliveries route there.
>• Existing jobs keep their queue; only jobs scheduled after merge are affected.
>• Blocker: the observation shows site "elm" subscribes only to "reports", so its new jobs would have
>  no consumer.
>

**Diagram**

```mermaid
graph TD
  A["reports.py scheduler"] --> B["DELIVERY_QUEUE = report-dispatch"] --> C["report-dispatch queue"]
  C --> D["cedar workers"]
  C -.-> E["elm workers: no subscription"]
  F["reports queue"] --> G["elm workers"]
```

**High-Level Assessment**

>The following are alternative approaches to this PR:

**1. Subscribe all sites to report-dispatch before routing cutover**

- ➕ Guarantees consumers exist for every queue the producer publishes to
- ➕ Keeps the rollout to a single-constant change once subscriptions are in place
- ➖ Requires a deployment or config change at elm before this merges
- ➖ Adds a coordination step across sites

**2. Dual-subscribe workers during a transition window**

- ➕ Lets workers drain both queues while the cutover happens
- ➕ Reduces risk of stranded jobs at any site
- ➖ More complex worker config
- ➖ Needs a follow-up cleanup once cutover is complete

>**Recommendation:** Do not merge until elm's workers subscribe to report-dispatch. The observation shows elm subscribes only to 'reports', and the PR states existing subscriptions stay in place, so nothing adds the new subscription. Once elm is subscribed (the cedar site already is), the one-line change is safe. Alternatively, dual-subscribe during the window and remove the old queue later.

**Files changed (1)  +1 / -1**

**Other (1)  +1 / -1**

**reports.pyPoint DELIVERY_QUEUE at the dedicated report-dispatch queue +1/-1**

>Point DELIVERY_QUEUE at the dedicated report-dispatch queue
>
>
>• Changes the DELIVERY_QUEUE constant from 'reports' to 'report-dispatch'. Jobs scheduled after this change are enqueued with the new queue name. Jobs already enqueued keep their stored queue value. The constant is used once, when scheduling inserts rows, so no other call sites change.
>
>
>reports.py

## Comment on the pull request

Code Review by the reviewer

**1.  New reports go undelivered at Elm 🐞 Bug**

>
**Description**

>
>
>
>**schedule()** assigns every new delivery to **report-dispatch**, but Elm’s only worker subscription and
>the README quickstart’s worker command still select **reports**. Because workers match queue names
>exactly, Elm’s worker skips all eight new jobs due during the observed cutover window, while Cedar
>subscribes to both queues; on a fresh database, the quickstart worker processes zero jobs and the
>summary shows the sample report as pending.
>
>

>

Dismiss ↗ |
