import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts/compare_posts.py"
spec = importlib.util.spec_from_file_location("compare_posts", SCRIPT)
posts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(posts)


def sample():
    return [dict(platform="Instagram", account="example", format="solo-reel", metric="views",
                 url=f"https://example.org/{i}", count=str(count),
                 published=f"2026-06-{10-i:02}T00:00Z", observed=f"2026-06-{10-i:02}T10:00Z")
            for i, count in enumerate([600, 100, 200, 300, 400, 9000])]


class ComparePostsTests(unittest.TestCase):
    def test_nearest_snapshot_once_and_exclude_candidate(self):
        rows = sample()
        rows.insert(1, dict(rows[3], observed="2026-06-07T09:00Z", count="1000"))
        result = posts.compare(rows + rows)
        self.assertIn("median 300 across 5", result)
        self.assertIn("2.00x", result)

    def test_insufficient_history(self):
        for change in [dict(platform="X"), dict(format="collab-reel"), dict(metric="likes"),
                       dict(account="other"), dict(count=""), dict(observed="2026-06-09T13:00Z"),
                       dict(published="2026-06-10T01:00Z", observed="2026-06-10T11:00Z")]:
            rows = sample()
            rows[1].update(change)
            with self.subTest(change=change):
                self.assertIn("4 comparable posts", posts.compare(rows))

    def test_zero_and_invalid_input(self):
        self.assertIn("Zero median", posts.compare([dict(r, count="0") for r in sample()]))
        for change in [dict(count="-1"), dict(observed="2026-06-10T00:00Z"),
                       dict(published="2026-06-10T01:00"), dict(count="")]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                posts.compare([dict(sample()[0], **change)])
