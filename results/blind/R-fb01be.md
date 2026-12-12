# Review R-fb01be

Case 06, with snapshot. Answer key: `answer-key/case-06.md`

## Comment on the pull request

### Outside the diff (1)

**Update the worker queue in the example.**

README.md, lines 7 · **🎯 Functional Correctness** · **⚡ Quick win**
The preceding command now schedules the job on report-dispatch (reports.py:9,23-28). This worker selects only reports, so the example leaves the job pending. Change the example worker to --queue report-dispatch.

### Architecture review (1)

 Successful scheduling no longer implies that the documented reports worker, or Elm's listed worker, can pick up the job when it is due. The scheduler commits a report-dispatch row and returns its ID, but a reports worker cannot select that row or record its delivery receipt. Reverting the scheduler does not restore that guarantee for rows already committed. The report service rollout must ensure that a worker consumes report-dispatch on the database that holds those jobs and keep that worker available until the queue is drained.

---

## Comment on the pull request

**Walkthrough**

**Changes: Delivery queue**

|Layer / File(s)|Summary|
|:---|:---|
|**Update delivery queue default**   `reports.py`|`DELIVERY_QUEUE` now defaults to `"report-dispatch"` instead of `"reports"`.|

**Possibly related PRs**

- : This PR also routes newly scheduled deliveries to the `report-dispatch` queue.

## Comment on `reports.py` line 9

**Subscribe Elm workers before routing new jobs to this queue.**

Elm workers subscribe only to `reports` during the stated observation window. `schedule` writes `report-dispatch`, and `deliver_due` selects jobs by exact queue match. The eight new Elm jobs due in that window will therefore remain pending. Add the new subscription before changing the default, while retaining the existing subscription for old jobs.
