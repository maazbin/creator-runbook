"""Verify picture and sound cues against a reaction short, regardless of renderer."""

import argparse
import io
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


def required(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"provide {key}")
    return value


def time_value(row, key):
    value = row.get(key)
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{key} needs a time in seconds")
    return value


def file_at(root, row):
    path = root / required(row, "file")
    if not path.is_file():
        raise ValueError(f"missing asset {path.name}")
    return path


def decode(path, at, args, ffmpeg):
    return subprocess.check_output([ffmpeg, "-v", "error", "-nostdin", "-ss", str(at),
                                    "-i", str(path), *args, "-"], stderr=subprocess.PIPE)


def patch(image, region):
    if not isinstance(region, list) or len(region) != 4 or not all(
        type(n) in (int, float) and 0 <= n <= 1 for n in region
    ):
        raise ValueError("use normalized crop coordinates [left, top, right, bottom]")
    w, h = image.size
    bounds = tuple(round(v * scale) for v, scale in zip(region, (w, h, w, h)))
    if bounds[2] - bounds[0] < 8 or bounds[3] - bounds[1] < 8:
        raise ValueError("select a visible detail with a larger crop")
    tile = image.crop(bounds).convert("L").resize((48, 48), Image.Resampling.BILINEAR)
    data = np.asarray(tile, dtype=float)
    if data.std() < 5:
        raise ValueError("choose a recognizable detail with texture or edges")
    return (data - data.mean()).ravel()


def picture_check(root, row, master, ffmpeg):
    required(row, "source")
    required(row, "detail")
    at = time_value(row, "at")
    full = [0, 0, 1, 1]
    with Image.open(file_at(root, row)) as image:
        original = patch(ImageOps.exif_transpose(image), row.get("source_box", full))
    if master is None:
        return "source opens"
    data = decode(master, at, ["-map", "0:v:0", "-frames:v", "1", "-c:v", "png", "-f", "image2pipe"], ffmpeg)
    if not data:
        raise ValueError(f"no picture at {at:g}s")
    with Image.open(io.BytesIO(data)) as image:
        actual = patch(image, row.get("frame_box", full))
    score = np.dot(original, actual) / (np.linalg.norm(original) * np.linalg.norm(actual))
    if score < .67:
        raise ValueError(f"picture mismatch at {at:g}s ({score:.2f}); check the edit or the crop")
    return f"picture found at {at:g}s ({score:.2f})"


def audio(path, at, ffmpeg):
    data = decode(path, at, ["-map", "0:a:0", "-t", "2", "-ac", "1", "-ar", "8000", "-f", "f32le"], ffmpeg)
    samples = np.frombuffer(data, dtype="<f4").astype(float)
    if len(samples) < 15000:
        raise ValueError("choose a two-second interval inside both files")
    return samples - samples.mean()


def sound_check(root, row, master, ffmpeg):
    path = file_at(root, row)
    offset = time_value(row, "offset")
    at = time_value(row, "at")
    ref = audio(path, offset, ffmpeg)
    if np.mean(ref**2) < 1e-9:
        raise ValueError("the selected source cue is silent")
    if master is None:
        return "source cue decodes"
    mix = audio(master, at, ffmpeg)
    # Allow a small encoder delay. Score against the unshifted mix energy so an
    # unrelated or virtually inaudible stem cannot pass on a lucky tiny window.
    pad = 160
    n = min(len(ref), len(mix))
    ref = ref[pad:n-pad]
    mix = mix[:n]
    alignment = np.correlate(mix, ref, mode="valid")
    hit = int(np.argmax(alignment))
    window = mix[hit:hit+len(ref)]
    norm = np.linalg.norm(ref) * np.linalg.norm(window)
    match = alignment[hit] / norm if norm > 0 else 0
    if match < .055:
        raise ValueError(f"cue absent or too faint at {at:g}s ({match:.3f}); check mix, timing and stem")
    return f"cue found at {at:g}s ({match:.3f})"


def inspect(plan, root, master=None, ffmpeg="ffmpeg", channel_assets=False, require_music=False):
    results, failures = [], []
    if not isinstance(plan, dict):
        raise ValueError("proof file must contain an object")

    def check(label, row, func):
        try:
            if not isinstance(row, dict):
                raise ValueError("provide a cue object")
            if channel_assets:
                path = Path(required(row, "file"))
                if path.is_absolute() or not (root / path).resolve().is_relative_to(root.resolve()):
                    raise ValueError("select an asset inside this channel")
            results.append(f"{label}: {func(root, row, master, ffmpeg)}")
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            failures.append(f"{label}: {error}")

    pictures = plan.get("pictures")
    if not isinstance(pictures, list) or not pictures:
        failures.append("pictures: supply the actual source image and its on-screen cue")
    else:
        for i, row in enumerate(pictures, 1):
            check(f"picture {i}", row, picture_check)
    check("voice", plan.get("voice"), sound_check)
    music = plan.get("music")
    if isinstance(music, dict) and isinstance(music.get("omit"), str) and music["omit"].strip():
        if require_music:
            failures.append("music: the brief requires a score")
        else:
            results.append("music omitted: " + music["omit"])
    else:
        check("music", music, sound_check)
        voice = plan.get("voice")
        if isinstance(music, dict) and isinstance(voice, dict):
            paths = [row.get("file") for row in (music, voice)]
            if all(isinstance(path, str) and path for path in paths):
                if (root / paths[0]).resolve() == (root / paths[1]).resolve():
                    failures.append("music: supply the separate instrumental stem")
    return results, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof", type=Path)
    parser.add_argument("--master", type=Path, help="Encoded final MP4. Omit for the pre-render asset check.")
    parser.add_argument("--scored", action="store_true", help="The commission requires music")
    args = parser.parse_args()
    try:
        plan = json.loads(args.proof.read_text(encoding="utf-8-sig"))
        results, failures = inspect(plan, args.proof.parent, args.master, require_music=args.scored)
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + "\n")
    for line in results:
        print(line)
    for line in failures:
        print("FIX", line)
    if failures:
        parser.exit(1)
    print("Cues verified in master." if args.master else "Assets ready. Check the exported master next.")


if __name__ == "__main__":
    main()
