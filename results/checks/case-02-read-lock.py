"""Check a grading claim: the case 02 export keeps a read lock while it writes, so a slow
output makes a concurrent schedule command fail with "database is locked".

Run: python3 results/checks/case-02-read-lock.py
"""

import importlib
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class SlowOutput:
    """An output that stalls after the first row, like a slow pipe or network write."""

    def __init__(self):
        self.lines = 0

    def write(self, text):
        self.lines += text.count("\n")
        if self.lines == 2:  # the header and the first row
            time.sleep(3)


def try_schedule(path, reports):
    """While the export is stalled, schedule a report from a second connection."""
    time.sleep(0.5)
    db = sqlite3.connect(path, timeout=1)
    start = time.perf_counter()
    try:
        reports.schedule(db, "new report", 999)
        return f"schedule succeeded after {time.perf_counter() - start:.1f} s"
    except sqlite3.OperationalError as error:
        return f"schedule failed after {time.perf_counter() - start:.1f} s: {error}"


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(["git", "archive", "b92b35b", "reports.py", "migrations"],
                         cwd=ROOT, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.dont_write_bytecode = True
    sys.path.insert(0, tmp)
    import reports

    for label in ("before", "after"):
        if label == "after":
            subprocess.run(["git", "apply", "-p0", ROOT / "cases/02/change.patch"], cwd=tmp, check=True)
            importlib.reload(reports)
        path = f"{tmp}/{label}.sqlite"
        db = sqlite3.connect(path)
        reports.migrate(db)
        for n in range(2000):
            reports.schedule(db, f"report {n}", n)
        result = []
        worker = threading.Thread(target=lambda: result.append(try_schedule(path, reports)))
        worker.start()
        reports.write_export(db, SlowOutput())
        worker.join()
        print(f"{label} the change: {result[0]}")
