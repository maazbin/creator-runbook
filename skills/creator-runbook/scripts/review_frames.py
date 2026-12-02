"""Extract selected moments from the encoded master into a phone-size review strip."""

import argparse
import io
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


def contact_sheet(master, times, output):
    if not 2 <= len(times) <= 8:
        raise ValueError("Choose two to eight timestamps in seconds.")
    if any(not math.isfinite(t) or t < 0 for t in times):
        raise ValueError("Timestamps must be finite and at or after the start.")
    if list(times) != sorted(set(times)):
        raise ValueError("Choose distinct timestamps in increasing order.")
    if output.suffix.lower() != ".png" or output.resolve() == master.resolve():
        raise ValueError("Save the review strip to a separate PNG.")
    sheet = Image.new("RGB", (240 * len(times), 450), "#181918")
    draw = ImageDraw.Draw(sheet)
    for index, when in enumerate(times):
        # Ask ffmpeg for a small aspect-preserving image, including rotation metadata.
        data = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", str(when), "-i", str(master),
            "-map", "0:v:0", "-frames:v", "1", "-vf",
            "scale=240:420:force_original_aspect_ratio=decrease,setsar=1",
            "-c:v", "png", "-f", "image2pipe", "-",
        ])
        if not data:
            raise ValueError(f"No picture at {when:g}s. Choose a time inside the video.")
        with Image.open(io.BytesIO(data)) as frame:
            sheet.paste(frame, (240 * index + (240 - frame.width) // 2, (420 - frame.height) // 2))
        draw.text((index * 240 + 8, 427), f"{when:.2f} s", fill="white")
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("seconds", type=float, nargs="+")
    args = parser.parse_args()
    try:
        contact_sheet(args.master, args.seconds, args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Could not create the review strip: {error}\n")
