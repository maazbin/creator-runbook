# Choosing an X story and directing a reaction

## Research first

1. Use the creator's local date and timezone. Open the original X post. Save the URL, author, publication time, actual claim and any quoted source. A roundup can locate a post. Its date cannot date the post. If access is limited, name the public data provider and link the original.
2. Take timestamped readings of views, likes, replies and reposts where available. Compare the same post and provider twice. Show raw changes and the observation window. Compare against other candidates sampled over the same window. Avoid extrapolation, composite scores and promises of virality. A single large total establishes reach only.
3. Separate **published today**, **previous 24 hours** and **older**. Label renewed attention only with evidence from today. Show any older examples separately and say so if no same-day breakout was verified. Recheck the lead just before production. If the date rolls over, relabel it.
4. Inspect the real clip with sound. Log the specific action and its in/out points. If there is only an interview, a still or a chapter title, pitch a quote reaction or find a better story. A text post can anchor an original, reproducible test. Credit the post, label your own experiment, and actually run it. Never imply that a source performed your test. Check reuse rights separately.
5. For a topics-first request, give the strongest pick first, the evidence, one line that could open the film, the exact picture, the human question, and the intended delivery. Stop for selection. Keep the research with the pitch. Avoid generating a host or ordering paid assets at this stage.

For a ranked topic, capture the dated trend chart, provider, geography, exact ranked phrase and local observation time. Keep the ranking separate from your proposed angle. A trending event does not establish that a particular take or post went viral. For a request specifically for today's original posts, a topic chart alone is insufficient.

For individual X posts run `python scripts/reaction_brief.py BRIEF.json` and use its factual labels. Use ISO timestamps with offsets, the creator’s current local time for `as_of`, and an ordered list of observations. Update the readings before reusing a brief. The check reports measured changes. Editorial judgment determines whether they merit a recommendation.

```json
{
  "url": "https://x.com/example/status/1234567890",
  "published": "2026-05-10T23:55:00+05:00",
  "as_of": "2026-05-11T00:22:00+05:00",
  "observations": [
    {"at":"2026-05-11T00:05:00+05:00","provider":"X","views":8000,"likes":95},
    {"at":"2026-05-11T00:22:00+05:00","provider":"X","views":9300,"likes":114}
  ]
}
```

## Let the evidence carry the story

Keep the selected moving presenter and voice. Choose a delivery that fits the subject. One steady conversational take may be all the story needs. A cut, new fact or visual reveal requires no change in volume, expression, gesture, pace or music. Keep the same direction across cues as long as it fits. For each beat record the visible or audible trigger, words or silence, posture, expression, vocal pace and sound. Use the same values for a continuous take. Leave room for listeners to reach their own conclusions. Avoid scripted emotion progressions in pitches.

| Evidence | Host and words | Sound |
| --- | --- | --- |
| An unexpected fee appears | Eyes read the total. Hands still. Quiet disbelief. “Why am I paying delivery?” | Let the question finish in silence. |
| A repeat test exposes the boundary | Glance back at the viewer. Small knowing smile. “One rupee.” | Let the click land first. |
| A correction prevents a repeat | Relax the brow. Even conversational pace. “That’s the test I’d keep.” | End cleanly. |

For a privacy incident, lose the smile and give the consequence space. For a funny malfunction, let the mistake land before a dry aside. For an impressive demo, watch the crucial action before reacting. Keep the peak optional. Let the situation decide whether to ask a question.

Before host generation, add a `proof` object with `kind` (clip, quote or test), `source`, `observed`, and for clips `in_s`, `out_s` and `audio`. Add a `beats` list with `trigger`, `line` (or “silence”), `face`, `movement`, `delivery` and `sound`. Run the same check with `--production`. A passing file only establishes a documented plan. Inspect the material yourself.

## Record and review

- Give each changed intention its own take or supported direction. Keep acting notes out of spoken text. Use the host's recorded cadence and preserve lip sync. Avoid fixed acceleration, repeated hype openers, constant eyebrow lifts, pointing, shouting, and a music rise on every line.
- Test the opening, turning point and close together. Watch muted for premature reactions or a frozen or looping face. Listen with the picture hidden for forced stress and missing pauses. Then hear the full mix at normal speed. Keep source audio clear where it provides the evidence.
- If a provider cannot play the intended change, use a quieter take or hold on the evidence with natural voiceover during that beat. Never substitute a portrait for a requested moving presenter. Record what worked in project review. Carry enduring creator feedback into the private series.
