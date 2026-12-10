# Source

Vendored on 2026-12-10 at the owner's request ("open this link and add skills repos and other usefull information yu get", the Promo & demos list of this repo's README).

- Upstream: https://github.com/Tejashmakwana/motionmaxxing @ `8c8ec0f` (2026-10-06)
- Licence: Apache-2.0 (`LICENSE`, `NOTICE`, kept unchanged); bundled three.js (MIT), opentype.js (MIT) and Inter (OFL) in `runtime/`
- Read and scanned before vendoring (2026-12-10): no telemetry or hidden network calls. Network use is opt-in: `scripts/voice.py` and `providers.sh` call api.elevenlabs.io with `ELEVENLABS_API_KEY` (paid voice); `scripts/imagegen.py` generates image plates through the Codex CLI (spends credits); `scripts/fetch_logo.mjs` and `brand.mjs` fetch a brand's logo and site (api.svgl.app, cdn.jsdelivr.net, huggingface.co, the brand's own URL). For Nutrition Hub never fetch or regenerate the logo (decision 1: the original file in `nutrition-hub-white-glass/assets/logo/`), and use the voice or image tools only with the owner's OK (decision 10).

## Changed here

- The frontmatter `description` was shortened to fit the skill-list budget, and a line added: "For Nutrition Hub,
  load nutrition-hub-white-glass first; its rules win." A **Nutrition Hub notes** line was added at the top of the body. Nothing else was changed. The upstream
  description was:

  > Direct and build professional motion-graphics films (launch videos, product promos, feature reveals, brand stings, kinetic-type pieces, social ads, CTAs) that read as made by a senior motion designer, not AI slop. Finds an idea only this brand could own (from its logo, control, material, verb, voice), builds a world for it (ground, light, depth, texture, 3D or generated image surfaces for the hero moment), then builds with a seek-safe GSAP runtime driven by curves measured frame by frame from 53 professional recreations, and reviews its own render honestly with scripted gates (look.py, lint.mjs) instead of self-certifying. Given a website URL it captures the brand (colours, fonts, official logo, copy, screenshots); with an ElevenLabs key it writes and voices the script, scores it, and cuts picture and sound together. Use for any request to make, plan, storyboard, fix or critique a motion graphic or promo video, in HyperFrames or plain HTML.

## Not included here

`.git` and `docs/media/` (14 MB of demo GIFs and MP4s for the upstream README; `docs/hero` and the two docs pages are kept).

## Use for Nutrition Hub

Direction and critique: the brand-owned idea, measured motion curves and the scripted review gates (`look.py`, `lint.mjs`) on a Nutrition Hub film. It was left out on an earlier check (`.claude/README.md`) because it bans kickers, centred stat callouts, on-screen source notes and fades; the owner asked for it on 2026-12-10, and those bans don't apply to Nutrition Hub (a source on every number is a fixed rule, decision 11). The brand skill's standing decisions win over this skill's look, fonts and defaults (see
`nutrition-hub-white-glass/reference/companions.md` §10).
