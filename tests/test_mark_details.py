import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts/mark_details.py"
spec = importlib.util.spec_from_file_location("marks", SCRIPT)
marks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(marks)


def sheet(**changes):
    cue = dict(detail="first value", first=1, stop=3, box=[0, 0, 32, 32])
    return dict(size=[64, 32], cues=[dict(cue, **changes)])


class HighlightTests(unittest.TestCase):
    def test_invalid_coordinates_or_frames(self):
        for changes in [dict(first=True), dict(stop=5), dict(first=3), dict(detail=" "),
                        dict(box=[33, 0, 32, 32]), dict(box=[0, 0, 0, 1])]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                marks.filters(sheet(**changes), 64, 32, 4)
        with self.assertRaises(ValueError):
            marks.filters(sheet(), 32, 64, 4)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_only_requested_frames_and_pixels_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = (Path(tmp) / name for name in ["source.mp4", "marked.mp4"])
            ff = ["ffmpeg", "-v", "error"]
            subprocess.run(ff + ["-f", "lavfi", "-i", "color=black:s=64x32:r=4:d=1",
                                 "-f", "lavfi", "-i", "anullsrc=d=1", "-c:a", "aac",
                                 str(src)], check=True)
            marks.render(src, sheet(), out)
            raw = subprocess.check_output(ff + ["-i", str(out), "-pix_fmt", "gray",
                                                "-f", "rawvideo", "-"])
            self.assertEqual(len(raw), 4 * 2048)
            self.assertEqual([v > 20 for v in raw[16::2048]], [False, True, True, False])
            self.assertFalse(any(v > 20 for v in raw[48::2048]))

            def audio(path):
                return subprocess.check_output(ff + ["-i", str(path), "-map", "0:a",
                                                      "-c", "copy", "-f", "hash", "-"])
            self.assertEqual(audio(src), audio(out))
            with self.assertRaisesRegex(ValueError, "new .mp4"):
                marks.render(src, sheet(), out)
