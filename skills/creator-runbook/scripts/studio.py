"""Local production projects shared by the dashboard and channel queue."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

STAGES = ("Brief", "Research", "Script", "Production", "Review", "Delivery")
FOLDERS = ("brief", "research", "script", "production", "review", "release")
KINDS = ("Text", "Video", "Carousel", "Image", "Document")
STATES = ("Draft", "In review", "Ready", "On hold", "Published")
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,62}\Z")
MEDIA = {
    ".mp4",
    ".webm",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".pdf",
    ".srt",
    ".txt",
    ".md",
    ".wav",
    ".mp3",
}


def init(db, root):
    for folder in ("assets", "deliveries", "projects"):
        (root / folder).mkdir(exist_ok=True)
    db.executescript("""
      CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY, title TEXT NOT NULL, summary TEXT NOT NULL, stage TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS project_jobs(job INTEGER PRIMARY KEY, project TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, project TEXT NOT NULL, destination TEXT NOT NULL,
        kind TEXT NOT NULL, note TEXT NOT NULL, created TEXT NOT NULL);
      CREATE INDEX IF NOT EXISTS reviews_by_project ON reviews(project,id);
    """)


def field(value, limit, optional=False):
    if (
        not isinstance(value, str)
        or len(value) > limit
        or (not optional and not value.strip())
    ):
        raise ValueError("Enter valid text within the field's length limit.")
    return value.strip()


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:55].rstrip("-")


def check_id(key):
    if (
        not isinstance(key, str)
        or not ID.fullmatch(key)
        or key.split("-")[0]
        in {
            "con",
            "aux",
            "prn",
            "nul",
            *(f"com{i}" for i in range(1, 10)),
            *(f"lpt{i}" for i in range(1, 10)),
        }
    ):
        raise ValueError("Use a short lowercase ID with letters, numbers or hyphens.")
    return key


def inside(root, candidate):
    root = root.resolve()
    path = candidate.resolve()
    if not path.is_relative_to(root):
        raise ValueError("File is outside the local workspace.")
    return path


def project_dir(root, key):
    return inside(root, root / "projects" / check_id(key))


def require(db, key):
    r = db.execute("SELECT * FROM projects WHERE id=?", (check_id(key),)).fetchone()
    if r is None:
        raise ValueError("Unknown project.")
    return dict(r)


def create(db, root, key, title, summary="", stage="Brief"):
    key = check_id(key)
    title = field(title, 140)
    summary = field(summary, 1100, True)
    if stage not in STAGES:
        raise ValueError("Unknown stage.")
    if db.execute("SELECT 1 FROM projects WHERE id=?", (key,)).fetchone():
        raise ValueError("This project ID already exists.")
    folder = project_dir(root, key)
    for part in FOLDERS:
        inside(root, folder / part).mkdir(parents=True, exist_ok=True)
    db.execute("INSERT INTO projects VALUES(?,?,?,?)", (key, title, summary, stage))
    return key


def bind(db, key, job):
    require(db, key)
    if not db.execute("SELECT 1 FROM jobs WHERE id=?", (job,)).fetchone():
        raise ValueError("Unknown queue job.")
    db.execute(
        "INSERT OR IGNORE INTO project_jobs(job,project) VALUES(?,?)", (job, key)
    )
    if (
        db.execute("SELECT project FROM project_jobs WHERE job=?", (job,)).fetchone()[0]
        != key
    ):
        raise ValueError("This queue job belongs to another project.")


def reviews(db, project, limit=-1):
    return [
        dict(r)
        for r in db.execute(
            "SELECT id,destination,kind,note,created FROM reviews WHERE project=? ORDER BY id DESC LIMIT ?",
            (project, limit),
        )
    ]


def add_review(db, project, destination, kind, note):
    require(db, project)
    if kind not in ("Went well", "Improve", "Next experiment"):
        raise ValueError("Unknown feedback type.")
    db.execute(
        "INSERT INTO reviews(project,destination,kind,note,created) VALUES(?,?,?,?,?)",
        (
            project,
            field(destination, 120, True),
            kind,
            field(note, 2400),
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
        ),
    )


def object_at(path):
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data if isinstance(data, dict) else {}
    except (ValueError, UnicodeError):
        return {}


def read_copy(root, path):
    path = inside(root, path)
    if not path.is_file():
        return ""
    with path.open(encoding="utf-8-sig", errors="replace") as f:
        return f.read(32000)


def files(root, directory):
    if not directory.is_dir():
        return []
    items = []
    for f in sorted(directory.rglob("*")):
        if (
            not f.resolve().is_relative_to(root.resolve())
            or not f.is_file()
            or f.suffix.lower() not in MEDIA
        ):
            continue
        rel = f.relative_to(root).as_posix()
        items.append(
            dict(
                name=f.name,
                relative=f.relative_to(directory).as_posix(),
                url="/files/" + quote(rel, safe="/"),
                bytes=f.stat().st_size,
            )
        )
    return items


def packet(root, folder, key, platform, kind, status, title="", channel=""):
    assets = files(root, folder)
    return dict(
        id=key,
        platform=platform,
        channel=channel,
        kind=kind,
        status=status,
        title=read_copy(root, folder / "title.txt").strip() or title,
        post=read_copy(root, folder / "post.txt"),
        files=assets,
        release=object_at(inside(root, folder / "release.json")),
    )


def snapshot(db, root, project=None):
    projects = [
        dict(r) for r in db.execute("SELECT * FROM projects ORDER BY rowid DESC")
    ]
    jobs = [
        dict(r)
        for r in db.execute("""SELECT j.id,j.channel,j.request_id,j.status,j.title,j.issue,p.project
        FROM jobs j LEFT JOIN project_jobs p ON j.id=p.job ORDER BY j.id DESC""")
    ]
    base = dict(
        projects=projects, stages=STAGES, jobs=jobs, desk=str(root), project=None
    )
    if not projects:
        return base
    item = require(db, project or projects[0]["id"])
    folder = project_dir(root, item["id"])
    packs = []
    for f in sorted((folder / "release").glob("*")):
        if not f.is_dir() or not f.resolve().is_relative_to(root.resolve()):
            continue
        meta = object_at(inside(root, f / "platform.json"))
        packs.append(
            packet(
                root,
                f,
                f.name,
                meta.get("platform", f.name),
                meta.get("kind", "Text"),
                meta.get("status", "Draft"),
                meta.get("title", ""),
            )
        )
    for r in db.execute(
        """SELECT j.* FROM jobs j JOIN project_jobs p ON j.id=p.job
                           WHERE p.project=? AND j.status='ready' ORDER BY j.id""",
        (item["id"],),
    ):
        d = Path(r["path"] or "")
        if (
            not d.is_absolute()
            or not d.resolve().is_relative_to((root / "deliveries").resolve())
            or not d.is_dir()
        ):
            continue
        cfg = json.loads(r["profile"])
        data = object_at(inside(root, d / "episode.json"))
        packs.append(
            packet(
                root,
                d,
                f"job-{r['id']}",
                cfg["platform"],
                str(data.get("kind", "video")).title(),
                "Ready",
                r["title"],
                r["channel"],
            )
        )
    tree = {
        stage: files(root, inside(root, folder / part))
        for stage, part in zip(STAGES, FOLDERS)
    }
    prod = tree["Production"]

    def media(preferred, extensions):
        return next(
            (x["url"] for x in prod if x["name"].lower() == preferred),
            next(
                (
                    x["url"]
                    for x in prod
                    if Path(x["name"]).suffix.lower() in extensions
                ),
                None,
            ),
        )

    base["project"] = dict(
        **item,
        packets=packs,
        tree=tree,
        reviews=reviews(db, item["id"]),
        directory=str(folder),
        cover=media("cover.jpg", {".jpg", ".webp", ".png"}),
        preview=media("master.mp4", {".mp4", ".webm"}),
    )
    return base
