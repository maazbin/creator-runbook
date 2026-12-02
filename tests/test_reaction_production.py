import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"
sys.path.insert(0, str(SCRIPTS))
import check_reaction
import mix_music
import record_take


class ReactionProductionTest(unittest.TestCase):
    def test_directed_copy_preserves_spoken_text_and_direction(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "beats.json"
            source.write_text(json.dumps([{"text": "Why?", "rate": "+4%", "pitch": "+2Hz"},
                                          {"text": "Here's why.", "pause_after": .15}]))
            beats = record_take.beats_from(source, "+0%", "+0Hz")
            self.assertEqual(beats, [("Why?", "+4%", "+2Hz", 0),
                                     ("Here's why.", "+0%", "+0Hz", .15)])
            source.write_text('[{"text":"Why?", "pitch":"skeptical"}]')
            with self.assertRaisesRegex(ValueError, "signed pitch"):
                record_take.beats_from(source, "+0%", "+0Hz")

    def test_silent_opt_out_respects_a_scored_brief(self):
        plan = {"music": {"omit": "dry interview"}}
        _, errors = check_reaction.inspect(plan, Path("."), require_music=True)
        self.assertTrue(any("requires a score" in message for message in errors))
        _, errors = check_reaction.inspect(plan, Path("."))
        self.assertFalse(any("music" in message for message in errors))

    @unittest.skipUnless(shutil.which("ffmpeg"), "requires FFmpeg")
    def test_mixed_export_and_missing_media(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rng = np.random.default_rng(12)
            texture = rng.integers(0, 255, (24, 32), dtype="uint8")
            Image.fromarray(texture).resize((320, 240)).save(root / "source.png")
            # An actual short spoken fixture exercises the score detector under speech.
            voice = SCRIPTS.parents[2] / "examples/earthrise/take.mp3"
            mix_music.mix(voice, mix_music.BUNDLED, root / "mix.wav", 5, -17)
            def export(path, audio):
                subprocess.run(["ffmpeg", "-v", "error", "-loop", "1", "-i", str(root / "source.png"),
                                "-i", str(audio), "-t", "5", "-c:v", "libx264", "-pix_fmt",
                                "yuv420p", "-c:a", "aac", str(path)], check=True)
            export(root / "film.mp4", root / "mix.wav")
            plan = {"pictures": [{"file": "source.png", "source": "test pattern",
                                  "detail": "distinct texture", "at": 1}],
                    "voice": {"file": str(voice), "offset": 1, "at": 1},
                    "music": {"file": str(mix_music.BUNDLED), "offset": 1, "at": 1}}
            _, errors = check_reaction.inspect(plan, root, root / "film.mp4")
            self.assertEqual(errors, [])
            export(root / "dry.mp4", voice)
            _, errors = check_reaction.inspect(plan, root, root / "dry.mp4")
            self.assertTrue(any("music" in error for error in errors))
            Image.fromarray(255-texture).resize((320, 240)).save(root / "wrong.png")
            plan["pictures"][0]["file"] = "wrong.png"
            _, errors = check_reaction.inspect(plan, root, root / "film.mp4")
            self.assertTrue(any("picture mismatch" in error for error in errors))
