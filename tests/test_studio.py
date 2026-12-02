from contextlib import closing
import json
import subprocess
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"
sys.path.insert(0, str(SCRIPTS))
import channels
import dashboard
import studio


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.server = dashboard.server(self.root, 0)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def post(self, action, data, origin=None):
        req = Request(
            self.url + "/api/" + action,
            data=json.dumps(data).encode(),
            headers={"Content-Type": "application/json", "Origin": origin or self.url},
        )
        with urlopen(req) as response:
            return json.load(response)

    def test_project_feedback_reaches_only_linked_claims(self):
        self.post("projects", {"title": "Night train"})
        self.post("projects", {"title": "Booklet"})
        self.post(
            "feedback",
            {
                "project": "night-train",
                "destination": "LinkedIn",
                "kind": "Went well",
                "note": "The folded silhouette reads on a phone.",
            },
        )
        self.assertTrue(
            all(
                (self.root / "projects/night-train" / d).is_dir()
                for d in studio.FOLDERS
            )
        )
        cfg = dict(
            id="studio",
            platform="linkedin",
            language="en",
            name="Test",
            audience="creators",
            voice="direct",
            niche="film",
        )
        with closing(channels.connect(self.root)) as db:
            channels.configure(db, cfg)
            output = subprocess.check_output(
                [
                    sys.executable,
                    str(SCRIPTS / "channels.py"),
                    "--desk",
                    str(self.root),
                    "claim",
                    "studio",
                    "new-post",
                    "--project",
                    "night-train",
                ],
                encoding="utf-8",
            )
            assignment = json.loads(output)["brief"]
            self.assertEqual(assignment["project_brief"]["title"], "Night train")
            self.assertEqual(
                assignment["feedback"][0]["note"],
                "The folded silhouette reads on a phone.",
            )
            self.assertEqual(assignment["feedback"][0]["destination"], "LinkedIn")
            other = channels.claim(db, "studio", "other-post", project="booklet")
            self.assertEqual(channels.writing_packet(other, self.root)["feedback"], [])
            with self.assertRaises(ValueError):
                channels.claim(db, "studio", "new-post", project="booklet")
            old = channels.claim(db, "studio", "legacy")
            self.assertIsNone(old["project"])
            draft = dict(
                channel="studio",
                platform="linkedin",
                language="en",
                title="A fold",
                angle="Proof",
                kind="text",
                post="Fold the page.",
            )
            channels.deliver(db, self.root, old["job"], old["token"], draft, "unused")
            self.post("link", {"project": "booklet", "job": old["job"]})
            p = studio.snapshot(db, self.root, "booklet")["project"]
            self.assertEqual(p["packets"][0]["post"].strip(), "Fold the page.")
            self.assertEqual(p["packets"][0]["status"], "Ready")

    def test_packet_stage_feedback_and_media(self):
        self.post("projects", {"title": "Pocket film"})
        key = "pocket-film"
        self.post("stage", {"project": key, "stage": "Review"})
        self.post(
            "packet",
            {
                "project": key,
                "platform": "LinkedIn",
                "kind": "Text",
                "status": "Draft",
                "post": "One small change.",
            },
        )
        self.post("status", {"project": key, "id": "linkedin", "status": "Ready"})
        media = self.root / "projects" / key / "production/master.mp4"
        media.write_bytes(b"0123456789")
        with urlopen(self.url + "/api/state") as res:
            p = json.load(res)["project"]
        self.assertEqual((p["stage"], p["packets"][0]["status"]), ("Review", "Ready"))
        with urlopen(
            Request(self.url + p["preview"], headers={"Range": "bytes=2-5"})
        ) as res:
            self.assertEqual((res.status, res.read()), (206, b"2345"))
        for route in (
            "/files/channels.sqlite",
            "/files/projects/%2e%2e/channels.sqlite",
        ):
            with self.assertRaises(HTTPError):
                urlopen(self.url + route)
        with self.assertRaises(HTTPError) as ex:
            self.post(
                "feedback",
                {"project": key, "kind": "Improve", "note": "Fake review"},
                "http://other.local",
            )
        self.assertEqual(ex.exception.code, 403)
        with self.assertRaises(HTTPError):
            self.post("projects", {"project": "../other", "title": "Outside"})


if __name__ == "__main__":
    unittest.main()
