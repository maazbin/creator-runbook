# Show what changed in an experiment

Start with a consequence someone can see or hear. Collect the original report, the
exact version of any replication, and footage you can use. Keep a private log of
the URLs, dates, permissions, source lines and what each shot actually establishes.
A changed output alone cannot establish intent.

## Build the cut around the approved performance

1. Put the baseline reply beside the same prompt after the intervention. If the
   prompt or test set changed, say so. Keep a single example separate from a rate
   measured across many trials. End on the smallest conclusion the evidence supports.
2. Record the explanation in plain language. Use the creator's existing approved
   avatar and voice when requested. For a brief opener, frame both hands, let one
   natural gesture complete in two or three seconds, then cut to the evidence.
   Check the eyes, fingers and lip sync at playback speed before rendering more.
3. Lock the narration. For a visual revision keep the mix and old master untouched.
   Mark the frame at which the viewer hears each key value. Fit the visuals to
   those cues. Render a new presenter take only if the performance needs to change.
4. Record the actual file, code or demonstration. Show where it came from before
   punching in. Keep units, signs and column headings in frame. Distinguish a
   stored parameter, a neuron identifier and a runtime multiplier. If the original
   and the replication used different settings, label each run separately.
5. Use a steady crop for each reveal. Highlight the values where they already
   appear. Avoid floating counters, invented dashboards and unrelated stock shots.
   Label a typeset excerpt as such and compare every character with the original.
   Never imply that a source excerpt is a live test.

## Mark a locked shot

Use a finished, unrotated, even-sized MP4 with optional AAC audio. Measure boxes
after cropping. Save the following example as cues.json and replace the example
coordinates with your own. The two boxes appear together on frame 12. The next
pair takes over on frame 45. All frames are zero-based and stop is exclusive.

```json
{
  "size": [1080, 1920],
  "cues": [
    {"detail": "first ID",  "first": 12, "stop": 45, "box": [288, 740, 128, 60]},
    {"detail": "second ID", "first": 12, "stop": 45, "box": [288, 840, 128, 60]},
    {"detail": "positive multiplier", "first": 45, "stop": 80, "box": [510, 740, 132, 60]},
    {"detail": "negative multiplier", "first": 45, "stop": 80, "box": [510, 840, 132, 60]}
  ]
}
```

From the skill directory with modern FFmpeg and ffprobe on PATH, run

```sh
python scripts/mark_details.py locked.mp4 cues.json highlighted.mp4
```

Each box is measured in pixels from the top left as x, y, width, height. The
script checks dimensions and frame bounds, re-encodes video and copies the first
audio stream if present. It does not read the underlying text or track motion.
For moving footage, cut to a still hold or use tracked markers in your editor.

## Check the edit

Compare each detail against the source. Step through the frame before, first
frame, last marked frame and first clear frame of each cue. Watch once muted at
phone size and once with sound. Check that the old master still matches its
recorded hash and the new audio matches the approved mix. Keep private media,
voice IDs and account details out of public examples.
