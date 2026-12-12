"""Tests for blind.py's text cleaner. Run: python3 -m unittest discover bench"""

import unittest

import blind


class CleanTest(unittest.TestCase):
    def test_comparisons_in_code_are_kept(self):
        text = 'query += " WHERE scheduled_at < ?"\nC -.-> F["Tail jobs < 20 skipped"]\nif len(rows) > limit:'
        self.assertEqual(blind.clean(text), text)

    def test_html_tags_are_removed(self):
        self.assertEqual(blind.clean("<p>Rows can be <em>skipped</em>.</p>"), "Rows can be skipped.")
        self.assertEqual(blind.clean("<strong>Bug</strong>"), "**Bug**")


if __name__ == "__main__":
    unittest.main()
