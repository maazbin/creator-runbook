"""Export private, normal-speed excerpts around edits, including the final mix."""
import argparse
import math
from pathlib import Path
import subprocess
import tempfile

import delivery
import studio


def windows(times, radius, duration):
    if not math.isfinite(radius) or radius <= 0:
        raise ValueError("Use a positive number of seconds on each side.")
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Check the master duration.")
    if not times or any(not math.isfinite(t) or not 0 < t < duration for t in times):
        raise ValueError("Each transition must fall inside the picture and sound.")
    return [(max(0, t - radius), min(duration, t + radius)) for t in sorted(set(times))]


def render(root, project, times, radius):
    folder = studio.project_dir(root, project)
    source = studio.inside(folder, folder / "production/master.mp4")
    streams = delivery.probe(source)
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if not video or not audio:
        raise ValueError("Review a master with picture and the final mix.")
    duration = min(float(s["duration"]) for s in (video, audio))
    spans = windows(times, radius, duration)
    review = studio.inside(folder, folder / "review")
    review.mkdir(exist_ok=True)
    # A new directory keeps earlier review notes and exports intact.
    output = Path(tempfile.mkdtemp(prefix="joins-", dir=review))
    for i, (start, end) in enumerate(spans, 1):
        target = output / f"{i:02}-{start:.3f}-{end:.3f}.mp4"
        subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-ss", str(start), "-i", str(source),
            "-t", str(end - start), "-map", f"0:{video['index']}", "-map", f"0:{audio['index']}",
            "-map_metadata", "-1", "-map_chapters", "-1", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(target)
        ], check=True)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("seconds", type=float, nargs="+", help="Cut times in the exported master")
    parser.add_argument("--radius", type=float, default=3, help="Seconds before and after each cut")
    parser.add_argument("--desk", type=Path, default=Path.home() / ".creator-runbook")
    args = parser.parse_args()
    try:
        print(render(args.desk.expanduser().resolve(), args.project, args.seconds, args.radius))
        print("Listen first, watch muted, then play together. Recheck the full master after changes.")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
