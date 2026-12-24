# Choose a story from X and Instagram

Use this for a trend scan or a request to grow reach. Respect the requested
platforms and audience. For a specific commissioned subject, go straight to
[verification](research.md#research-a-new-subject). A trend scan ends with a
pitch unless the creator also asked for production.

## Find a question people are passing along

1. Check the clock and the audience's time zone. Start with the last 24 to 72
   hours. Label older examples as format references or explain the new trigger.
2. Sample at least three relevant creators across different audiences when
   possible. Include a specialist and a local voice. Confirm identity from the
   profile, links and recent work. A name match alone can lead to a dormant
   namesake. Compare ordinary recent posts with standout posts. Record pinned
   items, collaborations, paid content and recycled clips separately.
3. On X, look at original posts, quote posts, replies and recent search results.
   Open the post for its view count. Exclude ads and look for independent
   demonstrations. On Instagram, match the Reels grid count to the **same
   permalink** on the profile. Check the post date, collaborators and counts
   next to the actual buttons. A popular comment can have its own like count.
4. Inspect the opening and payoff when accessible. Label what you actually saw
   (caption, still, partial playback or full clip). Read several relevant replies,
   including objections. Is the audience discussing the problem, the creator,
   a running joke or the accuracy of the footage? Turn a repeated question into
   a hypothesis. A few ranked comments cannot establish why a post spread.
5. Group copies of one clip and cross-posts of one announcement together. They
   can show distribution on two services while offering only one factual source.
   Check the original document or demonstration, event date, post date and
   current status separately. A new viral clip about an old proposal does not
   make it a new law. Check rights before using any footage.

## Measure what is visible

Record snapshots privately. Preserve rounded labels and missing values in the
notes. Keep views, unique reach, likes, shares, replies and reposts distinct.
Never sum platform totals or infer private saves. A single total cannot tell
you whether interest is accelerating. For growth, record the same metric on
the same post twice and report the change over that interval. If the display
is rounded, show the rounding or withhold a change smaller than its precision.

For a baseline, collect consecutive eligible posts from the same account,
platform and format. Separate collaborations from solo posts. Exclude promotions
and pinned exceptions before choosing the comparison set. Do not cherry-pick
low performers. Historical observations at similar ages are essential. A grid
of lifetime totals usually cannot supply them on the first visit.

Optional local check from the skill directory

```sh
python scripts/compare_posts.py observations.csv
```

Use one canonical link per post, timestamps with offsets and integer counts.
Leave unknown counts blank. Keep exact and rounded observations separate.
Put the candidate first. These rows are **illustrative** and deliberately too
few to claim a lift.

```csv
platform,account,format,metric,url,published,observed,count
Instagram,example,solo-reel,views,https://example.org/new,2026-06-10T00:00Z,2026-06-10T10:00Z,600
Instagram,example,solo-reel,views,https://example.org/old,2026-06-08T00:00Z,2026-06-08T09:00Z,300
```

The helper takes the closest snapshot per previous post available before the
candidate was published, within 20% of the candidate's age. A ten-hour post
matches eight to twelve hours. It needs five matches and a positive median.
These are conservative editorial defaults, not platform thresholds. Report
sample size and window. If history is insufficient, give raw observations and
say what remains unknown. A multiple of the median is descriptive only.

## Decide what to pitch

- Prefer a visible change that matters to someone unfamiliar with the creator.
  A smaller post showing a real consequence can beat a celebrity's inside joke.
- Rank a short list by evidence of sharing, freshness, audience fit, available
  proof and a new angle. Name the strongest counterargument to your first pick.
  Distinguish an observed pattern from a hypothesis about its cause.
- Give each candidate a dated permalink, visible counts and age, a verified
  fact, and a reason someone would send it to a specific person. For the lead,
  write an original first line, first shot, reveal and one important caveat.
  Skip artificial scores and guarantees.
- After publication, save comparable snapshots in the private desk (for example,
  at 6, 24 and 72 hours). Test one variable on the next release using the
  [posting guide](posting.md). Keep personal analytics and credentials out of Git.
