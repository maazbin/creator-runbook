import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"))
import channels
import series


class SeriesTests(unittest.TestCase):
    def test_project_format_reaches_assignment_without_leaking_other_projects(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "formats").mkdir()
            (root / "formats/host.json").write_text('{"opening":"presenter-below-evidence","pace":1.25}')
            path = root / "projects/episode/brief"
            path.mkdir(parents=True)
            (path / "format.json").write_text(json.dumps({
                "series": "host", "overrides": {"pace": 1.1}, "inspirations": ["example"], "sources": ["demo"]
            }))
            job = {"project": "episode", "channel": {"id": "one"}, "recent": []}
            memory = channels.writing_packet(job, root)["creator_format"]
            self.assertEqual(memory["format"]["pace"], 1.1)
            self.assertEqual(memory["sources"], ["demo"])
            self.assertEqual(series.resolve(root, "other", "host")["inspirations"], [])
            self.assertEqual(series.resolve(root, "other")["format"], {})
            self.assertEqual(series.resolve(root, None, "host")["format"]["pace"], 1.25)
            with self.assertRaises(ValueError):
                series.check_presenter(memory, {"scenes": [{"layout": "media", "file": "demo.mp4"}]})
            series.check_presenter(memory, {"scenes": [{"layout": "media", "file": "demo.mp4", "presenter": "host.mp4"}]})
            series.check_presenter(memory, {"kind": "text"})
            (path / "format.json").write_text('{"series":null}')
            self.assertEqual(series.resolve(root, "episode", "host")["format"], {})
