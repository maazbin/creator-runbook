# Cover and title choices

For a new video release, default to two complete packages. If the creator wants to isolate one change, keep the other element fixed. Keep the final film, audio, captions and source facts fixed. Preserve the previous files privately. Never publish to run a test without authorization.

## Design two ways into the same story

1. Find the strongest demonstrable action and the decision that follows it. Write the exact frame time for each in the final export. Confirm both stills visually. Keep a hypothetical consequence clearly hypothetical.
2. Make A about the action. Start with the creator's approved look or a strong real frame of the subject. Give one visual element priority. For example, show a snapping hand with “SNAP. SENT.” and pair it with “Can a Finger Snap Send an Email?”
3. Make B about the stakes. Change the visual idea and composition. A letter with “Refund by Friday?” circled can support “Would You Let AI Promise a Refund in Your Name?” A color swap gives little information. Use source evidence for factual claims. Treat generated art as illustration and disclose where applicable.
4. Use the creator's design language. A few large words, clear contrast and a single focal point usually work best. Make the title add context beyond the cover. Leave room for platform overlays. Check spelling, face, gesture, truthfulness and legibility at phone size, in grid crops and full size. Redesign a weak crop. Prepare separate portrait and landscape compositions when needed.
5. Export both covers in the same format and the destination's aspect ratio. Keep the originals in variants/. Copy the selected file byte for byte to Cover.jpg (or Cover.png for PNG) at packet root. Save the selected public title in title.txt and platform.json or the selected first line in post.txt. Keep attribution and disclosures in the unchanged body. Include both options in the delivery archive.

## Choose the right comparison

Check current official guidance, account eligibility and the actual composer. Recheck [YouTube thumbnail uploads](https://support.google.com/youtube/answer/72431), [YouTube test eligibility](https://support.google.com/youtube/answer/16391400), [Facebook Reels tests](https://about.fb.com/news/2023/11/helping-creators-test-content-and-earn-rewards/) and [TikTok cover selection](https://support.tiktok.com/en/using-tiktok/creating-videos/editing-posting-and-deleting). Record the date and links privately.

- Inspect the actual surface. A custom upload, a frame picker, a saved alternative and a native test are different controls. For a frame picker, give seconds from the exact video and let the creator preview the frame. Never insert a cover into an approved film by default.
- For Instagram, Facebook and TikTok captions, supply alternative first lines when the composer has no title. On Bilibili provide titles and separate topic tags in the requested language. X and LinkedIn text posts get two complete readable alternatives. Skip artwork for a text-only assignment.
- Label a recommended lead as editorial. Explain the reason and specify what could overturn it. A simultaneous title and cover change tests a package. To attribute effects, vary one element at a time. Keep the audience, clip, body and attribution fixed. Use a native split test only when supported. Otherwise use private comparisons or report observational results with limitations.
- Before testing, record the metric, denominator, observation window and decision rule in review/. For a private test, alternate presentation order and check that viewers can identify the promise at a glance. Separate their answers from measured platform results. Never invent a winner. Save outcomes or an inconclusive result with the project feedback.

## Studio contract

Add a variants object to the existing private release.json without overwriting policy or upload notes. Use the exact relative paths within that packet and frame times in seconds. A and B are choices for a single release. A different video cut gets its own packet.

```json
{
  "variants": {
    "field": "title",
    "lead": "A",
    "suggested": "A",
    "compare": "package",
    "plan": {
      "hypothesis": "The visible gesture makes the promise easier to identify.",
      "metric": "People who correctly describe the promise after one glance",
      "denominator": "All ten people shown each option, including unsure answers",
      "window": "One private session before release, alternating which option appears first",
      "decision": "Choose a pair if at least two more people understand it. Otherwise keep A and record inconclusive."
    },
    "note": "A shows the gesture immediately. Choose a cover manually for this Short.",
    "A": {"text": "Can a Finger Snap Send an Email?", "image": "variants/Cover-A.jpg", "alt": "A snapping hand beside a paper plane", "frame": 1.2},
    "B": {"text": "Would You Let AI Promise a Refund in Your Name?", "image": "variants/Cover-B.jpg", "alt": "Friday circled on a refund letter", "frame": 32.6}
  }
}
```

Use field `hook` to change just the first line of post.txt. The dashboard copies the full post with that opening. Each opening must work with the unchanged body and fit the platform's limit. For text packets omit image, frame and alt. Use frame only for video. Check each option in Platforms and compare clipboard text with the intended public fields. Run `python scripts/delivery.py check PROJECT --policy --variants`. This checks presence and basic consistency. It cannot judge visual quality or establish that a platform test ran.

### Isolate one change

| `variants.compare` | Public line | Cover and source frame | What the comparison can answer |
| --- | --- | --- | --- |
| `package` | Different | Different artwork | Which complete promise works here? |
| `cover` | Identical, including punctuation | Different artwork | Does a different picture change the response? |
| `copy` | Different title or opening | Same image bytes and frame time for video | Does the wording matter? |

To turn the example into a cover comparison, copy A's text to B. To compare titles, give B the same image path, alt text and frame as A. Set the corresponding mode and rewrite the hypothesis. The checker defaults older video packets to `package` and other formats to `copy`. It checks file bytes and text. Inspect the actual pictures for meaningful differences. For a frame picker, confirm that the intended frames also differ in a cover comparison.

Save the private `plan` when preparing a comparison. Studio shows it under **How to compare**. Older drafts can omit it. Once supplied, all five fields are checked. A small private preview can guide an edit. It cannot establish a platform lift.

## Save a choice

1. Read the packet before writing. `suggested` records the editorial recommendation. `lead` is the active choice. Start a fresh pair with both set to the recommendation. Preserve the active choice on revisions. If that option no longer fits the facts, flag it for review.
2. Compare the two cards under **Overview → A/B choices**. Check the intended account and cut. Use **Frame** to inspect the underlying film, then open each designed image. **Copy** and **Save cover** leave the selection unchanged.
3. When the creator chooses B, use **Use B** in Overview or Platforms. An agent can run `python scripts/delivery.py select PROJECT --packet PACKET_ID --choice B` from the skill folder. Pass `--desk PATH` before `select` for a custom desk. Use A to switch back. Published and linked deliveries stay read-only.
4. Reload the release. Check the selected text and thumbnail in the local folder, the full clipboard body, separate tags, attribution and the two original options. Run the release check again. Refresh any requested exports from the saved files. A prior ZIP is a snapshot. No selection posts content, runs a platform test or clears rights.

## Verify the handoff

Keep a private record per destination in the project review folder. Use this sequence when the creator authorizes a public change.

1. **Identify the upload.** Match account, URL or video ID, cut and requested fields. Preserve existing settings and the approved media. For an upload-only request, use the existing post. Avoid a duplicate upload or starting an experiment.
2. **Verify each field.** Save, reopen and compare the exact default title, its image, alternate title and alternate image. If the surface accepts only one pair, apply the approved lead and keep the alternate private. An alternate can be saved without being served. A public preview can differ from the editor. Record both observations separately.
3. **Report the evidence.** Use “prepared”, “submitted”, “confirmed in editor”, “observed publicly” or “unverified” for each field. A click on Save proves only submission. If access drops, check the saved state before retrying. Never infer a running test from an options menu.
4. **Measure later when requested.** Record the platform's actual experiment status and dates, or label a manual change observational. For each option capture the surface, traffic source, time zone, interval, numerator and denominator. Compare like populations. Feed starts and thumbnail impressions answer different questions. If a story broke overnight, a before/after swap can reflect the news cycle. Keep the outcome inconclusive when exposure or attribution is missing.

Keep the decision in **Feedback**. For example, “Most preview readers understood the bill. Several mistook the staged call for news footage. Keep the amount, move the dramatization label closer to the caller, and recheck on a small phone.” Store a durable preference only when the creator wants it repeated.
