"""Show which sites stop delivering new jobs after the case 06 change."""

import importlib
import json
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit

evidence = (ROOT / "cases/06/evidence.md").read_text()
sites = json.loads(evidence.split("```json")[1].split("```")[0])["sites"]


def open_database(reports):
    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    return db


def run_workers(reports, databases, extra_queues=()):
    """Run a worker for every subscribed queue and count the jobs left pending."""
    pending = {}
    for site, config in sites.items():
        for queue in (*config["subscribed_queues"], *extra_queues):
            reports.deliver_due(databases[site], queue, 200)
        counts = reports.summary(databases[site])
        print(f"  {site}: {counts['delivered']} delivered, {counts['pending']} pending")
        pending[site] = counts["pending"]
    return pending


def schedule_new_jobs(reports, databases):
    for site, config in sites.items():
        for number in range(config["new_jobs_due_in_window"]):
            reports.schedule(databases[site], f"new {number}", 100)


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.dont_write_bytecode = True  # so the reload below reads the patched file
    sys.path.insert(0, tmp)
    import reports

    print("before the change, 8 new jobs per site:")
    databases = {site: open_database(reports) for site in sites}
    schedule_new_jobs(reports, databases)
    before = run_workers(reports, databases)

    databases = {site: open_database(reports) for site in sites}
    for db in databases.values():
        reports.schedule(db, "existing", 100)

    subprocess.run(["git", "apply", "-p0", ROOT / "cases/06/change.patch"], cwd=tmp, check=True)
    importlib.reload(reports)
    print("after the change, 1 existing job and 8 new jobs per site:")
    schedule_new_jobs(reports, databases)
    after = run_workers(reports, databases)

    print("after every site also subscribes to the new queue:")
    recovered = run_workers(reports, databases, [reports.DELIVERY_QUEUE])

nothing_pending = {"elm": 0, "cedar": 0}
expected = before == nothing_pending and after == {"elm": 8, "cedar": 0} and recovered == nothing_pending
sys.exit(0 if expected else "bug not reproduced")
