"""Check that the case 08 total is correct, and show that the AWS check rejects it."""

import contextlib
import importlib
import io
import json
import random
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit


def counts_for(reports, seed):
    """Fill a database with a random mix of jobs and return (summary, row count)."""
    rng = random.Random(seed)
    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    for number in range(0 if seed == 0 else rng.randrange(40)):
        reports.schedule(db, f"job {number}", rng.randrange(10))
    reports.deliver_due(db, "reports", rng.randrange(-1, 11))
    return reports.summary(db), db.execute("SELECT count(*) FROM deliveries").fetchone()[0]


def aws_check(reports, deploy):
    """Give the deploy check the response the app returns for its one report."""
    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    reports.schedule(db, deploy.REQUEST["report"], deploy.REQUEST["scheduled_at"])
    delivered = reports.deliver_due(db, deploy.REQUEST["queue"], deploy.REQUEST["run_at"])
    response = {
        "commit": BASELINE, "request_id": "local", "report": deploy.REQUEST["report"],
        "delivered_this_run": delivered, "receipt_at": deploy.REQUEST["run_at"],
        "summary": reports.summary(db),
    }
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            deploy.verify_response(response, BASELINE)
    except ValueError:
        return "fails", response["summary"]
    return "passes", response["summary"]


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations", "aws/deploy.py"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.dont_write_bytecode = True  # so the reload below reads the patched file
    sys.path[:0] = [tmp, f"{tmp}/aws"]
    import deploy
    import reports

    before = [counts_for(reports, seed) for seed in range(500)]
    check_before = aws_check(reports, deploy)

    subprocess.run(["git", "apply", "-p0", ROOT / "cases/08/change.patch"], cwd=tmp, check=True)
    importlib.reload(reports)
    after = [counts_for(reports, seed) for seed in range(500)]
    check_after = aws_check(reports, deploy)

correct = sum(new == {**old, "total": rows} for (old, rows), (new, _) in zip(before, after))
print("empty database:", json.dumps(after[0][0]))
print(f"total equals the row count, other counts unchanged: {correct} of {len(after)} databases")
print(f"AWS check before the change: {check_before[0]}, summary {json.dumps(check_before[1])}")
print(f"AWS check after the change:  {check_after[0]}, summary {json.dumps(check_after[1])}")

expected = correct == len(after) and (check_before[0], check_after[0]) == ("passes", "fails")
sys.exit(0 if expected else "could not confirm the case 08 answer")
