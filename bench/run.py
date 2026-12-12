"""Open the case PRs for one reviewer and save what it posts.

    python3 bench/run.py open proofline code            # open all the PRs of a round
    python3 bench/run.py open proofline code 01 02      # or only some cases
    python3 bench/run.py save proofline code --wait     # save each review when its window ends
    python3 bench/run.py status proofline code
    python3 bench/run.py retry proofline code 03        # only if the last attempt cannot be graded

Every command can be run again after an interruption: it skips what is done.
Attempts are stored in results/raw/<reviewer>-<case>-<round>-<number>/.
Requires Python 3.10+ and a signed-in GitHub CLI.
"""

import argparse
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results/raw"
WINDOW = timedelta(minutes=10)
MAX_ATTEMPTS = 3  # the first one and two retries
ROUNDS = {
    "test": ["00"],
    "code": ["01", "02", "03", "04", "05", "06", "07", "08"],
    "snapshot": ["04", "05", "06"],
}
FROZEN = ["docs/scoring-rules.md", "answer-key", "bench", "cases"]
# Check outcomes that mean the review did not run to the end.
FAILED_CHECKS = {"failure", "cancelled", "timed_out", "action_required", "stale", "skipped", "startup_failure"}


def run(*command):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"{' '.join(command[:3])} failed: {result.stderr.strip()}")
    return result.stdout


def api(path, **fields):
    """Read one GitHub endpoint, or post to it when fields are given."""
    args = [arg for key, value in fields.items() for arg in ("-f", f"{key}={value}")]
    return json.loads(run("gh", "api", path, *args))


def api_list(path, key=None):
    """Read every page of a GitHub list."""
    pages = json.loads(run("gh", "api", "--paginate", "--slurp", path))
    return [item for page in pages for item in (page[key] if key else page)]


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def now():
    return datetime.now(timezone.utc)


def write_json(path, data):
    """Write through a temporary file, so an interruption cannot leave half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    part.replace(path)


def attempts(reviewer, case, round_name):
    """Return the stored attempts for one case, oldest first."""
    found = RAW.glob(f"{reviewer}-{case}-{round_name}-*/attempt.json")
    return sorted((json.loads(path.read_text()) for path in found), key=lambda a: a["number"])


def pr_text(case, round_name):
    folder = ROOT / ("bench/test-case" if round_name == "test" else f"cases/{case}")
    body = (folder / "body.md").read_text().strip()
    if round_name == "snapshot":
        body += "\n\n" + (folder / "evidence.md").read_text().strip()
    return (folder / "title.txt").read_text().strip(), body


def new_attempt(args, config, case, number, pull, started_at, trigger):
    attempt = {
        "id": f"{args.reviewer}-{case}-{args.round}-{number}",
        "reviewer": args.reviewer, "case": case, "round": args.round, "number": number,
        "repo": config["repos"][args.round], "pr": pull["number"], "url": pull["html_url"],
        "base": pull["base"]["sha"], "head": pull["head"]["sha"],
        "trigger": trigger, "started_at": started_at,
        "window_ends_at": (parse_time(started_at) + WINDOW).isoformat(),
        "harness_commit": run("git", "rev-parse", "HEAD").strip(),
        **{key: config[key] for key in ("plan", "model", "settings")},
        "state": "waiting",
    }
    write_json(RAW / attempt["id"] / "attempt.json", attempt)
    print(f"{attempt['id']}: started {started_at}, {pull['html_url']}")


def require_frozen():
    """The rules, keys and scripts must be committed before a reviewer sees a case."""
    if changed := run("git", "status", "--porcelain", "--", *FROZEN).strip():
        sys.exit(f"Commit these first, so the attempt records the exact rules it ran under:\n{changed}")


def pinned(round_name, case):
    """The (base, head) commits a case must be reviewed at, or None in the test round."""
    if round_name == "test":
        return None
    pins = json.loads((ROOT / "bench/pins.json").read_text())
    return pins["base"], pins[case]


def open_case(args, config, case):
    if attempts(args.reviewer, case, args.round):
        return print(f"{args.reviewer}-{case}-{args.round}: already opened")
    repo = config["repos"][args.round]
    base, head = "pilot/base", f"pilot/{case}"
    pins = pinned(args.round, case)
    if pins:
        for branch, pin in zip((base, head), pins):
            if (sha := api(f"repos/{repo}/commits/{branch}")["sha"]) != pin:
                sys.exit(f"{repo} {branch} is at {sha}, expected {pin}")
    title, body = pr_text(case, args.round)
    # An interrupted run may have opened the PR without storing the attempt. Reuse it only if
    # it is the PR this run would open. Any other PR for the case means the reviewer may
    # already have seen the change, which a person has to judge.
    owner = repo.split("/")[0]
    existing = api_list(f"repos/{repo}/pulls?state=all&head={owner}:{head}")
    same = [pull for pull in existing if pull["state"] == "open" and pull["base"]["ref"] == base
            and (not pins or (pull["base"]["sha"], pull["head"]["sha"]) == pins)]
    if existing and not same:
        found = ", ".join(pull["html_url"] for pull in existing)
        sys.exit(f"{repo} already has another PR from {head} ({found}). "
                 "The reviewer may have seen this change: decide by hand before opening a new one.")
    pull = same[0] if same else api(f"repos/{repo}/pulls", title=title, body=body, base=base, head=head)
    new_attempt(args, config, case, 1, pull, pull["created_at"], "pull request opened")


def retry_case(args, config, case):
    earlier = attempts(args.reviewer, case, args.round)
    if not earlier or earlier[-1]["state"] == "waiting":
        sys.exit(f"Case {case} has no saved attempt to retry.")
    last = earlier[-1]
    if last["gradable"]:
        sys.exit(f"{last['id']} can be graded, so the rules do not allow a retry.")
    if len(earlier) == MAX_ATTEMPTS:
        sys.exit(f"Case {case} already had {MAX_ATTEMPTS} attempts.")
    if last["repo"] != config["repos"][args.round]:
        sys.exit(f"{last['id']} ran in {last['repo']}, but bench/reviewers.json now names "
                 f"{config['repos'][args.round]}. Put the old repository back to retry it.")
    pull = api(f"repos/{last['repo']}/pulls/{last['pr']}")
    commits = (pull["base"]["sha"], pull["head"]["sha"])
    for source, wanted in ((last["id"], (last["base"], last["head"])), ("bench/pins.json", pinned(args.round, case))):
        if wanted and commits != wanted:
            sys.exit(f"{last['url']} is now at base {commits[0]}, head {commits[1]}, not the commits in "
                     f"{source}. A retry must review the same code.")
    # An interrupted retry may have posted its request without storing the attempt.
    issue = f"repos/{last['repo']}/issues/{last['pr']}/comments"
    me = api("user")["login"]
    earlier_requests = [comment for comment in api_list(issue)
                        if comment["user"]["login"] == me and comment["body"].strip() == config["retry_comment"]
                        and parse_time(comment["created_at"]) > parse_time(last["window_ends_at"])]
    comment = earlier_requests[0] if earlier_requests else api(issue, body=config["retry_comment"])
    new_attempt(args, config, case, last["number"] + 1, pull, comment["created_at"], config["retry_comment"])


def fetch(attempt):
    """Read everything on the PR, exactly as GitHub returns it."""
    repo, pr, head = attempt["repo"], attempt["pr"], attempt["head"]
    checks = api_list(f"repos/{repo}/commits/{head}/check-runs?filter=all", "check_runs")
    return {
        "pull": api(f"repos/{repo}/pulls/{pr}"),
        "reviews": api_list(f"repos/{repo}/pulls/{pr}/reviews"),
        "review_comments": api_list(f"repos/{repo}/pulls/{pr}/comments"),
        "issue_comments": api_list(f"repos/{repo}/issues/{pr}/comments"),
        "check_runs": checks,
        "annotations": {
            str(check["id"]): api_list(f"repos/{repo}/check-runs/{check['id']}/annotations")
            for check in checks if check["output"]["annotations_count"]
        },
        "statuses": api_list(f"repos/{repo}/commits/{head}/statuses"),
    }


def posted(raw, attempt, app):
    """List what the reviewer posted inside the attempt's window."""
    start, end = parse_time(attempt["started_at"]), parse_time(attempt["window_ends_at"])
    items = []
    for kind in ("reviews", "review_comments", "issue_comments"):
        for item in raw[kind]:
            if (item["user"] or {}).get("login") != f"{app}[bot]":
                continue
            created = item.get("submitted_at") or item.get("created_at")
            if created and start <= parse_time(created) <= end:
                # Reviews carry no edit time, so only comments can be flagged.
                late_edit = parse_time(item.get("updated_at") or created) > end
                items.append({"kind": kind, "id": item["id"], "body": item["body"] or "", "edited_after_window": late_edit})
    for check in raw["check_runs"]:
        # A check that started before this attempt belongs to an earlier one, even if it finishes
        # inside this window. Comments carry no such time, so a late comment from an earlier
        # attempt on the same PR cannot be told apart (see REPORT.md).
        if (check["app"]["slug"] == app and check["completed_at"] and start <= parse_time(check["completed_at"]) <= end
                and parse_time(check["started_at"]) >= start):
            output = check["output"]
            text = "\n".join(filter(None, (output["title"], output["summary"], output["text"])))
            items.append({"kind": "check_runs", "id": check["id"], "body": text, "edited_after_window": False,
                          "conclusion": check["conclusion"]})
    return items


def judge_state(items, config):
    """Name the attempt's state. A person confirms it when grading."""
    def matches(key, texts):
        return bool(config[key]) and any(re.search(config[key], text, re.IGNORECASE) for text in texts)

    # Only what was there when the window ended counts, so text edited later is ignored here too.
    items = [item for item in items if not item["edited_after_window"]]
    checks = [item["body"] for item in items if item["kind"] == "check_runs"]
    everything = [item["body"] for item in items]
    # A finding may sit on a line or in a summary or PR comment. Any comment that is not just a
    # quota, error or incomplete notice may hold one, so it goes to the grader to decide.
    status = ("quota_pattern", "error_pattern", "incomplete_pattern")
    findings = any(item["kind"] == "review_comments" or (
        item["kind"] != "check_runs" and item["body"].strip()
        and not any(matches(key, [item["body"]]) for key in status)) for item in items)
    notices = checks or everything
    if matches("quota_pattern", notices) and not findings:
        return "quota stop", False
    if matches("error_pattern", notices):
        return ("incomplete", True) if findings else ("error", False)
    if any(item.get("conclusion") in FAILED_CHECKS for item in items if item["kind"] == "check_runs"):
        return ("incomplete", True) if findings else ("error", False)
    if matches("incomplete_pattern", notices):
        return "incomplete", findings
    finished = matches("finished_pattern", everything) if config["finished_pattern"] else bool(checks)
    return ("completed", True) if finished else ("timed out", False)


def save_case(args, config, case):
    for attempt in attempts(args.reviewer, case, args.round):
        if attempt["state"] != "waiting":
            print(f"{attempt['id']}: already saved, {attempt['state']}")
            continue
        left = (parse_time(attempt["window_ends_at"]) - now()).total_seconds()
        if left > 0:
            if not args.wait:
                print(f"{attempt['id']}: window ends in {left / 60:.0f} minutes")
                continue
            print(f"{attempt['id']}: waiting {left / 60:.0f} minutes", flush=True)
            # Short sleeps against the wall clock: a long sleep pauses while the computer sleeps.
            while now() < parse_time(attempt["window_ends_at"]):
                time.sleep(30)
        raw = fetch(attempt)
        items = posted(raw, attempt, config["app"])
        state, gradable = judge_state(items, config)
        attempt |= {
            "state": state, "gradable": gradable, "saved_at": now().isoformat(),
            "items": [{key: item[key] for key in ("kind", "id", "edited_after_window")} for item in items],
        }
        # The PR must still be on the commits it was opened at, or the tool may have reviewed other code.
        moved = (raw["pull"]["base"]["sha"], raw["pull"]["head"]["sha"]) != (attempt["base"], attempt["head"])
        if moved:
            attempt |= {"gradable": False, "note": "The PR's commits changed during the window; a person must decide."}
            print(f"{attempt['id']}: the PR's commits changed during the window, so it is not graded")
        folder = RAW / attempt["id"]
        write_json(folder / "raw.json", raw)
        write_json(folder / "attempt.json", attempt)  # last, so "saved" always means both files exist
        edited = sum(item["edited_after_window"] for item in items)
        print(f"{attempt['id']}: {state}, {len(items)} items" + (
            f", {edited} edited after the window: blind.py withholds their text, so grade them from "
            "GitHub's edit history as they read when the window ended" if edited else ""))


def show_case(args, config, case):
    stored = attempts(args.reviewer, case, args.round)
    for attempt in stored:
        print(f"{attempt['id']}: {attempt['state']}, {attempt['url']}")
    if not stored:
        print(f"{args.reviewer}-{case}-{args.round}: not attempted")


def main():
    reviewers = json.loads((ROOT / "bench/reviewers.json").read_text())
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = {"open": open_case, "save": save_case, "status": show_case, "retry": retry_case}
    parser.add_argument("action", choices=actions)
    parser.add_argument("reviewer", choices=reviewers)
    parser.add_argument("round", choices=ROUNDS)
    parser.add_argument("cases", nargs="*", help="case numbers, or none for the whole round")
    parser.add_argument("--wait", action="store_true", help="with save: wait for each window to end")
    args = parser.parse_args()
    config = reviewers[args.reviewer]
    if unknown := set(args.cases) - set(ROUNDS[args.round]):
        parser.error(f"not in the {args.round} round: {', '.join(sorted(unknown))}")
    if args.action == "retry" and not args.cases:
        parser.error("name the cases to retry")
    if not config["repos"][args.round]:
        parser.error(f"{args.reviewer} has no repository for the {args.round} round yet")
    if args.action in ("open", "retry"):
        require_frozen()
    for case in args.cases or ROUNDS[args.round]:
        actions[args.action](args, config, case)


if __name__ == "__main__":
    main()
