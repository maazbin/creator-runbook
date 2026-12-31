# Plan the release before the first cut

For a complete production, use an existing local [Studio project](studio.md) or create one. Run these commands from the skill directory, replacing sample IDs. Use the same desk as the dashboard.

    python scripts/delivery.py plan field-test
    python scripts/delivery.py check field-test

The first command writes a private list at projects/field-test/brief/destinations.json. Repeating it reads the saved plan. Keep it with the project across revisions. For an explicitly limited new release use `plan field-test --only instagram linkedin`. For a nondefault desk put `--desk PATH` before the command. A standalone queue job, strategy, script, sample or edit to one asset stays within its own brief. Never infer permission to publish, contact anyone or schedule.

## Set the scope once

1. Honor explicit scope. For changed instructions, edit the private project list deliberately. Keep prior files and report exclusions.
2. Otherwise use the saved project plan, then the resolved series' `destinations` list, then the desk's `destinations.json`, then the seven starter packets below. The latter two use the same JSON list format. A saved list replaces the default.
3. Change format choices **before production** for the topic and audience. Use a different ID for each channel or version. An ID must match its release folder. The dashboard shows other packets as well. It counts planned drafts with copy separately.

Example for two accounts and one text post

    [
      {"id":"main","platform":"YouTube","kind":"Video","aspect":"16:9"},
      {"id":"clips","platform":"YouTube","kind":"Video","aspect":"9:16"},
      {"id":"linkedin","kind":"Text"}
    ]

A custom outlet needs a kind and a video needs a deliberate framing decision. Available kinds are Video, Text, Image, Carousel and Document. For a genuinely silent film set audio to false. For an intentional caption exception use an empty captions string. For a different language specify its SRT filename. To change a saved kind replace the entry with a fresh short object as above. Never weaken the plan just to make checks pass.

## One example, seven different jobs

| Packet ID | Starter deliverable | How to adapt the same tutorial |
| --- | --- | --- |
| youtube | 16:9 video, title | Walk through the correction with chapters and copyable instructions |
| instagram | 9:16 Reel | Lead with the result, make the improved prompt worth saving |
| tiktok | 9:16 video | Answer a searcher's specific how-to question and invite a concrete test |
| facebook | 9:16 Reel | Give context for someone encountering the experiment through a share |
| linkedin | Text | Explain the decision and give a practical review question a team can use |
| x | Image | Pair a concise observation with a readable before/after detail and alt text |
| bilibili | 16:9 video, title, Captions.srt, Tags.txt | Use the creator's language for the title, description, chapters, cover, captions and separate topic tags |

Use the brief or series language unless a packet has an explicit language such as `{"id":"bilibili","language":"English"}`. Preserve English when requested. Never infer an instruction to translate from the outlet alone. Put topic-field tags in a separate comma-separated Tags.txt without hashtags. Studio shows its own Copy tags button. Keep them out of post.txt.

For a short, choose a vertical YouTube Short by setting the YouTube aspect to 9:16. For a long film, select one complete moment for portrait outlets. Share a render when pacing, crop, music rights, language and audience fit. Adapt each post independently. A title swap or a different hashtag tail does not make a new post. Use [posting](posting.md) for destination research. Before writing, record the date, one relevant source per destination, search language, account verification and why a term fits in research/discovery.md. Use current native examples or platform guidance. Label untested reach as unknown. Carry required credits, licenses and disclosures into each standalone public packet. Keep research and private notes out of post.txt.

## Check what the creator will receive

Every delivery check requires a [mention and tag review](platform-review.md#required-mention-and-tag-review) per destination. A draft without relevant handles or tags still needs the reason in its private record. Include the selected profiles, public hashtags and separate keyword files in the handoff where applicable.

For new or revised copy, use the [per-platform review](platform-review.md) and run `python scripts/delivery.py check PROJECT --policy`. Keep the dated evidence in the private desk. Open **Before posting** in Studio, then verify the title, post and tags copy independently without any of those notes.

Create release/ID/platform.json with platform, kind and status (usually "In review"), post.txt and any required title.txt. Include one MP4 or WebM, Cover.jpg and Captions.srt per video unless configured otherwise. Use Alt text.txt for images or ordered carousel descriptions. Documents need a PDF. Use separate packets for different video cuts. Keep [A/B covers and titles](cover-tests.md) for the same cut together in one packet. Use release.json for private posting notes. Run `python scripts/delivery.py check PROJECT --policy --variants` for full releases.

Run check after packaging. It reads the same Studio packets as the dashboard. Missing or held drafts, identical bodies across platforms, absent required files and video stream or aspect mismatches return a nonzero exit code. Install or locate ffprobe for video checks. A green check cannot establish rights, caption quality, playback, safe framing or creative merit. Apply the [edit pass](story-pass.md), open each packet, check local links and verify any claimed offers. Report blockers per outlet, provide the ready drafts and leave everything private.
