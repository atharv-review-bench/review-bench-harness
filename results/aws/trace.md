# One commit from PR to a verified AWS invocation

The commit `79e84a0` (case 07's index on pending deliveries, cherry-picked from pin `68ef658`) is traced from a GitHub PR through CI and a merge to `main`. From there it was deployed to my AWS account and invoked once, and the response was checked. AWS account IDs are masked in the saved logs.

| Step | Evidence | Commit | Result |
|---|---|---|---|
| 1. PR opened | [PR #1](https://github.com/atharv-review-bench/review-bench-harness/pull/1) | `79e84a0` | open, mergeable |
| 2. CI on the PR | [run 49013460274](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49013460274), `ci-pr-run-49013460274.log` | `79e84a0` | package + smoke passed, no AWS credentials |
| 3. Merged to `main` | merge commit `f305317`, parents `b92b35b` and `79e84a0`, 2026-12-12 19:04:34 UTC | `f305317` | merged with a merge commit, so `79e84a0` keeps its SHA |
| 4. CI on `main` | [run 49013862262](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49013862262), `ci-main-run-49013862262.log` | `f305317` | package + smoke passed |
| 5. Deploy | [run 49014094666](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49014094666), `deploy-run-49014094666.log` | `f305317` | stack `ai-review-bench` CREATE_COMPLETE in us-east-1 at 19:07:05 UTC |
| 6. Verified invocation | `verified-response.json` | `f305317` | `Weekly orders`, delivered_this_run 1, receipt_at 101, summary delivered 1 / pending 0 |

## Checked from the AWS side (CLI, admin profile, 2026-12-12)

- **Sign-in:** CloudTrail has an `AssumeRoleWithWebIdentity` event at 19:07:02 UTC. The subject was `repo:atharv-review-bench@365939621/review-bench-harness@1486804654:ref:refs/heads/main`, the session was `GitHubActions` and the role was `ai-review-bench-github-DeploymentRole-…`. No AWS access key is stored in GitHub.
- **Function:** Lambda `ai-review-bench`, python3.12, code SHA-256 `CboXZ1bHzTPvvYUrP6XxMcy+JU+M6NrhLu1vIvJ+diM=`, last modified 19:07:21 UTC.
- **Log:** the CloudWatch log group `/aws/lambda/ai-review-bench` has `START`/`END`/`REPORT` lines for request `d0d2591f-c170-45cf-bb27-5fea721fb11b`. That request ID matches the verified response. Duration was 30.69 ms.

## Live facts and snapshot facts

- **From the live deployment:** the deployed commit, the AWS request ID, the stack and function, the role sign-in, and the report numbers that the deployed function returned.
- **From a supplied case snapshot:** the code change itself (case 07's migration, from the benchmark's pinned case) and the request the check sends (`Weekly orders`, scheduled at 100, run at 101).
- **What the live call does and doesn't show:** each call builds a fresh in-memory SQLite database, runs every migration (including case 07's `002_pending_by_queue.sql`), then schedules and delivers one report. So "1 delivered, 0 pending" shows the deployed code migrates and delivers correctly. It says nothing about existing data, the size of a real table, or how long the index takes to build on one. Those parts of case 07 come from the snapshot, not from this deployment.

## Clean-up

- Deployment deleted with the `delete` operation: [run 49014590851](https://github.com/atharv-review-bench/review-bench-harness/actions/runs/49014590851), `delete-run-49014590851.log`. Checked afterwards with the CLI: stack `ai-review-bench` does not exist, function `ai-review-bench` not found, no `/aws/lambda/ai-review-bench` log group.
- Roles stack `ai-review-bench-github` deleted after the delete run succeeded. Checked with the CLI: no IAM roles named `ai-review-bench*` remain.
- GitHub OIDC provider `token.actions.githubusercontent.com` (created only for this) deleted. Checked with the CLI: the account has 0 OIDC providers. The repo variables `AWS_REGION`, `AWS_DEPLOY_ROLE_ARN` and `AWS_LAMBDA_ROLE_ARN` still point at the deleted roles. They are kept only as a record and grant nothing.
