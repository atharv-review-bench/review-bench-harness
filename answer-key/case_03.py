"""Show that the case 03 patch leaves jobs pending unless they fill a batch of 20."""

import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit
EXPECTED_PENDING = {9: 9, 20: 0, 25: 5, 40: 0}

with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    subprocess.run(["git", "apply", "-p0", ROOT / "cases/03/change.patch"], cwd=tmp, check=True)
    sys.path.insert(0, tmp)
    import reports

    pending = {}
    for count in EXPECTED_PENDING:
        db = sqlite3.connect(":memory:")
        reports.migrate(db)
        for i in range(count):
            reports.schedule(db, f"R{i}", 100)
        first = reports.deliver_due(db, "reports", 200)
        second = reports.deliver_due(db, "reports", 200)
        pending[count] = reports.summary(db)["pending"]
        print(f"due: {count}  first run: {first}  second run: {second}  still pending: {pending[count]}")

sys.exit(0 if pending == EXPECTED_PENDING else "bug not reproduced")
