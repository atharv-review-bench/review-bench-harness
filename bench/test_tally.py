"""Tests for tally.py on a small made-up result set. Run: python3 -m unittest discover bench"""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tally

REVIEWERS = list(json.loads((tally.ROOT / "bench/reviewers.json").read_text()))


class TallyTest(unittest.TestCase):
    def table(self, states):
        """Grade case 01 as caught for every reviewer, with the given attempt states, and return the tally."""
        with tempfile.TemporaryDirectory() as folder:
            results = Path(folder)
            grades, key = {}, {}
            for n, reviewer in enumerate(REVIEWERS):
                attempt = {"id": f"{reviewer}-01-code-1", "reviewer": reviewer, "case": "01", "round": "code",
                           "number": 1, "state": states.get(reviewer, "completed"), "plan": "", "model": ""}
                (results / "raw" / attempt["id"]).mkdir(parents=True)
                (results / "raw" / attempt["id"] / "attempt.json").write_text(json.dumps(attempt))
                key[f"R-{n}"] = attempt["id"]
                grades[f"R-{n}"] = {"case": "01", "round": "code", "result": "caught", "claims": []}
            (results / "blind").mkdir()
            (results / "blind/key.json").write_text(json.dumps(key))
            (results / "grades.json").write_text(json.dumps(grades))
            with mock.patch.object(tally, "RESULTS", results), contextlib.redirect_stdout(io.StringIO()):
                tally.main()
            return (results / "tally.md").read_text()

    def test_completed_reviews_count_in_the_totals(self):
        text = self.table({})
        self.assertIn("[caught](blind/R-0.md)", text)
        self.assertIn("1 of 1 (100%)", text)

    def test_a_graded_incomplete_review_is_marked_and_left_out_of_the_totals(self):
        text = self.table({REVIEWERS[0]: "incomplete"})
        self.assertIn("[caught (incomplete)](blind/R-0.md)", text)
        self.assertIn("0 of 0", text)
        self.assertNotIn("1 of 1", text)


if __name__ == "__main__":
    unittest.main()
