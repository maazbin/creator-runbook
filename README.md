# Creator Runbook

**Describe the film. Get the masters back.**

For a source-led short, put the actual post or document on screen and move the camera to the words that change the story. The [worked editing recipe](skills/creator-runbook/references/evidence-short.md) includes a [six-second shot you can play and scrub locally](skills/creator-runbook/examples/evidence-short/index.html). Open the HTML from a checkout, then edit the cue times and highlight boxes for your own source.

## Browse the content library

Each row is a project. Read across to see what goes on YouTube, TikTok, Instagram, Bilibili, X and LinkedIn. Select a project name to open its master. Select a platform entry to see the cut, slides or text prepared for that audience.

![Content library showing seven projects by platform. Making Yarmuk has a ready Instagram carousel, a ready LinkedIn text post and a Bilibili video on hold.](docs/images/content-library.png)

| YouTube · The last train | Instagram · Making Yarmuk |
| --- | --- |
| [![The YouTube draft paused on the paper plane beside the train, with its title and post copy below.](docs/images/platform-video.png)](docs/images/platform-video.png) | [![The Instagram release with three carousel slides in order, the caption and three downloadable images.](docs/images/platform-carousel.png)](docs/images/platform-carousel.png) |

## Open your production studio

From the repository root, start the dashboard with Python 3.10 or later.

```sh
python skills/creator-runbook/scripts/dashboard.py --open
```

Open **New project** to create the production folders. Follow a film from brief through delivery, play the current cut and open each platform’s copy and assets. Record what worked, what to improve and what to test next. The coding agent receives those notes when it claims the next assignment linked to the project. [Directory layout and queue handoff](skills/creator-runbook/references/studio.md)

<details><summary>See the project overview and try the public walkthrough</summary>

![Creator Runbook's local studio showing the Last Train project, release mix, six-stage pipeline and platform packets](docs/images/studio-overview.png)

![A platform packet showing the public LinkedIn text and review action](docs/images/studio-platform.png)

To explore the public Last Train example in a separate demo desk, run the first command once and the second whenever you want to open it.

```sh
python examples/studio_demo.py --desk .scratch/studio-demo
python skills/creator-runbook/scripts/dashboard.py --desk .scratch/studio-demo --port 4189 --open
```

</details>

## Make the film

**Test a faceless news reaction.** Give the agent a headline and ask for a scored reaction short. It can capture the underlying release, direct the narrator in passages, mix the included instrumental, and compare the picture and sound cues to the final export. The same check works on a custom HTML render. [Reaction workflow and runnable examples](skills/creator-runbook/references/reaction-short.md)

**See a photograph change the story.** The first Apollo 8 Earthrise frame was black and white. Watch the lunar horizon as the cut switches to the color exposure. [Play the 17-second film](https://raw.githubusercontent.com/maazbin/creator-runbook/main/examples/earthrise/film.mp4) · [Photographs, sources and edit notes](examples/earthrise/README.md) · [Use the same workflow on another subject](skills/creator-runbook/references/image-led-edit.md).

Give your coding agent a brief and any footage you want it to use. Creator Runbook takes it from a sourced script to a playable film. A smaller model can work one shot at a time: pair a line with a visible change, render the difficult moment, and check whether a viewer can follow it on mute. The [worked booklet edit](skills/creator-runbook/examples/booklet/film.json) shows that handoff from sentence to screen.

The finish is a designed frame: real typography, a grade, and a join that means something. Shorts and long-form documentaries. YouTube, Instagram, TikTok, Bilibili, Douyin, Xiaohongshu, and the other players in [the platform list](skills/creator-runbook/references/platforms.md).

## A seven-word brief

“A paper plane misses the last train.” Watch the door light disappear, then follow the wing onto the last carriage. [Play the 15-second animation](examples/last-train/film.mp4) · [See the four shots and their source](examples/last-train/README.md).

## A finished pair

[Cordouan, 25 July 1823](examples/cordouan/). One researched film, two edits.

- Long master, 16:9, for YouTube and Bilibili. A cold open and one schematic chapter.
- Short master, 9:16, for Reels, TikTok, Shorts, and Douyin. The date is on screen in the first second.
- English and Chinese type, from the same grade and the same consistency document.

The pictures are labeled reconstructions. The date and the mechanism are sourced in that document. Those masters are a stills study. A new shot is a lit render, as in [the render path](skills/creator-runbook/references/render.md).

## Make one

Paste this into your coding agent.

```text
Use the video skill at https://github.com/maazbin/creator-runbook.
Read skills/creator-runbook/SKILL.md and handle setup for me.
Make a 45-second film, 16:9 and 9:16, about one real mechanism I can check.
Design the type, the grade, and the joins. Write the consistency note.
Give me the playable masters, captions, and the YouTube and Bilibili posts.
```

For your own footage, replace the brief and give the agent the folder. To keep the skill across projects, ask the agent to install `skills/creator-runbook`. It follows the [Agent Skills specification](https://agentskills.io/specification).

## Decide what to post

Ask the agent, “Which version of this idea belongs on LinkedIn and YouTube? Give me the actual copy and one opening to test on each.” It chooses a format per audience, supplies the relevant title, body, description, assets and links, and sets a comparison before release. An account with no performance history starts with an editorial hypothesis. [See the text-only LinkedIn example](examples/distribution/linkedin.json) and [the selection and testing guide](skills/creator-runbook/references/posting.md).

## Coming from Filmcraft

Creator Runbook includes Filmcraft’s writing exercises, documentary paper edits and offline booklet animation. Install `skills/creator-runbook` for the full workflow. For a chat-only model, paste [the standalone brief](START-HERE.txt).

- [Watch the 21-second booklet animation](examples/booklet-study.mp4) or [rebuild it from its original edit plan](skills/creator-runbook/references/filmcraft-plans.md).
- [Read the five-minute archival script](skills/creator-runbook/examples/documentary/the-corner.md) and [see how evidence becomes a timed documentary edit](skills/creator-runbook/references/documentary-example.md).
- [Read the original model trials](examples/filmcraft-trials.md) for two cases where a draft implied more than its sources supported.

## What you can hand it

| You say | What the agent does |
| --- | --- |
| “Here is the folder. I am not opening an editor.” | Selects from the footage, builds what is missing, and returns masters. |
| “No assets. Find the story and make the pictures.” | Researches the claim, produces original picture and type, labels reconstructions. |
| “A documentary, and a short for every player.” | One consistency document, a long 16:9 cut, a 9:16 cut with its own first second, posts per destination. |
| “Use five seconds of me. Let my voice carry the demo.” | A short on-camera open, the voice continuous over the work, and a return for the close. [Presenter edit](skills/creator-runbook/references/presenter-short.md). |

## Under the hood

The agent writes, designs, and directs. Picture and type follow [the craft note](skills/creator-runbook/references/craft.md). A missing shot is drawn by the agent, as in [the render path](skills/creator-runbook/references/render.md). The cut is executed with FFmpeg. A spoken line is a performance from [the voice note](skills/creator-runbook/references/voice.md). The included helper uses Python, Pillow, and FFmpeg to assemble those finished shots, draw an intertitle when a chapter card is actually called for, and mux captions. Your footage and channel history stay in a private working directory.

The files in `examples/motion-notes` and `examples/last-light` are assembler fixtures. They are not the visual standard.

[Read the skill](skills/creator-runbook/SKILL.md) · [Craft](skills/creator-runbook/references/craft.md) · [Render](skills/creator-runbook/references/render.md) · [Voice](skills/creator-runbook/references/voice.md) · [Platforms](skills/creator-runbook/references/platforms.md) · [Production](skills/creator-runbook/references/production.md) · [MIT license](LICENSE)
