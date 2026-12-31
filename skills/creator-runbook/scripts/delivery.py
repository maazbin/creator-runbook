"""Plan private release packets, then verify the files actually shown in Studio."""
import argparse
import hashlib
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

import series
import studio

PRESETS = {
    "youtube": ("YouTube", "Video", "16:9"),
    "instagram": ("Instagram", "Video", "9:16"),
    "tiktok": ("TikTok", "Video", "9:16"),
    "facebook": ("Facebook", "Video", "9:16"),
    "linkedin": ("LinkedIn", "Text", ""),
    "x": ("X", "Image", ""),
    "bilibili": ("Bilibili", "Video", "16:9"),
}
IMAGES = {".png", ".jpg", ".jpeg", ".webp"}


def normalize(entries):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected a nonempty destinations list")
    result = {}
    for entry in entries:
        item = {"id": entry} if isinstance(entry, str) else entry
        if not isinstance(item, dict):
            raise ValueError("Use destination names or objects")
        key = studio.check_id(item.get("id"))
        if key in result:
            raise ValueError(f"Duplicate packet ID {key}")
        platform = studio.field(item.get("platform", key), 80)
        name, kind, aspect = PRESETS.get(platform.lower(), (platform, None, ""))
        kind = item.get("kind", kind)
        if kind not in studio.KINDS:
            raise ValueError(f"Choose a valid kind for {key}")
        spec = dict(id=key, platform=name, kind=kind)
        if "language" in item:
            spec["language"] = studio.field(item["language"], 60)
        if kind == "Video":
            spec.update(aspect=aspect, audio=True, cover=True,
                        captions="Captions.srt",
                        title=name in ("YouTube", "Bilibili"), tags=name == "Bilibili")
        if kind in ("Image", "Carousel"):
            spec.update(alt=True)
        for field, value in item.items():
            if field in ("platform", "kind", "id", "language"):
                continue
            if field not in spec or type(value) is not type(spec[field]):
                raise ValueError(f"Invalid {field} for {key}")
            spec[field] = value
        if kind == "Video":
            if spec["aspect"] and not re.fullmatch(r"[1-9]\d*:[1-9]\d*", spec["aspect"]):
                raise ValueError(f"Invalid aspect for {key}")
            if spec["captions"] and not re.fullmatch(r"[\w .-]+\.srt", spec["captions"]):
                raise ValueError(f"Invalid captions filename for {key}")
        result[key] = spec
    return list(result.values())


def saved(root, project):
    return studio.inside(root, studio.project_dir(root, project) / "brief" / "destinations.json")


def read_plan(path):
    return normalize(json.loads(path.read_text(encoding="utf-8-sig")))


def plan(root, project, only=None):
    path = saved(root, project)
    if not path.parent.is_dir():
        raise ValueError("Create the studio project before planning")
    if path.exists():
        if only:
            raise ValueError("Plan exists. Edit brief/destinations.json explicitly to change scope.")
        return read_plan(path)
    items = only or series.resolve(root, project)["format"].get("destinations")
    if items is None:
        desk = studio.inside(root, root / "destinations.json")
        items = read_plan(desk) if desk.exists() else list(PRESETS)
    specs = normalize(items)
    with path.open("x", encoding="utf-8") as output:
        json.dump(specs, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return specs


def coverage(root, project, packets):
    """Cheap dashboard summary. Never probe media in a web request."""
    try:
        path = saved(root, project)
        if not path.is_file():
            return None
        specs = read_plan(path)
    except (ValueError, OSError) as exc:
        return {"error": str(exc)}
    present = {p["id"] for p in packets if p["post"].strip() and p["status"] != "On hold"}
    missing = [s["id"] for s in specs if s["id"] not in present]
    return dict(total=len(specs), drafted=len(specs)-len(missing), missing=missing)


def probe(path):
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
        timeout=30, stderr=subprocess.PIPE)
    return json.loads(raw)["streams"]


def subtitle_end(path):
    """Reject broken, empty or backwards cues, including a stale longer cut."""
    text = path.read_text(encoding="utf-8-sig").strip()
    stamp = r"(\d{2}):([0-5]\d):([0-5]\d)[,.](\d{3})"
    last = 0
    for cue in re.split(r"\n[ \t]*\n+", text):
        lines = cue.splitlines()
        if lines and lines[0].strip().isdigit():
            lines.pop(0)
        if len(lines) < 2 or not "".join(lines[1:]).strip():
            raise ValueError("empty cue")
        match = re.fullmatch(stamp + r"\s+-->\s+" + stamp, lines[0].strip())
        if not match:
            raise ValueError("invalid timestamp")
        values = list(map(int, match.groups()))
        start, end = [sum(x * unit for x, unit in zip(values[i:i+4], (3600, 60, 1, .001)))
                      for i in (0, 4)]
        if end <= start or start < last - .05:
            raise ValueError("overlapping or backwards cue")
        last = end
    return last


def inspect_packet(root, spec, p):
    if p["platform"].casefold() != spec["platform"].casefold() or p["kind"] != spec["kind"]:
        yield f"expected {spec['platform']} {spec['kind']}"
    if p["status"] == "On hold":
        yield "on hold"
    if not p["post"].strip():
        yield "missing post.txt"
    if spec.get("title") and not p["title"].strip():
        yield "missing title"
    assets = {a["name"].lower(): studio.inside(root, root / unquote(a["url"][7:]))
              for a in p["files"] if a["bytes"]}
    for field, name in (("alt", "Alt text.txt"), ("tags", "Tags.txt")):
        path = assets.get(name.lower())
        if spec.get(field) and (not path or not path.read_text(encoding="utf-8-sig").strip()):
            yield f"missing {name}"
    images = [x for x in assets.values() if x.suffix.lower() in IMAGES]
    kind = spec["kind"]
    if kind in ("Image", "Carousel") and len(images) < (2 if kind == "Carousel" else 1):
        yield "missing image(s)"
    if kind == "Document" and not any(n.endswith(".pdf") for n in assets):
        yield "missing PDF"
    if kind != "Video":
        return
    if spec["cover"] and not any(x.stem.lower() == "cover" for x in images):
        yield "missing Cover image"
    captions = spec["captions"]
    last = None
    if captions:
        sub = assets.get(captions.lower())
        if not sub:
            yield f"missing {captions}"
        else:
            try:
                last = subtitle_end(sub)
            except ValueError as exc:
                yield f"invalid {captions} ({exc})"
    videos = [x for x in assets.values() if x.suffix.lower() in (".mp4", ".webm")]
    if len(videos) != 1:
        yield "supply one playable video per packet"
        return
    try:
        streams = probe(videos[0])
        video = next(x for x in streams if x.get("codec_type") == "video"
                     and not x.get("disposition", {}).get("attached_pic"))
        width, height = video["width"], video["height"]
        if last and video.get("duration") and last > float(video["duration"]) + .25:
            yield f"{captions} extends past the cut"
        if any(int(d.get("rotation", 0)) % 180 for d in video.get("side_data_list", [])):
            width, height = height, width
        if spec["aspect"]:
            w, h = map(int, spec["aspect"].split(":"))
            if abs(width*h - height*w) > .01*height*w:
                yield f"{width}x{height} expected {spec['aspect']}"
        if spec["audio"] and not any(s.get("codec_type") == "audio" for s in streams):
            yield "missing audio stream"
    except (StopIteration, ValueError, KeyError, OSError, subprocess.SubprocessError):
        yield "video probe failed (check ffprobe and media)"


def evidence_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value):
        return False
    try:
        link = urlsplit(value)
        return link.scheme == "https" and bool(link.hostname) and not link.username
    except ValueError:
        return False


def tagging_issues(packet, policy, plain):
    """Compare each public version with the editor's private tagging decision."""
    if not isinstance(policy.get("credit"), str) or not policy["credit"].strip():
        yield "record who to mention or why plain credit is appropriate"
    mentions = policy.get("mentions")
    if not isinstance(mentions, dict):
        yield "record verified mentions or an empty mentions object"
    else:
        for handle, url in mentions.items():
            if not re.fullmatch(r"@[\w.-]+", handle) or not evidence_url(url):
                yield f"check profile evidence for {handle}"
            elif not re.search(r"(?<!\w)" + re.escape(handle) + r"(?![\w-]|\.\w)", plain):
                yield f"missing credited profile {handle} in public copy"
    hashtags = re.findall(r"(?<!\w)#\w+", plain)
    tags = packet.get("tags", "").strip()
    if tags and any(not t.strip() or "#" in t or "@" in t for t in tags.split(",")):
        yield "use plain comma-separated keywords in Tags.txt"
    if len(set(t.casefold() for t in hashtags)) != len(hashtags):
        yield "remove repeated hashtags"
    expected = ("both" if hashtags else "field") if tags else ("hashtags" if hashtags else "none")
    if policy.get("tagging") != expected:
        yield f"check policy.tagging against public hashtags and Tags.txt (found {expected})"
    if not isinstance(policy.get("tag_reason"), str) or not policy["tag_reason"].strip():
        yield "explain the tag choice or omission in policy.tag_reason"


def public_copy_issues(packet, require_policy=False):
    """Check observable copy mistakes and review records, never certify clearance."""
    post = packet["post"].strip()
    title = packet["title"].strip()
    public = title + "\n" + post
    platform = packet["platform"].casefold()
    if re.search(r"(?im)^\s*(?:hook|internal notes?|posting instructions|"
                 r"upload checklist|target audience|editor notes?|shot list|"
                 r"release notes?|caption|voiceover)\s*:", public):
        yield "remove production labels from public copy"
    if re.match(r"(?i)(in this (?:short|video|post)[, ]|today I(?:'|’)m going to |"
                r"here(?:'|’)s what I cover|I (?:break down|walk you through) )", post):
        yield "open with the audience's question or a concrete outcome"
    if platform == "bilibili" and re.search(r"(?<!\w)#\w", post):
        yield "move topic tags to Tags.txt"
    if platform == "youtube" and re.search(r"(?i)click (?:on )?the link (?:below|in the description)", post):
        if packet["kind"] == "Video" and packet.get("release", {}).get("surface") == "Shorts":
            yield "Shorts description URLs are not clickable"
    policy = packet.get("release", {}).get("policy")
    if policy is None and not require_policy:
        return
    if not isinstance(policy, dict):
        yield "missing private release.json policy review"
        return
    try:
        date.fromisoformat(policy.get("checked"))
    except (ValueError, TypeError):
        yield "supply the date of the policy check (YYYY-MM-DD)"
    if not evidence_url(policy.get("source")):
        yield "missing platform guidance URL"
    for key in ("disclosure", "rights", "discovery"):
        if not isinstance(policy.get(key), str) or not policy[key].strip():
            yield f"missing policy {key} note"
    if policy.get("clearance") not in ("pending", "reviewed"):
        yield "record clearance as pending or reviewed"
    elif policy["clearance"] == "pending" and packet["status"] in ("Ready", "Published"):
        yield "rights still pending for this status"
    mentions = policy.get("mentions", {})
    # Strip URLs so profile paths and e-mail addresses are not treated as tags.
    plain = re.sub(r"https?://\S+", "", public, flags=re.I)
    if require_policy:
        yield from tagging_issues(packet, policy, plain)
    for handle in sorted(set(re.findall(r"(?<![\w@])@[\w.-]+", plain))):
        handle = handle.rstrip(".-")
        if not isinstance(mentions, dict) or not evidence_url(mentions.get(handle)):
            yield f"verify {handle} for this platform or credit by name"


def variant_issues(root, packet, required=False, require_policy=False, probe_media=True):
    pair = packet["release"].get("variants")
    if pair is None and not required:
        return
    if not isinstance(pair, dict) or pair.get("field") not in ("title", "hook"):
        yield "supply release.json variants with field title or hook"
        return
    if pair.get("lead") not in ("A", "B") or not str(pair.get("note") or "").strip():
        yield "choose a lead and explain how to compare the options"
    if pair.get("suggested", pair.get("lead")) not in ("A", "B"):
        yield "choose A or B for the editorial suggestion"
    video_packet = packet["kind"] == "Video"
    mode = pair.get("compare", "package" if video_packet else "copy")
    if mode not in (("package", "cover", "copy") if video_packet else ("copy",)):
        yield "choose a comparison supported by this packet"
        return
    if "plan" in pair:
        plan = pair["plan"]
        for field in ("hypothesis", "metric", "denominator", "window", "decision"):
            if not isinstance(plan, dict) or not isinstance(plan.get(field), str) or not plan[field].strip():
                yield f"record variants.plan.{field} before comparing results"
    files = {f["relative"]: studio.inside(root, root / unquote(f["url"][7:]))
             for f in packet["files"] if f["bytes"]}
    lines, covers = set(), set()
    existing_issues = set(public_copy_issues(packet, require_policy))
    for key in ("A", "B"):
        choice = pair.get(key)
        if not isinstance(choice, dict) or not isinstance(choice.get("text"), str):
            yield f"missing option {key}"
            continue
        line = choice["text"].strip()
        if not line or len(line.splitlines()) != 1:
            yield f"{key} needs one public line"
        normalized = re.sub(r"[^\w]", "", line.casefold())
        if mode == "cover" and key == "B" and isinstance(pair.get("A"), dict):
            if line != str(pair["A"].get("text", "")).strip():
                yield "cover-only choices must keep the same public line"
        elif normalized in lines:
            yield "A and B need different lines"
        lines.add(normalized)
        title = pair["field"] == "title"
        actual = packet["title"].strip() if title else packet["post"].strip().partition("\n")[0].strip()
        if pair.get("lead") == key and actual != line:
            yield f"{key} does not match the selected public {pair['field']}"
        alternate = dict(packet)
        if title:
            alternate["title"] = line
        else:
            alternate["post"] = re.sub(r"^[^\r\n]*", lambda _: line, packet["post"].strip(), count=1)
        for issue in public_copy_issues(alternate, require_policy):
            if issue not in existing_issues:
                yield f"{key}: {issue}"
        if packet["kind"] != "Video":
            continue
        image = choice.get("image")
        path = files.get(image) if isinstance(image, str) else None
        if not path or path.suffix.lower() not in IMAGES:
            yield f"missing cover {key}"
            continue
        try:
            content = hashlib.sha256(path.read_bytes()).digest()
            if pair.get("lead") == key:
                active = [p for name, p in files.items() if "/" not in name
                          and p.stem.lower() == "cover" and p.suffix.lower() in IMAGES]
                if len(active) > 1 or (active and hashlib.sha256(active[0].read_bytes()).digest() != content):
                    yield "packet cover does not match the selected option"
            if mode == "copy" and key == "B" and covers:
                if content not in covers or choice.get("frame") != pair["A"].get("frame"):
                    yield "copy-only choices must keep the same cover and frame"
            elif content in covers:
                yield "identical A/B covers"
            covers.add(content)
            if not probe_media:
                continue
            picture = next(x for x in probe(path) if x["codec_type"] == "video")
            if picture["width"] < 1 or picture["height"] < 1:
                raise ValueError
            if "frame" in choice:
                video = next(f for f in files.values() if f.suffix.lower() in (".mp4", ".webm"))
                stream = next(x for x in probe(video) if x["codec_type"] == "video")
                if type(choice["frame"]) not in (float, int) or not 0 <= choice["frame"] < float(stream["duration"]):
                    yield f"{key} frame is outside the cut"
        except (ValueError, KeyError, StopIteration, OSError, subprocess.SubprocessError):
            yield f"cannot verify {key} cover or frame"


def replace_files(folder, changes):
    """Stage all bytes first. Restore earlier files if a later replace fails."""
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        backups = {}
        for target, data in changes.items():
            if target.parent != folder or target.resolve() != target or target.is_symlink():
                raise ValueError("Release files must be local to this packet.")
            (stage / target.name).write_bytes(data)
            if target.exists():
                backup = stage / (target.name + ".bak")
                backup.write_bytes(target.read_bytes())
                backups[target] = backup
        written = []
        try:
            for target in changes:
                os.replace(stage / target.name, target)
                written.append(target)
        except OSError:
            for target in reversed(written):
                if target in backups:
                    os.replace(backups[target], target)
                else:
                    target.unlink()
            raise


def select_variant(root, project, ident, choice, expected=None):
    """Apply one existing choice to one local draft under the desk writer lock."""
    if choice not in ("A", "B"):
        raise ValueError("Choose A or B.")
    folder = root / "projects" / studio.check_id(project) / "release" / studio.check_id(ident)
    if folder.resolve() != folder or not folder.is_dir():
        raise ValueError("Choose a local draft.")
    meta = studio.object_at(studio.inside(folder, folder / "platform.json"))
    if meta.get("status") not in studio.STATES or meta["status"] == "Published":
        raise ValueError("Only unpublished local drafts can change.")
    if meta.get("kind") not in studio.KINDS or not isinstance(meta.get("platform"), str):
        raise ValueError("Check the packet format and platform first.")
    packet = studio.packet(folder, folder, ident, meta["platform"], meta["kind"],
                           meta["status"], meta.get("title", ""))
    problems = list(variant_issues(folder, packet, required=True, probe_media=False))
    if problems:
        raise ValueError(" / ".join(problems))
    info = packet["release"]
    pair = info["variants"]
    if expected is not None and expected != pair:
        raise ValueError("These choices changed. Refresh before choosing again.")
    if choice == pair["lead"]:
        return
    line = pair[choice]["text"].strip()
    changes = {}

    def encode(obj):
        return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode()

    if pair.get("compare") != "cover" and pair["field"] == "title":
        meta["title"] = line
        changes[folder / "title.txt"] = (line + "\n").encode()
        changes[folder / "platform.json"] = encode(meta)
    elif pair.get("compare") != "cover":
        path = folder / "post.txt"
        raw = path.read_bytes().decode("utf-8")
        match = re.match(r"^(\ufeff?\s*)([^\r\n]+)", raw)
        if not match or match[2].strip() != pair[pair["lead"]]["text"].strip():
            raise ValueError("The opening line changed. Review the post first.")
        changes[path] = (match[1] + line + raw[match.end():]).encode()
    if packet["kind"] == "Video":
        source = studio.inside(folder, folder / pair[choice]["image"])
        covers = [f for f in folder.iterdir() if f.stem.lower() == "cover" and f.suffix.lower() in IMAGES]
        target = covers[0] if covers else folder / ("Cover" + source.suffix.lower())
        if (len(covers) > 1 or target.suffix.lower().replace(".jpeg", ".jpg") !=
                source.suffix.lower().replace(".jpeg", ".jpg") or
                any(studio.inside(folder, folder / pair[k]["image"]) == target for k in ("A", "B"))):
            raise ValueError("Keep both options separate from the active cover and use the same format.")
        # A copy-only change must leave the already verified cover in place.
        if pair.get("compare") != "copy" or not covers:
            changes[target] = source.read_bytes()
    pair.setdefault("suggested", pair["lead"])
    pair["lead"] = choice
    changes[folder / "release.json"] = encode(info)
    replace_files(folder, changes)


def check(root, project, packets, require_policy=True, require_variants=False):
    path = saved(root, project)
    if not path.exists():
        return ["Missing plan. Run plan first."]
    by_id = {p["id"]: p for p in packets}
    preferences = series.resolve(root, project)["format"].get("public_copy", {})
    excluded = preferences.get("exclude_phrases", []) if isinstance(preferences, dict) else []
    if not isinstance(excluded, list) or not all(isinstance(s, str) and s.strip() for s in excluded):
        return ["Expected a list of phrases in public_copy.exclude_phrases"]
    copy = {}
    problems = []
    for spec in read_plan(path):
        key = spec["id"]
        p = by_id.get(key)
        if not p:
            problems.append(f"{key}: missing packet")
            continue
        problems += [f"{key}: {issue}" for issue in inspect_packet(root, spec, p)]
        problems += [f"{key}: {issue}" for issue in public_copy_issues(p, require_policy)]
        problems += [f"{key}: {issue}" for issue in variant_issues(root, p, require_variants, require_policy)]
        if excluded:
            fields = [p["title"], p["post"], p.get("tags", "")]
            pair = p["release"].get("variants")
            if isinstance(pair, dict):
                fields.extend(str(pair[k].get("text", "")) for k in ("A", "B") if isinstance(pair.get(k), dict))
            public = " ".join(" ".join(fields).casefold().split())
            if any(" ".join(s.casefold().split()) in public for s in excluded):
                problems.append(f"{key}: public copy includes wording excluded by the saved series")
        body = re.sub(r"(?<!\w)[@#]\S+|https?://\S+", "", p["post"])
        body = " ".join(body.casefold().split())
        if body:
            other = copy.setdefault(body, spec)
            if other["platform"] != spec["platform"]:
                problems.append(f"{key}: same copy as {other['id']}")
    return problems


def main():
    import channels
    from contextlib import closing
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desk", type=Path, default=Path.home() / ".creator-runbook")
    parser.add_argument("action", choices=("plan", "check", "select"))
    parser.add_argument("project")
    parser.add_argument("--packet", help="Local release ID for select")
    parser.add_argument("--choice", choices=("A", "B"), help="Apply an existing A/B option")
    parser.add_argument("--only", nargs="+", help="Explicit destinations for a NEW plan")
    parser.add_argument("--policy", action="store_true", help="Accepted for compatibility. All checks require platform, mention and tag reviews.")
    parser.add_argument("--variants", action="store_true", help="Require A/B choices for each planned packet")
    args = parser.parse_args()
    root = args.desk.resolve()
    try:
        if args.action == "select":
            if not args.packet or not args.choice or args.only or args.policy or args.variants:
                parser.error("use select PROJECT --packet ID --choice A|B")
            with closing(channels.connect(root)) as db, channels.transaction(db):
                studio.require(db, args.project)
                select_variant(root, args.project, args.packet, args.choice)
            print(f"{args.packet}: {args.choice} selected locally. Nothing posted.")
            return 0
        if args.packet or args.choice:
            parser.error("--packet and --choice require select")
        if args.action == "plan":
            print(json.dumps(plan(root, args.project, args.only), indent=2))
            return 0
        if args.only:
            parser.error("check always uses the saved project plan")
        with closing(channels.connect(root)) as db:
            packets = studio.snapshot(db, root, args.project)["project"]["packets"]
        issues = check(root, args.project, packets, require_policy=True, require_variants=args.variants)
        print("\n".join(issues) or "Packet checks passed. Review playback and copy before posting.")
        for p in packets:
            review = p["release"].get("policy")
            if isinstance(review, dict) and review.get("clearance") == "pending":
                print(f"{p['id']}: rights pending. Keep this draft private.")
        return int(bool(issues))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
