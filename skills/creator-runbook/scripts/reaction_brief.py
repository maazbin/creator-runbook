"""Review a timestamped X pitch and optional host plan. Uses only supplied evidence."""
import argparse
from datetime import datetime, timedelta
import json
import math
from pathlib import Path
import re


def instant(value):
    dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.utcoffset() is None:
        raise ValueError("Include the UTC offset on every timestamp")
    return dt


def fields(obj, keys):
    for key in keys.split():
        if not isinstance(obj, dict) or not isinstance(obj.get(key), str) or not obj[key].strip():
            raise ValueError("Missing " + key)


def production_plan(data):
    proof = data.get("proof")
    fields(proof, "kind source observed")
    if proof["kind"] == "clip":
        fields(proof, "audio")
        start, end = proof.get("in_s"), proof.get("out_s")
        if not all(type(x) in (int, float) and math.isfinite(x) for x in (start, end)) or not 0 <= start < end:
            raise ValueError("Verify the clip in and out points")
    elif proof["kind"] not in ("quote", "test"):
        raise ValueError("Choose clip, quote or test")
    beats = data.get("beats")
    if not isinstance(beats, list) or not beats:
        raise ValueError("Add host beats")
    for beat in beats:
        fields(beat, "trigger line face movement delivery sound")
    # Distinct evidence can call for exactly the same performance throughout.


def check(data, production=False):
    fields(data, "url published as_of")
    if not re.fullmatch(r"https://(?:www\.)?(?:x|twitter)\.com/\w+/status/\d+/?(?:\?.*)?", data["url"], re.ASCII):
        raise ValueError("Use the original X status URL")
    now = instant(data["as_of"])
    published = instant(data["published"]).astimezone(now.tzinfo)
    if published > now:
        raise ValueError("Publication is in the future")
    label = ("published today" if published.date() == now.date() else
             "previous 24 hours" if now - published <= timedelta(days=1) else "older")
    report = dict(publication=label, published_local=published.isoformat(), change_today=None)
    samples = data.get("observations")
    if not isinstance(samples, list) or not samples:
        raise ValueError("Missing engagement observations")
    today = []
    previous = None
    for item in samples:
        fields(item, "at provider")
        at = instant(item["at"]).astimezone(now.tzinfo)
        if not published <= at <= now or (previous and at <= previous):
            raise ValueError("Check observation order and times")
        previous = at
        counts = {k:item[k] for k in ("views","likes","reposts","replies") if k in item}
        if not counts or any(type(v) is not int or v < 0 for v in counts.values()):
            raise ValueError("Include observed nonnegative counts")
        if at.date() == now.date():
            today.append((at, item["provider"], counts))
    if len(today) >= 2:
        end, provider, last = today[-1]
        for start, source, first in today[:-1]:
            shared = first.keys() & last.keys()
            if source == provider and shared:
                report["change_today"] = dict(start=start.isoformat(), end=end.isoformat(),
                    provider=source, delta={k:last[k]-first[k] for k in sorted(shared)})
                break
    if production:
        production_plan(data)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--production", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(check(json.loads(args.brief.read_text(encoding="utf-8-sig")), args.production), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
