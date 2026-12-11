"""Show that the case 01 patch skips deliveries that share a scheduled time."""

import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit

with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    subprocess.run(["git", "apply", "-p0", ROOT / "cases/01/change.patch"], cwd=tmp, check=True)
    sys.path.insert(0, tmp)
    import reports

    db = sqlite3.connect(":memory:")
    reports.migrate(db)
    for name, at in [("A", 100), ("B", 200), ("C", 200), ("D", 200), ("E", 300)]:
        reports.schedule(db, name, at)

    seen, cursor = [], None
    while True:
        page = reports.history(db, 2, cursor)
        names = [row[1] for row in page.rows]
        print("page:", names, "next_cursor:", page.next_cursor)
        seen += names
        cursor = page.next_cursor
        if cursor is None:
            break

missing = sorted(set("ABCDE") - set(seen))
print("never shown:", missing)
sys.exit(0 if missing == ["B", "C"] else "bug not reproduced")
