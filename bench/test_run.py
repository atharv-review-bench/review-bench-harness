"""Tests for run.py with a fake GitHub. Run: python3 -m unittest discover bench"""

import contextlib
import io
import json
import tempfile
import unittest
from argparse import Namespace
from datetime import timedelta
from pathlib import Path
from unittest import mock

import run

CONFIG = json.loads((run.ROOT / "bench/reviewers.json").read_text())["proofline"]
BOT = {"login": "prooflinedev[bot]"}


def stamp(minutes):
    """A GitHub timestamp, in minutes after the PR was opened two hours ago."""
    return (OPENED + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


OPENED = run.now().replace(microsecond=0) - timedelta(hours=2)


def check(title, minutes):
    return {"id": 9, "app": {"slug": "prooflinedev"}, "completed_at": stamp(minutes) if minutes else None,
            "output": {"title": title, "summary": None, "text": None, "annotations_count": 0}}


def comment(minutes, user=BOT, edited=None):
    return {"id": minutes, "user": user, "body": "a finding", "created_at": stamp(minutes),
            "updated_at": stamp(edited or minutes)}


class FakeGitHub:
    def __init__(self, checks=(), comments=(), opened=0):
        self.checks, self.comments, self.opened = list(checks), list(comments), opened
        self.pulls, self.posts = [], []

    def api(self, path, **fields):
        if "/commits/" in path:
            pins = json.loads((run.ROOT / "bench/pins.json").read_text())
            return {"sha": pins[path.rsplit("/", 1)[1]]}
        if fields:
            self.posts.append((path, fields))
            if path.endswith("/comments"):
                return {"created_at": stamp(70)}
            self.pulls.append({"number": 1, "html_url": "url", "created_at": stamp(self.opened),
                               "base": {"sha": "b"}, "head": {"sha": "h"}})
        return self.pulls[0]

    def api_list(self, path, key=None):
        if key == "check_runs":
            return self.checks
        if "/pulls?" in path:
            return self.pulls
        return self.comments if path.endswith("pulls/1/comments") else []


class RunTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.raw = Path(folder.name)
        self.args = Namespace(reviewer="proofline", round="code", wait=False)

    def call(self, github, *steps):
        """Run the steps on case 01 and return its stored attempts."""
        with (mock.patch.object(run, "RAW", self.raw), mock.patch.object(run, "api", github.api),
              mock.patch.object(run, "api_list", github.api_list), contextlib.redirect_stdout(io.StringIO())):
            for step in steps:
                step(self.args, CONFIG, "01")
            return run.attempts("proofline", "01", "code")

    def state(self, *checks, comments=()):
        attempt = self.call(FakeGitHub(checks, comments), run.open_case, run.save_case)[0]
        return attempt["state"], attempt["gradable"]

    def test_quiet_review_is_completed(self):
        self.assertEqual(self.state(check("Proofline review finished: no new findings", 10)), ("completed", True))

    def test_no_sign_of_finishing_is_not_a_quiet_review(self):
        self.assertEqual(self.state(check("Proofline is reviewing this change", None)), ("timed out", False))

    def test_finishing_after_the_window_is_a_timeout(self):
        self.assertEqual(self.state(check("Proofline review finished: no new findings", 11)), ("timed out", False))

    def test_incomplete_review_needs_a_finding_to_be_graded(self):
        self.assertEqual(self.state(check("Proofline review incomplete", 10)), ("incomplete", False))

    def test_incomplete_review_with_a_finding_is_graded(self):
        result = self.state(check("Proofline review incomplete: 1 finding in this run", 10), comments=[comment(9)])
        self.assertEqual(result, ("incomplete", True))

    def test_only_the_reviewers_comments_inside_the_window_count(self):
        comments = [comment(5), comment(6, edited=30), comment(7, user={"login": "someone"}), comment(11)]
        github = FakeGitHub([check("Proofline review finished: 2 findings in this run", 10)], comments)
        items = self.call(github, run.open_case, run.save_case)[0]["items"]
        self.assertEqual([(i["id"], i["edited_after_window"]) for i in items if i["kind"] == "review_comments"],
                         [(5, False), (6, True)])

    def test_open_twice_creates_one_pull_request(self):
        github = FakeGitHub()
        self.assertEqual(len(self.call(github, run.open_case, run.open_case)), 1)
        self.assertEqual(len(github.posts), 1)

    def test_open_after_a_crash_finds_the_pull_request(self):
        github = FakeGitHub()
        self.call(github, run.open_case)
        (self.raw / "proofline-01-code-1/attempt.json").unlink()
        self.assertEqual(len(self.call(github, run.open_case)), 1)
        self.assertEqual(len(github.posts), 1)

    def test_nothing_is_saved_before_the_window_ends(self):
        self.assertEqual(self.call(FakeGitHub(opened=115), run.open_case, run.save_case)[0]["state"], "waiting")

    def test_a_saved_review_is_never_overwritten(self):
        self.call(FakeGitHub([check("Proofline review finished: no new findings", 10)]), run.open_case, run.save_case)
        before = (self.raw / "proofline-01-code-1/raw.json").read_text()
        self.call(FakeGitHub([check("changed", 10)]), run.save_case)
        self.assertEqual((self.raw / "proofline-01-code-1/raw.json").read_text(), before)

    def test_a_gradable_attempt_cannot_be_retried(self):
        github = FakeGitHub([check("Proofline review finished: no new findings", 10)])
        with self.assertRaises(SystemExit):
            self.call(github, run.open_case, run.save_case, run.retry_case)

    def test_a_timed_out_attempt_can_be_retried(self):
        github = FakeGitHub()
        stored = self.call(github, run.open_case, run.save_case, run.retry_case)
        self.assertEqual([a["number"] for a in stored], [1, 2])
        self.assertEqual(github.posts[-1][1], {"body": "@prooflinedev review"})


if __name__ == "__main__":
    unittest.main()
