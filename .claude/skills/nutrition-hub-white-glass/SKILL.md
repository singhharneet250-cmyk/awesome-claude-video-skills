---
name: nutrition-hub-white-glass
description: Brand and motion system for Nutrition Hub Khanna (the "Liquid Glass Motion System"). Use for EVERY video edit or video graphic made for Nutrition Hub, whatever the tool (ffmpeg, HTML/Playwright, HyperFrames, Remotion, IT Reelsmaker, Motion Reel, CapCut, ManyMotions, Clipzi, OpusClip, Picsart and so on). That includes reels, shorts, product films, supplement explainers, captions, title cards, data callouts, lower thirds, thumbnails and end cards. Holds the original logo file (always use it, never redraw it), the palette, type, glass components, motion timings, caption style, footage grade, a tested render pipeline, realistic 3D molecule and product-hero templates, a caption generator, an automated delivery QA, and which companion skill or plugin to use for each job (this skill wins wherever they disagree).
---

# Nutrition Hub Khanna: Liquid Glass Motion System

A premium, science-led visual language for supplement education, product films and
high-retention fitness reels. **Clarity first. Depth second. Accent with intent.**
White-on-white layers, translucent surfaces, restrained red highlights and precise
3D graphics. Keep every frame clean, legible and editorial.

**Liquid Glass** *(owner, 2026-11-26)*: the system was called White Glass. The owner moved every glass surface to
liquid glass (clearer, light bending at a rigid rim, after Apple's Liquid Glass and the owner's reference) and renamed
the system in the docs. The palette, type and rules are unchanged, and the skill keeps its id
(`nutrition-hub-white-glass`, `?scheme=white-glass`) so every command still works. The name describes the look:
never use Apple's logos, icons or system controls in a Nutrition Hub video.
**Clear, liquid, glossy** *(owner, 2026-11-26, for every edit from now on)*: cards, chips and handles are **clear**
Liquid Glass (strength 0.9): see-through, with a thick rounded edge that bends the picture like a drop of water and
polished highlights. Text on the glass stays brand **ink** (owner's choice over iOS's white text). **No drop
shadows** under glass, chips, pills or stickers, and **no glow or shadow beside words** on them (caption words keep
their §6 legibility shadow).

`reference/playbook.png` is the source playbook. Look at it when in doubt. Everything
marked *(derived)* below adapts the playbook to video. Unmarked values come straight from it.

## How to use this skill (read only what the task needs)

This file is the core: the owner's standing decisions, the current defaults, the standard workflow and the content
rules. The details are in `reference/`, one file per part, moved there word for word on 2026-12-05 (the decisions' full
text on 2027-01-02, `reference/decisions.md`) so a task loads only what it uses. Section numbers (§1–§10) and decision numbers are unchanged: a pointer such as "§4 L", "SKILL.md §6"
or "decision 16" means the file in this table. Read only the file the task needs, and in a big file only the part
(find it with `grep -n`, then read those lines). Don't re-read a file already read in this conversation.

| Task | Read |
|---|---|
| The full text of a decision (the owner's words, dates, what it replaced) | `reference/decisions.md` (same numbers) |
| Check the whole system (tools, scripts, doc paths) before a job, or when something fails | `python3 scripts/doctor.py` (`--fix` installs what is missing) |
| The signature set: the fixed recipe of the next 10 reels, its caps and the review after them (decision 39) | `assets/signature.json`; `reference/decisions.md` 39 |
| Plan or edit a reel from footage (the usual job) | the standard workflow below, then `reference/workflow.md` (§9: edit.json, render commands, QA) |
| Open a reel in Adobe Premiere Pro (or DaVinci Resolve) to finish or re-cut it | `reference/workflow.md`, the export lines: `timeline.py export edit.json --to premiere` (2026-12-14) |
| Edit a reel on the phone in Premiere on iPhone (it can't open the Premiere XML) | `reference/workflow.md`, the export lines: `timeline.py export edit.json --to iphone` (2026-12-15) |
| A glass card, b-roll, orbit, frame escape, chat, motion kit, screen insert, cut-out, voice, 3D UI | `reference/components.md` (§4 A–P; its first lines list the letters) |
| Logo placement, colours and gradients, fonts and sizes | `reference/look.md` (§1 logo, §2 palette, §3 type) |
| Motion timings, transitions, moves, sound effects | `reference/motion.md` (§5) |
| Captions: style, colours, placement, `captions.py` | `reference/captions.md` (§6) |
| Sizes, safe zones, export and encode settings | `reference/formats.md` (§7) |
| Which companion skill, plugin or connector for a job | `reference/companions.md` (§10) |
| A PNG: an emoji, icon or sticker from open free sets, a photo cut-out, an SVG drawing | `python3 scripts/png_kit.py --help` (search, sheet, get, cutout, draw; licence beside every PNG) |
| Which script or template does what | `reference/files.md` |
| An effect the owner names ("Whip Slide", "Echo Stack", "Mic Blur") | `reference/effect-names.md` |
| Blend modes (Difference, Overlay, Screen, Multiply), Mode Switch, Comment CTA (R32) | `reference/effect-names.md` (Blend modes kit); `scripts/blend.py`, `templates/blend-kit.html` |
| The publishing pack: cover and text (carousel or thumbnail only when asked) | `reference/publishing-pack.md` (decision 16 in full) |
| A product image or post | `reference/product-images.md` (decision 21 in full) |
| A sport or Swiss poster (R31 design images) | `reference/effect-names.md` (Posters) and `templates/poster.html` |
| A ready reel brief to start from ("Asli ya Nakli?") | `reference/reel-recipes.md` |
| Directing a reel: the slate, the Director's brief, the Director's cut, the review after posting; hook, retention, the Director's report | `reference/direction.md` (§0 for the director's role) |
| A style from the owner's reference reels | `reference/style-references.md` |
| Colour of a take: scopes, skin tone, one colour, light on the face, the same look again (R43) | `scripts/grade.py --help`; all 50 editing skills and where they live: `reference/editing-skills-50.md` |
| A pro editor UI piece or footage effect (Money Card, Selection Tags, Mosaic Tiles, Tall Stack, Pixel Sweep...) | `reference/effect-names.md` (Pro editor pack), `reference/style-references.md` (R31) |
| A font pairing or font upgrade, or another font for a video | `reference/typography-pairings.md`, decision 26 (`assets/fonts/fonts.json`) |
| Picking the best take, cutting the pauses, the editor's polish pass (decision 35) | `reference/footage-editing.md` §1b |
| Voice effects by scene: the 14 effects, `voicefx.py plan` and `samples` (decision 36) | `reference/components.md` §4 O |
| Tested ffmpeg recipes for footage | `reference/footage-editing.md` |
| What to film for b-roll | `reference/broll-shot-list.md` |
| How a take was lit, a coloured side light, a lighting setup to film with | `reference/studio-lighting.md` (`scripts/light_read.py`) |
| Blender, OpenChatCut, ghost-editor | `reference/blender-mcp.md`, `reference/openchatcut.md`, `reference/ghost-editor.md` |
| Tools learned from prompt-motion.com and the owner's links | `reference/learned-tools.md` |

## Owner's standing decisions (read before every edit)

The current rule of each decision, newest owner word first, 2026-11-25 to 2027-01-02. **The full text (the owner's words,
dates, measurements and what each replaced) is in `reference/decisions.md` under the same number**: read a decision there
before you change it or when its detail matters to the job. The newest owner decision wins over an older one; decision 15
says which rules are fixed and which are defaults open to upgrades.

1. **Logo**: the original file only (`assets/logo/`), never redrawn or restyled, the name not repeated beside it. No end
   card or logo in an edit unless the owner says yes: offer it as a question.
2. **Background**: the real room stays; remove it only on the owner's ask for that video. The ink studio only when the
   owner says so; never offered unasked (2026-12-12).
3. **Glass**: clear Liquid Glass 0.9, liquid edge, gloss, every card a lens (about 1.14×), rose-to-ice tint, ink words; no
   drop shadows, no glow beside words. Over a talking head the style is asked per video (25).
4. **Logo Red** `#D30204` (highlight `#FC2B16`, deep `#940102`), measured on the logo's H; red type takes the H's gloss. Over
   footage the R33 role colours lead since 2026-12-20 (37); Logo Red stays on the logo's parts and under `"scheme": "house"`.
5. **Gradients** in brand colours on type, fills, icons, glass and captions; never on the logo, photos or video.
6. **Captions**: Roman script (Roman Punjabi for the owner), word-timed; never repeat a word that is big on screen (hand
   over to it); each line where the frame is clean, checked on stills; `"style": "strong"` when contrast is under 3:1.
   Default look: R33, one word at a time at the chest (37).
7. **Voice**: clear and natural (`voice.py`), never robotic.
8. **Export**: one file, x264 High CRF 14, preset slow, AAC 320k, -14 LUFS, sent as a download link in the private reels
   repo (2026-12-17; no CRF 2, no CRF 12 copy); a CRF 20 copy for WhatsApp on request. Ask for the original camera file.
9. **Plan first**: `timeline.py plan edit.json --stills` (beat chart, timeline drawing, stills, sheets), the final render
   only on the OK, no full-film render unasked, and say how long a render takes.
10. **Sound**: original music (`score.py`) and the SFX kit; licensed music, AI voice, AI b-roll or anything paid only on the OK.
11. **Claims**: a unit and a source on every number, authorised wording, no cure claims, a varied-diet line on supplements.
12. **Repository**: never remove the installed skills or plugins; `main` only on a yes; the owner's handle and phone
    only in the private reels repo (`brand-private.json`).
13. **Looks**: ask before each final render, with `timeline.py looks edit.json`: `liquid`, `aura-rose` or `aura-red`.
14. **Moves**: Whip Slide on 2-3 topic joins, one Slide Aside and Back (`slide.py`); no zooms, flashes or glitches,
    except Glass UI's 2 Glitch Cuts and 1 Light Wipe on joins (25).
15. **Fixed rules and upgrades**: fixed = the logo file, claims, nothing paid without the OK, the repo and privacy, plan
    first. Everything about look and craft is a default open to upgrades: offer **Upgrade** beside **Current** on the same
    still; a pick becomes the default from that date (recorded in `reference/decisions.md` 15); "only this video" = one-off.
16. **Publishing pack** after every final render: the cover (2160x3840) and `Publishing-Text.md`; a carousel or thumbnail
    only when asked. Read `reference/publishing-pack.md` first.
17. **Small text is bare**, no glass: sources 28 px or more, labels, notes and handles 30 px or more (`textsize.cjs`).
18. **Cards below the chest**, ending by y 1500 with their source line.
19. **Free space first** (`freespace.py`): glass on the calm side, bare words on the busy side; the bottom blur only while
    something sits low on a busy band.
20. **Voice ask**: A clean, B reverb throws on 2-4 words, or C scene voice FX (36), with a sound check; never reverb on the
    whole voice.
21. **Product images**: the frame-escape post (`product_frame.py make`); Instagram posts in `product_post.py` styles (keywords
    confirmed first, English only). Read `reference/product-images.md` first.
22. **The owner's ask overrides a default** for that job (say which default it sets aside); **upgrade yourself**: every
    plan carries an **Upgrade (recommended)**; adopt new references (measure, keep what serves, remake in the house look,
    test on the owner's footage, offer per video); offer, don't block; stills and posts are shown straight away.
23. **Ask for the real b-roll** the talk needs: `"need"` entries, first question in the plan card, with a stand-in.
24. **R25-R29 builds and Glass Type are options per video**, never defaults; type sized from the references; Frame Down or
    Frame Escape makes room for big numbers on a tight shot.
25. **Glass UI or House, asked every video** with the style sheet; the render waits for `"style"`. Glass UI (recommended):
    `glass-ui.html` scenes, clear glass 0.9 with medium smoke 0.55, white words, the reference's icon colours (Lucide only),
    every glass in the reel in the Glass UI skin, b-roll beats in the speaker's blurred room.
26. **Fonts per video** from `assets/fonts/fonts.json` (`"font"`), asked with a font sheet; the default is Inter Display with
    close letters (`inter-tight`) everywhere since 2026-12-24 (37).
27. **Every motion is glass**: glass fills from `brand.css`, `.nh-lens` over footage; no glass on glass.
28. **Glass UI room** behind every b-roll beat, transition and cut-out: the speaker's own room, blurred and dimmed.
29. **Ask before applying a new effect, tool or conversion** to a video: offer it on a still or sample, apply on the OK.
30. **High-quality UI**: vector HTML, `render.cjs --ss 2 --blur 4`, real glass; the R31 pro kit keeps the reference's exact
    style; each piece offered per video.
31. **Auto colour** (`"accent": "auto"`, `fx_pro.py palette`): on request only since 2026-12-20.
32. **Covers: ask first** (style, colours, letters, words, face). The panel cover is the reel cover (`cover_frame.py panel
    --three`); the face follows the topic; cut-out styles (`cover_cutout.py`; owner's five: quote, torn, ribbed, outline,
    poster; plus topic and bw3d), `cover_any.py` for one brief in any style; bright pairs on product images only; run
    `check cover.png`. The same entry lists Glass Icons and the R44-R46 kits (R44 used whenever the words call for it).
33. **Patch, never re-render**: `timeline.py patch edit.json --window a-b` for a change to part of a rendered reel.
34. **Claude directs the reels**: the slate, the Director's brief before the shoot, the Director's cut at the plan, a review
    after posting; every reel its own mix (`director.py`), except in the signature run (39). Read `reference/direction.md` §0 first.
35. **Claude edits the reels**: `takes.py pick` and `build`, the polish pass; nothing is shown until every check passes
    (lip sync, frames, captions, sound, phone playback), and what was changed is said in a line. Read
    `reference/footage-editing.md` §1b before picking takes.
36. **Voice FX by scene**: `voicefx.py plan` (14 effects, with limits); read `reference/components.md` §4 O first.
37. **R33 colour type** for reels: role colours (red `#F91C00` problem, blue `#01D0FE` answer, orange `#FE6301` topic,
    yellow `#FDCD01` money, white connectors), Inter Display tight everywhere, the Colour Stack in Blend Behind, captions
    one word at the chest 1.6x; `"scheme": "house"` brings back the earlier look. The room behind the speaker stays sharp
    (blur behind b-roll only); colours follow the wall; Smoked Glass UI. Options per video with a still: light rooms with
    the 3D camera, the living room, ray-traced glass rooms (`bg_camera.py --bg glass:...`: daylight, shelf, glow, wave,
    spikes, and since 2027-01-02 reed, hammered and fade from the owner's glass pictures), Canvas Story, the Flow Kit, the
    50 editing skills (`reference/editing-skills-50.md`).
38. **Colour grading measured** on every image, cover, post and video before it is sent: real blacks and whites, no cast,
    one level across products or takes; label, logo and skin colours untouched.
39. **The signature set, frozen for 10 reels** (2027-01-02, "Fix everything"): every new reel gets `"preset": "signature"`
    (`assets/signature.json`): Colour Stack hook, one smoked Glass UI card below the chest with its source, Stat Card or
    Headline Wall proof, Whip Slide joins (at most 2), one-word chest captions, real b-roll on the blurred room, the Comment
    Pill to end. The plan's one tap approves it: no style, look or font questions for those reels (25, 13, 26 set aside).
    About 70 % signature and 1-2 fresh pieces a reel (34's 35 % target set aside); at most 2 attention tricks a reel
    (Glitch Cut, Light Wipe, Streak Whip, Zoom Blur Cut, Burn Change, Pixel Sweep, X-ray Flash, Colour Drain); glass rooms
    only behind hooks, b-roll and products. After reel 10, the review with the owner's numbers decides the recipe.
    The rest of the toolbox is the special-occasion shelf (launches, product films, the owner's asks). `"preset": "none"`
    gives one reel its own mix; a reel rendered before 2027-01-02 keeps its look on a patch.

## Current defaults (one row per default)

What every edit uses unless the owner says otherwise. When the owner picks an upgrade (decision 15), change its row
here and add the dated line under decision 15; "only this video" changes neither.

| Part | Current default | Since | Rule |
|---|---|---|---|
| End card and logo | left out; offered as a question | 2026-11-27 | 1 |
| Background | the real one; removed only on the owner's ask (the ink studio, `--bg ink`, only when the owner says so; 2026-12-12) | 2026-11-25 | 2 |
| Blurred room | behind b-roll graphics only; the room behind the speaker stays sharp (`"room_blur": "broll"`) | 2026-12-29 | 37 |
| Glass | clear Liquid Glass 0.9, lens 0.12 (about 1.14×), rose to ice tint, ink text, no shadows or glow; Glass UI: clear 0.9, no tint, medium smoke 0.55 (`"glass_smoke"`), white words; every moving part glass (glass fills, `.nh-lens`); in Glass UI every b-roll beat, transition and cut-out on the blurred room | 2026-12-13 | 3, 25, 27, 28, §4 A |
| Signature set | every new reel: the recipe in `assets/signature.json`, approved with the plan's one tap; 10 reels, then the review | 2027-01-02 | 39 |
| Style over a talking head | signature reels: Glass UI, medium smoke, by the recipe (39); otherwise asked before every video, with the style sheet: Glass UI (recommended; `glass-ui.html`, icon tiles, Glitch Cut, Light Wipe; every other card, the 3D UI and the motion kit in the Glass UI skin, b-roll beats in the speaker's blurred room) or House Liquid Glass; the render waits for it | 2026-12-11 | 25 |
| Accent | R33 colours by role on type and graphics over footage: red `#F91C00` problem, blue `#01D0FE` answer or place, orange `#FE6301` topic or question, yellow `#FDCD01` money, white connectors; Logo Red `#D30204` stays on the logo's own parts; `"scheme": "house"` = Logo Red key | 2026-12-20 | 37, 4, §2 |
| Gradients | brand ramps on type, fills, icons, glass and captions | 2026-11-26 | 5, §2 |
| Type | Inter Display, letters close, in every effect, card and caption (`inter-tight`: key Bold, small words Medium; Outfit before 2026-12-24); another free face per video (`"font"`, asked in the plan) | 2026-12-20 | 37, §3, 26 |
| Big type, ribbons, beams | the Colour Stack (`pro-colorstack`): just above the head, foot tucked behind it, in Blend Behind (auto mode that keeps each colour's hue; `"blend": "normal"` = solid); under `"scheme": "house"` the white scheme at 70 % with red from the logo's H | 2026-12-20 | 37, 15 |
| Cover | the panel cover with a smile (`cover_frame.py smiles`, `frame --no-escape`, then `panel --three`): white side, stacked headline, cracked red panel; the editorial cover on request | 2026-12-26 | 32 |
| Captions | R33: Inter Display Bold (Outfit before 2026-12-24), white, one word at a time on hard cuts, at the chest, 1.6x, bare, Roman script, never repeating a big word on screen; under `"scheme": "house"`: Inter Display Bold 63, about 3 words beside the head (Glass UI: typed in, light red key word) | 2026-12-20 | 37, 6, 25, §6 |
| Look | signature reels: `liquid` by the recipe (39); otherwise asked before each final render: `liquid`, `aura-rose` or `aura-red` | 2026-11-28 | 13, 39 |
| Cards | below the chest, above y 1500, glass on the calm side (`freespace.py`) | 2026-12-03 | 18, 19 |
| Big numbers and words | room made on a tight shot: Frame Down (`--frame down`) or Frame Escape | 2026-12-10 | 24 |
| Small text | bare, no glass; sources 28 px or more, labels and notes 30 px or more | 2026-12-03 | 17 |
| Bottom blur | only while something sits low on a busy band | 2026-12-03 | 19, §4 E |
| Moves | Whip Slide on 2-3 topic joins (signature reels: at most 2), one Slide Aside and Back; at most 2 attention tricks a reel in all (39; Glitch Cut, Light Wipe and the rest); no zooms | 2027-01-02 | 14, 25, 39, §5 |
| Voice | `voice.py` on every take; ask A clean, B reverb throws or C scene voice FX (`voicefx.py plan`), with a sound check | 2026-12-19 | 7, 20, 36 |
| Music and SFX | original `score.py` (`"music": {"mood": "drama", "under": 14}`) and the SFX kit | 2026-12-03 | 10, §9 |
| Export | 1080x1920 30 fps, one file at CRF 14, preset slow (the one sent, as a download link; no CRF 2), AAC 320k, -14 LUFS | 2026-12-12 | 8, §7 |
| Publishing pack | cover 2160x3840 + the text; carousel (2160x2700) and thumbnail (3840x2160 JPG under 2 MB) only when asked | 2026-12-13 | 16 |
| Product image | the frame-escape post, 2160x2700 | 2026-12-04 | 21 |
| Instagram product posts | eight styles that adapt to the product (`product_post.py`), glass cards, English only, nothing under 28 px at 1080 wide | 2026-12-24 | 21 |
| B-roll the talk needs | asked for: `"need"` entries, first question in the plan card | 2026-12-10 | 23 |
| Owner's asks and upgrades | an ask overrides a default for that job; every plan carries an **Upgrade (recommended)** beside **Current** | 2026-12-10 | 22 |
| UI pieces | vector HTML, `render.cjs --ss 2 --blur 4`, real glass; fx_pro.py pieces in the `r33` theme (R31's reference look with `"theme": "reference"` or `"scheme": "house"`) | 2026-12-20 | 30, 37 |
| Key colour of the R31 pieces | the R33 roles (decision 37); `"accent": "auto"` (picked from the take, fresh per video) on request | 2026-12-20 | 37, 31 |

## Standard workflow (every reel from footage)

0. **Direct** (decision 34): before the shoot, the slate and the Director's brief for the reel the owner picks
   (`reference/direction.md` §0); the owner films from it. When footage arrives unbriefed, direct it from step 4 on.
1. **Probe:** at a session's first job, `python3 scripts/doctor.py --quick` (the whole system in 2 s; `--fix` installs what is
   missing; 2027-01-02). Then `python3 scripts/encode.py check take.mp4`; below full HD, ask for the original camera file first. Check
   the logo's sha256 (§1).
2. **Voice:** `python3 scripts/voice.py take.mp4 clean.mp4`.
3. **Words:** `python3 scripts/transcribe.py IMG_*.mov --out-dir words/` (2026-12-17): AI4Bharat IndicWhisper Punjabi
   (MIT; it replaced Whisper's Punjabi mode, which garbled 4 of 10 takes, and the Hindi pass) gives word timings and a
   draft Roman Punjabi spelling per word; polish the words against what was said, then `{top}`/`{low}` on each .srt
   cue where the frame is clean (decision 6). `--lang hi` or `en` for Hindi or English talks.
   **Pick and cut** (decision 35, 2026-12-19), whenever there is more than one take or a take with retries:
   `python3 scripts/takes.py pick script.txt IMG_*.mov --out-dir picks/ --words-dir words/`, show `takes.md` and
   `takes.jpg`, then `python3 scripts/takes.py build picks/takes.json --out body.mov`. Run `voice.py` on the body and
   caption from `body.words.json`.
4. **edit.json:** the take and every track (b-roll, overlays, captions, moves, SFX, music, look); card places from
   `freespace.py` (decisions 18, 19). Use effects by the owner's names (`reference/effect-names.md`). Each moment
   that needs footage you don't have (an event, a place, an activity) goes in as a `"need"` b-roll entry (decision 23).
5. **Plan:** `python3 scripts/timeline.py plan edit.json --stills`. `preflight.py` runs inside it (owner, 2026-12-25: "Upgrade yourself to remove every errors"). Fix every FAIL and Director's fix, then run it again. On a light wall set `"room_tone": "light"` so the Paper Cut beats sit in the light blurred room (night scenes keep `"room_tone": "dark"` on the beat).
6. **Ask once:** show the files `edit.plan.md` lists (beat chart, timeline drawing, stills, style sheet, look sheet,
   font sheet) and ask all of its questions in one question card: the style (Glass UI or House, decision 25), what to
   send for studio quality, b-roll to upload (decision 23), the look, the font (decision 26), voice A or B (send the
   A/B sound check), end card or logo, and any **Upgrade** beside **Current**. Say how long the render will take.
   Signature reels (decision 39): the card is one tap for the recipe, plus only what is new (studio quality,
   b-roll, the 1-2 fresh pieces); the style, look and font sheets are skipped.
7. **Render on the OK only:** `python3 scripts/timeline.py render edit.json` writes the one delivery file (CRF 14)
   and runs `qa.py` (with the reel's key colour, `--accent`) and the reel check (`timeline.py verify edit.json`,
   2026-12-17): captions on a card or the face (each card's own pixels at that moment, from the card files the render
   listed in `timeline_work/overlays.json`, 2026-12-19), a hidden face, flashes, the bottom bar and right rail, card
   bodies below y 1500. A "may sit on a card" line was measured by the card's whole-life box only (its files not
   found): look at the frame before changing anything. Fix every real WARN with a patch before sending. Send its download link (in the private reels repo). A later change is a patch
   (`timeline.py patch edit.json --window a-b`, decision 33), never a full render.
8. **Publishing pack** (decision 16, `reference/publishing-pack.md`).

For graphics-only pieces (title cards, explainers, 3D), start from a template (`reference/files.md`) and render with
`scripts/render.cjs` (§9 step 5); the plan-first rule still holds.

## 8. Content rules (evidence-led)

- Every number shows its **unit** and an on-screen **source note** ("Source: …").
- Never invent statistics, doses, studies or results. If the user gives no source, ask, or
  put `[SOURCE NEEDED]` in the draft and flag it.
- No cure, treat or guarantee claims, and no before-and-after promises. Keep the tone calm and factual.
- The copy in the templates is example content (the ISSN creatine position stand). Replace it.
