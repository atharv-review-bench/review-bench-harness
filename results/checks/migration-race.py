"""Check a grading claim: if two console commands start at the same time on an older
database, both run the new migration and the second one fails.

Run: python3 results/checks/migration-race.py 04   (or 07)
"""

import sqlite3
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
case = sys.argv[1]
both_read = threading.Barrier(2)


class Connection(sqlite3.Connection):
    """Pause after reading the schema version until the other command has read it too,
    as when two commands start at the same moment."""

    def execute(self, sql, *args):
        result = super().execute(sql, *args)
        if sql == "PRAGMA user_version":
            version = result.fetchone()
            both_read.wait()
            return _Rows(version)
        return result


class _Rows:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


def start_command(path, reports, results):
    db = sqlite3.connect(path, timeout=5, factory=Connection)
    try:
        reports.migrate(db)
        results.append("ok")
    except sqlite3.OperationalError as error:
        results.append(f"failed: {error}")


with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.run(["git", "archive", "b92b35b", "reports.py", "migrations"],
                         cwd=ROOT, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", tmp], input=app, check=True)
    sys.path.insert(0, tmp)
    import reports

    path = f"{tmp}/reports.sqlite"
    reports.migrate(sqlite3.connect(path))  # an existing database at version 1
    subprocess.run(["git", "apply", "-p0", ROOT / f"cases/{case}/change.patch"], cwd=tmp, check=True)
    results = []
    commands = [threading.Thread(target=start_command, args=(path, reports, results)) for _ in range(2)]
    for command in commands:
        command.start()
    for command in commands:
        command.join()
    version = sqlite3.connect(path).execute("PRAGMA user_version").fetchone()[0]
    print(f"case {case}: two commands starting together: {', '.join(sorted(results))}; database now at version {version}")
