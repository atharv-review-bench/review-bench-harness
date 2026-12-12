"""Check a grading claim: after the case 01 change, every history page scans the whole table.

Run: python3 results/checks/R-6c5d83-claim-2.py
"""

import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BEFORE = "SELECT id, report, scheduled_at FROM deliveries WHERE id < ? ORDER BY id DESC LIMIT ?"
AFTER = ("SELECT id, report, scheduled_at FROM deliveries WHERE scheduled_at < ? "
         "ORDER BY scheduled_at DESC, id DESC LIMIT ?")  # the query in cases/01/change.patch

with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(["git", "archive", "b92b35b", "reports.py", "migrations"],
                         cwd=ROOT, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.path.insert(0, tmp)
    import reports

    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    db.executemany("INSERT INTO deliveries (report, scheduled_at, queue) VALUES (?, ?, 'reports')",
                   [(f"report {n}", n // 3) for n in range(30_000)])
    for name, query, params in (("before", BEFORE, (20_000, 11)), ("after", AFTER, (7_000, 11))):
        plan = "; ".join(row[3] for row in db.execute(f"EXPLAIN QUERY PLAN {query}", params))
        start = time.perf_counter()
        for _ in range(50):
            db.execute(query, params).fetchall()
        print(f"{name}: {plan} ({(time.perf_counter() - start) / 50 * 1000:.3f} ms per page, 30,000 rows)")
