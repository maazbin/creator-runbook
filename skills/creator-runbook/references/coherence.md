# Make the next shot feel inevitable

Use this pass for a new short, a recut or a creator who says “it feels slow” or “the energy is off.” The agent does the logging and the edit. A creator can supply a topic, a link or an approved cut. Ask only for missing material or decisions that would change the result.

## Start with the creator

Watch the last approved export with sound. Find two stretches that felt right to the creator. Write down what survives a cut in each one. For example, a sentence continues over a demonstration, the music thins just before a difficult answer, or a listener looks down at a detail before speaking. Check the [private series](series.md) and the latest feedback. Give the next episode those relationships. Choose its own emotion.

Keep these separate in the private desk.

| Keep across episodes when approved | Decide for this story | Leave behind |
| --- | --- | --- |
| Moving take and look, voice, pronunciation, caption treatment, placement of evidence, sourcing standard | Amount of face time, pace, silence, score, camera distance, length, whether a question earns an answer | Rejected takes, forced excitement, last episode’s facts, an effect kept by habit |

If the creator liked the rhythm but disliked the finish, record both. An approved export can contain a weak scene. Never promote that scene to the series by accident.

## Build the story from a decision

1. In one sentence, name the person, the thing they need and what might stop them. Put the cost on screen while the opening words are still being spoken. Try the first second with the title and audio hidden. Can a stranger see the subject?
2. Write the question a viewer would ask *now*. Under it put the next visible action or piece of evidence that could answer it. If two adjacent passages could trade places without changing the logic, find the missing link or cut one.
3. Mark each source as observed, reported, denied, inferred or illustrated. Put the qualification where the inference could go wrong. Keep the original wording visible long enough to read. A dramatized phone call cannot establish what happened to a real customer.
4. Give the creator a position someone could disagree with. Point the camera at the evidence while it is being weighed. Return to the person when their judgment changes what a viewer might do. A faceless edit can make that shift with a deliberate pause and a direct line.
5. End when the consequence lands. Try removing the last graphic. If the audience loses nothing, leave it out. A hand hesitating over a receipt can carry more than a new diagram, a repeated headline and another question.

## A worked sequence from a checkout story

The example follows a fictional Rs 480 purchase against a Rs 500 balance. The mistake would be to turn a reported service problem into a confirmed breach. The more interesting question is what a balance buys when a payment has yet to clear. Times below describe one 83.83-second edit. Use the actual speech and events in your own material.

| Time | What connects the scenes | Picture and type | Voice, music and effects |
| --- | --- | --- | --- |
| 0–9 s | Why put the milk back if there is enough money? | Lead with the balance, then the smaller bill, then “Processing”. Let the shopkeeper check for an alert. | Conversational read. One scan sound. Give “Nothing” space where a confirmation should have been. |
| 9–15 s | The absent notification makes the next sound matter. How can a stranger know about the delay? | Identify the call as a dramatization. Put its interface above the listening presenter. Move close for the question, then show the headline that answers it. | Start the call cue just before the picture changes. Narrow the caller’s sound. Let the presenter listen before responding. |
| 15–38 s | The headline explains the caller’s confidence. What does the reporting actually support? | Hold the providers’ responses. Label regional figures with unit, period and denominator. Attempts and successful breaches describe different things. | Give the explanation to voiceover. Lower the score under names and figures. Cut the comparison if the listener forgets the caller. |
| 38–45 s | The same caller asks for a code. The decision is now clear. | Bring back the same layout, this time with masked boxes. Remove the interface for “Hang up.” Return briefly to the headline, then to the speaker. | Pull the bed down before the short instruction. Place the disconnect sound after it. The quieter distinction between knowing a headline and knowing a person carries the reaction. |
| 45–68 s | Safety of funds leads to a different question about access. Who carries the delay? | Show the statement, then the family, then the seller. Ten illustrated Rs 480 tabs accumulate into Rs 4,800. Label the example throughout. | Keep the same voice over the change of viewpoint. Let the final amount be audible before asking what the seller can restock. |
| 68 s onward | How far does this one example travel? | Keep only context that changes the viewer’s answer. Try holding on the counter through the last question. | Listen to the whole passage. The creator valued the continuity across the film and found the final illustration weak. Treat that as an edit note. |

## Direct the layers together

**The presenter.** Pick a moving take when motion was requested. Preserve natural lip timing. Reuse an earlier strong take at the exact words it matches. If a pickup differs, put the source or action full screen over the join. A reaction should follow the clue. Hold a neutral face where nothing has changed. Let voiceover cover most of the demonstration when the creator wants less screen time.

**The typography.** Give the eye one place to go. Put the object of attention above the presenter in a split composition. Keep captions clear of eyes, mouth, evidence and platform controls. Use a stable baseline and a contrasting backing over changing footage. Break at a phrase boundary, keeping names and amounts with their units. Let the largest type carry the new fact, the small label carry provenance and one accent mark the changed word. On a dense document, zoom into the relevant line and move the face out of the way. Check at phone size against the actual grid crop and playback controls.

**The voice.** Audition every unfamiliar name in a complete sentence before ordering a full take. Keep pronunciation hints private. In this case the spoken input used `easy پیسہ` while the caption, title and tags kept `Easypaisa`. Listen for a change of accent, unnatural gaps, and clipped consonants after stitching. Keep thinking time where it lets the viewer infer something.

**The soundtrack.** First cut a speech-only pass. Mark deliberate pauses. Lay in sounds that the action motivates. Try the same passage with silence and with a cleared instrumental. Decide where the score enters, thins and recovers by listening to the sentence across the cut. An incoming sound can anticipate a picture. A voice can continue over a new image. Keep those overlaps short enough to preserve who is speaking. Check speech on a phone speaker and the joins on headphones. A louder mix cannot fix a missing reason to keep watching.

## Review the transitions on the actual export

From the skill folder, use Python, FFmpeg and ffprobe. Pick the real times of a source change, a performance change and a handoff to the consequence. The following example uses the checkout film’s timeline.

```sh
python scripts/review_joins.py PROJECT 9.43 41.13 45.10 57.83 --radius 3
```

The command reads `production/master.mp4` and writes short MP4s with the mixed audio into a fresh private folder under `review/`. Use `--desk PATH` for a custom desk. Each filename gives its in and out points. Increase the radius if a sentence is clipped by the review window. The clips are for inspection. Check the original master for final sync and quality.

1. **Listen with the picture hidden.** Can you hear whose turn it is, why they pause and what changes? Fix abrupt ambience, missing breaths and music that masks the key word.
2. **Watch muted.** Follow the eye across the cut. Does the viewer see the clue before the reaction? Check contrast, reading time, gaze, gesture and labels.
3. **Play together at normal speed.** If an effect, a caption and a gesture all compete for the same word, remove one. Watch the full cut again without scrubbing. Save the exact time, what broke, the edit and what changed on replay.

Return the playable export, the [two publication choices](cover-tests.md) when in scope, and one short note about what to preserve next time. Keep the private review clips out of the release.
