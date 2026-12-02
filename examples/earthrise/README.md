# Before the blue

A 17-second, vertical photographic essay about the first Earthrise exposure taken aboard Apollo 8. [Watch the film](https://raw.githubusercontent.com/maazbin/creator-runbook/main/examples/earthrise/film.mp4).

![Five frames from the finished film show the monochrome exposure, the lunar rim and the later color exposure.](review.png)

## What the pictures establish

NASA's reconstruction identifies the three exposures by frame number and uses lunar terrain to locate the spacecraft as it rolled. The film pairs the first two exposures. Their positions above the horizon and their different film stocks supply the turn. The short compresses the interval between photographs. The editorial push-in and pointer guide the eye and depict no spacecraft motion. [NASA Goddard reconstruction and photographic timeline](https://svs.gsfc.nasa.gov/4129/)

| Asset | Original record | Treatment |
| --- | --- | --- |
| bw.jpg | NASA / Apollo 8, AS08-13-2329. [Registered monochrome frame](https://svs.gsfc.nasa.gov/vis/a000000/a004100/a004129/as08_13_2329_fit.png) | Portrait crop from the registered photograph. |
| color.jpg | NASA / Apollo 8, AS08-14-2383. [Registered color frame](https://svs.gsfc.nasa.gov/vis/a000000/a004100/a004129/as08_14_2383_fit.png) | Same source-space crop. Color is native to this exposure. |

Photographic credit belongs to NASA. The media terms for these NASA records are separate from the repository's software license. [NASA guidelines for educational and informational use](https://www.nasa.gov/nasa-brand-center/images-and-media/)

## Edit decisions

| Cue | Picture and type | Join |
| --- | --- | --- |
| Opening | Show the monochrome photograph immediately. Set “Before the blue.” above the image. Keep the date and exposure ID away from the lunar surface. | Hold while the viewer finds Earth. |
| “Look just above” | The photograph widens to the edge of the screen. A short fine line touches the rim, then leaves. “On the rim.” replaces the opening question's visual cue. | Continue the same image and continuous narration. |
| “Look at the same horizon” | Switch to the later exposure. Keep the lunar rim in a similar position so the eye can judge how much empty sky now separates Earth from it. Set “Earthrise.” and leave the photograph up after the voice ends. | A direct cut between exposures preserves the visible jump. |

Georgia sets the display titles. Bahnschrift sets captions, archive IDs and dates. The sample uses the US-English speaker `en-US-AndrewNeural` at −3%, reading the [spoken copy](voice.txt) in one take. The [captions](captions.srt) follow that recording. There is no score in this cut.

## Reproduce

From the repository root, with Python, Pillow and FFmpeg on PATH:

```sh
python examples/earthrise/render.py
python skills/creator-runbook/scripts/review_frames.py examples/earthrise/film.mp4 examples/earthrise/review.png 1.6 6.0 12.68 12.8 15.8
```

The source photographs and take are included, so rebuilding the cut is offline. To choose local fonts, pass `--serif /path/to/display.ttf --sans /path/to/text.ttf` to the renderer. It checks the caption width. Regenerating speech separately requires a connected speech provider; a new take needs its timings checked again.
