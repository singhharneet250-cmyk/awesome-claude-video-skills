# Source

Vendored on 2026-12-10 at the owner's request ("open this link and add skills repos and other usefull information yu get", the Promo & demos list of this repo's README).

- Upstream: https://github.com/iart-ai/ecommerce-video-skills @ `18bdc66` (2026-12-08)
- Licence: MIT (`LICENSE`, iart.ai)
- Read and scanned before vendoring (2026-12-10): no telemetry or hidden network calls. No network calls in the skill files: it writes Remotion code, which needs `npm install` of Remotion (npm registry) and renders locally. The helper scripts (`scripts/contact-sheet.sh`, `probe-mp4.sh`, `seek-shot.sh`) are plain ffmpeg/ffprobe and were copied from the upstream repo root into this skill.

## Changed here

- The frontmatter `description` was shortened to fit the skill-list budget, and a line added: "For Nutrition Hub,
  load nutrition-hub-white-glass first; its rules win." A **Nutrition Hub notes** line was added at the top of the body. Nothing else was changed. The upstream
  description was:

  > This skill should be used when the user asks to "make a photo slideshow", "turn photos into a video", "create a photo montage video", "make a picture slideshow with music", "build a memories/recap video from photos", "add Ken Burns pan/zoom to photos", "sync slide changes to the music beat", or "render a video from a folder of images". Covers per-photo Ken Burns motion, transitions, beat-synced timing, mixed aspect-ratio handling, captions/dates, intro/outro cards, and templating a photo folder into a finished video.

## Not included here

the other skills of the repo, its README and CI.

## Use for Nutrition Hub

Store and event recaps from the owner's photos. Keep each photo as shot; anyone recognisable must have agreed. The brand skill's standing decisions win over this skill's look, fonts and defaults (see
`nutrition-hub-white-glass/reference/companions.md` §10).
