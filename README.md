# Creator Runbook

**Bring a story, a source, or a cut you like.** Give this skill to a coding agent and it can research the claim, direct the performance, edit picture and sound, and deliver a playable film with captions, covers and copy for each destination. Keep the project on your own machine.

[Start a short](#make-your-first-short) · [See an edit](#how-a-sequence-holds-together) · [Compare covers](#choose-what-to-publish) · [Open Studio](#try-the-local-studio) · [Explore examples](#borrow-a-workflow)

## Make your first short

Paste this into your coding agent. Add one link, an idea or a folder of footage.

> Use [Creator Runbook](https://github.com/maazbin/creator-runbook). Read `skills/creator-runbook/SKILL.md` and handle setup. Make a vertical short from the material I give you. Find the moment that makes someone care. Match my last approved cut if you have it. Give me the playable edit, captions, two title and cover options, and the post copy. Keep everything private until I approve publishing.

**Already have a channel?** Add a sentence such as “Keep the delivery and sound of this cut, use less of me on screen, and rethink the ending.” The agent can save your recurring choices in a [private series](skills/creator-runbook/references/series.md). A change for one episode can stay with that episode.

**Still choosing a topic?** Ask for three ideas and the evidence behind each. The [research workflow](skills/creator-runbook/references/reaction-direction.md) separates a new post from an older story getting fresh attention. It checks the original action before promising a demonstration and stops at the shortlist when you ask for ideas first.

## How a sequence holds together

A shopper has **Rs 500**. Milk and bread cost **Rs 480**. Why put the milk back?

In [The Last 500](https://youtube.com/shorts/M4eiEJmbfQs), an illustrated payment stalls. The seller checks his phone. We expect a confirmation sound. Instead, the next thing we hear is a stranger calling about the delay. That change of sound sets up the next question before the presenter asks it.

| 10.62 s · Listen | 40.66 s · Recognize | 41.42 s · Act | 44.55 s · Reconsider |
| --- | --- | --- | --- |
| ![A dramatized call above the listening presenter. The caller asks whether the banking app is still down.](docs/images/milk-caller.jpg) | ![The same call layout returns with six masked digits. A yellow caption draws attention to the request.](docs/images/milk-code.jpg) | ![The presenter fills the frame. The short caption reads Hang up.](docs/images/milk-decision.jpg) | ![The presenter looks into the camera as the caption reads He didn’t know me.](docs/images/milk-headline.jpg) |
| The call begins while the viewer is still waiting for an alert. | The familiar layout lets the viewer spot the one thing that changed. | The music drops. The interface disappears. Two words get the whole frame. | A public headline explains what the stranger knew. The quieter delivery lets the distinction land. |

[Watch the call](https://www.youtube.com/watch?v=M4eiEJmbfQs&t=8s) · [Hear the change in the mix](https://www.youtube.com/watch?v=M4eiEJmbfQs&t=38s) · [Read the full edit walkthrough](skills/creator-runbook/references/coherence.md)

What changed across revisions?

- **Story.** A payment delay, a stranger’s question and a shopkeeper’s choice became one chain of consequences. The edit distinguishes a dramatized call from the reporting.
- **Performance.** An earlier moving take came back because the delivery fit the call. The voice continues over evidence. The face returns for a question or a judgment.
- **Type.** The interface stays above the speaker, captions stay below the mouth, and yellow marks the words that change the decision. The source gets the whole screen when it needs the space.
- **Sound.** A scan, a missing alert and a disconnect each have a job. The score makes room for the speaker. The creator liked how these layers worked together and wanted a stronger final scene. Both notes belong in the next brief.

The screenshots are from the published film. The call and purchase are dramatizations. The [transition review tool](skills/creator-runbook/references/coherence.md#review-the-transitions-on-the-actual-export) lets your agent pull playable clips around edits in your own master. Listen with the screen hidden, watch muted, then play the whole sequence.

## Choose what to publish

The agent makes two ways into the same story. **A** could show the bill and ask why the shopper put the milk back. **B** could show the seller and ask who carries the cost of a delayed payment. Those packages ask different questions. A preference for one tells you little about the typography alone.

![The Last Train demo compares a paper plane at the open door with the same plane riding on the roof.](docs/images/studio-choices.png)

| What you want to learn | What changes | What stays fixed |
| --- | --- | --- |
| Which promise gets understood? | Title and artwork together | Film, audience, body copy |
| Does the wording help? | Title or opening line | Cover and source frame |
| Does the picture help? | Cover | Exact title or opening line |

In **Overview → A/B choices**, compare the actual covers, scrub to the source frame and select a local draft. Open **How to compare** for the hypothesis, measure, audience count, time window and decision rule when a plan is present. The checker catches accidental changes to the element you meant to hold fixed.

**A local choice, a saved upload and a running platform test are three separate steps.** When you authorize an upload, the agent checks each saved field. When you ask for an experiment, it checks eligibility and records what actually ran. A manual title swap during breaking news can be inconclusive. [See the A/B guide and upload checklist](skills/creator-runbook/references/cover-tests.md).

## Try the local Studio

From a checkout with Python 3.10 or later, create a private demo desk once, then start the dashboard.

```sh
python examples/studio_demo.py --desk .scratch/studio-demo
python skills/creator-runbook/scripts/dashboard.py --desk .scratch/studio-demo --port 4189 --open
```

Open **Last Train**, choose **Use B**, then open **Platforms** to check the draft. Switch back to A. Add one note under **Feedback** about what you want the next cut to keep. The demo stays separate from your own projects.

For your own library run `python skills/creator-runbook/scripts/dashboard.py --open`. Choose **New project** or ask your agent to set up the [private desk](skills/creator-runbook/references/studio.md). Rendering and media checks also use FFmpeg and ffprobe. See [production setup](skills/creator-runbook/references/production.md) for dependencies.

![The local content library groups video, carousel and text drafts by project and platform.](docs/images/content-library.png)

<details>
<summary>See a platform draft, carousel and project overview</summary>

| YouTube · Last Train | Instagram · Making Yarmuk |
| --- | --- |
| [![A video draft with its title and description.](docs/images/platform-video.png)](docs/images/platform-video.png) | [![Three carousel images and the platform caption.](docs/images/platform-carousel.png)](docs/images/platform-carousel.png) |

![Studio overview with release mix and production stages.](docs/images/studio-overview.png)

![A LinkedIn packet showing the copy and review action.](docs/images/studio-platform.png)

</details>

A [release plan](skills/creator-runbook/references/release-plan.md) can cover one destination or a full set. The [platform review](skills/creator-runbook/references/platform-review.md) checks credit, verified profiles, relevant hashtags, separate keyword fields, required disclosures and outstanding rights. Keep editorial notes and account details private.

## Borrow a workflow

| Start with | See it in use |
| --- | --- |
| One post or source document | [Evidence-led short](skills/creator-runbook/references/evidence-short.md) with a [six-second interactive shot](skills/creator-runbook/examples/evidence-short/index.html) to open locally |
| A recurring presenter | [Presenter edit](skills/creator-runbook/references/presenter-short.md), [suspense and reveal](skills/creator-runbook/references/suspense-reaction.md) and [portable format](skills/creator-runbook/examples/suspense-reaction.json) |
| Voiceover and original material | [Faceless reaction](skills/creator-runbook/references/reaction-short.md) and [Earthrise](examples/earthrise/README.md), a 17-second photo edit |
| A seven-word brief | [A paper plane misses the last train](examples/last-train/film.mp4) and [its four shots](examples/last-train/README.md) |
| Long and short documentaries | [Cordouan in two aspect ratios](examples/cordouan/) and [a five-minute archival script](skills/creator-runbook/examples/documentary/the-corner.md) |
| An existing Filmcraft project | [Booklet film](examples/booklet-study.mp4), [edit plan](skills/creator-runbook/references/filmcraft-plans.md) and [model trials](examples/filmcraft-trials.md) |
| A written idea | [LinkedIn example](examples/distribution/linkedin.json) and [choosing a format](skills/creator-runbook/references/posting.md) |

Install the [skill folder](skills/creator-runbook) for reuse across projects, or use the [standalone brief](START-HERE.txt) with a chat-only model. Keep personal footage, account history and private review files outside the repository.

[Skill instructions](skills/creator-runbook/SKILL.md) · [Craft](skills/creator-runbook/references/craft.md) · [Voice](skills/creator-runbook/references/voice.md) · [Rendering](skills/creator-runbook/references/render.md) · [Platforms](skills/creator-runbook/references/platforms.md) · [MIT license](LICENSE)
