# Source

Vendored on 2026-12-10 at the owner's request ("open this link and add skills repos and other usefull information yu get", the Promo & demos list of this repo's README).

- Upstream: https://github.com/iart-ai/ad-video-skills @ `b4375b4` (2026-12-08)
- Licence: MIT (`LICENSE`, iart.ai)
- Read and scanned before vendoring (2026-12-10): no telemetry or hidden network calls. No network calls in the skill files: it writes Remotion code, which needs `npm install` of Remotion (npm registry) and renders locally. The helper scripts (`scripts/contact-sheet.sh`, `probe-mp4.sh`, `seek-shot.sh`) are plain ffmpeg/ffprobe and were copied from the upstream repo root into this skill.

## Changed here

- The frontmatter `description` was shortened to fit the skill-list budget, and a line added: "For Nutrition Hub,
  load nutrition-hub-white-glass first; its rules win." A **Nutrition Hub notes** line was added at the top of the body. Nothing else was changed. The upstream
  description was:

  > This skill should be used when the user asks to "make a launch video", "create a product hype/sizzle film", "build a teaser/trailer for a drop", "do a reveal montage with an end-card CTA", "cut a hero video to the beat", or "export a launch film in 16:9/9:16/1:1". Covers the hook→tease→reveal→feature-montage→end-card arc and multi-aspect export.

## Not included here

the other skills of the repo, its README and CI.

## Use for Nutrition Hub

A new product or flavour arriving at the store: hook, tease, reveal, three label facts, end card (ask first, decision 1). The brand skill's standing decisions win over this skill's look, fonts and defaults (see
`nutrition-hub-white-glass/reference/companions.md` §10).
