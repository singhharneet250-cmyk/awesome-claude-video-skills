*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

## 10. Companion skills, plugins and connected tools

This skill decides **how it looks and moves**. The companions below do the heavy lifting.
Use the one that fits the job, load this skill first, and give the companion the brand
inputs in the last column.

| Job | Use | Give it |
|---|---|---|
| One long recording with many retakes → a clean raw cut (best take per line, voice smoothed, faces checked), on an Apple-silicon Mac | ghost-editor's raw-cut tools only, at commit `d71bdb6` (`reference/ghost-editor.md`) | Nothing else from it (no styles, memes, stock, Google images, other brands' logos); its `rawcut.mp4` becomes the `edit.json` source |
| A person matte for the frame escape in a busy room | ghost-editor's `matte.py` (BiRefNet), or CapCut "Remove background" exported with transparency | `fx.py escape --matte matte.webm` reads the alpha channel |
| Raw talking-head phone take → finished 9:16 reel (cut retakes and pauses, word-timed subs, face-aware layout) | `it-reelsmaker` plugin | A brand profile: Inter, §2 palette, the original logo file, §6 caption style, §5 motion. Its subtitles off or restyled to §6 (or burn ours with `scripts/captions.py`). |
| Branded title cards, data callouts, lower thirds, end cards | This skill's `templates/` + `scripts/render.cjs` (first choice: tested and on-brand) | — |
| An editable HyperFrames project or the HyperFrames desktop app | `hyperframes` plugin (project plugin, `.claude/settings.json`) | `assets/brand.css` tokens; grade footage with §2 numbers via its `media-treatment`. Its skill sends a usage note to HeyGen once per run and asks first; say no to skip. |
| A project that is already in Remotion | `remotion` plugin | `Easing.bezier(.22,1,.36,1)`; springs `{damping: 200, overshootClamping: true}` |
| A cinematic promo built from a web page or app (shot cards, the Ink Press template), or finding and aligning SFX for a finished film | `video-shotcraft` (vendored, Apache-2.0, Remotion; 124 shot recipes with demo source) | Brand decisions win: no shadows beside words, brand gradients, original music (`score.py`) by default; its Freesound SFX search is fine (CC0 by default); its uploader posts only with the owner's own key and OK |
| Product film or showreel rendered from code (no footage) | `motion-reel` plugin | Real product photos only (§4 D); palette, logo, §5 motion |
| A realistic 3D molecule (small molecule) | `templates/molecule-3d.html` (§4 B) | A molecule id; new ones via `scripts/make_molecule.py` |
| A realistic protein or enzyme film from a PDB / AlphaFold structure | `molecular-film` skill (Blender, GPU machine) | Its Liquid Glass look constants; labels from our callouts |
| A realistic product hero shot | `templates/product-hero-3d.html` (§4 D) | The real cut-out product photo, never a regenerated one |
| Any step inside Blender or three.js (materials, glass, lighting, HDRI, depth of field, headless render) | `use-3d-software` skill | §2 palette and §5 motion as the targets |
| Live control of Blender on the owner's computer: read the scene, build and light it, look through the camera, render a still | `blender` MCP server (`.mcp.json`, set-up and rules in `reference/blender-mcp.md`) | Real product photos only (never `generate_3d` for products, labels or logos); Liquid Glass look constants from `molecular-film`; safe mode stays on |
| Cut b-roll into a talking head (on spoken words or at set times) | `scripts/broll.py` (§4 F) | The owner's clips, named as in `reference/broll-shot-list.md`, plus word timings |
| Orbit, frame escape, chat takeover, the R7 pack (sticky, before + after, pull-back, depth scatter, green screen, headline wall, phone, UI world, comment); head and hand motion | `scripts/fx.py` + `fx_pack.py`, the overlay templates, `scripts/motion_track.py` (§4 G–K) | A plain-wall take or a matte video for the escape; real, consented chats or the "Example chat" label |
| A rough cut on a real timeline the owner can see and tweak: transcript cuts, pause removal, beat order, b-roll placement, FCPXML | OpenChatCut v0.2.17 on the owner's computer, through the `openchatcut` MCP server (`.mcp.json`; set-up and rules in `reference/openchatcut.md`) | `approvalMode: "manual"`; §5 transitions only (no glitch or zoom punch); captions per §6 or burned after export; then the Liquid Glass finishing pass and `qa.py` |
| Where a Nutrition Hub handle is taken or free, and look-alike accounts copying the brand | Sherlock (MIT, sherlock-project 0.16.2) through `scripts/handle_check.sh` (installs it on first use) | Only the brand's own handles and look-alikes, never a private person; a hit means a name exists, check it by eye; here most platforms are blocked by the network, so run it on the owner's computer |
| Photoreal B-roll with no product in it (powder pouring, a shaker, a gym, an athlete) | Only with the owner's OK: Runway, ManyMotions or Veo / Kling (`social-media-skills` ai-video router). They spend the owner's credits. | §4 B prompt base with high-key white light. Never for packaging, labels, logos, results or real people's bodies. Say it is AI-generated where the platform asks. |
| One-off ffmpeg operations | `reference/footage-editing.md` recipes first (tested), then the `ffmpeg-llm` plugin | — |
| Captions from a transcript | `scripts/captions.py` | Word timings from faster-whisper (runs here, as in the `shorts` skill's `scripts/transcribe.py`; PyAV below 16; the cloud environment's setup script installs faster-whisper 1.2.1 with `av<16` in every new session, owner's OK 2026-12-03), IT Reelsmaker's transcription or the WhisperAI connector. For the owner's Punjabi talks set `language="hi"`: auto-detect picks Punjabi and returns junk, Hindi gives good word timings and rough Devanagari words (tested 2026-11-27, `small` model, about 1.7× real time on this CPU). Rewrite the words in clean Roman Punjabi on those timings and show them to the owner before burning |
| Long video → short clips | `shorts` skill (claude-shorts, vendored MIT: local faster-whisper transcript, Claude picks the moments with you, ffmpeg cuts, no credits), or the Clipzi / OpusClip connectors | Our §6 captions (`scripts/captions.py`) instead of its Bold/Bounce/Clean styles; real background; `encode.py` delivery. Connectors: logo, Inter, palette, a plain caption preset (no box, no pop) |
| Sound effects | `scripts/sfx.py` (original kit, §5): cue sheets from `render.cjs` and `broll.py` | — |
| Licensed music (and SFX beyond the kit) | Epidemic Sound connector, only with a commercial plan for the business | Music calm and clean, 18–22 dB under the voice; SFX by §5 rules |
| Fit a size cap (WhatsApp 16 MB, Gmail, Outlook) | `halfsize` skill (`--for whatsapp`), or the tested ffmpeg fallback in `reference/footage-editing.md` §9 | — |
| Hooks, scripts, captions for the post | `social-media-skills` (hook-writer, reels-script, caption-writer) | §8 content rules |
| A launch film, feature film or promo rendered from code, held to measured gates (words in the middle, one element carried, hidden cuts, copy check, forensics) | `cinetic` skill (vendored, MIT; `.claude/skills/cinetic`) | This skill's tokens as the supplied brand kit: its "no red accent", "no serif" and "no glassmorphism" bans don't apply to Nutrition Hub (its own rule: a supplied brand wins) |
| A product film built on the product's own design system, cut to music on measured beats | `product-film` skill (vendored, MIT) | Liquid Glass as the design system; honest claims (§8) |
| Captions in 3D around a talking head: depth groups, a hero word behind the head, a ring of words in front | `camera-3d-captions` skill (vendored, Apache-2.0, HyperFrames) | §6 type and colours; **no whip-ins, push-ins or camera zooms on the footage** (§5): the footage never zooms; only the house build's text camera (`camera-captions.html`) pushes or trucks through the words (Camera Push, Front Camera Captions; 2026-12-18); depth, rings and words behind the head |
| Interface graphics with real 3D depth: a tilt card, a myth-to-fact flip, a 3D phone, a fold-out checklist, an isometric stack, a card carousel, 3D bars, a word prism | `liquid-glass-3d-ui` skill (in-house, 2026-12-04; template `templates/ui-3d.html`, §4 P) | Built on these rules; QA sheet (`ui3d_sheet.cjs`) before the plan; no camera moves, no shadows, one red focal point |
| An animated science or maths diagram (absorption, a dose curve, a ratio, a graph that draws itself) | `manim-composer` to plan, then `manimce-best-practices` to build (vendored, MIT; `pip install manim`) | White or ice background, ink type in Inter, Logo Red #D30204 as the one accent, no shadows beside words, unit and source on every number; render a clip and place it with `timeline.py` |
| A small vector animation as a Lottie file (icon, check mark, loader, stat counter, lower third) for the app, the website, Remotion or HyperFrames | `text-to-lottie` skill (vendored, MIT; Skottie player in its `player/` folder) | §2 palette, §5 critically damped motion (no bounce), no shadows beside words; never the logo (use the original file as a layer) |
| A whole film made in OpenMotion Cloud (templates, recreating a reference, AI media) | `openmotion` skills (vendored, Apache-2.0), only with the owner's OK: the footage goes to their cloud and generation spends credits; connect from the owner's own app (this cloud session can't reach it) | All the owner's standing decisions; nothing it generates replaces the real logo, products or the owner's voice |
| An AI still or clip the owner can't film (generic b-roll: sunlight through an office window, vegetables on a table; a background plate or texture) | `open-generative-ai` skill (vendored, MIT; Flux, Midjourney, Kling, Veo, Sora, Seedance… through MuAPI), only with the owner's OK for that job: every generation spends MuAPI credits | Never the logo, products, labels, results or a real person's face or body (face swap and product shots are blocked); disclose AI; grade it and cut it in as 1-4 s b-roll |
| Ideas: 240 Claude motion videos with the prompt or skill behind each | prompt-motion.com (allowed in this repo's cloud environment; `reference/learned-tools.md`) | Borrow the technique, rebuild it in Liquid Glass |
| Finish or re-cut the edit on a desktop editor | DaVinci Resolve via `timeline.py export` (.otio) | Effects are markers; render them with `timeline.py render` |
| Finish, re-cut or retime a reel in Adobe Premiere Pro on the owner's computer (owner, 2026-12-14) | `timeline.py export edit.json --to premiere` (`scripts/premiere.py`: Final Cut 7 XML + media + SRT + LUT) | Nothing to set: it carries the house look as rendered layers. In Premiere the fixed rules still hold: the logo file as it is, a unit and a source on every number, no cure claims |
| Edit a reel on the phone in Premiere on iPhone (owner, 2026-12-15) | `timeline.py export edit.json --to iphone` (`premiere.phone_kit`: plain files from the Files app) | The phone app can't open the Premiere XML (Adobe's link runs phone to desktop only); add captions in the house look with the kit's Inter Display font |
| Adobe's own Creative Cloud tools from Claude (quick cuts, resizing for platforms, audio clean-up, Adobe Fonts, Adobe Stock) | The `Adobe` plugin from the Anthropic directory, offered 2026-12-14; installed only when the owner adds it | Anything that uses Adobe credits, Stock licences or a paid plan only with the owner's OK; the logo never redrawn or restyled by an AI tool |
| Royalty-free music | Mixkit (free licence covers social and ads, no attribution; check each track's licence page) or Epidemic Sound with a commercial plan | 18–22 dB under the voice |
| Building or fixing this skill's own tools (a new effect or script, a render bug, a multi-step change to the pipeline) | `superpowers` plugin (Jesse Vincent / obra, Anthropic Directory, MIT; added 2026-12-04: "Add superpower skill"): brainstorming, writing-plans, systematic-debugging, verification-before-completion, test-driven-development, code review | The owner's process wins (decision 9, CLAUDE.md 7): for a video, the plan is the beat chart, the timeline drawing and the stills, not its brainstorming Q&A. Its git skills (worktrees, finishing a branch) follow decision 12: commit only when the owner asks, merge to `main` only on a yes, never remove installed skills |
| A sale, price-drop or offer reel (discount reveal, was-to-now strike, promo code, countdown, CTA) | `promo-video` skill (vendored 2026-12-10, MIT, Remotion) | Real label prices and offer dates only; Logo Red on the new price; §5 motion (its bounces off) |
| Store or event photos → a slideshow or recap with Ken Burns moves and cuts on the beat | `photo-slideshow` skill (vendored 2026-12-10, MIT, Remotion) | The owner's photos as shot; beats from `score.py` music; §6 captions; anyone recognisable has agreed |
| A demo from screenshots (an app, a website, a label close-up) with a cursor, zooms and callouts | `product-demo-video` skill (vendored 2026-12-10, MIT, Remotion) | Generic device frames, never Apple's; Liquid Glass callouts |
| Ad variants for A/B tests (one template × a CSV of hooks, offers and CTAs), exported in several aspects | `ad-creative-video` skill (vendored 2026-12-10, MIT, Remotion) | Every variant inside §8, with a source line per number |
| A customer review or testimonial video | `testimonial-video` skill (vendored 2026-12-10, MIT, Remotion) | Real reviews word for word with the customer's written OK; no rating or result that wasn't given |
| A product-drop teaser or launch film; 30 ready templates to rebrand | `launch-video` skill (vendored 2026-12-10, MIT, Remotion), or `opus-5-5-video-templates` (vendored, MIT, HyperFrames) | End card or logo only on the owner's OK (decision 1), the original file; real product photos in place of the templates' AI demo photos |
| A batch of store reels, one per product, that don't look alike | `motion-promo-reels` skill (vendored 2026-12-10, MIT; canvas + ffmpeg) | Real product photos and label facts; its paid voice-over only with the owner's OK |
| Motion direction and a scripted critique of a film (one brand-owned idea, measured curves, `look.py` and `lint.mjs` gates) | `motionmaxxing` skill (vendored 2026-12-10, Apache-2.0) | Its bans on kickers, stat callouts, source notes and fades don't apply; never its logo fetcher (decision 1); its ElevenLabs voice and image plates only with the owner's OK |
| A store commercial put through an independent-critic loop (the Gauntlet) and a quality bar | `business-motion-film` skill (vendored 2026-12-10, MIT) | Real footage first; its AI footage only with the owner's OK, disclosed |
| Final check | `scripts/qa.py`, then §9.7 by eye | — |

**When a companion disagrees with this skill, this skill wins, unless the owner asks for the companion's way**
(owner, 2026-12-10: "make yourself more flexible", decision 22). Take structure and tooling from companions. A
companion's look, fonts or moves are defaults-level choices (decision 15): offer one as an **Upgrade** when it would
serve the video better, and use it when the owner asks for it or picks it. The fixed rules (the original logo file;
a unit and a source on every number, no cure claims; nothing paid without the OK; privacy) hold whatever a companion
says. With no ask from the owner, these defaults apply:

- **Look:** palette, Inter, glass components and the original logo file come from here.
  Ignore a companion's default theme, fonts, colours and style presets. Nutrition Hub
  type defaults to Inter plus the two §3 accent faces in `assets/fonts/`. Upgrades come from
  `reference/typography-pairings.md` (free fonts only, decision 15), not from a companion's font-picking step.
- **Motion:** §5 overrides any motion advice. That means no camera zoom punches or snap-zooms,
  no whip pans (except the Whip Slide on a join, decision 14), no pop, spring or bounce captions, no logo crash-ins from oversize, and no
  glitch or flash frames, even when a companion recommends them for retention. The one
  oversize entrance allowed is §5's 04 Slam, on a hook or slam word. A slow
  push-in of up to about 5% over a whole shot is fine.
- **Captions:** §6 overrides karaoke, "Hormozi" and word-pop presets.
- **Pacing:** retention advice from companions is welcome when it fits §5 (hook readable by 0.6 s, a beat every 1.5–3 s, text holds).
- **Content:** §8 overrides any generated copy. No invented numbers, sources or results.
- **Sound:** licensed or synthesized only, finished at −14 LUFS.

In any app (ManyMotions, Clipzi, OpusClip, Picsart, CapCut, HyperFrames and so on): upload
`assets/logo/nutrition-hub-logo.png` as the logo, set Inter and the §2 colours, pick the
caption preset closest to "plain bold words with a soft shadow and one red word, no box, no animation",
set transitions to cut, fade or dip-to-white, and run `scripts/qa.py` on the export.
