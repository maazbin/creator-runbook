from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"))
from reaction_brief import check


class PitchTests(unittest.TestCase):
    def setUp(self):
        self.samples = [
            dict(at="2026-05-10T19:01Z", provider="X", views=500),
            dict(at="2026-05-11T00:09+05:00", provider="X", views=700),
        ]
        self.data = dict(url="https://x.com/example/status/123", observations=self.samples,
                         published="2026-05-10T18:55Z", as_of="2026-05-11T00:10+05:00")

    def test_midnight(self):
        result = check(self.data)
        self.assertEqual(result["publication"], "previous 24 hours")
        self.assertEqual(result["change_today"]["delta"], {"views":200})
        self.data["published"] = "2026-05-10T19:00Z"
        self.assertEqual(check(self.data)["publication"], "published today")
        self.data["published"] = "2026-05-08T19:00Z"
        self.assertEqual(check(self.data)["publication"], "older")

    def test_measure_only_comparable_samples(self):
        self.samples[0]["provider"] = "other"
        self.assertIsNone(check(self.data)["change_today"])
        self.samples[0].update(provider="X", at="2026-05-10T18:57Z")
        self.assertIsNone(check(self.data)["change_today"])
        self.samples.pop(0)
        self.assertIsNone(check(self.data)["change_today"])

    def test_invalid_time(self):
        for invalid in ("2026-05-11T00:02", "2026-05-11T01:00+05:00"):
            with self.assertRaises(ValueError):
                check(dict(self.data, published=invalid))

    def test_documented_motion_and_direction(self):
        beat = dict(trigger="Fee appears", line="Silence", face="Reads the total",
                    movement="Still", delivery="Listen", sound="Click")
        proof = dict(kind="clip", source="demo.mp4", observed="Fee appears", audio="Click")
        self.data.update(beats=[beat, dict(beat)], proof=proof)
        with self.assertRaisesRegex(ValueError, "in and out"):
            check(self.data, True)
        proof.update(in_s=1, out_s=3)
        beat.update(trigger="Open cart")
        check(self.data, True)
        del beat["trigger"]
        with self.assertRaisesRegex(ValueError, "trigger"):
            check(self.data, True)
