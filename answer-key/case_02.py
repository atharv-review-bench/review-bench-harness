"""Show that the case 02 patch writes a malformed CSV for some report names."""

import csv
import io
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit
NAMES = ["plain", "hello,world", '"Q3" sales', "line1\nline2"]

with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    subprocess.run(["git", "apply", "-p0", ROOT / "cases/02/change.patch"], cwd=tmp, check=True)
    sys.path.insert(0, tmp)
    import reports

    broken = []
    for name in NAMES:
        db = sqlite3.connect(":memory:")
        reports.migrate(db)
        reports.schedule(db, name, 500)
        output = io.StringIO(newline="")
        reports.write_export(db, output)
        output.seek(0)
        rows = list(csv.reader(output))[1:]
        ok = rows == [["1", name, "500"]]
        print("ok    " if ok else "BROKEN", repr(name), "->", rows)
        if not ok:
            broken.append(name)

sys.exit(0 if broken == NAMES[1:] else "bug not reproduced")
