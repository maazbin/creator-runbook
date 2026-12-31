# Keep a recurring creator format

On a returning commission, read the private desk at `~/.creator-runbook` (or the selected `--desk`). List its `formats/*.json` and its studio projects. Match the creator, series and medium to the brief. Resume the project for a revision. Give a different subject its own project, even when the same host and inspiration carry over. An explicit new instruction overrides the saved choice for this commission. Promote it to the series only when the creator wants it to recur.

For recurring copy preferences, record exact unwanted phrases in the private series under `public_copy.exclude_phrases` as a JSON list of strings. The delivery check looks for these phrases in the title, body, tags and both alternatives. Keep required disclosures intact and report any conflict before release.

Save reusable choices in `formats/<series>.json`. Example for one creator's recurring reaction:

```json
{
  "applies_to": "This creator's vertical technology reactions",
  "opening": "presenter-below-evidence",
  "closing": "presenter-below-evidence",
  "look": "Use the creator's selected white outfit and private look locator",
  "speech": "Existing creator voice at natural speed. Direct each take from the observed action.",
  "score": "Choose music or silence after hearing the source and the host together.",
  "hook": "Show the evidence while the presenter voices the specific claim"
}
```

Keep reusable inspirations in this file under `references`. Write the URL, observed time range and reusable choice. Save the actual project assignment in `projects/<id>/brief/format.json`:

```json
{
  "series": "tech-reactions",
  "inspirations": [{"url": "https://example.org/reference", "at": "0–4s", "observed": "Demo above presenter, then enlarge the number", "verification": "visual previews only"}],
  "sources": [{"asset": "original-demo.mp4", "credit": "Developer's original recording", "interval": "0–4s"}],
  "overrides": {}
}
```

A channel profile can select its normal series with `"creator_format": "tech-reactions"`. The project can pick another series or set `"series": null` for a standalone commission. Overrides replace individual top-level format fields. Keep source permissions, private asset locators, reference observations and release history inside the desk. The public skill carries the method.

Read the resolved assignment with `python scripts/channels.py format --project <id>` from the installed skill. Use `format --series <id>` to inspect a saved series. Queued assignments include the same data in `brief.creator_format`.

For a reference-led hook, log what the first frame shows, the first supported spoken or on-screen claim, when the number lands, and what replaces the host. Label inferred speech. Use the primary footage cited in the reference when available and appropriate. Keep the creator's face, voice, score and own commentary. Save the first exported frame and a frame after the first cut beside the project's review notes. Inspect them at phone size for garment, panel position, actual source, caption clearance and legibility. Check lip sync against the take at normal playback. If the host appears in frame zero in the series format, a voiceover-only export is a workprint.
