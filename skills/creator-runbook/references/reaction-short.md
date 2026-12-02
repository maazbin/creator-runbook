# Produce a faceless news reaction

A reaction needs something for the viewer to react to. Start with the announcement, interface, document or event itself. Use the following sequence when the commission is a voiced, image-led reaction. It works with an HTML compositor, a custom renderer or the episode assembler.

### 1. Collect before laying out a frame

Open the primary release and inspect the underlying artifact. Save a local capture, photograph or usable footage frame. Record the URL, credit, reuse basis and the exact detail a viewer should notice. Find a second kind of picture when the story moves from the announcement to its real-world consequence. A release screenshot proves what the company offered. A credited photograph of a server rack can illustrate the physical work of self-hosting. Label an illustrative location accurately.

If you have a screenshot full of tiny text, crop to the one row, button or figure the sentence refers to. Keep enough surrounding context to identify the source. If you lack source photography for a conceptual beat, generate or draw a clearly identified illustration. Save the actual picture file. If a search fails, try the product page, repository file list or documentation. A gradient with the source name typed over it still leaves the picture missing.

If the agent already has browser capture, use it. For a clean public page an alternative is `python -m playwright screenshot --browser chromium --viewport-size "900,1100" --wait-for-timeout 1500 "PAGE_URL" source.png` with Playwright and its Chromium browser installed. Open the resulting image. A cookie wall, empty shell or illegible page needs another crop or source before it can enter the film.

### 2. Write and direct the beats

Choose one question, one worked example and one opinion the viewer can distinguish from a reported claim. For an open-weight model launch, try this paper edit:

| Spoken change | Visible evidence or action | Sound decision |
| --- | --- | --- |
| “If I can download it, what am I paying for?” | Open on a real object. Cut on “download” to the actual model repository and enlarge a weights filename. | Curious question to one developer. Leave a breath for the file reveal. |
| “Someone still has to run it.” | Cut from the file row to a physical rack. Identify it as illustrative if it belongs to another facility. | Lower the voice on “run it”; introduce a low pulse. |
| “Here’s what one run could cost.” | Show the published price. Build one example calculation, with units, then hold the result. | Let the music recede as the total lands. |
| “I'd try it on my own backlog.” | Show what that test would involve or return to the key evidence for the ending. | Deliver the opinion personally; resolve the cue under the last shot. |

Use the same reasoning with a new subject. Set titles to carry an idea, captions to carry the actual words and small type to credit the evidence. Check the longest caption and the important detail at phone size. Hold while the viewer reads. Cut, push or reveal when the argument changes. Remove a duplicated headline before adding animation.

### 3. Produce two separate sound elements

**Voice.** Cast a speaker for the requested language and locale. Direct the opening question and the strongest change of mind first. Write a question the speaker can genuinely ask, a short supplied fact, then a deliberately personal reaction. Preview those lines back to back. Listen for a change of intent, intelligible names, breathing room and a clean sentence ending. If the lines still sound alike, rewrite the phrasing or change takes or supported delivery controls. A speaker name plus the word “energetic” in a plan does not change a recording.

Use an expressive provider already available to the creator or a consented recording. For the bundled Edge path, keep one speaker and put delivery controls on thought-sized passages. A JSON file such as the following goes directly to `record_take.py`. Full phrases preserve continuity; tweak by ear. With a provider that supports acting direction, send it in the provider's direction field.

```json
[
  {"text":"If I can download this, what am I paying for?", "rate":"+3%", "pitch":"+2Hz", "pause_after":0.16},
  {"text":"Someone still has to run it.", "rate":"-4%", "pitch":"-2Hz"}
]
```

**Music.** For an energetic news reaction, plan a scored mix by default. Use the creator’s direction when a dry or ambient treatment fits. For a scored mix, use a cleared instrumental, an original cue, or the included original editorial pulse. Pick where it enters, where speech should dominate, and where it resolves. The bundled instrumental is a starting choice for tech commentary. Choose a different sound for grief, comedy or another niche. If the brief requests voice alone, record that decision and skip the score. Keep the voice and music separately. From the skill folder:

```sh
python scripts/record_take.py performance.json voice.wav --locale en-US --speaker en-US-AndrewNeural
python scripts/mix_music.py voice.wav mix.wav --seconds 90
```

Supply the real cut length and a voice timeline with any intended entrance offset. Add `--music licensed-bed.wav` to choose a different track. The mixer loops and fades the score and lowers it during speech. Put **mix.wav** on the final timeline in place of the solo narrator. Listen to the encoded export on a small speaker or headphones. If you have no audio playback, report exactly what was measured and leave expressive delivery for listening review.

### 4. Show that the media survived export

Write a small project-local `proof.json`. For each evidence-bearing change use the original independent picture or a frame from the source footage. Use the source region and its matching region in the encoded film, measured at the stated time. Crop coordinates are fractions of width and height, in left/top/right/bottom order. Pick a detail free of overlays. A screenshot of your own title slide cannot establish what appeared in the original announcement. For a multi-beat reaction, sample the opening proof, the consequence or example in the middle, and the return to evidence near the payoff. The one-row example below shows the format; expand it for your edit.

```json
{
  "pictures": [
    {"file":"weights.png","source":"URL or archive record","detail":"Published weights filename",
     "at":6,"source_box":[0,0,1,1],"frame_box":[0.1,0.30,0.9,0.65]}
  ],
  "voice":{"file":"voice.wav","at":6,"offset":6},
  "music":{"file":"music.ogg","at":2,"offset":2}
}
```

Replace the example coordinates, filenames and times. For the bundled track, copy `assets/audio/editorial-pulse.ogg` into the private project and use that path. For looped music use the source offset inside the loop. Choose a two-second cue where the instrument should be heard and a separate line where the narrator should be clear. If the commission explicitly calls for a dry edit, use `"music":{"omit":"creator requested voice alone"}`.

```sh
python scripts/check_reaction.py proof.json
python scripts/check_reaction.py proof.json --master finished.mp4 --scored
```

The first command checks the inputs. The second compares actual picture detail and aligned audio against the export, including with custom HTML renderers. Install NumPy and Pillow if missing; FFmpeg must be available. A mismatch identifies the asset, crop or mix to repair. Sample additional timestamps if much of the film is unrepresented. Finally watch the joins and listen to the question and payoff. These comparisons cannot judge taste, attribution, acting, or whether the claim follows from the picture.
