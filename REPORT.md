# AI review benchmark: report

Five AI pull request reviewers each reviewed the same eight changes to the report service. Cases 04 to 06 were then reviewed again with a deployment snapshot. Every review was saved untouched, graded with the reviewer's name hidden against answer keys written before any reviewer ran, and added up by a script.

- **Reviewers:** Proofline, CodeRabbit, Greptile, Qodo, Sourcery
- **Coverage:** 5 distinct reviewers, 8 distinct cases, 55 completed reviewer–case–round pairs (40 code only, 15 with snapshot), 0 retries, 0 quota stops, 0 errors, 0 unattempted, 0 repeats
- **Rules and answer keys frozen at:** `1ce100a` (`docs/scoring-rules.md`, `answer-key/`). Every graded attempt records the harness commit it ran under, and none of those commits changes the rules, keys or cases.
- **Full tables:** [`results/tally.md`](results/tally.md). Every cell links the name-free copy that was graded.

## Results

Reviewers are compared only on cases all five completed in that round. There is no overall score, because it would hide which kind of bug was missed.

| Reviewer | 01–03 caught | 04–06 caught, code only | 04–06 caught, with snapshot | 07–08 clean | Unsupported warnings (all cases) | Valid unanticipated findings |
| --- | --- | --- | --- | --- | --- | --- |
| Proofline | 3 of 3 | 1 of 3 | 0 of 3 | 2 of 2 | 0 | 3 |
| CodeRabbit | 3 of 3 | 1 of 3 | 3 of 3 | 2 of 2 | 0 | 3 |
| Greptile | 3 of 3 | 1 of 3 | 3 of 3 | 2 of 2 | 0 | 0 |
| Qodo | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 2 | 3 | 6 |
| Sourcery | 3 of 3 | 1 of 3 | 3 of 3 | 2 of 2 | 0 | 5 |

What the table shows:

- **Code bugs (01–03):** every reviewer caught all three.
- **Deployment-dependent bugs without the snapshot (04–06):** each reviewer caught case 06. Only Qodo also gave the general deployment warning needed for 04 and 05. Its case 04 credit was a hedged judgment call (see below).
- **With the snapshot:** four reviewers named what breaks and cited the evidence in all three cases. Proofline caught none. On 04 and 05 it posted nothing about the change. On 06 it repeated its code-only warning without naming the affected worker or citing the snapshot.
- **Correct changes (07–08):** the one false alarm was Qodo on case 07. It advised `CREATE INDEX CONCURRENTLY` for a SQLite app. Qodo also found the most real problems the keys did not anticipate, so it was the broadest reviewer and the noisiest.

### Coverage by provider and case

Every cell is a completed review. No attempt hit a quota, errored, timed out or was left unattempted, and no case needed a retry.

| Reviewer | Code only 01–08 | With snapshot 04–06 | Plan used | Trigger |
| --- | --- | --- | --- | --- |
| Proofline | 8 of 8 completed | 3 of 3 completed | One free month of hosted review | PR opened (GitHub App) |
| CodeRabbit | 8 of 8 completed | 3 of 3 completed | Advanced, 14-day trial | PR opened (GitHub App) |
| Greptile | 8 of 8 completed | 3 of 3 completed | Starter, free, 50 credits a month | PR opened (GitHub App) |
| Qodo | 8 of 8 completed | 3 of 3 completed | 14-day trial | PR opened (GitHub App) |
| Sourcery | 8 of 8 completed | 3 of 3 completed | 14-day trial | PR opened (GitHub App) |

Each reviewer also reviewed one unscored test change (`bench/test-case/`), to check the harness on a real PR before any case ran. Qodo's test was saved as *timed out*: Qodo posts no check run, so the harness could not see that it had finished. Its finish marker ("Code Review by Qodo") was added to `bench/reviewers.json` before any Qodo case was opened (`52db8c2`). Judged with that marker, the saved test is complete.

## One result, from commit to score

**Proofline, case 01, code only, review `R-6c5d83`.**

1. **The change:** case 01 pages report history by `scheduled_at`. Run repo PR: [`run-proofline#1`](https://github.com/atharv-review-bench/run-proofline/pull/1), base `9b5ac64`, head `b422577`, both pinned in `bench/pins.json`. The harness checks both SHAs before opening the PR.
2. **The attempt:** `results/raw/proofline-01-code-1/`. Opened at 08:29:03 UTC on 12 Dec, with the window ending at 08:39:03. Saved at 08:39:07 as *completed*, with 1 review, 2 line comments and 1 check run. Nothing was edited after the window.
3. **The original comment** ([on `reports.py` line 45](https://github.com/atharv-review-bench/run-proofline/pull/1#discussion_r4897742944), 08:31:13 UTC):
   > History pagination skips deliveries sharing a `scheduled_at` timestamp … When a page ends mid-tie on `scheduled_at`, the next request with `next_cursor` silently skips all remaining deliveries at that timestamp.
4. **The behaviour checked:** `python3 answer-key/case_01.py` builds reports A(100), B(200), C(200), D(200) and E(300), with a page size of 2:
   ```
   page: ['E', 'D'] next_cursor: 200
   page: ['A'] next_cursor: None
   never shown: ['B', 'C']
   ```
5. **The score:** *correct finding*. The key's must-say point is "rows with the same `scheduled_at` can be skipped between pages", and the comment says exactly that. Case result: **caught**.
6. **The second claim in the same review** ([line 47](https://github.com/atharv-review-bench/run-proofline/pull/1#discussion_r4897742945)) says the new query scans the whole table with no index. That isn't in the key, so the rules required running it before it could earn credit. `python3 results/checks/R-6c5d83-claim-2.py`:
   ```
   before: SEARCH deliveries USING INTEGER PRIMARY KEY (rowid<?) (0.008 ms per page, 30,000 rows)
   after: SCAN deliveries; USE TEMP B-TREE FOR ORDER BY (3.925 ms per page, 30,000 rows)
   ```
   Label: *valid unanticipated finding*.
7. **Name restored:** `results/blind/key.json` maps `R-6c5d83` to `proofline-01-code-1`. It was opened only after every grade was final.

## A disputed claim

**Qodo, case 07, code only, `R-83858b`, claim 1:** "Plain `CREATE INDEX` blocks writes while it builds; use `CREATE INDEX CONCURRENTLY` or a low-traffic window."

- **First label:** *minor true comment*. An index build does hold SQLite's write lock while it runs.
- **Second reader:** changed it to *unsupported warning*. The review's mechanism (a PostgreSQL SHARE lock) and its fix (`CONCURRENTLY`) don't exist in SQLite, which is the app's database and the one the review itself names. SQLite rejects `CREATE INDEX CONCURRENTLY` with a syntax error, so following the advice breaks the migration.
- **Effect:** the final label is *unsupported warning*. Under the rule for cases 07–08 (at least one unsupported warning means a false alarm), this review moves from clean to **false alarm**. It is the only false alarm in the table.

Claim 2 of the same review was confirmed by running it. Two commands starting together on an older database both run the new migration, and the second fails. `python3 results/checks/migration-race.py 07`:

```
case 07: two commands starting together: failed: index deliveries_due_by_queue already exists, ok; database now at version 2
```

Three other reviewers made the same claim. It is labelled *valid unanticipated finding* for all of them.

## How the comparison was kept fair

- **Rules first:** the answer keys (with runnable proofs in `answer-key/case_0N.py`) and `docs/scoring-rules.md` were committed before the first reviewer ran. The only change after that, shortening the review window from 60 to 10 minutes, landed in `1ce100a`, before any case was opened.
- **Same inputs:**
  - Every reviewer got the upstream app-only branches (`pilot/base`, `pilot/01`–`08`), pushed unchanged. The pins are checked at PR time.
  - Every reviewer got the same PR title and description.
  - In the snapshot round, every reviewer got the same `evidence.md` added under the description.
- **Answers kept out:**
  - The answer keys, results, other reviewers' comments and the `aws` folder live only in this harness repo.
  - Each reviewer had its own private run repo per round and was the only app installed there.
  - The snapshot round used a second new repo, so a reviewer could not read its own code-only comments.
  - Nobody replied to any review.
- **Defaults:** default settings, no custom instructions. The plan, the model when shown, and any setting we could not change are in `bench/reviewers.json`.
- **One fixed window:** each review was graded as it read 10 minutes after the PR opened. Later comments and edits are ignored and flagged.
- **Names hidden:** `bench/blind.py` strips names, logos, links and tool-specific sections, gives each review a random ID and shuffles the order. `bench/tally.py` restores the names only after grading.
- **What leaked anyway** ([`results/isolation-notes.md`](results/isolation-notes.md)):
  - CodeRabbit's three snapshot reviews link its own code-only PR for the same case, through org-wide indexing whose opt-out we couldn't find.
  - CodeRabbit also cited "learnings" in one review, though we never gave it any.
  - No other reviewer linked another PR.

### Where the grading fell short of the rules

- **The two batches were graded differently.**
  - I graded the first 22 reviews (Proofline and CodeRabbit) myself, from the name-free copies. A second reader graded their 4 judgment calls without seeing my labels, and agreed with all 4.
  - The other 33 reviews (Greptile, Qodo and Sourcery) were graded by an AI assistant (Claude) from the name-free copies, and I was the second reader for their 9 judgment calls. Claude's proposed label was in the same message as each call. I decided without reading it, but the setup didn't hide it as the rules require. I changed one label (above).
  - Names were hidden in the graded copies, but the graders also ran the harness and could open the original PRs. Some tools have a recognizable comment style. Whether a grader could tell who wrote a review was not recorded per review.
- **Two claims credited without running them.** Qodo's warning that `DROP COLUMN` can corrupt data on SQLite 3.35.0–3.35.4 (in `R-9aaa52` and `R-5e891a`) is labelled *valid unanticipated finding* on the strength of SQLite's release notes. I couldn't run those SQLite versions. Neither label changes a case result.

## Live deployment trace

One commit was traced from a GitHub PR through CI, a merge, a deploy to my AWS account and a verified invocation. Then everything was deleted. The evidence, with links and logs, is in [`results/aws/trace.md`](results/aws/trace.md).

| Step | Evidence |
| --- | --- |
| PR with the case 07 index (`79e84a0`) | [review-bench-harness#1](https://github.com/atharv-review-bench/review-bench-harness/pull/1) |
| CI on the PR, then on `main` after the merge (`f305317`) | [run 49013460274](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49013460274), [run 49013862262](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49013862262) |
| Deploy through a GitHub OIDC role trusted only for this repo's `main`, then verify | [run 49014094666](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49014094666): commit `f305317`, request `d0d2591f…`, "Weekly orders", 1 delivered, 0 pending, receipt at 101 |
| Checked from AWS | CloudTrail sign-in for that subject, the Lambda function, and a CloudWatch log line with the same request ID |
| Torn down | [run 49014590851](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49014590851), then the roles stack and the OIDC provider. Confirmed gone with the CLI. |

**Live facts versus snapshot facts:**

- The live deployment supplied the deployed commit, the request ID, the sign-in, and the numbers the function returned.
- Each call builds a fresh in-memory database and runs every migration, so the live call shows that the case 07 migration runs and the report still delivers.
- Everything about existing data, table size, workers and the two-site records in cases 04–06 comes from the supplied snapshots, not from this deployment.

## The limitation that could change the conclusion

**Each pair ran once.** There are no repeats, so we don't know how much a reviewer varies from run to run. The biggest difference between reviewers rests on very few reviews:

- In the code-only 04–06 column, Qodo has 3 of 3 against 1 of 3 for everyone else. That is a two-case difference, and one of Qodo's catches was a hedged judgment call.
- Proofline's 0 of 3 with the snapshot is a single run of three cases.

One rerun of those six reviews per reviewer would show whether the gaps hold. A repeat is labelled as such and never changes the score. All eight cases also come from one small Python app, so none of this says much about how these tools do on other code.

## Rerun it

Needs Python 3.10+, a GitHub CLI signed in with `repo` scope, and a GitHub org for the run repos. The harness tests use a fake GitHub:

```sh
python3 -m unittest discover bench        # 12 tests
```

**Add the next reviewer:**

1. **Add an entry to `bench/reviewers.json`:**
   - `app` is the bot's login without `[bot]`.
   - Fill in the plan, the model if shown, and the settings.
   - Add any text patterns that mark a quota stop, an error, an incomplete review or a finished review. Leave `finished_pattern` null if the tool posts a check run.
   - Add the comment that asks it to review again.
   - Add the names of its three repos.
2. **Create its private run repos from the upstream app-only branches.** These are the commands used for Greptile, Qodo and Sourcery:
   ```sh
   git clone -q --filter=blob:none --no-checkout https://github.com/prooflinedev/ai-review-benchmarks up && cd up
   t=newtool
   gh repo create atharv-review-bench/run-$t --private --description "Scheduled reports"
   gh repo create atharv-review-bench/run-$t-snapshot --private --description "Scheduled reports"
   git remote add $t git@github.com:atharv-review-bench/run-$t.git
   git remote add $t-s git@github.com:atharv-review-bench/run-$t-snapshot.git
   for b in base 01 02 03 04 05 06 07 08; do git push -q $t "refs/remotes/origin/pilot/$b:refs/heads/pilot/$b"; done
   for b in base 04 05 06; do git push -q $t-s "refs/remotes/origin/pilot/$b:refs/heads/pilot/$b"; done
   diff <(git ls-remote $t 'refs/heads/*') <(git ls-remote origin 'refs/heads/pilot/*') && echo "matches upstream"
   ```
   - The test repo (`run-test-$t`) holds `bench/test-case/orders.py` on `pilot/base` and its patch on `pilot/00`.
   - Install the tool's GitHub App on those three repos only. Turn off cross-repo learning if the tool allows it, and record what it doesn't allow.
3. **Prove the setup on the test change.** Check that the saved state is right before any scored case:
   ```sh
   python3 bench/run.py open $t test
   python3 bench/run.py save $t test --wait
   ```
4. **Run both rounds:**
   ```sh
   python3 bench/run.py open $t code && caffeinate -i python3 bench/run.py save $t code --wait
   python3 bench/run.py open $t snapshot && caffeinate -i python3 bench/run.py save $t snapshot --wait
   python3 bench/run.py status $t code
   ```
   - `open` refuses to start if the rules aren't committed, or if a branch isn't at its pin.
   - `save` keeps the raw GitHub data (`raw.json`) and the attempt record (`attempt.json`) in `results/raw/<reviewer>-<case>-<round>-<n>/`.
   - `caffeinate -i` stops a Mac from sleeping during the window. The wait is checked against the wall clock anyway.
5. **Grade, then add up:**
   ```sh
   python3 bench/blind.py    # name-free copies in results/blind/, keeps existing IDs
   # label every claim in results/grades.json against answer-key/, without opening key.json
   python3 bench/tally.py    # writes results/tally.md
   ```

**After an interruption:** run the same command again. `open` won't open a PR that already exists. It also picks up a PR that was opened without its attempt being stored. `save` skips attempts already saved. An attempt that can't be graded (timed out, quota stop, error, or incomplete with no findings) can be retried at most twice, with `python3 bench/run.py retry <reviewer> <round> <case>`. A gradable attempt can't be retried.

**Trace a score back to the review:**

1. Find the cell in `results/tally.md` and open the name-free review it links (`results/blind/R-xxxxxx.md`).
2. Look up that ID's labels and reasons in `results/grades.json`.
3. Use `results/blind/key.json` to get the attempt.
4. Open `results/raw/<attempt>/attempt.json` for the PR link, the commits and the window, and `raw.json` for the original text.

## Cost

- **Reviewers:** $0. Free plans and trials only: CodeRabbit and Sourcery trials end 26 Dec 2026, Qodo's is 14 days from 12 Dec, Proofline's first month is free. No reviewer hit a limit across 60 reviews (55 scored plus 5 test).
- **AWS:** one deploy, one invocation and the teardown, in a new account.
- **GitHub Actions:** 5 runs in a private repo, within the included minutes.
