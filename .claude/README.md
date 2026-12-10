# Video toolkit for Nutrition Hub edits

What Claude Code loads in this repo, and why. The brand skill decides the look; everything
else does the heavy lifting under its rules.

## Skills in this repo (`.claude/skills/`)

| Skill | What it adds |
|---|---|
| `nutrition-hub-white-glass` | The Liquid Glass brand and motion system: original logo, palette, Inter type, glass components, motion timings, caption style, footage grade, HTML templates and the render pipeline. 2026-11-26: renamed Liquid Glass in the docs (the skill id is unchanged); real liquid glass over footage (`scripts/glass.py`), 17 motion-kit beats from the owner's references (`templates/motion-kit.html`), a screen insert (`scripts/screen_insert.py`), motion blur (`render.cjs --blur`), a DaVinci Resolve export (`timeline.py export`), clear, liquid, glossy glass by default with no shadows beside words, and high-quality full-HD output (`scripts/encode.py`: visually lossless steps, CRF 14 delivery, a source check). Also `scripts/captions.py` (word timings → on-brand captions), `scripts/qa.py` (automated delivery QA), a routing table for the companions below (SKILL.md §10), and realistic 3D: `templates/molecule-3d.html` (17 supplement molecules as ceramic and frosted-glass models from verified computed conformers, studio light, contact shadow, real-camera motion blur and depth of field) and `templates/product-hero-3d.html` (your real product photo in a 3D studio with shadow, reflection and parallax, label untouched). 2026-12-05: SKILL.md became a short core (the owner's decisions, the current defaults, the standard workflow and a router), with §1–§10 and the long decisions moved word for word into `reference/` files that load only when a task needs them (about a quarter of the old size); `timeline.py plan` makes the whole plan in one command. |
| `liquid-glass-3d-ui` | 3D motion and UI graphics in Liquid Glass, built in-house (2026-12-04): a tilt card with parallax depth and a light sweep, a Myth → Fact flip card, a 3D phone with thickness, a scrolling list and a tap, a fold-out checklist, an isometric layer stack, a 3D card carousel, isometric 3D bars with counting numbers and a rolling word prism (`nutrition-hub-white-glass/templates/ui-3d.html`). Overlays get real glass over your footage. It comes with a QA contact-sheet script (`scripts/ui3d_sheet.cjs`: safe area, sources, sound cues, small text), the full parameter and craft references, and skill-creator test cases (`evals/`). |
| `molecular-film` | Blender-grade protein and enzyme films from real PDB / AlphaFold structures with the [Molecular_Animation](https://github.com/AmadeusBio-ai/Molecular_Animation) framework (Apache-2.0, pinned commit), given the Liquid Glass look. Needs Blender 5.2 and a GPU, so it runs on your own machine. |
| `use-3d-software` | Exact Blender 5.x and three.js steps for realistic materials, glass, lighting, HDRI, depth of field and headless renders. Vendored from [codepawl/creator-generalist](https://github.com/codepawl/creator-generalist) (MIT). |
| `cinetic` | Premium launch, product and promo films from code, held to measured gates (words in the middle, one element carried, hidden cuts, copy check, forensics). Vendored from [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) (MIT) @ f4bbfc8, found on prompt-motion.com; its description defers to the Liquid Glass skill. |
| `product-film` | A product film built on the brand's own design system and cut to music on measured beats (Remotion). Vendored from [Rieranthony/product-film-skill](https://github.com/Rieranthony/product-film-skill) (MIT) @ fe11efc. |
| `video-shotcraft` | Cinematic product videos with Remotion: 124 shot-recipe cards with demo source, the Ink Press promo template, beat sync, and Freesound SFX search and alignment. Vendored from [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (Apache-2.0) @ 1152363 without its music and template sound files (see its SOURCE.md); its description defers to the Liquid Glass skill. |
| `camera-3d-captions` | Captions in 3D around a talking head: depth groups, a hero word behind the head, a ring of words (HyperFrames). Vendored from [heygen-com/hyperframes-community-skills](https://github.com/heygen-com/hyperframes-community-skills) (Apache-2.0) @ ba7a0bb. No camera zooms on Nutrition Hub reels. |
| `shorts` (folder `claude-shorts`) | Long video → vertical short clips: faster-whisper transcript with word timings, Claude scores and offers the best moments, you pick, ffmpeg cuts and exports. Vendored from [AgriciDaniel/claude-shorts](https://github.com/AgriciDaniel/claude-shorts) (MIT) @ a369fad; brand captions replace its Bold/Bounce/Clean styles. See its SOURCE.md. |
| `manim-composer`, `manimce-best-practices`, `manimgl-best-practices` | Plan and build animated science and maths diagrams with Manim (3Blue1Brown style). Vendored from [adithya-s-k/manim_skill](https://github.com/adithya-s-k/manim_skill) (MIT) @ cef0450. |
| `text-to-lottie` | Lottie (Bodymovin JSON) animations from a text brief: icons, loaders, stat counters, lower thirds, diagrams, with the local Skia Skottie player in `player/`. Vendored from [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie) (MIT) @ 3c72912 without its README GIFs. |
| `openmotion` + 8 `openmotion-*` skills | The OpenMotion Cloud studio (director, production, templates, recreate a reference, media, design, games) through its hosted MCP server with OAuth. Vendored from [nexu-io/openmotion](https://github.com/nexu-io/openmotion) (Apache-2.0) @ 49f69b4, skills only. It uploads your media to their cloud and its AI generation spends credits, so it is used only with your OK, from your own app. |
| `halfsize` | Compress a finished video to an exact size cap (WhatsApp 16 MB, Gmail, Outlook) and report the measured quality. Vendored from [YKLovePython/halfsize](https://github.com/YKLovePython/halfsize) (MIT), pinned to v0.2.0. See `skills/halfsize/SOURCE.md`. |
| `promo-video`, `photo-slideshow`, `product-demo-video` | Remotion skills for the store: a sale or price-drop reel (discount reveal, was-to-now strike-through, promo code, countdown, CTA) from product and offer data; a photo slideshow with Ken Burns moves and cuts on the beat; a product or app demo from screenshots with a cursor and zooms. Vendored from [iart-ai/ecommerce-video-skills](https://github.com/iart-ai/ecommerce-video-skills) (MIT) @ 18bdc66 on 2026-12-10. |
| `ad-creative-video`, `testimonial-video`, `launch-video` | Remotion skills for ads: A/B variants of one ad from a CSV of hooks, offers and CTAs with multi-aspect export; a review or testimonial video (real reviews with the customer's OK only); a launch or product-drop teaser. Vendored from [iart-ai/ad-video-skills](https://github.com/iart-ai/ad-video-skills) (MIT) @ b4375b4 on 2026-12-10. |
| `motion-promo-reels` | Promo reels made by code (canvas, ffmpeg, numpy), one per product in a batch, each with its own plan so they don't look alike. Vendored from [david-d2c2/motion-promo-reels](https://github.com/david-d2c2/motion-promo-reels) (MIT) @ 3a6a125 on 2026-12-10. Its voice-over (ElevenLabs or OpenAI) is paid: only with your OK. |
| `motionmaxxing` | Motion direction and critique: one idea only the brand could own, a seek-safe GSAP runtime with curves measured from 53 pro recreations, and scripted review gates (`look.py`, `lint.mjs`). Vendored from [Tejashmakwana/motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) (Apache-2.0) @ 8c8ec0f on 2026-12-10 without its 14 MB of README media. Its ElevenLabs voice and image plates cost money (your OK only), and it never fetches or redraws the logo for us. |
| `business-motion-film` | A premium short commercial for a real business, with code-built motion and an independent-critic loop (the Gauntlet). Vendored from [echris6/motion-video-kit](https://github.com/echris6/motion-video-kit) (MIT) @ e4b1c00 on 2026-12-10; its film was the most readable at phone size in the 16-film test. Its AI footage spends credits: only with your OK. |
| `opus-5-5-video-templates` | 30 free motion-graphics templates (launch film, app promo, ad, demo, explainer, logo reveal, brand film) to rebrand and render locally with HyperFrames. Vendored from [lumian2015/opus-5-5-video-templates](https://github.com/lumian2015/opus-5-5-video-templates) (MIT; fonts OFL, GSAP standard licence) @ 79bbf5b on 2026-12-10. The demo brands and photos are fictional and AI-made: swap in real product photos. |

**Keep skill descriptions short** (tuned 2026-12-05). Claude Code shows every skill's description in one list with a
budget of 30,000 characters (1 % of the context). With this repo's skills, the plugins and the account skills there
are 199 skills; a skill past the budget is listed by name only, and a skill without a description rarely gets picked.
On 2026-12-05 six of this repo's skills had lost their descriptions (`openmotion-recreate`,
`openmotion-template-to-video`, `openmotion-video-to-template`, `product-film`, `text-to-lottie`, `video-shotcraft`).
The 24 descriptions were cut from 20,795 to about 10,000 characters and all of them show again. Rules for a new or
updated skill:

- The description says only what the skill does and when to use it (about 300–500 characters, never over 1024),
  ending with "For Nutrition Hub, load nutrition-hub-white-glass first." and the one brand rule that matters most.
- Where it came from (repo, commit, licence), the full brand notes and any cost or privacy warning go in a
  **Nutrition Hub notes** line at the top of the skill's body. It loads whenever the skill is used.
- Check it in a fresh session: `claude -p "hi" --debug-file d.txt` prints "Skill listing over budget: N skills, X
  chars", and the Skill tool's list shows which skills appear by name only.

## Project plugin (`.claude/settings.json`)

| Plugin | What it adds |
|---|---|
| `hyperframes@hyperframes` | HeyGen's HyperFrames skills (Apache-2.0): editable HTML-to-video projects, the CLI, the block registry, media, captions and Remotion ports. Claude Code offers to install it when you open this repo. Its main skill asks before sending HeyGen a usage note; say no to skip. |
| `remotion@remotion` | Remotion's official Claude Code plugin (MIT, from [remotion-dev/claude-code-plugin](https://github.com/remotion-dev/claude-code-plugin)): best practices, captions, multimedia, 3D, rendering and Studio skills for videos in React. Claude Code offers to install it when you open this repo. Remotion itself is free for individuals and companies of up to 3 people; bigger companies need its company licence. |

## Project MCP servers (`.mcp.json` at the repo root)

| Server | What it adds |
|---|---|
| `openchatcut` | [OpenChatCut](https://github.com/0xsline/OpenChatCut) (AGPL-3.0, use v0.2.17), a local video editor with a multi-track timeline. Claude Code edits an open project through a draft that you approve inside OpenChatCut (`approvalMode: "manual"`); it can't export, generate, delete or publish. No remote telemetry was found; AI calls go only to services you add keys for. It needs OpenChatCut running on your computer (`localhost:5199`): see `skills/nutrition-hub-white-glass/reference/openchatcut.md`. Nothing of its code is copied into this repo. |
| `blender` | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) (MIT), pinned to 2.2.7. Claude Code drives a running Blender on your computer: it reads the scene, builds and lights it with Blender Python, looks through the camera and renders. Telemetry is off (`DISABLE_TELEMETRY`) and safe mode is on (scripts can't touch files, programs or the network). It needs Blender, uv and the add-on on your computer: see `skills/nutrition-hub-white-glass/reference/blender-mcp.md`. Claude Code asks you to approve it the first time you open the repo. In a cloud session it has no Blender to reach. |

## Companion installed on your own computer

| Tool | What it adds |
|---|---|
| [ghost-editor](https://github.com/kurbaitaev/ghost-editor) (MIT, commit `d71bdb6`) | Added at the owner's request on 2026-11-25, after first being left out. Only two parts are used: its raw cut (the best take of each line from a long multi-take recording, voice smoothed, faces checked) and its BiRefNet person matte for the frame escape. Its styles, memes, stock fetching and Google B-roll check are not used. It needs an Apple-silicon Mac: see `skills/nutrition-hub-white-glass/reference/ghost-editor.md`. Nothing of it is copied into this repo. |

## Plugins enabled from the Anthropic Directory

These were added from the plugin catalog on claude.ai, not from files in this repo:

- **IT Reelsmaker**: raw talking-head footage → finished 9:16 reel (pause and retake cuts, word-timed subtitles, face-aware layout, −14 LUFS).
- **Remotion**: the official Remotion skills.
- **Motion Reel**: product films and showreels rendered from code, with a contact-sheet critique loop.
- **ffmpeg-llm**: natural-language → FFmpeg commands.

## Considered and left out

From the 526 repos in `data/skills.json`, these were read and not added because they fight
the Liquid Glass rules or duplicate a plugin above:

- `Tejashmakwana/motionmaxxing` was left out here at first (it bans kickers, centred stat callouts, on-screen source notes and fades, which are core Liquid Glass components). The owner asked for the promo skills on 2026-12-10, so it is now installed above, with those bans marked as not applying to Nutrition Hub.
- `hughminhphan/motion-kit`: declares its motion rules override every other skill.
- `iart-ai/tiktok-video-skills`: recommends zoom punches, whip pans and spring "pop" captions, all banned here.
- `louisedesadeleer/cut-video`: macOS/Homebrew install; IT Reelsmaker cuts pauses and retakes.
- `remotion-dev/skills`: no licence file to copy under; the official Remotion plugin is used instead.
- `mromidev/claude-blender-skills`: realistic Blender drone, forest and car films; Windows-centred scripts and not supplement content. `use-3d-software` covers the Blender craft.
- `sunxiayi/make-blender-education-video-skill`: forces its own Kokoro voice, Arial subtitles and English-only narration, against your recorded Hinglish VO and Inter captions.
- The rest of `codepawl/creator-generalist` (characters, games, cutaways): renders through its own Crucible engine and MCP server; only its `use-3d-software` tool skill was taken.
