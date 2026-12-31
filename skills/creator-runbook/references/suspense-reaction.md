# A suspense-led technology reaction

Use [presenter direction](reaction-direction.md) for each take. The audience can feel suspense while the host stays quiet. Choose a different structure if there is no genuine unknown.

Use this recipe for an evidence-led vertical short where the viewer can make a prediction. Keep the host's series local. The [profile](../examples/suspense-reaction.json) is a starting point for a new creator. Preserve the choices already saved in an existing series. A current instruction wins.

## Find an observable mystery

1. Capture the current date and creator timezone. Look at a fresh discussion and a primary source. Save original publication date, today's reason to cover it, links, what you personally inspected and any dated view count with its provider. A resurgent experiment can be old. State the distinction. Treat an indexed count as a snapshot. A search result alone cannot establish reach.
2. Open the actual media with sound. Write down the first visible clue, first failed attempt, where the answer becomes legible and a limitation. Check permission, privacy and wardrobe for clips and covers. Choose one demonstration you could explain with the sound off. Skip a second example unless it changes the answer.
3. Write three one-sentence hooks. Try a prediction, a contradiction and a consequence. Choose the one that points at something visible immediately. Remove the greeting and any title animation before the evidence. No invented stakes, missing qualifications or fake experiment.
4. Before generating a performance, resolve [series memory](series.md) and check existing assets and consent. Record complete lines at natural speed. A single short presenter take can contain both bookends and a brief pivot. Record the remaining narration separately. Keep all source timecodes. Never reuse old words from a different topic to simulate a fresh endorsement.

## Build the edit around the answer

Use these proportions as a starting point. Move the cuts to words and physical events. Preserve a continuous shot through each action.

| Portion | Picture and sound | Reject if |
| --- | --- | --- |
| First 8% | Real action above the presenter from frame zero. Ask the audience to predict the result. | A logo takes the first beat, the answer is already visible, or a clipped syllable opens the film. |
| 8–25% | Hold the real clue. Lower the bed so the viewer can hear it. Establish the first attempt and why it failed. | A synthetic effect pretends to be the evidence. |
| 25–60% | Follow the key detail. On a reversal, briefly let the host fill the frame. Demonstrate one causal relationship with a moving diagram or a source close-up. | The graphic would work unchanged for another topic. |
| 60–82% | Revisit the same action, this time with the hidden detail readable. Resolve the question. Hold the answer through a full reading. | A caption, cover, platform overlay or title spoils the reveal. |
| Last 18% | Give the limit, a first-person decision and the person affected. Return to the original split. Ask a question with two defensible answers. | The speaker merely asks for engagement, speaks for the creator without approval or loses the last word. |

A worked example. A writer hides the page. Ask what they wrote. Isolate the scratch. Show how the barrel can move with the tip stationary. Bring back the real replay and reveal the words only at the end. Distinguish estimated motion from the creator's lettering and reported outcome. A single result leaves room for a different result on mute. The personal decision concerns what to keep in view during a recorded call.

## Finish and remember

- Start at 1080 × 1920, 30 fps for a portrait series. For a half split, align the actual seam at 960 and remove any letterboxing in the supplied presenter. Check forehead, chin, eye line, gestures, caption position and the object of interest. Keep the natural mouth timing. If an off-camera pace was selected, apply that rate only once and retime every subtitle from the resulting audio.
- Let the shot establish a place. Use one marker color to track a physical detail. Draw any highlight on the same camera transform as the real pixels. Give one label to a schematic or reconstruction. Cut when the evidence changes. Keep the original type in source magnifications.
- Audition the action and voice on their own first. Add a credited pulse only if it helps the viewer anticipate this specific reveal. Leave the sound of an action intact. Preserve deliberate pauses and trim dead air with handles on both sides. Listen to the whole mix, especially the first consonant and the last breath.
- Save the actual beat times and source URLs in review/story.json using the example below. Run `python scripts/story_check.py PROJECT` from the skill folder. Inspect the proof frames in review/story-frames, the playback in Studio and every caption with sound off. The check verifies timing and extracts frames. The agent must still judge whether the images prove the claim, the answer stays hidden and the speech is complete.
- Use [release planning](release-plan.md) and [cover choices](cover-tests.md). For a timed mystery, choose two covers before the reveal. Keep outcomes separate from hypotheses. Record feedback about a new recurring preference in the private series only if the creator asks. Store one-off timing and exceptions in the project. Keep private media, IDs and authorization out of shared examples.

Example for a 50-second hosted master. Replace every cue and statement with evidence from this episode.

```json
{
  "source": "https://example.org/original",
  "question": "What did the writer put on the page?",
  "clue": "The pen makes a sound when it touches the paper.",
  "mechanism": "The back can still move while the tip stays planted.",
  "answer": "The creator reports four matching words.",
  "limit": "One recording with sound.",
  "decision": "I would move the pen off camera.",
  "closing": "Would you trust the crop?",
  "seconds": {"opening": 0, "clue": 4.4, "mechanism": 17, "reveal": 33, "return": 42, "last_word_end": 49.6}
}
```
