# Review R-c024da

Case 04, code only. Answer key: `answer-key/case-04.md`

## Comment on the pull request

Confidence Score: 5/5

**[Medium impact]** The PR appears safe to merge; no remaining application code depends on the dropped column.

Summary

Removes `deliveries.legacy_format` with a numbered migration.
- Delivery rows no longer store a legacy format choice.
