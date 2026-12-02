"""Record a named Edge voice to a PCM WAV for Creator Runbook's audio input."""

import argparse
import asyncio
import subprocess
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


async def record(args):
    import edge_tts

    text = args.script.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError("The spoken script is empty.")
    if args.output.suffix.lower() != ".wav":
        raise ValueError("Choose a .wav output for the recorded take.")
    voice = select_voice(await edge_tts.list_voices(), args.locale, args.speaker)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        encoded = Path(temp) / "take.mp3"
        wav = Path(temp) / "take.wav"
        await edge_tts.Communicate(text, voice["ShortName"], rate=args.rate).save(str(encoded))
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(encoded), "-ar", "48000",
                        "-ac", "1", "-c:a", "pcm_s16le", str(wav)], check=True)
        wav.replace(args.output)
    print(f"{voice['Locale']} | {voice['ShortName']} | {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path, help="UTF-8 file containing only the spoken copy")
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
