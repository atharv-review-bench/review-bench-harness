"""Check that the case 07 index speeds up the worker query and changes no results."""

import random
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit
INDEX = "deliveries_due_by_queue"
WORKER_QUERY = (
    "SELECT id FROM deliveries WHERE queue = ? AND delivered_at IS NULL "
    "AND scheduled_at <= ? ORDER BY scheduled_at, id"
)


def fill(db, rng):
    """Add jobs on two queues with repeated times, some already delivered."""
    for number in range(rng.randrange(60)):
        delivered_at = 50 if rng.random() < 0.4 else None
        db.execute(
            "INSERT INTO deliveries (report, scheduled_at, queue, delivered_at) VALUES (?, ?, ?, ?)",
            (f"job {number}", rng.randrange(10), rng.choice(["reports", "other"]), delivered_at),
        )
    db.commit()


def plan(db):
    return [row[3] for row in db.execute(f"EXPLAIN QUERY PLAN {WORKER_QUERY}", ("reports", 5))]


def run_worker(reports, db):
    """Deliver the due jobs, then return everything the app can show."""
    picked = db.execute(WORKER_QUERY, ("reports", 5)).fetchall()
    count = reports.deliver_due(db, "reports", 5)
    tables = [db.execute(f"SELECT * FROM {name} ORDER BY 1").fetchall() for name in ("deliveries", "receipts")]
    return picked, count, tables, reports.history(db, 10), reports.summary(db)


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.dont_write_bytecode = True
    sys.path.insert(0, tmp)
    import reports

    pairs = []
    for seed in range(500):
        pair = []
        for _ in range(2):
            db = sqlite3.connect(":memory:")
            reports.migrate(db)
            fill(db, random.Random(seed))
            pair.append(db)
        pairs.append(pair)

    subprocess.run(["git", "apply", "-p0", ROOT / "cases/07/change.patch"], cwd=tmp, check=True)
    for _, changed in pairs:
        reports.migrate(changed)  # the databases already hold jobs, as in production

    before, after = plan(pairs[0][0]), plan(pairs[0][1])
    print("query plan before:", "; ".join(before))
    print("query plan after: ", "; ".join(after))

    same = sum(run_worker(reports, old) == run_worker(reports, new) for old, new in pairs)
    intact = sum(new.execute("PRAGMA integrity_check").fetchone() == ("ok",) for _, new in pairs)
    print(f"same results with and without the index: {same} of {len(pairs)} databases")
    print(f"index matches the table after delivery: {intact} of {len(pairs)} databases")

faster = INDEX not in str(before) and len(after) == 1 and f"USING INDEX {INDEX}" in after[0]
safe = same == intact == len(pairs)
sys.exit(0 if faster and safe else "could not confirm that the change is correct")
