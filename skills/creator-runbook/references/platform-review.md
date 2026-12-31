# Public copy and platform review

Use this for every account and format, including standalone text. The links below were checked on 2026-12-15. Reopen applicable guidance before drafting. Platform rules change. Check region, account type, composer, subject, distribution and any commercial relationship. Record the actual verification date. When a source is unavailable, mark the uncertainty privately and give the creator a concrete check before publishing.

## Write for the person scrolling

1. Open with one decision, surprising observation or specific question. Read just that line aloud without the video or title. Does a stranger know what matters? Remove “In this video”, “I break down”, instructions, shot plans, campaign goals and filler. When a title poses the question, let the description advance the story instead of repeating it.
2. Give one observable detail, then the creator's own consequence or opinion. Label a hypothetical as such. Avoid invented use, results, urgency, misleading before/after claims and engagement bait. Use a follow-up question only when the answer is genuinely open.
3. Start fresh for each placement. For example, a Reel might open “Would you let AI promise a refund by Friday?” A support lead on LinkedIn might need “Who signs off when a chatbot gives a customer a payment date?” Follow with what the system can verify. A demo of an unrelated email can illustrate a hypothetical, never prove that a refund was issued.
4. Research discovery terms separately per topic and destination. Prefer a few relevant terms in natural language. Check native examples, search or official guidance and record dated URLs and rationale privately. Do not claim measured reach without data. Never add a trending name that has no role in the story.
5. Mention a source when readers benefit from finding the original work. Verify each account against the original post, the destination's page or its owner's official directory. Confirm in the native picker where required. Otherwise use a name plus the original URL. Avoid handle lists, punctuation attached to handles and inferred cross-platform identities.

## Required mention and tag review

Every planned packet, including a text post or revision, needs both decisions in `release.json` under `policy`. The normal delivery check requires them.

1. Credit the subject and source where they help viewers find the work. Verify each handle on that destination. Save the handle and HTTPS profile or original post in `mentions`. Explain the credit and any composer selection in `credit`. With no reliable match, use a plain name and source link where applicable, save `mentions` as `{}` and explain why. Never assume pasted text resolves a native mention.
2. Select a few relevant hashtags for the caption when useful. Put dedicated upload keywords in `Tags.txt` as comma-separated plain terms. For YouTube, choose useful spellings or aliases for [Studio tags](https://support.google.com/youtube/answer/146402) separately from [public hashtags](https://support.google.com/youtube/answer/6390658). Keep Bilibili topic tags entirely in its separate field.
3. Set `tagging` to `hashtags`, `field`, `both` or `none`. Write a short `tag_reason` explaining the choice, including any omission. Keep profiles and hashtags in the shared body when changing hooks. Check both versions against character limits and verify Copy post and Copy tags separately in Studio.
4. Respect saved series preferences. Omit optional presenter boilerplate. Use native disclosures where required. If a required public statement conflicts with the brief, hold the release for review. Never claim that a local review applied a platform label or notified a profile.

## Rules to check by surface

Separate platform requirements from editorial preferences. Check the current composer for limits, account features, territories, language, links, native accessibility controls, topic fields and labels. A public caption alone may not meet a required upload declaration.

| Destination | Policy and upload checks | Editorial choice |
| --- | --- | --- |
| YouTube | For realistic generated or meaningfully altered footage, check [AI use](https://support.google.com/youtube/answer/14328491) in Studio. Check [reuse and monetization](https://support.google.com/youtube/answer/1311392) separately from copyright. [Shorts description links](https://support.google.com/youtube/answer/13748639) are plain text. | Put the real decision in the title. Pay it off immediately in the description. Keep required attribution there. Use [relevant hashtags](https://support.google.com/youtube/answer/6390658). |
| Instagram | Use the applicable [Meta AI disclosure](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/) for realistic synthetic video or audio. Check the [account's current guidance](https://about.fb.com/news/2024/10/best-practices-education-hub-creators-instagram/) and original media rights. | Start a Reel caption with the visual consequence. Confirm tagged profiles, link surfaces and any promised DM before mentioning them. |
| TikTok | Check [realistic AI labeling and prohibited uses](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content) and [music for commercial content](https://support.tiktok.com/en/business-and-creator/creator-and-business-accounts/commercial-use-of-music-on-tiktok). Check promotional disclosure if applicable. | Use the viewer's search phrasing from [Creator Search Insights](https://newsroom.tiktok.com/creator-search-insights?lang=en) where available. Show one precise example. |
| Facebook | Check [Meta disclosures](https://about.fb.com/news/2024/02/labeling-ai-generated-images-on-facebook-instagram-and-threads/), [original contribution](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/) and [spam guidance](https://about.fb.com/news/2025/04/cracking-down-spammy-content-facebook/). | Tell a short story that makes sense when shared. Keep captions relevant. Resolve Page tags in the composer. |
| LinkedIn | Check [professional policies](https://www.linkedin.com/legal/professional-community-policies), [AI assistance](https://www.linkedin.com/help/linkedin/answer/a1481496) and [mention selection](https://www.linkedin.com/help/linkedin/answer/a525082/mention-people-in-your-posts). | Write a professional choice and a reason someone could apply. A text post works alone. Select the actual Page or use plain attribution. |
| X | Check [authenticity and mention spam](https://help.x.com/en/rules-and-policies/authenticity), [post type](https://help.x.com/en/using-x/types-of-posts) and the account's weighted composer count. | Give a standalone point and source. [X recommends up to two hashtags](https://help.x.com/en/using-x/how-to-use-hashtags). This is guidance, not a hard limit. |
| Bilibili | Check [creator declarations](https://www.bilibili.com/opus/1208869908996161576) and [AI labeling](https://www.bilibili.com/opus/1106496554576904197). Confirm source and original/repost classification. | Match the creator's requested language throughout, including English when requested. Keep topic entries in Tags.txt separate from the synopsis. |

For every platform check safety, privacy, consent, copyrighted clips and audio, impersonation, sponsorship, affiliate links and stricter rules for regulated topics, minors or sensitive events where relevant. Check publication rules separately from recommendation and monetization eligibility. Verify licenses for the destination and commercial use. Credit alone cannot establish permission. Keep required public credits and disclosure text in post.txt, even if a native toggle is available. Do not transfer a platform's music license to another service. Hold unresolved uses for review. For any other destination, find the equivalent first-party guidance first.

## Record the decision privately

Merge a surface and policy object into each packet's release.json. Replace all example values with actual findings. Record discovery sources and unverified assumptions in research/discovery.md. Keep operational notes out of post.txt, title.txt, Tags.txt and alt text.

```json
{
  "surface": "Shorts",
  "policy": {
    "checked": "2026-12-15",
    "source": "https://support.google.com/youtube/answer/14328491",
    "disclosure": "Select Yes for AI use because the presenter is a realistic avatar.",
    "clearance": "pending",
    "rights": "Confirm permission for the excerpt before upload.",
    "discovery": "Customer support names the audience. No reach estimate.",
    "credit": "Select the original channel in the composer.",
    "mentions": {"@OpenAI": "https://www.youtube.com/@OpenAI"},
    "tagging": "hashtags",
    "tag_reason": "Use #CustomerSupport in the description for the refund example."
  }
}
```

Use an empty mentions object when there are no handles. Record reviewed only after checking applicable rights. A text-only original observation can say so. Keep pending drafts in review. Run `python scripts/delivery.py check PROJECT --policy` and inspect each **Before posting** panel. The command checks records, obvious production labels and missing evidence URLs. It cannot verify identity, determine whether a claim is true, assess legal rights or switch on a native label. The creator still decides whether to publish.
