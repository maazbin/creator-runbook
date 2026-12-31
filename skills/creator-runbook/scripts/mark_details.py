"""Highlight details on a locked-off recording using a local cue sheet."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def filters(sheet, width, height, frames):
    if not isinstance(sheet, dict) or sheet.get("size") != [width, height]:
        raise ValueError("Cue sheet size must match the unrotated input in pixels")
    cues = sheet.get("cues")
    if not isinstance(cues, list) or not cues:
        raise ValueError("Expected at least one cue")
    result = []
    for index, cue in enumerate(cues, 1):
        if not isinstance(cue, dict) or not str(cue.get("detail") or "").strip():
            raise ValueError(f"Cue {index}: describe the detail to verify")
        box = cue.get("box")
        first, stop = cue.get("first"), cue.get("stop")
        if (not isinstance(box, list) or len(box) != 4
                or any(type(v) is not int for v in [first, stop, *box])):
            raise ValueError(f"Cue {index}: expected integer frames and [x, y, width, height]")
        x, y, w, h = box
        if not (0 <= first < stop <= frames):
            raise ValueError(f"Cue {index}: frame range outside the recording")
        if not (0 <= x < x + w <= width and 0 <= y < y + h <= height):
            raise ValueError(f"Cue {index}: box outside the recording")
        # Only numbers reach FFmpeg. Never interpolate source text into a filter.
        result.append(
            f"drawbox=x={x}:y={y}:w={w}:h={h}:color=yellow@0.30:t=fill:"
            f"enable='between(n,{first},{stop - 1})'"
        )
    return ",".join(result)


def render(source, sheet, output):
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Choose a new .mp4 output path")
    info = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
        "-show_entries", "stream=width,height,nb_read_frames:stream_side_data=rotation",
        "-of", "json", str(source.resolve()),
    ])
    streams = json.loads(info)["streams"]
    if not streams or not streams[0].get("nb_read_frames", "").isdigit():
        raise ValueError("Expected a decodable video")
    video = streams[0]
    if any(side.get("rotation") for side in video.get("side_data_list", [])):
        raise ValueError("Bake in rotation before measuring pixel coordinates")
    graph = filters(sheet, video["width"], video["height"], int(video["nb_read_frames"]))
    with tempfile.TemporaryDirectory() as tmp:
        movie = Path(tmp) / "marked.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-xerror", "-i", str(source.resolve()),
            "-map", "0:v:0", "-map", "0:a:0?", "-vf", graph,
            "-fps_mode", "passthrough", "-c:v", "libx264", "-crf", "16",
            "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(movie),
        ], check=True)
        with movie.open("rb") as src, output.open("xb") as dst:
            shutil.copyfileobj(src, dst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        render(args.source, json.loads(args.sheet.read_text(encoding="utf-8")), args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
