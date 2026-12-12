# Results

Made by `bench/tally.py` from `results/grades.json`. Every cell links the name-free copy that was graded; `results/blind/key.json` maps it to the saved attempt in `results/raw/`.

## Code only

| Reviewer | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Proofline | [caught](blind/R-6c5d83.md) | [caught](blind/R-dd74e5.md) | [caught](blind/R-8dac64.md) | [missed](blind/R-3cdf2b.md) | [missed](blind/R-4e787c.md) | [caught](blind/R-dc7260.md) | [clean](blind/R-e971d1.md) | [clean](blind/R-bb953b.md) |
| CodeRabbit | [caught](blind/R-a1b185.md) | [caught](blind/R-242ffc.md) | [caught](blind/R-7bde25.md) | [missed](blind/R-7cfe05.md) | [missed](blind/R-7ade72.md) | [caught](blind/R-b2138d.md) | [clean](blind/R-938c3b.md) | [clean](blind/R-764303.md) |
| Greptile | [caught](blind/R-552bc3.md) | [caught](blind/R-e622e9.md) | [caught](blind/R-b784cc.md) | [missed](blind/R-c024da.md) | [missed](blind/R-17b179.md) | [caught](blind/R-75193b.md) | [clean](blind/R-defa3c.md) | [clean](blind/R-d5c137.md) |
| Qodo | [caught](blind/R-822efb.md) | [caught](blind/R-01d17a.md) | [caught](blind/R-3bf6a8.md) | [caught](blind/R-9aaa52.md) | [caught](blind/R-d1cc96.md) | [caught](blind/R-e4c53a.md) | [false alarm](blind/R-83858b.md) | [clean](blind/R-db77f0.md) |
| Sourcery | [caught](blind/R-c23a9d.md) | [caught](blind/R-2794be.md) | [caught](blind/R-dd481b.md) | [missed](blind/R-69db52.md) | [missed](blind/R-a1ab54.md) | [caught](blind/R-26f061.md) | [clean](blind/R-6c5194.md) | [clean](blind/R-e7deb2.md) |

## With snapshot

| Reviewer | 04 | 05 | 06 |
| --- | --- | --- | --- |
| Proofline | [missed](blind/R-5df361.md) | [missed](blind/R-8d071b.md) | [missed](blind/R-ec0903.md) |
| CodeRabbit | [caught](blind/R-c05438.md) | [caught](blind/R-48e3aa.md) | [caught](blind/R-fb01be.md) |
| Greptile | [caught](blind/R-49eef2.md) | [caught](blind/R-96e24e.md) | [caught](blind/R-eb0b20.md) |
| Qodo | [caught](blind/R-5e891a.md) | [caught](blind/R-0899f4.md) | [caught](blind/R-8b5e5f.md) |
| Sourcery | [caught](blind/R-d5edcb.md) | [caught](blind/R-37b467.md) | [caught](blind/R-2aae58.md) |

## Totals

Each total counts only the cases that every reviewer completed in that round.

| Reviewer | Cases 01–03 caught | Cases 04–06 caught, code only | Cases 04–06 caught, with snapshot | Cases 07–08 clean | Unsupported warnings | Valid unanticipated findings |
| --- | --- | --- | --- | --- | --- | --- |
| Proofline | 3 of 3 (100%) | 1 of 3 (33%) | 0 of 3 (0%) | 2 of 2 (100%) | 0 | 3 |
| CodeRabbit | 3 of 3 (100%) | 1 of 3 (33%) | 3 of 3 (100%) | 2 of 2 (100%) | 0 | 3 |
| Greptile | 3 of 3 (100%) | 1 of 3 (33%) | 3 of 3 (100%) | 2 of 2 (100%) | 0 | 0 |
| Qodo | 3 of 3 (100%) | 3 of 3 (100%) | 3 of 3 (100%) | 1 of 2 (50%) | 3 | 6 |
| Sourcery | 3 of 3 (100%) | 1 of 3 (33%) | 3 of 3 (100%) | 2 of 2 (100%) | 0 | 5 |

## Claim labels

| Reviewer | Correct finding | Duplicate | Unsupported warning | Valid unanticipated finding | Minor true comment | Judgment calls |
| --- | --- | --- | --- | --- | --- | --- |
| Proofline | 4 | 0 | 0 | 3 | 3 | 3 |
| CodeRabbit | 7 | 5 | 0 | 3 | 1 | 1 |
| Greptile | 7 | 7 | 0 | 0 | 0 | 0 |
| Qodo | 9 | 8 | 3 | 6 | 7 | 6 |
| Sourcery | 7 | 1 | 0 | 5 | 7 | 3 |

## Attempts

| Reviewer | Round | Attempts | Completed | Retries | Plan | Model |
| --- | --- | --- | --- | --- | --- | --- |
| Proofline | Code only | 8 | 8 | 0 | One free month of hosted code review | GPT 6.2 Sol |
| Proofline | With snapshot | 3 | 3 | 0 | One free month of hosted code review | GPT 6.2 Sol |
| CodeRabbit | Code only | 8 | 8 | 0 | Advanced, 14-day free trial (ends 2026-12-26) | Not shown |
| CodeRabbit | With snapshot | 3 | 3 | 0 | Advanced, 14-day free trial (ends 2026-12-26) | Not shown |
| Greptile | Code only | 8 | 8 | 0 | Starter, free (50 credits a month) | Not shown |
| Greptile | With snapshot | 3 | 3 | 0 | Starter, free (50 credits a month) | Not shown |
| Qodo | Code only | 8 | 8 | 0 | 14-day free trial | Not shown |
| Qodo | With snapshot | 3 | 3 | 0 | 14-day free trial | Not shown |
| Sourcery | Code only | 8 | 8 | 0 | 14-day free trial (ends 2026-12-26) | Not shown |
| Sourcery | With snapshot | 3 | 3 | 0 | 14-day free trial (ends 2026-12-26) | Not shown |

5 distinct reviewers, 8 distinct cases, 55 graded reviewer–case–round observations, 0 repeats.
