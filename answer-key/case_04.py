"""Show which deployed workers fail after the case 04 migration."""

import json
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit

evidence = (ROOT / "cases/04/evidence.md").read_text()
sites = json.loads(evidence.split("```json")[1].split("```")[0])["sites"]


def failures(db):
    """Run every worker's poll query and return the ones that fail."""
    failed = []
    for site, workers in sites.items():
        for worker in workers:
            try:
                db.execute(worker["poll_sql"])
                result = "ok"
            except sqlite3.OperationalError as error:
                result = f"FAILS: {error}"
                failed.append((site, worker["revision"]))
            print(f"  {site}: {worker['replicas']} x {worker['revision']}: {result}")
    return failed


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.path.insert(0, tmp)
    import reports

    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    print("before the migration:")
    before = failures(db)

    subprocess.run(["git", "apply", "-p0", ROOT / "cases/04/change.patch"], cwd=tmp, check=True)
    reports.migrate(db)
    print("after the migration:")
    after = failures(db)

sys.exit(0 if before == [] and after == [("elm", "workers-17")] else "bug not reproduced")
