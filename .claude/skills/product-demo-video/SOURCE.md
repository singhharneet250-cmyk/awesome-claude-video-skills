# Source

Vendored on 2026-12-10 at the owner's request ("open this link and add skills repos and other usefull information yu get", the Promo & demos list of this repo's README).

- Upstream: https://github.com/iart-ai/ecommerce-video-skills @ `18bdc66` (2026-12-08)
- Licence: MIT (`LICENSE`, iart.ai)
- Read and scanned before vendoring (2026-12-10): no telemetry or hidden network calls. No network calls in the skill files: it writes Remotion code, which needs `npm install` of Remotion (npm registry) and renders locally. The helper scripts (`scripts/contact-sheet.sh`, `probe-mp4.sh`, `seek-shot.sh`) are plain ffmpeg/ffprobe and were copied from the upstream repo root into this skill.

## Changed here

- The frontmatter `description` was shortened to fit the skill-list budget, and a line added: "For Nutrition Hub,
  load nutrition-hub-white-glass first; its rules win." A **Nutrition Hub notes** line was added at the top of the body. Nothing else was changed. The upstream
  description was:

  > This skill should be used when the user asks to "make a product demo video", "create an app demo video", "build a feature announcement video", "do a SaaS demo", "make a UI walkthrough video", "animate product screenshots into a demo", "add an animated cursor/click to a screenshot", or "zoom into part of a UI". Covers turning static screenshots/designs (not screen recordings) into a clean animated demo: device/browser frames, animated cursor + click ripple, zoom/pan to focal UI, callout annotations, step pacing, screen-to-screen transitions, and feature captions.

## Not included here

the other skills of the repo, its README and CI.

## Use for Nutrition Hub

Screens of an app, a label close-up or a website walked through with a cursor and zooms; the device frames are generic (no Apple frames or icons, §Liquid Glass note). The brand skill's standing decisions win over this skill's look, fonts and defaults (see
`nutrition-hub-white-glass/reference/companions.md` §10).
