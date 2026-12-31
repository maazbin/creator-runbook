# Voice

For a returning host, use the [beat directions](reaction-direction.md) for face, speech and movement together. Start at the recorded speed. Keep thinking time, breaths and intentional silence. Verify a change of thought on the rendered take before repeating the setup across the cut.

A steady conversational read can carry the entire film. If a line needs a change of tone, direct that moment and listen to it in context. A visual turn can land on silence or the same voice.

System.Speech, macOS `say`, and eSpeak do not perform. Do not use them. The helper's voiced mode does not invent a take. Render the contact take below and supply that wav as the scene's audio. `edge-tts` writes MPEG and does not read a line on stdin, so do not point `CREATOR_TTS_COMMAND` at it. That variable is only for an argv that already writes 16-bit PCM WAV, as [production](production.md) describes. A line with its own rate and pitch is a file. The helper has no field for the pace row.

## Which engine

Cast from the brief, then the channel's recorded preference. Record the spoken language, delivery locale, provider and exact speaker ID plus a short direction in the project. Treat the language used to request the film, device region and subject's nationality as independent of the narrator. Keep the same speaker across the film unless the script calls for several.

1. The creator supplied a recording, or an authorized voice. Use that take. Cut on a breath. Do not resynthesize a line you already have.
2. For synthesized speech, audition an available speaker matching that choice. A connected provider is useful when it offers the intended speaker and locale. If it lacks the voice, try another authorized engine with the same locale. If an explicitly commissioned voice remains unavailable, flag the pickup and carry on with the picture.
3. For Edge neural speech, list voices with `python -m edge_tts --list-voices` and select the exact identifier. For otherwise unspecified English, a reproducible starting choice is `en-US-AndrewNeural` (US English). For a British English brief, try `en-GB-RyanNeural`. Record the choice as an assumption when the creator left it open. Audition a full sentence containing the hardest name. Use a pronunciation adjustment for that word while preserving the speaker.

That service accepts rate and pitch. It does not accept a style tag. A style tag is dropped or replaced with the wrong clip, so do not send one.

## Record a selected voice

With FFmpeg on PATH and `edge-tts` installed, put the spoken passage in a UTF-8 text file. Run the bundled helper from the skill directory:

```sh
python scripts/record_take.py voice.txt take.wav --locale en-US --speaker en-US-AndrewNeural
```

It checks the provider's catalog, prints the actual locale and speaker, and writes a 48 kHz WAV ready for a scene's audio field. If the brief specifies a locale, always pass it; a mismatched speaker or unavailable voice fails before recording. For multilingual productions, select and verify each cast member on their own terms.

## Write the line

Two fields. The spoken field is only words a person would say. The direction field is the row below, or one sentence to a provider: who is speaking, to whom, and what just changed. Direction never goes inside the spoken field. Brackets, asterisks, and labels such as "sadly" are read aloud, or ignored.

Write the spoken field the way it is said. Short sentences. Contractions, unless the unstressed word is the point. A pause is a full stop or a new paragraph, not a stage direction. Say a number the way the ear should hear it, and leave the exact figure on screen. One feeling per line.

| The line | Rate | Pitch |
| --- | --- | --- |
| Setup, a fact before the turn | -8% | -2Hz |
| A question | -4% | +2Hz |
| The turn, where the meaning changes | -14% | -4Hz |
| The release, the last line letting the picture finish | -6% | +0Hz |

The turn uses a different row from the setup. Write the row beside the scene id before you synthesize.

## The contact line

Render the turn before any other line.

```text
python -m edge_tts --voice en-US-AndrewNeural --rate=-14% --pitch=-4Hz --text "The curve stays." --write-media turn.mp3
ffmpeg -y -i turn.mp3 -ar 48000 -ac 2 turn.wav
```

Use the film's voice name, the turn's words, and the turn's row. Open `turn.wav` and listen. If you cannot play it, say so and do not call the take finished. Render that line again when any of these is true:

- The turn is the same pace and pitch as the setup.
- A question does not lift at the end.
- The voice is the operating-system narrator.

Change the words or the row. Do not change the voice name, and do not start a second speaker. After the turn is right, render the other lines with the same voice and their own rows.

## Cut and continuity

The shot ends on the breath after the line. Add a little room from the same space if the picture holds. Do not stretch the voice to fill a longer shot, and do not compress it into one level. The picture is cut to this take.

Match the speaker, the mic distance, and the room across pickups. Keep the original sync audio when the mouth is visible. At source in-point s, edit start e, and playback rate r, a source word at w starts at e + (w − s) / r. If several gaps were removed, apply that mapping between the edits. Never lay a different line over a visible talking mouth.

Hand the wav to the assembler in [production](production.md). The caption file carries the words, not the direction.
