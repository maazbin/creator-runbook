from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"))
import review_joins


class JoinReviewTests(unittest.TestCase):
    def test_context_stays_in_sync_and_in_bounds(self):
        self.assertEqual(review_joins.windows([9, 1, 1, 5], 2, 10), [(0, 3), (3, 7), (7, 10)])
        for t in [0, 10, float("nan"), -1]:
            with self.assertRaises(ValueError):
                review_joins.windows([t], 2, 10)
        with self.assertRaises(ValueError):
            review_joins.windows([1], float("inf"), 10)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Needs FFmpeg")
    def test_render_preserves_audio_and_master(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            source = root / "projects/sample/production/master.mp4"
            source.parent.mkdir(parents=True)
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=96x160:d=2",
                            "-f", "lavfi", "-i", "sine=d=2", "-c:v", "libx264", "-c:a", "aac",
                            str(source)], check=True)
            original = source.read_bytes()
            out = review_joins.render(root, "sample", [1], 0.5)
            clip, = out.glob("*.mp4")
            streams = review_joins.delivery.probe(clip)
            self.assertEqual([s["codec_type"] for s in streams], ["video", "audio"])
            for stream in streams:
                self.assertAlmostEqual(float(stream["duration"]), 1, delta=0.06)
            self.assertEqual(source.read_bytes(), original)
