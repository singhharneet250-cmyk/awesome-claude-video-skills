# Source

Vendored on 2026-12-10 at the owner's request ("open this link and add skills repos and other usefull information yu get", the Promo & demos list of this repo's README).

- Upstream: https://github.com/iart-ai/ecommerce-video-skills @ `18bdc66` (2026-12-08)
- Licence: MIT (`LICENSE`, iart.ai)
- Read and scanned before vendoring (2026-12-10): no telemetry or hidden network calls. No network calls in the skill files: it writes Remotion code, which needs `npm install` of Remotion (npm registry) and renders locally. The helper scripts (`scripts/contact-sheet.sh`, `probe-mp4.sh`, `seek-shot.sh`) are plain ffmpeg/ffprobe and were copied from the upstream repo root into this skill.

## Changed here

- The frontmatter `description` was shortened to fit the skill-list budget, and a line added: "For Nutrition Hub,
  load nutrition-hub-white-glass first; its rules win." A **Nutrition Hub notes** line was added at the top of the body. Nothing else was changed. The upstream
  description was:

  > This skill should be used when the user asks to "make a sale video", "create a promo video", "build a discount/percentage-off reveal", "animate a was→now price with a strike-through", "do a Black Friday / flash-sale / clearance video", "make a promo-code reveal with a countdown", or "batch a promo template across many products". Covers the offer-announcement arc — discount reveal, price strike-through, promo code, urgency, product shot, CTA — and product+offer data → many videos.

## Not included here

the other skills of the repo (two are vendored beside it: photo-slideshow, product-demo-video), its README and CI.

## Use for Nutrition Hub

Sale and price-drop reels for the store: show the real label price and offer only, with the dates the offer runs. The brand skill's standing decisions win over this skill's look, fonts and defaults (see
`nutrition-hub-white-glass/reference/companions.md` §10).
