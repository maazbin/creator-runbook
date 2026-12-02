import copy
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/creator-runbook/scripts"
sys.path.insert(0, str(SCRIPTS))
import channels
import episode


def fixture(name, kind):
    return json.loads((ROOT / "examples" / name / (kind + ".json")).read_text(encoding="utf-8"))


class CreatorTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.db = channels.connect(self.root)
        self.addCleanup(self.db.close)
        self.cfg = fixture("motion-notes", "profile")
        channels.configure(self.db, self.cfg)

    def test_image_led_draft_requires_pictures_for_substantive_scenes(self):
        draft = fixture("motion-notes", "episode")
        config = {**self.cfg, "require_picture": True}
        episode.validate(draft, config)
        draft["require_picture"] = False
        for scene in draft["scenes"]:
            scene["layout"] = "statement"
            scene.pop("file", None)
        with self.assertRaisesRegex(ValueError, "actual picture"):
            episode.validate(draft, config)
        draft["scenes"][0].update(layout="media", file="opening.jpg")
        with self.assertRaisesRegex(ValueError, "supply a picture"):
            episode.validate(draft, config)
        episode.validate(draft, self.cfg)

    def test_reaction_profile_sends_directions_and_blocks_unverified_delivery(self):
        cfg = {**self.cfg, "require_reaction_proof": True, "require_music": True}
        channels.configure(self.db, cfg)
        job = channels.claim(self.db, cfg["id"], "reaction")
        packet = channels.writing_packet(job, self.root)
        self.assertIn("scripts/check_reaction.py", packet["directions"])
        draft = {**fixture("motion-notes", "episode"), "require_reaction_proof": False}
        with self.assertRaisesRegex(ValueError, "proof file"):
            channels.deliver(self.db, self.root, job["job"], job["token"], draft, "ffmpeg")
        self.assertEqual(channels.own(self.db, job["job"], job["token"])["status"], "working")

    def test_parallel_claim_and_reclaim(self):
        now = datetime.now(timezone.utc)
        other = channels.connect(self.root)
        self.addCleanup(other.close)
        job = channels.claim(self.db, "motion-notes", "launch", now)
        second = channels.claim(other, "motion-notes", "launch", now)
        self.assertEqual(second["status"], "working")
        replacement = channels.claim(other, "motion-notes", "launch", now + timedelta(hours=3))
        self.assertEqual(replacement["job"], job["job"])
        self.assertNotEqual(replacement["token"], job["token"])
        with self.assertRaises(ValueError):
            channels.own(self.db, job["job"], job["token"])

    def test_profiles_and_assets_are_isolated(self):
        channels.configure(self.db, fixture("last-light", "profile"))
        for item in ["last-light/secret.png", "motion-notes/diagram.png"]:
            dest = self.root / "assets" / item
            dest.parent.mkdir(parents=True)
            dest.write_bytes(b"fixture")
        job = channels.claim(self.db, "motion-notes", "first")
        packet = channels.writing_packet(job, self.root)
        self.assertEqual(packet["available_assets"], ["diagram.png"])
        with self.assertRaises(ValueError):
            episode.asset(self.root / "assets/motion-notes", "../last-light/secret.png")
        channels.configure(self.db, {**self.cfg, "audience": "Another audience"})
        self.assertEqual(
            channels.own(self.db, job["job"], job["token"])["profile"],
            json.dumps(self.cfg, ensure_ascii=False),
        )

    def test_evidence_and_destination(self):
        draft = fixture("motion-notes", "episode")
        episode.validate(draft, self.cfg)
        for edit in ("evidence", "channel", "runtime"):
            with self.subTest(edit=edit):
                bad = copy.deepcopy(draft)
                if edit == "evidence":
                    bad["scenes"][0]["evidence"] = ["invented"]
                if edit == "channel":
                    bad["channel"] = "last-light"
                if edit == "runtime":
                    bad["scenes"][0]["seconds"] = 20
                with self.assertRaises(ValueError):
                    episode.validate(bad, self.cfg)

    def test_platform_posts_use_only_the_selected_assets(self):
        draft = fixture("distribution", "linkedin")
        cfg = {**self.cfg, "id": draft["channel"], "platform": "linkedin", "language": "en"}
        channels.configure(self.db, cfg)
        assets = self.root / "assets" / cfg["id"]
        assets.mkdir(parents=True)
        for name in ("first.png", "second.jpg", "paper.pdf"):
            (assets / name).write_bytes(name.encode())
        for kind, names in (("text", []), ("image", ["first.png"]), ("document", ["paper.pdf"]),
                            ("carousel", ["second.jpg", "first.png"])):
            with self.subTest(kind=kind):
                job = channels.claim(self.db, cfg["id"], kind)
                item = {**draft, "kind": kind, "attachments": names}
                if kind == "document":
                    item["public_title"] = "The folded proof"
                path = Path(channels.deliver(self.db, self.root, job["job"], job["token"], item,
                                             "no-video-engine-installed"))
                self.assertEqual((path / "post.txt").read_text(encoding="utf-8").strip(), draft["post"])
                self.assertEqual(json.loads((path / "release.json").read_text(encoding="utf-8")), draft["release"])
                self.assertFalse((path / "video.mp4").exists())
                self.assertEqual((path / "title.txt").exists(), kind == "document")
                for index, name in enumerate(names, 1):
                    self.assertEqual((path / f"{index:02d}-{name}").read_bytes(), name.encode())

    def test_invalid_carousel_can_be_corrected_on_same_job(self):
        draft = fixture("distribution", "linkedin")
        cfg = {**self.cfg, "id": draft["channel"], "platform": "linkedin", "language": "en"}
        channels.configure(self.db, cfg)
        job = channels.claim(self.db, cfg["id"], "proof")
        item = {**draft, "kind": "carousel", "attachments": ["good.png", "../other/image.jpg"]}
        assets = self.root / "assets" / cfg["id"]
        assets.mkdir(parents=True)
        (assets / "good.png").write_bytes(b"fixture")
        with self.assertRaisesRegex(ValueError, "out-of-channel"):
            channels.deliver(self.db, self.root, job["job"], job["token"], item, "unused")
        self.assertFalse(any((self.root / "deliveries" / cfg["id"]).iterdir()))
        channels.deliver(self.db, self.root, job["job"], job["token"], draft, "unused")

    def test_cli_delivers_and_replays_once(self):
        ff = shutil.which(os.getenv("CREATOR_FFMPEG", "ffmpeg"))
        if not ff:
            self.skipTest("needs FFmpeg")

        def run(*args, data=None):
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "channels.py"),
                    "--desk",
                    str(self.root),
                    "--ffmpeg",
                    ff,
                    *map(str, args),
                ],
                input=json.dumps(data) if data else None,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            return json.loads(result.stdout)

        cfg = {**self.cfg, "id": "test", "seconds": 1, "size": [960, 540], "fps": 30}
        run("configure", data=cfg)
        job = run("claim", "test", "one")
        draft = fixture("motion-notes", "episode")
        draft["channel"] = "test"
        draft["scenes"] = [
            {**draft["scenes"][0], "layout": "compare", "points": ["Left", "Right"], "seconds": 1}
        ]
        for key in ("file", "audio", "in"):
            draft["scenes"][0].pop(key)
        final = Path(run("finish", job["job"], job["token"], data=draft)["ready"])
        self.assertTrue((final / "video.mp4").stat().st_size > 1000)
        info = subprocess.run(
            [ff, "-hide_banner", "-i", str(final / "video.mp4")], capture_output=True, text=True
        ).stderr
        self.assertIn("960x540", info)
        self.assertIn("30 fps", info)
        self.assertIn("00:00:01,000", (final / "captions.srt").read_text(encoding="utf-8"))
        self.assertEqual(run("claim", "test", "one")["path"], str(final))
        self.assertEqual(run("claim", "test", "two")["recent"][0]["angle"], draft["angle"])
        self.assertEqual(run("claim", "motion-notes", "two")["recent"], [])


if __name__ == "__main__":
    unittest.main()
