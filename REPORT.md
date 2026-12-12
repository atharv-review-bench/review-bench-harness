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
| Qodo | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 2 | 3 | 4 |
| Sourcery | 3 of 3 | 1 of 3 | 3 of 3 | 2 of 2 | 0 | 5 |

What the table shows:

- **Code bugs (01–03):** every reviewer caught all three.
- **Deployment-dependent bugs without the snapshot (04–06):** each reviewer caught case 06. Only Qodo also gave the general deployment warning needed for 04 and 05. Its case 04 credit was a hedged judgment call (see below).
- **With the snapshot:** four reviewers named what breaks and cited the evidence in all three cases. Proofline caught none. On 04 and 05 it posted nothing about the change. On 06 it repeated its code-only warning without naming the affected worker or citing the snapshot.
- **Correct changes (07–08):** the one false alarm was Qodo on case 07. It advised `CREATE INDEX CONCURRENTLY` for a SQLite app. Qodo was the broadest reviewer from the code alone, and also the only one with unsupported warnings. Sourcery confirmed the most real problems the keys did not anticipate.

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
  - CodeRabbit and Sourcery write a "Summary by …" section into the PR description on all 24 of their PRs. The grader's copy doesn't include that text. I read all 24: they only describe the change, and none says anything is broken or unsafe, so no grade is affected.

### Where the grading fell short of the rules

- **The two batches were graded differently.**
  - I graded the first 22 reviews (Proofline and CodeRabbit) myself, from the name-free copies. A second reader graded their 4 judgment calls without seeing my labels, and agreed with all 4.
  - The other 33 reviews (Greptile, Qodo and Sourcery) were graded by an AI assistant (Claude) from the name-free copies, and I was the second reader for their 9 judgment calls. Claude's proposed label was in the same message as each call. I decided without reading it, but the setup didn't hide it as the rules require. I changed three labels: one during grading (above), and two after Proofline's review of this PR (below).
  - Names were hidden in the graded copies, but the graders also ran the harness and could open the original PRs. Some tools have a recognizable comment style. Whether a grader could tell who wrote a review was not recorded per review.
- **The grading order could be rebuilt.** `bench/blind.py` listed each case's reviews in a seeded shuffle. Anyone who knew the seed and the order the reviewers were added could rebuild which ID was which, without `key.json`. Nobody did, but that can't be proven. The order is now sorted by the random IDs; `results/blind/README.md` keeps the order that was actually used.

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

## Proofline's review of this PR

Proofline reviewed this PR three times, and every finding is about the harness. I checked each one against the code and the 60 saved reviews, then decided what to do. Only one changed a reported number, and none changed a case result. Every code change has a test that fails on the old code and passes on the new one (`bench/test_run.py`, `bench/test_tally.py`, `bench/test_blind.py`, 28 tests). Re-judging all 60 saved reviews with the new code gives the same states and items.

**First review (8 findings, on `16a137a`):**

| # | Proofline's finding | Did it happen in our data? | What I did |
| --- | --- | --- | --- |
| 1 | Comment edits after the window are still graded | No: 0 of 60 reviews edited late | Changed. `blind.py` now withholds an edited comment's text and tells the grader to take the version from GitHub's edit history at the window's end. Edits to a review's top-level summary can't be detected, because GitHub gives them no edit time. That limit is stated here. |
| 2 | Two Qodo SQLite claims got *valid unanticipated finding* without being run | Yes | Agreed. Both are now *minor true comment* (judgment calls, second reader's decision): probably true about SQLite 3.35.0–3.35.4, but not run, so not shown to be a defect in this change. Qodo's valid unanticipated findings go from 6 to 4. |
| 3 | A failed or cancelled reviewer check counts as "completed" | No: all 48 reviewer checks succeeded | Changed. A failed check with no findings is now *error* (retryable). With findings it is *incomplete* (graded and marked), as the rules say. |
| 4 | Rerunning `retry` after a crash posts a second request | No retries happened | Changed. `retry` first looks for its own request posted after the last window and reuses it, the same way `open` reuses a PR. |
| 5 | A late answer to the first attempt can be credited to the retry | No retries happened | Partly changed. A check now counts only if it started after the attempt began, so a slow first-run check can't finish a retry. Comments carry no such time, so a late comment from an earlier attempt still can't be told apart. A fresh PR per retry would fix that, but it would show the tool the same change twice, so I left it as a known limit. |
| 6 | `retry` doesn't re-check the pinned commits | No retries happened | Changed. `retry` refuses if the PR's commits differ from the first attempt's or from `bench/pins.json`. |
| 7 | Crash recovery in `open` can adopt a closed or wrong PR | No: one PR per case, all opened by the harness | Changed. `open` reuses only an open PR with the same branches and pinned commits. If any other PR exists for the case, it stops, because the tool may already have seen the change and a person should decide. |
| 8 | The grading order can be rebuilt without `key.json` | Confirmed: I rebuilt case 01's order from the seed alone | Changed. Reviews are listed by their random IDs. Added to the grading gaps above, because the grading already done used the old order. |

**Second review (on `d03c795`):** Proofline accepted 7 of the fixes above and re-raised one. For finding 5 I recorded "accept risk", because the comment part is a known limit. It also raised 7 new findings, 4 of them only in its check.

| # | Proofline's finding | Did it happen in our data? | What I did |
| --- | --- | --- | --- |
| 6 again | Pinned commits aren't re-checked (pointed at `save`, not `retry`) | No: in all 60, the PR's commits at save time match those at the start | Changed. The retry check was already in place. The real remaining gap was at save time: `save` now marks an attempt not gradable if the PR's commits changed during the window. |
| N1 | Crash recovery in `open` doesn't compare the PR's title and description | No: all 60 PRs have our exact title, and our description is intact | Disagreed. The branches and pinned commits are already checked, and a matching hand-made PR is unlikely. The exact-text match it suggests would also wrongly reject our own PRs after CodeRabbit or Sourcery edit their descriptions. |
| N2 | Finish and error detection still reads comment text edited after the window | No: 0 late edits | Changed. `judge_state()` now ignores late-edited comments, the same rule `blind.py` applies to the grader's copy. |
| N3 | The grader's copy leaves out findings posted only in a tool's check | No: all 10 findings in Proofline's checks were also posted as graded line comments, the other tools' checks hold only status text, and there are 0 annotations | Disagreed, with that evidence. Adding check text would also rewrite the 55 copies already graded. |
| N4 | An incomplete review ignores findings in summary and PR comments | No: 0 incomplete reviews | Changed. Any summary or PR comment that isn't just a quota, error or incomplete notice now counts as possibly holding a finding, so the attempt goes to the grader instead of being retryable. |
| N5 | An error message throws away findings posted before the failure | No: 0 errors | Changed. Error text with findings is now *incomplete* (graded and marked), matching failed checks. |
| N6 | A retry records the configured repo, not the PR's repo | No: 0 retries, and all repos match | Changed. `retry` refuses if `bench/reviewers.json` now names a different repo from the one the attempt ran in. |
| N7 | The tally shows graded incomplete reviews as plain results and counts them in the totals | No: 0 incomplete reviews, and the tally is unchanged | Changed. Such cells now read e.g. "caught (incomplete)", and that case is left out of every reviewer's totals for the round, as the rules say. |

**Third review (on `b1b1043`), and where I stopped:** Proofline accepted the decisions above (11 fixed, 4 dismissed, 1 accepted risk) and raised 7 more findings. Each push brings a full new review with new edge cases, so I set a stopping rule: fix what touched our real data, record the rest as known limits, and make no further harness changes.

| # | Proofline's finding | Did it happen in our data? | What I did |
| --- | --- | --- | --- |
| H | The text cleaner in `blind.py` deleted anything shaped like `<…>`, including code such as `x < 20 … >` | Yes, in 1 graded copy | Fixed: only real HTML tags are removed (`bench/test_blind.py`). Rebuilding all 55 copies changed only `R-3bf6a8` (Qodo, case 03), whose diagram line "Tail jobs < 20 skipped" had been cut. It repeats the finding that review was already credited for, so it was added as a duplicate (Qodo's duplicates go from 8 to 9). The graded copy is kept in `results/blind/before-cleaner-fix/`. No case result changes. |
| R1 | Quota, error and incomplete notices in comments are ignored when the tool also has a check | No: 0 comments contain such a notice | Known limit, no change |
| R2 | After N4, a non-finding comment such as "Reviewing…" makes a failed attempt gradable, so it can't be retried | No: 0 failed attempts | Known limit, no change. The grader would record no case result for it. |
| R3 | A check run from another PR on the same commit could finish this attempt | No: every attempt has its own repository and head commit | Known limit, no change |
| R4 | "Edited text is still used" (N2), re-raised | — | Dismissed. It points at the line that now removes edited items. |
| R5 | "Retry doesn't re-check commits" (finding 6), re-raised | — | Dismissed. It points at `open_case()`. The retry check is in `retry_case()` and tested. |
| — | Check-only findings left out of copies (N3), re-raised | — | Proofline applied the earlier decline itself. |

## The limitation that could change the conclusion

**Each pair ran once.** There are no repeats, so we don't know how much a reviewer varies from run to run. The biggest difference between reviewers rests on very few reviews:

- In the code-only 04–06 column, Qodo has 3 of 3 against 1 of 3 for everyone else. That is a two-case difference, and one of Qodo's catches was a hedged judgment call.
- Proofline's 0 of 3 with the snapshot is a single run of three cases.

One rerun of those six reviews per reviewer would show whether the gaps hold. A repeat is labelled as such and never changes the score. All eight cases also come from one small Python app, so none of this says much about how these tools do on other code.

## Rerun it

Needs Python 3.10+, a GitHub CLI signed in with `repo` scope, and a GitHub org for the run repos. The harness tests use a fake GitHub:

```sh
python3 -m unittest discover bench        # 28 tests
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

**After an interruption:** run the same command again. `open` won't open a PR that already exists. It picks up a PR that was opened without its attempt being stored, but only if that PR is open and on the pinned commits. If it finds any other PR for the case, it stops and asks you to decide. `save` skips attempts already saved, and won't grade an attempt whose PR commits changed during the window. `retry` reuses a request it already posted, and refuses if the PR's commits or the tool's repository have changed. An attempt that can't be graded (timed out, quota stop, error, or incomplete with no findings) can be retried at most twice, with `python3 bench/run.py retry <reviewer> <round> <case>`. A gradable attempt can't be retried.

**Trace a score back to the review:**

1. Find the cell in `results/tally.md` and open the name-free review it links (`results/blind/R-xxxxxx.md`).
2. Look up that ID's labels and reasons in `results/grades.json`.
3. Use `results/blind/key.json` to get the attempt.
4. Open `results/raw/<attempt>/attempt.json` for the PR link, the commits and the window, and `raw.json` for the original text.

## Cost

- **Reviewers:** $0. Free plans and trials only: CodeRabbit and Sourcery trials end 26 Dec 2026, Qodo's is 14 days from 12 Dec, Proofline's first month is free. No reviewer hit a limit across 60 reviews (55 scored plus 5 test).
- **AWS:** one deploy, one invocation and the teardown, in a new account.
- **GitHub Actions:** 5 runs in a private repo, within the included minutes.
