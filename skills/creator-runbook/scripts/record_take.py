"""Record a named Edge voice to a PCM WAV for Creator Runbook's audio input."""

import argparse
import asyncio
import json
import re
import subprocess
import wave
import tempfile
from pathlib import Path


def select_voice(catalog, locale=None, speaker=None):
    if speaker:
        matches = [row for row in catalog if row["ShortName"] == speaker]
        if not matches:
            raise ValueError(f"Speaker {speaker!r} is unavailable in the provider catalog.")
        chosen = matches[0]
        if locale and chosen["Locale"].casefold() != locale.casefold():
            raise ValueError(f"{speaker} speaks {chosen['Locale']}; requested {locale}.")
        return chosen
    locale = locale or "en-US"
    matches = [row for row in catalog if row["Locale"].casefold() == locale.casefold()]
    defaults = {"en-us": "en-US-AndrewNeural", "en-gb": "en-GB-RyanNeural"}
    preferred = defaults.get(locale.casefold())
    for row in matches:
        if row["ShortName"] == preferred:
            return row
    options = ", ".join(sorted(row["ShortName"] for row in matches))
    if options:
        raise ValueError(f"Choose --speaker for {locale} from: {options}")
    raise ValueError(f"No available voices match {locale}.")


def beats_from(path, default_rate, default_pitch):
    raw = path.read_text(encoding="utf-8-sig").strip()
    rows = json.loads(raw) if path.suffix.lower() == ".json" else [{"text": raw}]
    if not isinstance(rows, list) or not rows:
        raise ValueError("The script needs at least one spoken passage.")
    beats = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("text"), str) or not row["text"].strip():
            raise ValueError("Give every passage its spoken text.")
        rate, pitch = row.get("rate", default_rate), row.get("pitch", default_pitch)
        pause = row.get("pause_after", 0)
        if not isinstance(rate, str) or not re.fullmatch(r"[+-]\d+%", rate):
            raise ValueError("Use a signed percentage for rate, e.g. +3%.")
        if not isinstance(pitch, str) or not re.fullmatch(r"[+-]\d+Hz", pitch):
            raise ValueError("Use a signed pitch in Hz, e.g. -2Hz.")
        if type(pause) not in (int, float) or not 0 <= pause <= 5:
            raise ValueError("pause_after is in seconds, between 0 and 5.")
        beats.append((row["text"].strip(), rate, pitch, pause))
    return beats


async def record(args):
    import edge_tts

    beats = beats_from(args.script, args.rate, args.pitch)
    if args.output.suffix.lower() != ".wav":
        raise ValueError("Choose a .wav output for the recorded take.")
    voice = select_voice(await edge_tts.list_voices(), args.locale, args.speaker)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        encoded = Path(temp) / "take.mp3"
        wav = Path(temp) / "take.wav"
        clip = Path(temp) / "passage.wav"
        with wave.open(str(wav), "wb") as output:
            output.setparams((1, 2, 48000, 0, "NONE", ""))
            for text, rate, pitch, pause in beats:
                await edge_tts.Communicate(text, voice["ShortName"], rate=rate, pitch=pitch).save(str(encoded))
                trim = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.07"
                edges = ["-af", f"{trim},areverse,{trim},areverse"] if len(beats) > 1 else []
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(encoded), *edges,
                                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(clip)], check=True)
                with wave.open(str(clip), "rb") as source:
                    if not source.getnframes():
                        raise ValueError("A passage contained no audible speech.")
                    output.writeframes(source.readframes(source.getnframes()))
                output.writeframes(bytes(2 * round(48000 * pause)))
        wav.replace(args.output)
    print(f"{voice['Locale']} | {voice['ShortName']} | {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path, help="Spoken text or a JSON array of directed passages")
    parser.add_argument("--pitch", default="+0Hz", help="Example: --pitch=-2Hz")
    parser.add_argument("output", type=Path)
    parser.add_argument("--locale", help="Delivery locale such as en-US or en-GB")
    parser.add_argument("--speaker", help="Exact provider ShortName")
    parser.add_argument("--rate", default="+0%", help="Example: --rate=-3%%")
    args = parser.parse_args()
    try:
        asyncio.run(record(args))
    except ImportError as error:
        parser.exit(1, f"Speech dependency unavailable: {error}. Install edge-tts.\n")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Could not record take: {error}\n")


if __name__ == "__main__":
    main()
