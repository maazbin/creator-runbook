"""Mix a continuous voice take and an instrumental into a stereo narration master."""

import argparse
import subprocess
import tempfile
from pathlib import Path

BUNDLED = Path(__file__).resolve().parents[1] / "assets/audio/editorial-pulse.ogg"


def mix(voice, music, output, seconds, gain):
    if output.suffix.lower() != ".wav" or output.resolve() in (voice.resolve(), music.resolve()):
        raise ValueError("Choose a separate WAV output.")
    output.parent.mkdir(parents=True, exist_ok=True)
    # The detector receives only speech. The quiet bed can rise during rests.
    graph = (
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,"
        "loudnorm=I=-17:TP=-2:LRA=8,aresample=48000,apad,asplit[voice][key];"
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,"
        f"afade=t=in:d=0.2,afade=t=out:st={max(0, seconds-1.2)}:d=1.2[bed];"
        "[bed][key]sidechaincompress=threshold=0.035:ratio=4:attack=18:release=320[duck];"
        "[voice][duck]amix=normalize=0,alimiter=limit=0.88:latency=1[out]"
    )
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temp = Path(directory) / "mix.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(voice), "-stream_loop",
                        "-1", "-i", str(music), "-filter_complex", graph, "-map", "[out]",
                        "-t", str(seconds), "-ar", "48000", "-c:a", "pcm_s16le", str(temp)], check=True)
        temp.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("voice", type=Path, help="Voice stem positioned on the edit timeline")
    parser.add_argument("output", type=Path)
    parser.add_argument("--seconds", type=float, required=True, help="Picture duration in seconds")
    parser.add_argument("--music", type=Path, default=BUNDLED, help="Instrumental cleared for this use")
    parser.add_argument("--gain-db", type=float, default=-17, help="Instrumental gain before ducking")
    args = parser.parse_args()
    if not 0 < args.seconds < float("inf") or not -80 <= args.gain_db <= 6:
        parser.error("Choose a positive finite duration and a music gain between -80 and +6 dB.")
    try:
        mix(args.voice, args.music, args.output, args.seconds, args.gain_db)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Mix failed: {error}\n")


if __name__ == "__main__":
    main()
