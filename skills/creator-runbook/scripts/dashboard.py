"""Serve a Creator Runbook desk on the developer's machine."""

import argparse
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import sqlite3
import tempfile
from urllib.parse import parse_qs, unquote, urlsplit
import webbrowser

import channels
import studio

UI = Path(__file__).resolve().parents[1] / "dashboard"
WEB = {"/": "index.html", "/studio.css": "studio.css", "/studio.js": "studio.js"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_data(self, status, data, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def json(self, status, obj):
        self.send_data(
            status,
            json.dumps(obj, ensure_ascii=False).encode(),
            "application/json; charset=utf-8",
        )

    def local(self):
        return self.headers.get("Host", "") in self.server.hosts

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if not self.local():
            return self.json(403, {"error": "Use the local dashboard address."})
        url = urlsplit(self.path)
        try:
            if url.path in WEB:
                path = UI / WEB[url.path]
                return self.send_data(
                    200,
                    path.read_bytes(),
                    mimetypes.guess_type(path)[0] or "application/octet-stream",
                )
            if url.path == "/api/state":
                with closing(channels.connect(self.server.root)) as db:
                    return self.json(
                        200,
                        studio.snapshot(
                            db,
                            self.server.root,
                            parse_qs(url.query).get("project", [None])[0],
                        ),
                    )
            if url.path.startswith("/files/"):
                root = self.server.root
                path = studio.inside(root, root / unquote(url.path[7:]))
                if (
                    path.relative_to(root).parts[:1]
                    not in (("projects",), ("deliveries",))
                    or path.suffix.lower() not in studio.MEDIA
                    or not path.is_file()
                ):
                    raise FileNotFoundError
                return self.serve_file(path)
            raise FileNotFoundError
        except FileNotFoundError:
            self.json(404, {"error": "File or page not found."})
        except (ValueError, OSError) as ex:
            if not isinstance(
                ex, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)
            ):
                self.json(400, {"error": str(ex)})

    def serve_file(self, path):
        with path.open("rb") as f:
            size = os.fstat(f.fileno()).st_size
            start = 0
            stop = size - 1
            query = self.headers.get("Range")
            if query:
                match = re.fullmatch(r"bytes=(\d*)-(\d*)", query)
                if match and any(match.groups()):
                    low, high = match.groups()
                    start = int(low) if low else max(0, size - int(high))
                    stop = min(int(high), size - 1) if low and high else size - 1
                if not match or not any(match.groups()) or start > stop:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.end_headers()
                    return
            self.send_response(206 if query else 200)
            self.send_header(
                "Content-Type",
                mimetypes.guess_type(path)[0] or "application/octet-stream",
            )
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Accept-Ranges", "bytes")
            if query:
                self.send_header("Content-Range", f"bytes {start}-{stop}/{size}")
            self.send_header("Content-Length", str(max(0, stop - start + 1)))
            self.end_headers()
            if self.command == "HEAD":
                return
            f.seek(start)
            left = stop - start + 1
            while left > 0:
                block = f.read(min(262144, left))
                if not block:
                    break
                self.wfile.write(block)
                left -= len(block)

    def do_POST(self):
        if (
            not self.local()
            or self.headers.get("Origin", "") not in self.server.origins
        ):
            return self.json(403, {"error": "Open the form in the local studio."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if (
                self.headers.get_content_type() != "application/json"
                or not 0 < length <= 128000
            ):
                raise ValueError("Invalid request.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected an object.")
            with (
                closing(channels.connect(self.server.root)) as db,
                channels.transaction(db),
            ):
                root = self.server.root
                key = data.get("project", "")
                if self.path == "/api/projects":
                    title = studio.field(data.get("title"), 140)
                    key = studio.create(
                        db,
                        root,
                        key or studio.slug(title) or "project",
                        title,
                        data.get("summary", ""),
                    )
                else:
                    studio.require(db, key)
                    if self.path == "/api/stage":
                        stage = data.get("stage")
                        if stage not in studio.STAGES:
                            raise ValueError("Choose a pipeline stage.")
                        db.execute(
                            "UPDATE projects SET stage=? WHERE id=?", (stage, key)
                        )
                    elif self.path == "/api/feedback":
                        studio.add_review(
                            db,
                            key,
                            data.get("destination", ""),
                            data.get("kind"),
                            data.get("note"),
                        )
                    elif self.path == "/api/link":
                        studio.bind(db, key, int(data.get("job", 0)))
                    elif self.path == "/api/status":
                        ident = studio.check_id(data.get("id"))
                        status = data.get("status")
                        if status not in studio.STATES:
                            raise ValueError("Unknown packet status.")
                        folder = studio.inside(
                            root, studio.project_dir(root, key) / "release" / ident
                        )
                        if not folder.is_dir():
                            raise ValueError("Unknown local release packet.")
                        path = studio.inside(root, folder / "platform.json")
                        meta = studio.object_at(path)
                        meta["status"] = status
                        with tempfile.NamedTemporaryFile(
                            mode="w", dir=folder, encoding="utf8", delete=False
                        ) as f:
                            json.dump(meta, f, ensure_ascii=False)
                        os.replace(f.name, path)
                    elif self.path == "/api/packet":
                        name = studio.field(data.get("platform"), 100)
                        ident = studio.check_id(data.get("id") or studio.slug(name))
                        kind = data.get("kind")
                        status = data.get("status")
                        if kind not in studio.KINDS or status not in studio.STATES:
                            raise ValueError("Choose a format and status.")
                        body = studio.field(data.get("post", ""), 30000, True)
                        title = studio.field(data.get("title", ""), 200, True)
                        parent = studio.project_dir(root, key) / "release"
                        folder = studio.inside(root, parent / ident)
                        if folder.exists():
                            raise ValueError(
                                "This packet ID already exists. Choose another ID for another account or variant."
                            )
                        with tempfile.TemporaryDirectory(dir=parent) as tmp:
                            staged = Path(tmp) / "packet"
                            staged.mkdir()
                            (staged / "platform.json").write_text(
                                json.dumps(
                                    dict(
                                        platform=name,
                                        kind=kind,
                                        status=status,
                                        title=title,
                                    ),
                                    ensure_ascii=False,
                                ),
                                encoding="utf8",
                            )
                            (staged / "post.txt").write_text(body, encoding="utf8")
                            os.rename(staged, folder)
                    else:
                        return self.json(404, {"error": "Unknown action."})
            self.json(200, {"project": key})
        except (ValueError, TypeError, OSError, sqlite3.Error) as ex:
            self.json(400, {"error": str(ex)})


def server(root, port):
    root = root.expanduser().resolve()
    with closing(channels.connect(root)):
        pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.root = root
    srv.hosts = {f"{name}:{srv.server_port}" for name in ("127.0.0.1", "localhost")}
    srv.origins = {"http://" + name for name in srv.hosts}
    return srv


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--desk", type=Path, default=Path.home() / ".creator-runbook")
    p.add_argument("--port", type=int, default=4177)
    p.add_argument("--open", action="store_true")
    a = p.parse_args()
    with server(a.desk, a.port) as srv:
        url = f"http://127.0.0.1:{srv.server_port}/"
        print(url, flush=True)
        if a.open:
            webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
