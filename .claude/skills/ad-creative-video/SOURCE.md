# Source

Vendored on 2026-12-10 at the owner's request ("open this link and add skills repos and other usefull information yu get", the Promo & demos list of this repo's README).

- Upstream: https://github.com/iart-ai/ad-video-skills @ `b4375b4` (2026-12-08)
- Licence: MIT (`LICENSE`, iart.ai)
- Read and scanned before vendoring (2026-12-10): no telemetry or hidden network calls. No network calls in the skill files: it writes Remotion code, which needs `npm install` of Remotion (npm registry) and renders locally. The helper scripts (`scripts/contact-sheet.sh`, `probe-mp4.sh`, `seek-shot.sh`) are plain ffmpeg/ffprobe and were copied from the upstream repo root into this skill.

## Changed here

- The frontmatter `description` was shortened to fit the skill-list budget, and a line added: "For Nutrition Hub,
  load nutrition-hub-white-glass first; its rules win." A **Nutrition Hub notes** line was added at the top of the body. Nothing else was changed. The upstream
  description was:

  > This skill should be used when the user asks to "make a video ad", "create an animated ad", "build a performance/UGC-style ad", "batch-produce ad creative variations", "generate ad variants for A/B testing", "swap headline/offer/CTA across many ad versions", or "export one ad in multiple aspect ratios for Meta/TikTok/Reels". Covers ad hook structures, hook→CTA message-match, data-driven variant generation (1 template × CSV = N ads), multi-aspect export, and platform specs.

## Not included here

the other skills of the repo (two are vendored beside it: testimonial-video, launch-video), its README and CI.

## Use for Nutrition Hub

A/B variants of one ad from a CSV (hook, offer, CTA) and multi-aspect exports; claims stay within §8 and each number keeps its source line. The brand skill's standing decisions win over this skill's look, fonts and defaults (see
`nutrition-hub-white-glass/reference/companions.md` §10).
