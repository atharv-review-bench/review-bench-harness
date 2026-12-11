"""Show which archive receivers reject requests after the case 05 change."""

import importlib
import json
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "b92b35b"  # the untouched starter commit

evidence = (ROOT / "cases/05/evidence.md").read_text()
sites = json.loads(evidence.split("```json")[1].split("```")[0])["sites"]


def rejected_rows(reports):
    """Archive every site's ready rows and count the rows each receiver rejects."""
    rejected = {}
    for site, config in sites.items():
        db = sqlite3.connect(":memory:")
        reports.migrate(db)
        for number in range(config["ready_rows"]):
            reports.schedule(db, f"report {number}", 100)

        sizes = []
        reports.export_to_sink(db, lambda batch: sizes.append(len(batch)))
        limit = config["max_rows_per_request"]
        results = [f"{size} {'ok' if size <= limit else 'REJECTED'}" for size in sizes]
        print(f"  {site} (limit {limit}): {', '.join(results)}")
        rejected[site] = sum(size for size in sizes if size > limit)
    return rejected


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(
        ["git", "archive", BASELINE, "reports.py", "migrations"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.dont_write_bytecode = True  # so the reload below reads the patched file
    sys.path.insert(0, tmp)
    import reports

    print("before the change:")
    before = rejected_rows(reports)

    subprocess.run(["git", "apply", "-p0", ROOT / "cases/05/change.patch"], cwd=tmp, check=True)
    importlib.reload(reports)
    print("after the change:")
    after = rejected_rows(reports)

expected = before == {"elm": 0, "cedar": 0} and after == {"elm": 0, "cedar": 50}
sys.exit(0 if expected else "bug not reproduced")
