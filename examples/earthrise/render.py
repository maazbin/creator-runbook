"""Rebuild the Apollo 8 photographic edit with Pillow and FFmpeg."""

import argparse
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT, FPS = 720, 1280, 30
DURATION = 17
PAPER, INK, MUTED, ACCENT = "#f1ece1", "#101211", "#b8b6ae", "#d9ad71"


def find_font(explicit, names, size):
    for name in ([explicit] if explicit else names):
        try:
            return ImageFont.truetype(str(name), size)
        except OSError:
            continue
    raise ValueError("Supply installed font files with --serif and --sans.")


def seconds(stamp):
    hours, minutes, rest = stamp.split(":")
    return 3600 * int(hours) + 60 * int(minutes) + float(rest.replace(",", "."))


def load_captions():
    cues = []
    for block in (ROOT / "captions.srt").read_text(encoding="utf-8").strip().split("\n\n"):
        _, timing, *lines = block.splitlines()
        start, end = map(seconds, timing.split(" --> "))
        cues.append((start, end, lines))
    return cues


def ease(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def frame(t, photos, fonts, cues):
    # Both source crops share a coordinate system in NASA's registered frame set.
    # The move runs through the exposure change to keep the lunar rim in place.
    image = Image.new("RGB", (WIDTH, HEIGHT), INK)
    draw = ImageDraw.Draw(image)
    display, small, caption = fonts
    color = t >= 12.73
    spread = 34 - 34 * ease((t - 4.30) / 2.0)
    left = round(spread)
    photo_width = WIDTH - 2 * left
    panel_height = 710
    zoom = 1 + 0.16 * ease((t - 4.30) / 6.6)
    source = photos[int(color)]
    crop_w = source.width / zoom
    crop_h = crop_w * panel_height / photo_width
    cx = source.width * 0.51
    cy = source.height * 0.52
    x = min(max(0, cx - crop_w / 2), source.width - crop_w)
    y = min(max(0, cy - crop_h / 2), source.height - crop_h)
    crop = (x, y, x + crop_w, y + crop_h)
    view = source.resize((photo_width, panel_height), Image.Resampling.BICUBIC, box=crop)
    image.paste(view, (left, 235))
    # An editorial pointer traces the lunar rim on the invitation to look.
    if 4.56 <= t < 7.52:
        reveal = ease((t - 4.56) / 0.45) * ease((7.52 - t) / 0.32)
        guide = Image.new("RGBA", image.size)
        pen = ImageDraw.Draw(guide)
        # Locate the point in source coordinates so it tracks the crop.
        tip_x = left + (0.397 * source.width - x) * photo_width / crop_w
        tip_y = 235 + (0.688 * source.height - y) * panel_height / crop_h
        shade = (236, 207, 159, round(235 * reveal))
        pen.line([(66, tip_y - 26), (tip_x - 32, tip_y - 26), (tip_x - 7, tip_y)],
                 fill=shade, width=2)
        pen.ellipse((tip_x - 3, tip_y - 3, tip_x + 3, tip_y + 3), fill=shade)
        image.paste(guide, mask=guide.getchannel("A"))

    def label(x, y, text, fill=MUTED):
        draw.text((x, y), text, font=small, fill=fill, anchor="ls")

    label(46, 65, "APOLLO 8    /    PHOTOGRAPHIC RECORD")
    draw.line((46, 86, WIDTH - 46, 86), fill="#575953")
    title = "Earthrise." if color else ("On the rim." if t >= 4.50 else "Before the blue.")
    start = 12.73 if color else (4.50 if t >= 4.50 else 0)
    offset = 9 * (1 - ease((t - start) / 0.38))
    draw.text((42, round(193 + offset)), title, font=display, fill=PAPER, anchor="ls")
    label(46, 990, "COLOR EXPOSURE" if color else "BLACK & WHITE EXPOSURE", ACCENT)
    draw.text((674, 990), "AS08-14-2383" if color else "AS08-13-2329",
              font=small, fill=MUTED, anchor="rs")
    draw.line((46, 1013, WIDTH - 46, 1013), fill="#575953")
    for start, end, lines in cues:
        if start <= t < end:
            for i, line in enumerate(lines):
                draw.text((46, 1074 + 44 * i), line, font=caption, fill=PAPER, anchor="ls")
            break
    label(46, 1191, "24 DEC 1968")
    draw.text((674, 1191), "PHOTOGRAPHS  /  NASA", font=small, fill=MUTED, anchor="rs")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serif")
    parser.add_argument("--sans")
    parser.add_argument("--output", type=Path, default=ROOT / "film.mp4")
    args = parser.parse_args()
    serif = ["georgia.ttf", "Georgia.ttf", "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"]
    sans = ["bahnschrift.ttf", "Arial.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
    fonts = [find_font(args.serif, serif, 83), find_font(args.sans, sans, 21),
             find_font(args.sans, sans, 36)]
    cues = load_captions()
    if any(fonts[2].getlength(line) > WIDTH - 92 for _, _, lines in cues for line in lines):
        raise ValueError("Rebreak the captions to fit the chosen font.")
    with Image.open(ROOT / "bw.jpg") as bw, Image.open(ROOT / "color.jpg") as color:
        photos = [bw.convert("RGB"), color.convert("RGB")]
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
           "-i", str(ROOT / "take.mp3"), "-af", "loudnorm=I=-16:TP=-1.5:LRA=8,apad",
           "-t", str(DURATION), "-c:v", "libx264", "-preset", "fast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "128k",
           "-movflags", "+faststart", str(args.output)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        try:
            for index in range(FPS * DURATION):
                encoder.stdin.write(frame(index / FPS, photos, fonts, cues).tobytes())
        finally:
            encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg could not finish the export.")


if __name__ == "__main__":
    main()
