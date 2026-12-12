"""Tests for run.py with a fake GitHub. Run: python3 -m unittest discover bench"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from argparse import Namespace
from datetime import timedelta
from pathlib import Path
from unittest import mock

import run

CONFIG = json.loads((run.ROOT / "bench/reviewers.json").read_text())["proofline"]
PINS = json.loads((run.ROOT / "bench/pins.json").read_text())
BOT = {"login": "prooflinedev[bot]"}
ME = {"login": "me"}


def stamp(minutes):
    """A GitHub timestamp, in minutes after the PR was opened two hours ago."""
    return (OPENED + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


OPENED = run.now().replace(microsecond=0) - timedelta(hours=2)


def check(title, minutes, conclusion="success", started=0):
    return {"id": 9, "app": {"slug": "prooflinedev"}, "started_at": stamp(started),
            "completed_at": stamp(minutes) if minutes else None, "conclusion": conclusion if minutes else None,
            "output": {"title": title, "summary": None, "text": None, "annotations_count": 0}}


def note(minutes, body, edited=None):
    """A comment by the reviewer on the PR itself, not on a line."""
    return comment(minutes, edited=edited) | {"body": body}


def pull(state="open", base="pilot/base", shas=(PINS["base"], PINS["01"]), number=1):
    return {"number": number, "html_url": f"url/{number}", "created_at": stamp(0), "state": state,
            "base": {"ref": base, "sha": shas[0]}, "head": {"ref": "pilot/01", "sha": shas[1]}}


def comment(minutes, user=BOT, edited=None):
    return {"id": minutes, "user": user, "body": "a finding", "created_at": stamp(minutes),
            "updated_at": stamp(edited or minutes)}


class FakeGitHub:
    def __init__(self, checks=(), comments=(), opened=0, pulls=(), notes=()):
        self.checks, self.comments, self.opened = list(checks), list(comments), opened
        self.pulls, self.posts, self.requests, self.notes = list(pulls), [], [], list(notes)

    def api(self, path, **fields):
        if path == "user":
            return ME
        if "/commits/" in path:
            return {"sha": PINS[path.rsplit("/", 1)[1]]}
        if fields:
            self.posts.append((path, fields))
            if path.endswith("/comments"):
                self.requests.append({"user": ME, "body": fields["body"], "created_at": stamp(70)})
                return self.requests[-1]
            self.pulls.append(pull() | {"created_at": stamp(self.opened)})
        return self.pulls[-1]

    def api_list(self, path, key=None):
        if key == "check_runs":
            return self.checks
        if "/pulls?" in path:
            return self.pulls
        if path.endswith("issues/1/comments"):
            return self.requests + self.notes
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

    def state(self, *checks, comments=(), notes=(), config=CONFIG):
        folder = tempfile.TemporaryDirectory()  # a fresh store, so one test can judge several reviews
        self.addCleanup(folder.cleanup)
        self.raw = Path(folder.name)
        with mock.patch.object(sys.modules[__name__], "CONFIG", config):
            attempt = self.call(FakeGitHub(checks, comments, notes=notes), run.open_case, run.save_case)[0]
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

    # Changes made after Proofline reviewed the harness (PR #2).

    def test_a_failed_check_with_no_findings_is_an_error(self):
        self.assertEqual(self.state(check("Proofline review finished", 10, "failure")), ("error", False))
        self.assertEqual(self.state(check("Proofline review finished", 10, "cancelled")), ("error", False))

    def test_a_failed_check_with_findings_is_graded_as_incomplete(self):
        result = self.state(check("Proofline review finished", 10, "failure"), comments=[comment(9)])
        self.assertEqual(result, ("incomplete", True))

    def test_retry_after_a_crash_does_not_ask_twice(self):
        github = FakeGitHub()
        self.call(github, run.open_case, run.save_case, run.retry_case)
        (self.raw / "proofline-01-code-2/attempt.json").unlink()
        self.assertEqual([a["number"] for a in self.call(github, run.retry_case)], [1, 2])
        self.assertEqual(len(github.requests), 1)

    def test_a_check_started_before_the_retry_does_not_finish_it(self):
        github = FakeGitHub()
        self.call(github, run.open_case, run.save_case, run.retry_case)
        github.checks = [check("Proofline review finished: no new findings", 75, started=5)]
        self.assertEqual(self.call(github, run.save_case)[-1]["state"], "timed out")
        github.checks = [check("Proofline review finished: no new findings", 75, started=71)]
        (self.raw / "proofline-01-code-2/attempt.json").write_text(
            (self.raw / "proofline-01-code-2/attempt.json").read_text().replace('"timed out"', '"waiting"'))
        self.assertEqual(self.call(github, run.save_case)[-1]["state"], "completed")

    def test_retry_refuses_commits_that_moved(self):
        github = FakeGitHub()
        self.call(github, run.open_case, run.save_case)
        github.pulls[-1]["head"]["sha"] = "0" * 40
        with self.assertRaises(SystemExit):
            self.call(github, run.retry_case)
        self.assertEqual(github.requests, [])

    def test_open_reuses_only_the_same_open_pull_request(self):
        github = FakeGitHub(pulls=[pull()])
        self.assertEqual(len(self.call(github, run.open_case)), 1)
        self.assertEqual(github.posts, [])

    def test_open_stops_at_any_other_pull_request_for_the_case(self):
        for other in (pull(state="closed"), pull(base="main"), pull(shas=("1" * 40, PINS["01"]))):
            github = FakeGitHub(pulls=[other])
            with self.assertRaises(SystemExit):
                self.call(github, run.open_case)
            self.assertEqual(github.posts, [])


    # Changes made after Proofline's second review of the harness (PR #2).

    def test_a_pull_request_whose_commits_moved_is_not_graded(self):
        github = FakeGitHub([check("Proofline review finished: no new findings", 10)])
        self.call(github, run.open_case)
        github.pulls[-1]["head"]["sha"] = "0" * 40
        attempt = self.call(github, run.save_case)[0]
        self.assertEqual((attempt["state"], attempt["gradable"]), ("completed", False))

    def test_a_finish_marker_added_after_the_window_does_not_count(self):
        qodo = dict(CONFIG, finished_pattern="Code Review by Qodo")
        self.assertEqual(self.state(notes=[note(2, "Code Review by Qodo: 1 bug", edited=14)], config=qodo),
                         ("timed out", False))
        self.assertEqual(self.state(notes=[note(2, "Code Review by Qodo: 1 bug")], config=qodo), ("completed", True))

    def test_an_incomplete_review_with_a_finding_in_a_summary_is_graded(self):
        result = self.state(check("Proofline review incomplete", 10), notes=[note(9, "Rows can be skipped")])
        self.assertEqual(result, ("incomplete", True))

    def test_an_error_after_findings_is_graded_as_incomplete(self):
        stopped = check("Proofline review stopped", 10)
        self.assertEqual(self.state(stopped, comments=[comment(9)]), ("incomplete", True))
        self.assertEqual(self.state(stopped, notes=[note(9, "Proofline review stopped: timeout")]), ("error", False))

    def test_retry_refuses_a_changed_repository(self):
        github = FakeGitHub()
        self.call(github, run.open_case, run.save_case)
        with mock.patch.dict(CONFIG["repos"], {"code": "elsewhere/run"}), self.assertRaises(SystemExit):
            self.call(github, run.retry_case)
        self.assertEqual(github.requests, [])


if __name__ == "__main__":
    unittest.main()
