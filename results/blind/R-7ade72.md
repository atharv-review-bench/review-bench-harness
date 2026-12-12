# Review R-7ade72

Case 05, code only. Answer key: `answer-key/case-05.md`

## Comment on the pull request

No actionable comments were generated in the recent review.

**Walkthrough**

**Changes: Export batching**

|Layer / File(s)|Summary|
|:---|:---|
|**Set export batch limit**   `reports.py`|`EXPORT_BATCH_SIZE` changes from 25 to 50. This raises the maximum rows passed to each `send` call.|
