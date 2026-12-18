# Ecomtik — Funny / Relatable Amazon Hook Video Factory

## The goal

Create authentic **15–20 second live-action Reels/TikToks** that get the attention of **Amazon brand owners** and **new-brand founders**, then turn attention into real conversations about Ecomtik Amazon Brand Management and Brand Launch services.

This is **a testable growth process, not a promise of viral views**. A funny hook without Amazon relevance may bring irrelevant views. The true goal is qualified WhatsApp enquiries and retained clients.

## Three original finished concepts

1. **PPC Panic:** surprised seller → comedic ad-spend reaction → analytics → Ecomtik management.
2. **Inventory Plot Twist:** happy listing launch → discovers zero inventory (clearly fictional skit) → stock packing → Ecomtik management.
3. **Brand Launch With Just Vibes:** founder celebrates → supplier asks about product samples → product research and packing → Ecomtik brand launch.

Sample stock footage is real filming from Pexels (not AI-generated photo motion). Actors are stock actors and **not** Ecomtik staff, clients, or endorsers.

## Editorial workflow

- Every Monday the pipeline generates **three hook ideas** and reviewable captions as GitHub Actions artifacts.
- Hook and concept library is editable at \`marketing/viral-hooks/hook_library.json\`.
- The renderer exports original 9:16, 1080×1920 H.264 MP4s with AAC audio.
- A human reviews: **first two seconds**, comic timing, factual accuracy, visuals, safe zones, contact details, licensing and CTA.
- After review, optionally upload the approved MP4 to Buffer, with individual captions for Facebook, Instagram and TikTok. **This pipeline does not auto-publish.**
- Rework the opening 2 seconds for A/B tests while keeping the same service payoff. Keep a log of test dates, retention, completion, shares, saves, profile visits, qualified WhatsApp enquiries and consultations.

## Brand standards (fixed defaults)

- Ecomtik **transparent logo in upper-left on every scene**. No white background box.
- Brand navy \`#0B1A33\` and amber \`#F5A623\`.
- **No 1/6, 5/6 or other scene counters**.
- No synthetic talking head or robotic voiceover. This first batch is captions + genuinely filmed action + **original** music and comedic sound stingers. Real on-camera talent/audio can be added later after licensed recording is supplied.
- WhatsApp **+971 56 167 7408**, website **ecomtik.com**, email **mr.ecomtik@gmail.com**.
- Do not invent Amazon revenue figures, reviews, testimonials, accreditations or guaranteed results.
- Make clear that unrealistic jokes (e.g. zero inventory) are situations or skits, not claims about a real client.

## Copyright / brand safety

Research TikTok Creative Center and public Reels for **hook structure** and creative style; do **not** download other creators' memes/videos/music and incorporate them without written rights. Do not imply stock models endorse Ecomtik. Pexels license and source links live in \`hook_library.json\`, and the build publishes \`RIGHTS_AND_SOURCES.md\`. TikTok in-app Commercial Music Library licenses can be platform-specific; our rendered versions therefore use original sound design rather than unlicensed trending music.

Links:
- [Meta Reels official creative principles](https://www.facebook.com/business/learn/lessons/create-fb-ig-reels)
- [TikTok Creative Codes](https://ads.tiktok.com/business/en/creative-codes)
- [Pexels License](https://www.pexels.com/license/)
- [Buffer Free scheduling rules](https://support.buffer.com/en-us/articles/how-many-posts-can-i-schedule-in-advance-Kmy2IEecqm)

## Commands

Requires Python 3.11+, Pillow, NumPy, imageio-ffmpeg and a working network for downloading the footage:

~~~sh
python -m pip install Pillow numpy imageio-ffmpeg
python marketing/viral-hooks/render.py validate
python marketing/viral-hooks/render.py plan
python marketing/viral-hooks/render.py render
~~~

Review the GitHub Action artifact \`ecomtik-three-funny-hook-videos\` for downloadable MP4s. The scheduled run **only prepares drafts**; video encoding happens on a PR check or explicit manual Run workflow > render.

For new variants, edit \`hook_library.json\`, maintain provenance with each asset, and ensure the first 2.5 seconds shows *the hook*. Reusing the same filmed actor isn't a substitute for credible stories. The aim is to grow attention and qualified leads with a consistent testing loop, not one-shot virality.
