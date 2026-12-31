import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"
sys.path.insert(0, str(SCRIPTS))
import channels
import delivery
import studio


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.db = channels.connect(self.root)
        self.addCleanup(self.db.close)
        self.key = studio.create(self.db, self.root, "sample", "Sample")
        self.project = studio.project_dir(self.root, self.key)

    def state(self):
        return studio.snapshot(self.db, self.root, self.key)["project"]

    def check(self):
        return delivery.check(self.root, self.key, self.state()["packets"], require_policy=False)

    def packet(self, key, kind="Text", post="A useful takeaway", status="In review"):
        folder = self.project / "release" / key
        folder.mkdir()
        (folder / "platform.json").write_text(json.dumps(
            dict(platform=key, kind=kind, status=status, title="How it works")))
        (folder / "post.txt").write_text(post)
        return folder

    def test_default_plan_is_private_and_frozen(self):
        self.assertIsNone(self.state()["coverage"])
        self.assertEqual(len(delivery.plan(self.root, self.key)), 7)
        self.packet("linkedin")
        self.assertEqual(self.state()["coverage"]["drafted"], 1)
        self.assertEqual(len(self.check()), 6)
        (self.root / "destinations.json").write_text('["x"]')
        self.assertEqual(len(delivery.plan(self.root, self.key)), 7)
        with self.assertRaises(ValueError):
            delivery.plan(self.root, self.key, ["tiktok"])
        self.assertFalse(self.db.execute("SELECT * FROM jobs").fetchall())

    def test_series_overrides_desk_and_explicit_scope_wins(self):
        (self.root / "destinations.json").write_text('["x"]')
        (self.project / "brief/format.json").write_text(
            '{"overrides":{"destinations":["linkedin"]}}')
        self.assertEqual(delivery.plan(self.root, self.key)[0]["id"], "linkedin")
        studio.create(self.db, self.root, "desk", "Desk")
        self.assertEqual(delivery.plan(self.root, "desk")[0]["id"], "x")
        studio.create(self.db, self.root, "one", "One")
        self.assertEqual(delivery.plan(self.root, "one", ["youtube"])[0]["id"], "youtube")

    def test_broken_plan_keeps_dashboard_available(self):
        delivery.saved(self.root, self.key).write_text('["../bad"]')
        self.assertIn("error", self.state()["coverage"])
        for bad in ([], ["x", "x"], [{"id": "x", "kind": "Bad"}],
                    [{"id": "youtube", "aspect": "0:0"}]):
            with self.assertRaises(ValueError):
                delivery.normalize(bad)

    def test_same_copy_with_different_tags_and_holds(self):
        delivery.plan(self.root, self.key, ["linkedin", {"id": "x", "kind": "Text"}])
        self.packet("linkedin", post="A question #one")
        self.packet("x", post="A question #two", status="On hold")
        self.assertIn("x: same copy as linkedin", self.check())
        self.assertIn("x: on hold", self.check())
        self.assertEqual(self.state()["coverage"]["missing"], ["x"])

    def test_english_bilibili_has_separate_tags_and_matching_cut(self):
        delivery.plan(self.root, self.key, [{"id": "bilibili", "language": "English"}])
        folder = self.packet("bilibili", "Video")
        self.assertIn("bilibili: missing Tags.txt", self.check())
        self.assertIn("bilibili: missing Captions.srt", self.check())
        (folder / "Tags.txt").write_text("Editing, Tutorial")
        (folder / "Cover.jpg").write_bytes(b"jpg")
        (folder / "Video.mp4").write_bytes(b"mp4")
        (folder / "Captions.srt").write_text("1\n00:00:00,000 --> 00:00:02,300\nLook")
        p = self.state()["packets"][0]
        self.assertEqual(p["tags"], "Editing, Tutorial")
        self.assertNotIn("Editing", p["post"])
        v = dict(codec_type="video", width=1080, height=1920, duration="1")
        with patch.object(delivery, "probe", return_value=[v]):
            self.assertEqual(len(self.check()), 3)
            self.assertIn("bilibili: Captions.srt extends past the cut", self.check())
            self.assertIn("bilibili: missing audio stream", self.check())
            self.assertIn("bilibili: 1080x1920 expected 16:9", self.check())
        v.update(duration="3", side_data_list=[{"rotation": -90}])
        with patch.object(delivery, "probe", return_value=[v, {"codec_type": "audio"}]):
            self.assertEqual(self.check(), [])

    def test_caption_and_image_failures(self):
        delivery.plan(self.root, self.key, ["x"])
        folder = self.packet("x", "Image")
        self.assertEqual(len(self.check()), 2)
        (folder / "Alt text.txt").write_text("The switch is on.")
        (folder / "Switch.jpg").write_bytes(b"image")
        self.assertEqual(self.check(), [])
        sub = folder / "Captions.srt"
        for cue in ("", "1\n00:00:01,000 --> 00:00:00,000\nWord", "bad --> time\nWord"):
            sub.write_text(cue)
            with self.assertRaises(ValueError):
                delivery.subtitle_end(sub)

    def test_policy_review_is_private_and_checks_attribution(self):
        delivery.plan(self.root, self.key, [{"id": "x", "kind": "Text"}])
        folder = self.packet("x", post="Would you trust @sample to send it?")

        def issues():
            return delivery.check(self.root, self.key, self.state()["packets"])

        self.assertIn("x: missing private release.json policy review", issues())
        review = dict(checked="2026-12-15", source="https://example.com/rules",
                      rights="Original text", disclosure="No media", clearance="reviewed",
                      discovery="Customer support", mentions={}, credit="Credit the author",
                      tagging="none", tag_reason="Direct question to the author")
        path = folder / "release.json"
        path.write_text(json.dumps(dict(policy=review)))
        self.assertIn("x: verify @sample for this platform or credit by name", issues())
        review["mentions"]["@sample"] = "https://example.com/profile"
        path.write_text(json.dumps(dict(policy=review)))
        self.assertEqual(issues(), [])
        self.assertNotIn("Original text", self.state()["packets"][0]["post"])
        review.update(source="javascript:bad", checked="not a date", clearance="pending")
        path.write_text(json.dumps(dict(policy=review)))
        (folder / "platform.json").write_text('{"platform":"X","kind":"Text","status":"Ready"}')
        problems = issues()
        for msg in ("rights still pending", "date of the policy check", "guidance URL"):
            self.assertTrue(any(msg in x for x in problems))

    def test_series_copy_exclusions_also_apply_to_unselected_opening(self):
        delivery.plan(self.root, self.key, ["linkedin"])
        folder = self.packet("linkedin", post="A new question")
        (self.project / "brief/format.json").write_text(json.dumps(
            {"overrides":{"public_copy":{"exclude_phrases":["studio details"]}}}))
        pair = dict(field="hook", lead="A", note="Compare openings",
                    A=dict(text="A new question"), B=dict(text="Studio  details"))
        (folder / "release.json").write_text(json.dumps(dict(variants=pair)))
        self.assertTrue(any("excluded by the saved series" in msg for msg in self.check()))
        pair["B"]["text"] = "What changed?"
        (folder / "release.json").write_text(json.dumps(dict(variants=pair)))
        self.assertEqual(self.check(), [])

    def test_review_matches_public_mentions_hashtags_and_separate_tags(self):
        policy = dict(mentions={"@demo":"https://www.youtube.com/@demo"},
                      credit="Demo channel", tagging="both", tag_reason="Channel topic and common spelling")
        packet = dict(tags="demo, demonstration")
        def errors(text):
            return list(delivery.tagging_issues(packet, policy, text))
        self.assertEqual(errors("By @demo. #Editing"), [])
        self.assertTrue(errors("By @demo2 #Editing"))
        self.assertTrue(errors("By @demo #Editing #editing"))
        self.assertTrue(errors("By @demo"))
        packet["tags"] = "#Demo"
        self.assertTrue(errors("By @demo #Editing"))
        packet["tags"] = ""
        self.assertTrue(errors("By @demo #Editing"))
        policy.update(mentions={}, credit="Original reporting", tagging="none", tag_reason="Private preview")
        self.assertEqual(errors("A preview"), [])
        for key in ("mentions", "credit", "tagging", "tag_reason"):
            original = policy.pop(key)
            self.assertTrue(errors("A preview"))
            policy[key] = original

    def test_alternate_opening_must_keep_credits_and_tag_choice(self):
        folder = self.packet("x", post="By @demo #Editing\n\nMore context.")
        policy = dict(checked="2026-12-15", source="https://example.com/rules", rights="Original",
                      clearance="reviewed", disclosure="Text", discovery="Editing", credit="Author",
                      mentions={"@demo":"https://x.com/demo"}, tagging="hashtags", tag_reason="Topic")
        pair = dict(field="hook", lead="A", note="Compare the openings",
                    A=dict(text="By @demo #Editing"), B=dict(text="Who made it?"))
        (folder / "release.json").write_text(json.dumps(dict(policy=policy, variants=pair)))
        issues = list(delivery.variant_issues(self.root, self.state()["packets"][0], require_policy=True))
        self.assertTrue(any("B: missing credited profile" in s for s in issues))
        self.assertTrue(any("B: check policy.tagging" in s for s in issues))

    def test_hook_choices_keep_the_selected_lead(self):
        delivery.plan(self.root, self.key, ["linkedin"])
        folder = self.packet("linkedin", post="What changed?\n\nA real example.")
        pair = dict(field="hook", lead="A", note="Compare the promise.",
                    A=dict(text="What changed?"), B=dict(text="Who decides?"))
        def problems():
            (folder / "release.json").write_text(json.dumps(dict(variants=pair)))
            return self.check()
        self.assertEqual(problems(), [])
        pair["lead"] = "B"
        self.assertTrue(any("selected public hook" in msg for msg in problems()))
        pair["B"]["text"] = "What changed?"
        self.assertIn("linkedin: A and B need different lines", problems())
        pair["B"]["text"] = "Hook: placeholder"
        self.assertTrue(any("production labels" in msg for msg in problems()))

    def test_cover_choices_use_real_packet_files(self):
        folder = self.packet("youtube", "Video")
        (folder / "Video.mp4").write_bytes(b"film")
        def check():
            packet = self.state()["packets"][0]
            return list(delivery.variant_issues(self.root, packet, required=True))
        self.assertTrue(check())
        pair = dict(field="title", lead="A", note="Use the frame picker.",
                    A=dict(text="How it works", image="A.jpg", frame=1),
                    B=dict(text="Who decides?", image="B.jpg", frame=4))
        (folder / "release.json").write_text(json.dumps(dict(variants=pair)))
        self.assertEqual(check(), ["missing cover A", "missing cover B"])
        for name in ("A.jpg", "B.jpg"):
            (folder / name).write_bytes(b"test")
        stream = dict(codec_type="video", width=1080, height=1920, duration="3")
        with patch.object(delivery, "probe", return_value=[stream]):
            self.assertIn("identical A/B covers", check())
            self.assertIn("B frame is outside the cut", check())
            (folder / "B.jpg").write_bytes(b"different")
            stream["duration"] = "5"
            self.assertEqual(check(), [])

    def test_isolate_cover_or_copy_and_keep_plan_private(self):
        folder = self.packet("youtube", "Video")
        (folder / "variants").mkdir()
        for path, data in [("variants/A.jpg", b"original"), ("variants/B.jpg", b"new"),
                           ("Cover.jpg", b"original"), ("title.txt", b"How it works\r\n")]:
            (folder / path).write_bytes(data)
        plan = dict(hypothesis="Show the receipt", metric="Choices", denominator="All viewers",
                    window="One preview", decision="Keep A on ties")
        pair = dict(field="title", lead="A", note="Preview", compare="cover", plan=plan,
                    A=dict(text="How it works", image="variants/A.jpg", frame=1),
                    B=dict(text="How it works", image="variants/B.jpg", frame=4))
        def choose():
            (folder / "release.json").write_text(json.dumps(dict(variants=pair)))
            delivery.select_variant(self.root, self.key, "youtube", "B")

        pair["B"]["text"] = "How it works?"
        with self.assertRaisesRegex(ValueError, "same public line"):
            choose()
        pair["B"]["text"] = "How it works"
        choose()
        self.assertEqual((folder / "Cover.jpg").read_bytes(), b"new")
        self.assertEqual((folder / "title.txt").read_bytes(), b"How it works\r\n")
        delivery.select_variant(self.root, self.key, "youtube", "A")
        pair.update(compare="copy")
        pair["B"]["text"] = "Watch what changes"
        with self.assertRaisesRegex(ValueError, "same cover"):
            choose()
        pair["B"]["image"] = "variants/A.jpg"
        with self.assertRaisesRegex(ValueError, "same cover"):
            choose()
        pair["B"]["frame"] = 1
        plan["window"] = " "
        with self.assertRaisesRegex(ValueError, "plan.window"):
            choose()
        plan["window"] = "One preview"
        with patch.object(delivery, "replace_files", wraps=delivery.replace_files) as replace:
            choose()
        self.assertNotIn(folder / "Cover.jpg", replace.call_args.args[1])
        self.assertEqual((folder / "Cover.jpg").read_bytes(), b"original")
        self.assertEqual((folder / "title.txt").read_text().strip(), "Watch what changes")
        self.assertEqual(self.state()["packets"][0]["release"]["variants"]["plan"], plan)

    def test_select_cover_and_title_together_without_touching_other_files(self):
        folder = self.packet("youtube", "Video")
        other = self.packet("other")
        (folder / "variants").mkdir()
        pair = dict(field="title", lead="A", note="Show the gesture.",
                    A=dict(text="How it works", image="variants/A.jpg"),
                    B=dict(text="Who decides?", image="variants/B.jpg"))
        path = folder / "release.json"
        path.write_text(json.dumps(dict(variants=pair, surface="Shorts")))
        for name, data in [("variants/A.jpg", b"first"), ("variants/B.jpg", b"second"),
                           ("Cover.jpg", b"first"), ("Video.mp4", b"original")]:
            (folder / name).write_bytes(data)
        delivery.select_variant(self.root, self.key, "youtube", "B", pair)
        self.assertEqual((folder / "Cover.jpg").read_bytes(), b"second")
        self.assertEqual((folder / "title.txt").read_text().strip(), "Who decides?")
        self.assertEqual(studio.object_at(folder / "platform.json")["title"], "Who decides?")
        self.assertEqual(studio.object_at(path)["variants"]["suggested"], "A")
        self.assertEqual(studio.object_at(path)["surface"], "Shorts")
        self.assertEqual(studio.object_at(other / "platform.json")["title"], "How it works")
        with self.assertRaisesRegex(ValueError, "changed"):
            delivery.select_variant(self.root, self.key, "youtube", "A", pair)
        delivery.select_variant(self.root, self.key, "youtube", "A")
        self.assertEqual((folder / "Cover.jpg").read_bytes(), b"first")
        self.assertEqual((folder / "Video.mp4").read_bytes(), b"original")
        (folder / "Cover.jpg").write_bytes(b"manual change")
        with self.assertRaisesRegex(ValueError, "does not match"):
            delivery.select_variant(self.root, self.key, "youtube", "B")

    def test_failed_update_restores_draft(self):
        folder = self.packet("x")
        path = folder / "post.txt"
        before = path.read_bytes()
        original = delivery.os.replace

        def fail_last(src, dst):
            if dst.name == "release.json":
                raise PermissionError("locked")
            original(src, dst)

        with patch.object(delivery.os, "replace", side_effect=fail_last):
            with self.assertRaises(PermissionError):
                delivery.replace_files(folder, {path: b"changed", folder / "title.txt": b"new",
                                                folder / "release.json": b"{}"})
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse((folder / "title.txt").exists())

    def test_public_copy_fields_and_surfaces(self):
        p = dict(post="In this video, I show you how.\nHook: click the link below",
                 title="", platform="YouTube", kind="Video", release={"surface": "Shorts"})
        self.assertEqual(len(list(delivery.public_copy_issues(p))), 3)
        p.update(platform="Bilibili", post="Which shot would you keep? #Editing")
        self.assertEqual(list(delivery.public_copy_issues(p)), ["move topic tags to Tags.txt"])
        p.update(platform="LinkedIn", post="Which shot would you keep? https://example.com/@sample")
        self.assertEqual(list(delivery.public_copy_issues(p)), [])


if __name__ == "__main__":
    unittest.main()
