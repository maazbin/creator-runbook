# Episode contract

Choose `kind` per post: `text`, `image`, `document`, `carousel` or `video` (the existing default). All kinds use channel, platform, language, title (internal queue label), angle and post. The post field is the exact public body, caption or video description. Set `public_title` only when there is a separate title to paste. Supply working links in the actual copy or identify their native placement in the release notes.

For text, omit scenes and attachments. For an image or PDF document, supply one relative filename in `attachments`; for an image carousel, list the finished images in display order. Use the channel's private asset directory. A PDF slide deck is one document. The delivery includes the numbered attachments and post.txt. No video engine is invoked for these formats.

For a distribution or testing brief, include a `release` object with six nonempty strings: `reason` (account fit and evidence), `link_placement`, `hypothesis`, `variant_b` (exact replacement), `measure` (metric, comparator and window) and `decision` (lead and decision rule). The agent checks the public copy using [the posting guide](posting.md). The CLI writes these private notes to release.json, and a supplied public title to title.txt. The film below shows the video-specific contract.

## Video drafts

For a voiced news reaction, follow [the reaction short](reaction-short.md). Set `require_reaction_proof` on the channel or draft and include the `reaction_proof` object from that guide in the draft. Its media paths are relative to the channel asset folder. Delivery checks those cues in the staged MP4 before marking the assignment ready. For a scored commission, also set `require_music` to `true` alongside `require_reaction_proof`. A channel requirement takes precedence over an individual draft.

For an image-led commission, set `"require_picture": true` in the draft or channel profile. This rejects an all-intertitle video and requires a `media` scene with a file for every substantive beat. A genuinely connective intertitle can use the existing `transition` basis. A draft cannot disable the profile's requirement. The producer still inspects each picture for relevance and rights.

Return one JSON object. Top-level fields are channel (profile id), platform, language (exact profile values), title, angle (a specific editorial question or story), post (public copy in the destination's register), and scenes in edit order. Sum seconds to the requested runtime, using whole frames at the profile’s fps (default 24). The validator allows a 15% runtime tolerance, with a one-second minimum margin. Respect stricter runtimes in the actual commission.

Each scene has a unique id, seconds, basis, evidence (list), voice (exact spoken words or empty string), picture (entry frame), change (visible action or exit), sound (what the listener hears), layout, heading, and line. For authored cards use layout statement, compare (two points), or steps (two or three points). The actual visible copy is heading, line, and points. For layout media supply file, relative to this channel's asset directory. Heading and line on a media scene are editorial metadata; burn required titles into the asset or use screen_label. Optional fields are in, presenter, presenter_in, audio and audio_in, with offsets in seconds. Audio may be @picture or @presenter to follow the selected clip. Supplied audio captions use voice as transcript; the optional caption field overrides the cue text. For wordless work use authored descriptive captions for meaningful sounds.

Use basis documented or observation with a real ID from the profile's sources for factual material. A proposal also needs screen_label and, for a voiced proposal, a spoken_qualification contained in voice. Use fiction for invented narrative and transition for purely connective material. Invented labels, footage and words cannot stand in for evidence. If an essential source is missing, research it or change the claim. For a technical validation failure, repair the named scene while preserving the underlying brief.

`statement`, `compare`, and `steps` are intertitles. A shot whose job is the subject uses `media` and a finished picture. A generated scene that could be mistaken for a record carries `screen_label`.

A complete tiny fixture is below. It illustrates the data shape. It is not the visual standard.

Channel sent to configure:

```json
{"id":"night-window","name":"Night Window","platform":"instagram","niche":"microfiction","audience":"night readers","language":"en","voice":"Quiet first person","format":"square","seconds":5,"delivery":"captioned"}
```

Episode sent to finish:

```json
{
  "channel":"night-window", "platform":"instagram", "language":"en",
  "title":"The watch", "angle":"A shift changes hands at dawn",
  "post":"The last light on the street is someone’s first shift.",
  "scenes":[{
    "id":"window","seconds":5,"basis":"fiction","evidence":[],"voice":"",
    "layout":"statement","heading":"One window was still lit.",
    "line":"By dawn, it was my turn to keep watch.",
    "picture":"An illuminated sentence in an otherwise dark frame.",
    "change":"The final line hands the watch to the narrator.","sound":"Intentional silence."
  }]
}
```

The drafts in the examples directory show a larger JSON shape. They are not the picture. Produce the shot as in [the render path](render.md), then set layout to `media` and `file` to the rendered path, as this contract already requires. There is no `media` key. The coding agent chooses the form, writes the actual words, and produces or selects assets before calling the assembler.
