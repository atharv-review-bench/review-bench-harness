# Review R-eb0b20

Case 06, with snapshot. Answer key: `answer-key/case-06.md`

## Comment on the pull request

Confidence Score: 4/5

**[Medium impact]** The routing change affects newly scheduled report jobs across the service\.

Do not merge until elm can consume `report-dispatch` or keeps using its existing queue.

Findings

1.  **Elm deliveries stay pending** ▶

Summary

Changes `DELIVERY_QUEUE` from `reports` to `report-dispatch`.
- New report deliveries use the dedicated dispatch queue.

## Comment on `reports.py` line 9

**Elm deliveries stay pending**

`schedule()` now saves every new job under `report-dispatch`, but the supplied cutover inventory says elm subscribes only to `reports` throughout the observation window. Since `deliver_due()` selects an exact queue name, elm's eight new jobs due in that window will remain pending. Add the new subscription at every site before switching, or keep routing unchanged at sites that are not ready.
