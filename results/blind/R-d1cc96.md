# Review R-d1cc96

Case 05, code only. Answer key: `answer-key/case-05.md`

## Comment on the pull request

PR Summary by the reviewer

Increase export batch size from 25 to 50 records

✨ Enhancement 🕐 Less than 5 minutes

**AI Description**

>
>• Raises EXPORT_BATCH_SIZE from 25 to 50 in reports.py.
>• Each archive sink request now carries up to 50 deliveries, halving calls per full export.
>• The constant is used only by export_to_sink, so no other code path changes.
>

**Diagram**

```mermaid
graph TD
  A["deliveries table"] --> B["export_to_sink"] --> C["islice batches of EXPORT_BATCH_SIZE"] --> D["archive sink send()"]
```

**High-Level Assessment**

>Changing the constant is the simplest way to reduce request count, and it is the right scope for this PR. Alternatives such as paging the sink's API or making batch size configurable were considered and dismissed as unnecessary for a one-value change. The main open question is whether the archive sink enforces a request size or payload limit at 50 records, which the diff cannot show.

**Files changed (1)  +1 / -1**

**Other (1)  +1 / -1**

**reports.pyRaise export batch size constant from 25 to 50 +1/-1**

>Raise export batch size constant from 25 to 50
>
>
>• Changes the module-level EXPORT_BATCH_SIZE constant from 25 to 50. export_to_sink uses this value with islice to group deliveries into archive requests, so each full export now makes about half as many send() calls.
>
>
>reports.py

## Comment on the pull request

Code Review by the reviewer

**View low (1)**

**1.  Exports may be rejected by the archive 🐞 Bug**

>
**Description**

>
>
>
>Raising **EXPORT_BATCH_SIZE** from 25 to 50 makes **export_to_sink** send up to 50 rows in each archive
>request, doubling the payload per call. If the archive sink caps records per request near 25, full
>exports would fail or be truncated at runtime, and the repository gives no documented limit to rule
>this out.
>
>

>

Dismiss ↗ |
