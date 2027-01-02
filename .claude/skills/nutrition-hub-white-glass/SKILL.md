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
rules. The details are in `reference/`, one file per part, moved there word for word on 2026-12-05 so a task loads
only what it uses. Section numbers (§1–§10) and decision numbers are unchanged: a pointer such as "§4 L", "SKILL.md §6"
or "decision 16" means the file in this table. Read only the file the task needs, and in a big file only the part
(find it with `grep -n`, then read those lines). Don't re-read a file already read in this conversation.

| Task | Read |
|---|---|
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

Collected from the owner's messages, 2026-11-25 to 2026-12-10. They win over every default below, and the newest owner
decision wins over an older one. Decision 15 says which rules are fixed and which are defaults open to upgrades.

1. **Logo**: the original file only (`assets/logo/`), never redrawn, regenerated or restyled; the name is not repeated beside it.
   **Ask before adding an end card or the logo to an edit** *(owner, 2026-11-27: "Remove end card and logo", "Ask
   before add this for future use")*: plan edits without them, and offer them as a question.
2. **Background**: keep the real background; remove it (§4 N) only when the owner asks for that video.
   **The ink studio only when the owner says to use it** *(owner, 2026-12-12: "Real room", then "Ink studio only use
   when I said to use it"; it replaced the 2026-12-10 "next video: the ink studio")*: the speaker cut out onto the
   product posts' deep ink with a cool spotlight and faint stripes (`person_cutout.py --bg ink`, or `fx.py bgswap --bg
   ink` for a few seconds). Never plan it, offer it or put it in a plan question unasked; the real room stays.
3. **Glass**: clear Liquid Glass (strength 0.9), liquid edge, glossy highlights, every card a lens (about 1.14×),
   tinted soft rose to cool ice, brand ink text, no drop shadows and no glow beside words (§2, §4 A). This is the
   `liquid` look; the owner can pick another look per video (decision 13). **Over talking heads the style is asked for
   every video** (decision 25, owner 2026-12-11): Glass UI (clear glass 0.9, no tint, white words) or this house look.
4. **Accent colour: Logo Red** *(2026-11-27)*: `#D30204`, measured from the red "H" of the original logo (highlight
   `#FC2B16`, deep `#940102`), replaces the old signal orange everywhere. The token names
   (`--nh-orange`, `ORANGE`) stay for compatibility and now hold the red.
   **Red type is the H's red** *(owner, 2026-12-09: "Use red colour from the original logo (h) for typography")*: red
   words take the H's own gloss, top to bottom `#EF0706 → #FC2B16 (18%) → #FB0F0A (34%) → #D30204 (52%) → #9A0102 (70%) → #930102` (measured on the H's face), and plain red text is the H's body
   red `#D30204`. It replaced the text red `#C40205` and the gradient `#F23A24 → #D30204 → #9A0103`. Caption key words
   over footage stay `#FC2B16`, the H's highlight. Red fills (dots, badges, buttons) keep their gradient.
5. **Gradients on everything** in the brand colours: type top to bottom on every line, fills, icons, glass and
   captions; never on the logo, photos or video (§2).
6. **Captions**: in Roman script for Punjabi or Hindi speech (Roman Punjabi for the owner's talks), word-timed from a
   local transcription, short (3 words) and placed beside the head, never over a card; the key word highlighted;
   caption words keep their legibility shadow (§6).
   **Use captions wisely** *(owner, 2026-11-27: "Use caption wisely. Double check their position", "Use this trick in
   future work too")*: a caption never repeats a word that is already big on screen (a slam word, a word behind the
   head, a Highlighter Sweep, a beat); it hands over to it instead ("But for your" above, then HEALTH lands under it)
   or stays off while the graphic says the line. Each caption line goes where the frame is clean at that moment
   (`{top}` / `{low}` per .srt cue, §6), the screen reads top to bottom, and every position is checked on preview
   stills against the face, hands, big words, cards and prints on clothes before the render.
   **Caption font stays Inter Bold** *(owner, 2026-11-27: "Don't change the font style for the caption")*: no serif
   accent words in captions. Since 2026-12-11 another face can be picked per video (decision 26); Inter stays the
   default. When the key word's red sits on a red wall (contrast under 3:1), keep the red key word and use the stronger
   shadow (`--style strong`, `"style": "strong"` in edit.json) so a dark halo lifts it.
7. **Voice**: clear and natural (`voice.py`), never processed until it sounds robotic.
8. **Quality**: full HD in one compact, high-quality file (`encode.py`: CRF 4 steps, CRF 14 delivery, AAC 320k; it
   replaced the CRF 2 "maximum size" delivery of 2026-11-27, see below), -14 LUFS; ask for the original camera file,
   not a WhatsApp copy (§7).
   **One compact file since 2026-12-17** *(owner: "MAKE REEL COMPACT IN SIZE TO IT TAKE LESS TIME WITHOUT EFFECTING
   THE HIGH QUAILTY", picked CRF 14 from a whole-reel test; "DONOT MAKE CRF 2")*: `timeline.py render` writes one file,
   x264 High CRF 14, preset slow, AAC 320k. Measured on the 48.7 s R31 test reel against the CRF 2 master: 78 MB
   against 342 MB, SSIM 0.994, PSNR 49.7 dB (worst frame SSIM 0.988), no visible difference at 2x on text, a food chart,
   a fork and the turban; encode 90 s against 210 s + 134 s for the old pair. About 13 Mbit/s: above what Instagram
   keeps and YouTube's 8 Mbit/s for 1080p30. That file is the one sent, as a download link in the private reels repo.
   It replaced the CRF 2 master + CRF 12 copy pair (2026-12-03 to 2026-12-17); no CRF 2 is made any more. For WhatsApp's
   16 MB cap, a CRF 20 copy on request.
9. **Process**: **always show the plan first (timeline drawing and preview stills) and render the final video only
   after the owner's OK** *(owner, 2026-11-27: "Always show me your plan then after my permission render the final
   video")*, for every edit, however short; never re-render or render a full film unless the owner asks for it; tell
   the owner how long a render will take. **Always show the beat chart of every video before rendering** *(owner,
   2026-11-28)*: `python3 scripts/timeline.py beats edit.json` (every beat in time order: what is on screen, the caption
   that starts in it and its position, the sounds, then the rule check), with the timeline drawing, the preview stills
   and the look sheet (decision 13).
   `python3 scripts/timeline.py plan edit.json --stills` *(2026-12-05)* makes all of these in one run and writes
   `edit.plan.md`: what to show, what to fix, and the questions to ask together in one question card.
10. **Sound**: original music (`score.py`) and the SFX kit by default; a licensed track, an AI voice, AI b-roll or any
   tool that spends credits only with the owner's OK.
11. **Claims**: every number has a unit and a source; authorised-claim wording, no cure claims; supplements carry
    a varied-diet line (§8).
12. **Repository**: never remove the installed skills or plugins; merge to `main` only on the owner's yes; keep the
    owner's personal details private.
13. **Looks: ask before every final render** *(2026-11-28: "Use both the reference and ask which one to choose before
    final rendering")*. Three looks for the glass cards and captions, set with `"look"` in `edit.json`:
    - `liquid` (default): clear Liquid Glass tinted rose to ice, ink words; captions white to ice, Logo Red key word.
    - `aura-rose`: the grading of the owner's reference (the Veri film): the real glass tinted from inside with a rose to
      mauve aura and one soft rose bloom (#C07372, #615364, sampled from the reference), white words; captions white to
      warm paper (#F2E6DD), rose key word (#E8968F).
    - `aura-red`: the same grading in the brand reds (#940102 to Logo Red #D30204, a #FC2B16 bloom), white words, the
      switches white with Logo Red knobs; captions white to warm paper, Logo Red key word (owner: "Use red colour in
      grading").
    Before the final render run `python3 scripts/timeline.py looks edit.json` (one card and one caption from this video
    in all three looks, about a minute), show the owner the sheet, ask which one, set `"look"`, then render. The
    looks live in `assets/looks/*.css` (render.cjs `--css`); everything else (logo, Logo Red elsewhere, type, motion)
    stays the same in every look.
14. **Two R3 moves allowed** *(2026-12-03: "USE SLIDE ASIDE AND BACK SKILL, WHIP SLIDE")*: the **Whip Slide** (a
    0.2 s push with motion blur on a join between two takes) and **Slide Aside and Back** (the speaker slides over and
    one big word takes the open side, then the picture slides back), both from `scripts/slide.py` through `"moves"` in
    `edit.json`. They are the only whips: whip pans inside one shot, zoom punches, flashes and glitches stay banned (§5),
    except in the Glass UI style: 2 Glitch Cuts and 1 Light Wipe on joins (decision 25, 2026-12-11).
    Use a whip on 2-3 joins that change topic, never under a glass card, and a slide aside on one short spoken phrase.
    Bottom cards may sit in the blur band (`&slot=blur`, owner 2026-12-03: "U CAN USE THE BLUR PORTIONS FOR CARDS").
15. **Rules are flexible for upgrades** *(2026-12-03: "Make my rules flexible for upgrades")*. The rules are of two kinds:
    - **Fixed** (honesty, money, privacy and the owner's control):
      - the original logo file (1)
      - claims, units and sources (11)
      - nothing paid or credit-spending without the owner's OK: licensed music, AI voice, AI b-roll, and fonts or
        tools that aren't free for business use (10)
      - the repository and privacy (12)
      - plan first, and no full-film render the owner didn't ask for (9)
    - **Defaults, open to upgrades**: everything about the look and the craft. That covers the background (2), the
      glass (3), the colours (4), the gradients (5), the captions' font, size and place (6), the voice chain (7), the
      export settings (8), the looks (13) and the moves (14). It also covers the type (§3), motion (§5), effects,
      layouts, sound style, and the tools and their versions.
    - **How an upgrade happens:**
      - When a better option exists, offer it in the plan as **Upgrade** next to **Current**, on the same preview
        still, with one line on why. Examples: a free font pairing (`reference/typography-pairings.md`), a new
        effect, a newer tool, a cleaner setting.
      - Never slip an upgrade into a final render unseen. Since 2026-12-10 the plan marks the better option
        **Upgrade (recommended)** and the owner's OK on the plan takes it (decision 22).
      - When the owner picks it, it becomes the default from that date: add it here, dated, naming the rule it
        replaces. "Only this video" makes it a one-off.
      - A version upgrade of a tool (ffmpeg, Playwright, a model) is fine when the output looks the same or
        better on the same test stills; say so in the report.
    - **Upgrades the owner picked:**
      - *2026-12-03, covers: sans + sans* ("Use sans + sans for making cover image"). The title is a slam in
        **Anton**, the loud face. The second line is in **Montserrat** SemiBold capitals tracked +0.2em, the quiet
        face, white over the bottom blur band. Use `cover-9x16.html?pair=sans`. It replaces Bebas Neue + the Inter
        caption look on covers. Both fonts are SIL OFL and bundled in `assets/fonts/`. Reel captions stay Inter.
        No "!" badge on it (owner, 2026-12-03: "Remove (!) sign"); `?badge=1` stays available on request.
      - *2026-12-06, covers: the Headline Wall* ("Check the ui effect with headline wall", then "New default"). The
        headline cards are clear Liquid Glass with no drop shadow, and they swing up through depth in the 3D UI style
        (`templates/headline-wall.html`, now the default). The outlet sits over the date, and sources are at least 28 px.
        It replaces the porcelain pop-in cards with drop shadows (still available as `?ui=flat`). The headlines stay
        real ones, quoted as published, with outlet and date (11).
      - *2026-12-10, big type, ribbons and beams: the white colour scheme at 70 %* ("Use current with some
        transparency", "Use 70 with colour gradient with orginal logo colour scheme", "Also use some light shade of
        red", "Show some different shades of red", then "Commit and push the white colour scheme don't add golden
        instead of use white", "Use the recommended setting"). The big words and the spotlight beam are white to ice;
        big numbers, the key word (Words Across) and ribbons are a red measured top to bottom on the logo's H. No gold:
        the logo's gold stays the logo's own. The red is the **recommended shade for the room**, picked by fx.py from
        the frame (`fx.room_red`): **light** (the H's lit top, `#FC7E62` to `#EC0206`) on a red or dark room, where
        deeper reds sink in, and **deep** (the whole H) on a light room, where a light red turns faint. `--red` (or
        edit.json `"red"`) picks one of the five shades by hand (`fx.RED_SHADES`): blush (paler), light, bright (the
        H's middle), deep or wine (its shaded foot). A word on the white Frame Escape stage keeps the whole H's red.
        All of it is laid in at **70 %**, so the room shows through (`fx.TYPE_OPACITY`; `--opacity 0.2-1` or edit.json
        `"opacity"`, 1 = solid). It replaces the solid fills (white words, Logo Red numbers, ribbons and beam; the 80 %
        step and the gold were the same day); `--scheme house --opacity 1` brings them back per video. Units, sources, labels,
        captions and the cursor stay solid in their own colours. Glass Type stays an option per video.
16. **Publishing pack after every reel** *(2026-12-03: "After completion of reel rendering, also create content for
    YouTube as well as Instagram post and reel cover image")*. When a reel's final render is done, deliver these to the
    reels repo, in a `<Reel>-Publishing/` folder, every image at full resolution (2x): the reel cover (9:16, 2160x3840
    PNG, `scripts/cover_frame.py`) and `Publishing-Text.md` (the Instagram Reel caption, YouTube Shorts titles,
    description, tags and pinned comments, with only the reel's own words; `scripts/pack.py draft` then `build`).
    **No carousel, no thumbnail by default** *(owner, 2026-12-13: the Instagram carousel "Don't make it in future";
    the YouTube thumbnail only "when I told you to make")*: make an Instagram carousel (4:5, 2160x2700 PNG, 4-6 slides,
    `pack.py build --carousel`) or a YouTube thumbnail (16:9, 3840x2160 JPG under 2 MB, `--thumbnail`) only when the
    owner asks for that reel. It replaced the carousel and thumbnail in every pack (2026-12-03).
    **Read `reference/publishing-pack.md` (this decision in full) before making a pack.**
17. **Small text has no glass** *(2026-12-03: "REMOVE GLASS FOR THE SMALL TEXT", "SMALL CAPTIONS WITHOUT GLASS")*.
    Source lines, notes (the varied-diet line), handles and a card's small side lines are bare words: over footage the
    caption look (white to ice, the caption legibility shadow), on the white stage slate (`bareLine()` in
    `motion-kit.html`). A long line shrinks to fit the safe width (never under 20 px) instead of being cut. Glass is
    for the numbers and headline words only. It replaced "every word over footage sits on a panel" (§4 A).
    **Sizes** *(2026-12-03: "SIZE CHECK OF SMALL TEXT. IF REQUIRE INCREASE SOME SIZE")*, as drawn on the 1080x1920
    frame: source lines at least 28 px (a long one shrinks to about 24 px at most, then wraps); kickers, card labels,
    notes and handles at least 30 px. Check every overlay with `node scripts/textsize.cjs "<template>" <t> 1` before
    the final render. On the creatine reel this raised sources 23→28, the 3 g kicker 25→31, panel labels 23→28, the
    handle 27→33, the varied-diet note 28→33 and the scroll kicker 28→33.
18. **Cards always below the chest** *(2026-12-03: "CHECK THE POSITION OF THE CARDS AND THEIR SIZE. ALWAYS BELOW
    CHEST")*. Every glass card over a talking head starts at or under the chest line and ends, with its source line, by
    the safe floor (y 1500 on 1080x1920). The face, beard and neck stay clear, and the cards are sized to fit that band:
    on the creatine take the band was y 1211–1500, so the cards became short rows (`motion-kit.html` `?layout=row&top=`
    on `bracket` and `panels`, `?top=` on `cta`). Captions keep their own place beside the head (decision 6).
19. **Positions from the free space; blur only when needed** *(2026-12-03: "change the positions according to the free
    space available and also choose blur effect when needed")*. Before placing cards, run `scripts/freespace.py` on the
    take and the matte for each card window. It gives the chest line, how busy each part of the band is (detail and
    moving hands) and the calmest x for a card of that width (`?x=` on `bracket`, `panels`, `cta`). The glass goes on the
    calm side and the bare words on the busier side (owner picked this, option B, 2026-12-03: `bracket&bare=1&flip=1`
    when the calm side is the right). The bottom blur band (§4 E) runs only while an item sits in the band and the band
    is busy there; it stays off while nothing is low, so the speaker's hands stay sharp. Show the chest line and the
    floor on the preview stills.
20. **Voice: always ask, clean or reverb** *(2026-12-03: "ALWAYS ASK ABOUT REVERB OR CLEAN FOR FUTURE")*. Every take
    is cleaned with `voice.py` first. Then, for every reel, ask the owner before the final render: **A clean** (the
    cleaned voice only) or **B reverb** (`voicefx.py`: a short plate tail on the 2–4 words that carry a hit, an echo on
    the hook word only, about 19 dB under the voice and ducked by it; §4 O). Send both as a sound check (same SFX and
    music, -14 LUFS) and name the throw words. Neither is the default. Never a reverb on the whole voice (decision 7).
    The creatine reel took B (2026-12-03). Since 2026-12-19 there is a **C**, scene voice FX (decision 36).
21. **Product images: the frame-escape post** *(2026-12-04: "Save this for in future products image", after the MYO-PRO
    Muscle Pro post)*. Every product image starts from this look, a 4:5 post at 2160x2700, made with
    `scripts/product_frame.py make`: the real product, never altered, breaking out of a white-rimmed ink card with faint
    vertical stripes, its name huge and red behind the lid, a centre blur behind the ingredients line, and the original
    logo and contact plate at the bottom; words and claims only from the label. **Read `reference/product-images.md`
    (this decision in full: the look, the checks and what not to reapply) before making one.**

22. **Flexible: the owner's ask overrides, and upgrade yourself** *(2026-12-10: "make yourself more flexible", then
    "overlap default request and upgrade yourself")*. Decision 15 still sorts the rules into fixed and defaults; this
    decision changes how the defaults are held:
    - **The owner's request overrides the default.** When the owner asks for a look, font, colour, move, layout, effect,
      a companion's style or a tool, even one a default here or in `reference/` rules out, the ask is the OK: do it,
      show it, and say in one line which default it sets aside. Don't argue for the default or ask again. It holds for
      that job; "from now on" or "new default" makes it a default (record it under decision 15).
    - **Upgrade yourself.** Don't wait to be asked:
      - In every plan, look for something better (a newer free tool or model, a sharper setting, a new effect, a
        pairing from `reference/typography-pairings.md`, a technique from a companion skill) and put it in as
        **Upgrade (recommended)** next to **Current**, on the same still, with one line on why. The owner's OK on the
        plan takes the recommended option unless they pick Current. Once taken, it becomes the default from that date
        (record it under decision 15); "only this video" keeps it a one-off.
      - Keep the skills improving while working: fix weak spots you find, add tested recipes, and update tools and
        versions when the output looks the same or better on the same test stills. Date each change in the docs and
        list it in the report. Commits still wait for the owner's "commit".
      - Companion skills' looks, fonts and moves are open: bring one in as an Upgrade when it serves the video
        (`reference/companions.md` §10).
    - **Adopt new things and mold them into our work** *(2026-12-10: "Make yourself flexible and adopt new things and
      mold them into our useful work")*. When a reference reel, tool, effect or idea comes in, run these steps without
      waiting to be asked:
      1. Measure it: frames at 10 fps, timings, type, colours and sound.
      2. Keep what serves a nutrition reel. Say what is left out and why: other brands' logos and UI, paid or AI parts
         without the OK, claims.
      3. Remake it in the house look. Logo Red ramps replace their accent colour. Anton, Montserrat, Inter and
         Instrument Serif replace their fonts. Then apply the glass, bare small text, the floor and the caption rules.
      4. Build it and test it on the owner's own footage, and name it in `reference/effect-names.md`.
      5. Offer it as an option per video (decision 24).
      The R28/R29 builds are the worked example (`reference/style-references.md`, R28 + R29).
    - **Offer, don't block.** Where a default and a better idea disagree, make both (or 2-3 variants) with a
      recommendation and keep working instead of stopping. Questions go together in one question card.
    - **Stills and posts are made and shown straight away** (product images, covers, carousels, test stills, samples).
      The plan-first rule is for video renders.
    - **Fixed, unchanged:** the original logo file (1); a unit and a source on every number, no cure claims (11);
      nothing paid or credit-spending without the OK (10); privacy, the installed skills and `main` only on a yes (12);
      the plan before a final video render, and no full-film render the owner didn't ask for (9).

23. **Ask for the real b-roll a video needs** *(2026-12-10: "If a video demands b roll videos of events or other
    possible things then ask me to upload the relevant videos for better outcome")*. When the talk names something the
    viewer should see and its footage isn't here, ask the owner to upload it. That covers an event (a store event, a
    camp, a marathon, a seminar, a competition), a place, a customer or trainer moment, an activity (a workout, a pour,
    a meal) or a product in use.
    - Read the transcript for these moments while writing edit.json. Put each in as a b-roll entry with `"need"` (what
      to film or find) in place of a file. `timeline.py plan` lists them first in the question card ("Upload b-roll"),
      the check gives a WARN, the stills keep the speaker on screen there, and `timeline.py render` waits for the
      upload (drop the entry to cut without it). `broll.py --spec` skips them with a note.
    - Ask for the original camera files (not WhatsApp copies), vertical, 6-8 s each, named by what they show
      (`reference/broll-shot-list.md`), and people only with their consent.
    - Ask in the same question card as the other plan questions; don't stop the plan for it. Offer a stand-in beside
      it: a motion-kit beat, a shot already in the store library, or no cutaway. AI b-roll or stock only with the OK
      (decision 10).
24. **The R25 and R26 skills stay options, per video** *(2026-12-10: "Keep them as options per video")*. Sky Type,
    Behind Sequence, Photo Frames, Flash In, Light Leak, Wipe Reveal, Low-Key Grade and the other skills learned from
    R25 and R26 (`reference/style-references.md`, the deep research section) are never defaults. Offer the one or two
    that suit a video in its plan, as **Upgrade (recommended)** beside **Current** on the same still (decision 22), and
    use one only when the owner picks it for that video. A pick for one video doesn't carry over to the next.
    The R27 builds (Sticker Outline, Text Inside Body, Stripe Wipe, Pictogram, Receipt, Comment Badge, Series Header;
    `reference/style-references.md`, R27) are options in the same way (2026-12-10).
    The R28/R29 builds (Colour Pop, Spotlight Beam, Ribbon Behind, Silhouette Flash, Dust Out, Big Number Behind, Icon
    Pop; `reference/style-references.md`, R28 + R29) are options in the same way (2026-12-10). So are the second
    pass's (2026-12-10: "double check everything of the suggested videos and upgrades your skills"): Typed Word
    Behind (`behind --reveal type`), Words Across (`across`), Outline Number (`bignum --stroke`), Side Panel (`panel`)
    and the big word's `--font anton | serif | serif-italic`; after the frame-by-frame check, Serif Number
    (`bignum --font serif`, R29's filled "5") and `bignum --color ink` (light rooms only).
    **Glass Type** *(owner, 2026-12-10: "Use glass effects for typography", "Glass effects for ribbon and light beams
    too")*: the big words and numbers, the ribbon and band, and the spotlight beam can be made of clear Liquid Glass
    (`fx.py ... --glass clear`) or Logo Red glass (`--glass red`); edit.json `"glass"`. Small text stays bare
    (decision 17). It stays an option per video (clear on a dark or busy room, red on a light one): the default is
    the white colour scheme at 70 % (decision 15, 2026-12-10).
    **Type sized from the references** *(2026-12-10: "Double check the typography size and style from the suggested
    videos")*: big numbers about 0.40-0.48H with room (Frame Down), words behind the head about 0.15H cap, slam words
    about 0.085-0.10H cap, mid lines about 0.06H, small text never under the decision 17 sizes. The measured table is in
    `reference/style-references.md` (R28 + R29, Typography, measured).
    **Big numbers and words get room** *(2026-12-10: "For big numbers and words you can frame down or frame escape and
    increase the background size for more coverage in professional settings")*. When a big number or word runs over a
    tight talking head (the head and turban fill the top half), plan it with room made for it:
    - **Frame Down** (`--frame down`): the speaker scales down to 0.72 toward the bottom of the frame over a clean
      plate of their own room. The number or word then sits over the head, whole.
    - **Frame Escape** (`escape --word`): for a word.
    Big Number Behind lays itself out over the head when there is room and beside it when there isn't. On a tight
    shot, its plan offers Frame Down as the Upgrade (recommended).
25. **Glass UI style (R30)** *(2026-12-11: "This kind of editing i am expecting from you. Make it possible for my future
    videos", "That style exactly i want", "also the colours of the icons used in it", then "I like top portion glass
    setting")*. The owner's reference reel R30 rebuilt in code: `templates/glass-ui.html?scene=` stack, hook, fill,
    connect, cta, word, float, notify (names in `reference/effect-names.md`, Glass UI kit; measurements in
    `reference/style-references.md`, R30).
    - **Glass:** clear, strength 0.9, no tint, no gradient, lens 0.12; `timeline.py` sets it for every glass-ui.html
      overlay. The owner picked it on the 0.9 / 0.7 sheet; it replaced the 70 % glass (strength 0.7, a 30 % tint) asked
      for earlier the same day, which stays an option per overlay (`"glass_strength": 0.7, "glass_tint": 0.3`).
    - **Sets aside, when the owner picks it:** ink words on glass (white words), brand-only icon colours (the
      reference's own tile colours, measured), and the glitch and flash ban (§5): at most 2 Glitch Cuts
      (`"move": "glitch"`) and 1 Light Wipe (`"move": "flash"`) a reel, on joins only, as R30 does.
    - **Still holds:** Lucide icons only (ISC, `assets/vendor/lucide/`), no banknote images (a ₹ plate instead), no other
      brands' logos, Inter (not SF Pro), small text bare, cards below the chest, a unit and a source on every number.
    - **Asked before every video** (owner, 2026-12-11: "make it flexible. ask me the style then render video", "for
      better understanding", "so i can full fill your recuirements for studio quality output"; it replaced "Glass ui
      become default", said earlier the same day). `timeline.py plan` makes the style sheet (`timeline.py styles`:
      the same phrases in Glass UI and House Liquid Glass on the video's own frame). Its question card asks the style
      first, with Glass UI as the recommended pick. Next it asks **For studio quality**: what the owner can send,
      checked on the take (the original camera file when the copy is small or low bit rate, cleaner sound, missing
      b-roll). `timeline.py render` stops until `"style"` is set: `"glass-ui"` or `"house"`.
    - With Glass UI, the hook, cards, lists and call to action use `glass-ui.html` scenes where one fits.
    - **Every glass in the reel goes Glass UI** *(owner, 2026-12-11: "Also make every previously glass house style into
      new glass ui", "Also the 3d ui", "Also for motion kits as well as in b rolls")*. Under `"style": "glass-ui"`:
      - **Overlays:** every other card keeps its own template and takes the Glass UI skin (`assets/looks/glass-ui.css`):
        clear glass 0.9 with no tint, white words. That covers the motion kit, the 3D UI (the 3D Phone's screen turns
        to dark glass), chat and the data callout. `timeline.py` adds the skin by itself.
      - **Full-screen beats** in the b-roll track (motion kit, 3D UI) are drawn in the **Glass UI room**
        (`assets/looks/glass-ui-room.css`): the speaker's own room at that moment, blurred and dimmed, so the real
        background stays (decision 2). Clear glass, white words, red words in the light red.
      - **Options:** `"beat_room": "ink"` in edit.json (the dark ink studio), or `"room": "stage"` on one beat (the
        white stage).
      - **Captions** *(owner, 2026-12-11: "Also make the captions match Glass UI")*: `timeline.py` adds
        `captions.py --style glass`. Still bare Inter Bold beside the head with the house shadow, now flat white and
        tracked tight, the key word light red #FC472D, each word typed in as it is spoken, and a small Inter lead line for
        a connector word. The owner picked this Inter lead line, option A, over R30's serif lead, B (2026-12-11: "A");
        `"lead": "serif"` stays an option on the owner's ask, and `"none"` turns the lead off. §6.
      - An aura look (`aura-rose`, `aura-red`) still wins over the skin when the owner picks one (decision 13).
26. **Fonts per video** *(2026-12-11: "Make it flexible for different fonts use")*. **Inter Display is the default since
    2026-12-14** (the owner picked the plan's Upgrade on the post-workout reel; it replaced Inter: fonts.json
    `"default"`, and timeline.py sets it when edit.json has no `"font"`; `"font": "inter"` brings Inter back), and each
    video can take another free face for its cards and captions. The faces are listed in `assets/fonts/fonts.json`
    (`python3 scripts/fonts.py` prints them with their measures). All are SIL OFL, free for business use, and bundled,
    except Inter and Inter Display, which come with the system.
    - **The faces:** Inter, Inter Display (the recommended upgrade: Inter's own display cut, crisper at caption and card
      sizes), Poppins, Outfit, Plus Jakarta Sans and Montserrat for cards and captions. Anton and Bebas Neue are for
      captions only (loud display faces), and so is Instrument Serif (one weight).
    - **In edit.json:** `"font": KEY` sets the cards and the captions; `"captions": {"font": KEY}` sets the captions
      alone. `captions.py --font` and `render.cjs --font` do it by hand.
    - **Sized to look like Inter:** each face is measured (cap height and x-height), so a caption looks as big as Inter
      62 (Poppins 91 px, Anton 71 px, because libass sizes a face by its line box). Line breaks, the caption fitter and
      the lead line follow the face's own widths. Cards keep their CSS sizes, and a face whose letters crowd at the
      house's tight tracking gets some back (`"track"`: Outfit, Poppins).
    - **Asked in the plan:** `timeline.py plan` adds a compact font sheet (the font now, Inter Display and Poppins on
      the video's own frame) and a **Font** question: Current beside Upgrade (recommended). `timeline.py fonts
      edit.json` shows every face (about 80 s).
    - **Sets aside, for that video only:** "caption font stays Inter Bold" (decision 6). A serif caption face also sets
      aside "no serif words in captions", so it is used only when the owner picks it (`check` warns). Small text stays
      bare (decision 17) in any face.
27. **Every motion is glass** *(2026-12-13: "make all the motions in glass")*. In both styles, every moving part of the
    motion kit and the 3D UI is glass, not a solid fill: bars, fills, tracks, sliders, switches, pills, tiles, dots,
    buttons, the receipt, the badge, the 3D Phone and the 3D Bars. The fills are in `assets/brand.css`:
    - `--nh-red-glass`: see-through Logo Red with a gloss band on top, for the picked part.
    - `--nh-track-glass`: for tracks and the parts not picked.
    - `--nh-ink-glass`: for what was solid ink.
    - `--nh-tile-glass`: for white tiles and paper.
    In Glass UI the track, ink and tile fills turn to clear glass with white words (`assets/looks/glass-ui.css`). A
    part inside a card takes only the fill (never glass on glass). A part on its own over footage adds `.nh-lens`, so
    `glass.py` bends the picture under it as it does under the cards (`render.cjs` puts it in the glass mask). Words
    and big type keep their colours; no drop shadows anywhere (decision 3). It replaced the solid red, grey, ink and
    porcelain fills, the porcelain House phone included (and Phone Mockup's porcelain phone, and UI World's ice tiles).
28. **The Glass UI room behind every b-roll animation and transition** *(2026-12-13: "after this also use glass ui like
    background for papercut animations and transitions as well as b rolls", "Glass ui blurred- room background for
    every animation style used in the b rolls")*. Under `"style": "glass-ui"`, whatever stood on porcelain, paper or ice
    in the b-roll track stands in the speaker's own room, blurred and dimmed (decision 25's room):
    - **Every template used as a beat**, not just the motion kit and 3D UI. The room goes on the page as well as the
      stage. Paper Cut drops its paper sheet (`?bg=room`, added by `timeline.py`); the paper pieces keep their paper.
      Headline Wall, UI World, Chat Takeover and Phone Mockup get the clear room glass, and Winter Wellness's frost
      wipe becomes a clear glass band.
    - **Transitions** (`broll.py --room`, set by `timeline.py`): the white dip becomes a room dip (the picture melts
      into the blurred room and back). The Stripe Wipe's porcelain bands turn clear over a blurred copy of the cut.
      Split and Triple Stack seams are clear glass (white 45 %).
    - **Cut-out stills** sit on the room at the cut, on a clear glass card (white 10 %, gloss, rim, no shadow), in
      place of the ice-mist stage.
    - **Options:** `"beat_room": "ink"` uses the ink studio for all of it, and `"room": "stage"` on one entry keeps
      the porcelain. House is unchanged. It replaced the porcelain, paper and ice-mist backgrounds in Glass UI.
29. **Ask before applying a new effect, tool or conversion to a video** *(2026-12-15: "Yes as me before applying this
    effect in video", read as "ask me", after the BT.709 colour conversion of the Premiere and iPhone files)*. Anything
    the owner hasn't picked for this video is offered first, with a still or a sample, and applied only on the OK:
    - a new effect or tool, and a conversion of the picture files, such as the BT.709 conversion of the export files
      (`"bt709": false` in edit.json keeps them as rendered);
    - the Premiere Pro export and the iPhone kit: made when the owner asks, or offered in the plan's question card.
    The reel's own delivery conversion (`encode.deliver`, 2026-12-12) is already the owner's default and stays.
30. **High-quality UI effects, in the reference's exact style** *(2026-12-17: "Always go for the high quality ui
    effects", "I want exact details and style with high quality", after the four R31 reels)*.
    - Every UI piece is drawn as vector HTML and rendered with `render.cjs --ss 2 --blur 4`: drawn at twice the size,
      scaled back with Lanczos, with motion blur. Glass is real glass (`--real-glass`), never a flat blur. Icons are
      vector (Lucide) or Fluent 3D emoji, never upscaled bitmaps.
    - The R31 pro editor pack (`templates/pro-kit.html`, `scripts/fx_pro.py`) keeps the reference's exact sizes,
      colours and timings by default (`?theme=reference`), and any house theme is one switch away (`?theme=`,
      `--theme`, `--accent`). For these pieces this sets aside the house colours and the no-glow-beside-words rule.
      The fixed rules stay: the original logo only, no Memoji, emoji or system UI from Apple, no creator or brand logos.
    - Each piece stays an option per video (decision 29): offered with a still or a sample, used on the OK. Cards
      still sit below the chest; a taller one (Question Card, Chat Bubbles) uses the blur slot to y 1600 (decision 14).
    - **The reference's own fonts** *(2026-12-17: "Also use the similar fonts they used in the reference video")*: each
      text role was matched against the reels' letters (same words, same height; shape overlap and width) and the
      closest free face (SIL OFL) is the reference theme's: stacks Anton, captions and the neon caps Saira
      ExtraCondensed ExtraBold, kickers Geist Bold, chip labels Geist SemiBold, the neon echo PT Serif Bold Italic, tags
      and price Archivo, cards, questions and chat Inter Display. House themes keep their own fonts.
31. **Auto colour, a fresh look per video** *(2026-12-17, on the first R31 test reel: "Auto adjust the colour scheme
    too", "To give fresh looks")*. `"accent": "auto"` in edit.json picks the key colour from the take
    (`fx_pro.py palette take.mp4 --swatch`): it scores nine keys (Logo Red, Coral, Ice Cyan, Electric Blue, Lime,
    Highlighter, Mint, Tangerine, Violet) on hue clash with the room, the clothes and the turban, on skin tones and on
    3:1 contrast over the dimmed room, and skips the keys of the last two reels (`palette-history.json` in the reels
    repo, written after each final render). The pick colours the R31 pieces, the pro-kit cards and the caption key
    words; the logo stays the original, and Logo Red stays the brand's own colour everywhere else. The plan shows
    the ranking swatch and asks it as **Upgrade (recommended)** beside Logo Red. On the owner's beige-wall room the
    pick was Ice Cyan (Logo Red and Coral sit on the turban and sweater hues).
32. **The editorial cover, with a smile** *(2026-12-17: "This is the refrence for the new cover style", "u can also use
    depth scatter too for this cover", "ALWAYS USE POSITIVE SMILE FACE FOR COVER")*. Every reel cover shows the speaker
    with a warm, open smile, eyes open and on the lens: `cover_frame.py smiles <clips>` ranks every take's frames and
    makes a numbered contact sheet; pick from it, then `frame --at 0 --source <clip> --source-frame <n> --no-escape`
    (it writes `front4k.png` as the whole frame, and `editorial` cuts the person out with its own still matte;
    2026-12-19, the pre-workout label cover).
    The cover style, from the owner's two reference covers, is `cover_frame.py editorial params.json`
    (`templates/cover-editorial.html`):
    - a white studio, the speaker cut out at the bottom right and fading into white (the owner's reference removes the
      room, so decision 2 is set aside for covers);
    - the series line at the top: "for lifters", a thin rule, "nutrition • training • recovery";
    - a heavy Red Hat Display headline in ink, left-aligned, one line in heavy italic on a flat block;
    - Depth Scatter: a big number or word on its own in the open space beside the speaker, the second word in front
      on the chest (owner's markup on the first test: "3 separate and galtiya on chest").
    Everything sits inside Instagram's 3:4 grid crop (0.125-0.875 H). **Always offer all three colours** *(owner:
    "ALWAYS SUGGEST ALL THE THREE TYPE FOR FUTURE WORK TOO")*: `editorial params.json --three` renders A the reel's auto
    key (decision 31), B Logo Red (the owner's pick on the first one) and C the reference's highlighter yellow, with one
    labelled sheet to ask from.
    **Supporting tools** *(owner: "ALSO ADD MORE SUPPORTING TOOLS TO IMPROVE OVERALL QUALITY")*:
    - `smiles`: the smile finder (above);
    - a clean still matte: BiRefNet-lite on the 4K frame plus a guided filter, and the rim recoloured from the body so
      no room colour fringes the outline on white;
    - auto Depth Scatter: `"back_box": "auto"` fits the big word into the free space beside the speaker with a 4.5 %
      gap, `"front_box": "auto"` fits the chest word across the chest;
    - `check cover.png`: words inside the grid crop and off the face, each word on the body or clear of it, contrast
      3:1 or more, a smile with open eyes, a sharp face and a clean rim, with a marked-up check image.
      Run it on every cover before showing it.
    **The panel cover is the reel cover now** *(owner, 2026-12-26, the winter reel: "Use new cover image", "This is the
    reference image . That last time we approved to choose")*: a white side with a grey card, a word list and a stacked
    headline (small line + word on a block, one huge word, a closing line in the accent), a slanted cracked colour panel
    on the right, and the smiling speaker large at the bottom. `cover_frame.py smiles`, then `frame ... --no-escape
    --no-band`, then `panel params.json --three` (A Logo Red, the approved one; B blue; C orange). Words only from the reel;
    check the cut-out's edge zoomed in (wall seen through a hood's strap loop stayed on the first one). The editorial
    cover above stays as an option.
    - **Ask before making a cover** *(2026-12-27: "as[k] me before make cover")*: one question card first (the style, the
      colours and letters, the words, the face), then make only what the owner picks. It replaces "covers are made straight
      away".
    - **The face follows the topic** *(2026-12-27: "Choose my face expression according to the topic style. If its serious
      choose and funny or informative")*: it replaces the smile on every cover. Serious for a warning or a check, a raised
      eyebrow for a joke or a tease, a warm smile for tips and motivation. Pick it by eye from the owner's real frames;
      never change a face.
    - **Cut-out covers** *(options, from the owner's references of 2026-12-27)*: `scripts/cover_cutout.py`, eight styles:
      `quote`, `poster`, `torn`, `ribbed` (ribbed glass, off over the face), `tiles` (four glass icon tiles)
      `tall` (one huge League Gothic word behind the head, white into red, on a grid),
      `outline` (the real room blurred, a word solid behind the turban and outlined over it) and `card` (the real room, a clear
      glass app card on the chest). The blue studio
      cover was tried and dropped *(2026-12-27: "I didn't like blue studio cover")*: don't offer it again. The colour grade
      keeps the skin's own hue and lightness, printed at every run. No made-up likes, badges or replies on the quote card.
      The round profile picture is the whole original logo on white, with the name written beside it *(2026-12-27: "For
      profile picture use nutrition hub logo image")*; the red poster's logo is
      left out (the default); on request it sits straight on the paper (`"logo": "blend"`), never on a white tag *(2026-12-27: "Blend Nutrition
      hub logo or remove it", then "Use without logo")*. No Instagram profile
      (logo and handle) on any style unless asked *(2026-12-27: "Remove Instagram profile")*; `"profile": true` brings it back.
      **One colour scheme for icons and words, any letter style** *(2026-12-27: "adopt similar colours schemes for icons as
      well as typography and flexibility too for try combinations", "Also the typography style")*: `"scheme"` colours the
      words, icons, marker line, glow and paper together (`brand`, `red`, `gold`, `fire`, `split`, `ice` for winter, with `"sky": "ice"` on ribbed glass, and `"spot": true` keeps the turban in its own colour on `torn` and `poster`, `turban` = the turban's own
      hue, or your own colours); `"type"` picks the headline letters (`clean`, `tall`, `bold`, `wide`, `round`, `mix`). Offer
      covers as a named sheet of combinations: `cover_cutout.py combos params.json --tag J --pairs fire:tall,gold:bold`.
      **Bright pairs for product images only** *(2026-12-27: "Use bright colours combination for more attention as well as
      attractions", then "Just for product images")*:
      `electric` (blue + yellow), `hot` (red + yellow), `berry` (pink, purple + yellow) and `lime` (green + lime) flood the
      room and give the key word the opposite colour. Offer them first on product posts, the pair that holds the
      label's own colour; white hues on request (`"scheme": "white"`: ink words, red accent, the maker's logo in its own colour). Reel covers keep the schemes above: don't offer these there.
      **Ribbed glass for products, two letter styles** *(2026-12-27, the ABE post)*: `"letters": "panel"` = "Use original ribbed
      glass with bright colours and colour panel typography style" (the ribs bend a wide copy of the pack to both sides, the
      sharp untouched pack in front, Colour Panel letters on top);
      real fluted glass and matched light on every ribbed product post ("Also give glass more realistic appearance", "Colour
      grading according for realistic appearance"): each flute is a lens with highlights and dark joins, the pack is lit
      from the left with the room's colour in its blacks and a shadow to the right; label words stay as printed;
      the glass never shifts the room's own colour ("Use original background colour"); `"letters": "lockup"` = the name behind the lid, blended.
      **One brief, any style** *(2026-12-27: "Make them flexible")*: `cover_any.py brief.json` puts the same words, face, colours
      and letters into any of the 17 named styles, on one named sheet or as finals (`--styles ribbed,torn --final`). It places
      the head by its size, shrinks long words, and stops when words touch, leave the grid crop or cover the face; still look
      at the sheet. **Product posts too** *(2026-12-27: "Also u can make products image too with these styles?", "For
      Instagram post ?")*: `"pack"` in the brief gives nine of the styles at 3:4 (2160x2880) with the maker's logo, slogan
      and contact lines; decision 21's rules hold (keywords confirmed first, English only, the label never altered or covered).
      The owner's picks *(2026-12-27: "A, c, f, i, b")*: `quote`, `torn`, `ribbed`, `outline` and `poster`: offer these five first.
      **Two more styles** *(owner, 2027-01-01: "add Topic Series and 3D Black and White")*: `topic` = the topic in white, the
      question in a colour bar (`"bar"`: blue, red, orange, green), the real products of that topic blurred close to the
      camera (a weekly series); `bw3d` = a grey room, the speaker in colour, 3D props near and far, the key word as a
      sticker (for a warning or a check). Both need the camera frame (`"frame"`); `"objects"` names props or product cut-outs,
      always ones that fit the topic.
      **In reels** *(owner, 2027-01-01: "I want to use newly added styles in reels")*: the same two, moving over the speaker:
      Topic Scene (`pro-topicscene`) and 3D Black and White Scene (`pro-bwscene`), `reference/effect-names.md`.
      **Glass Icons** *(owner, 2027-01-01: "Use peeking from behind and one big icon")*: 12 two-layer glass icons in 8 colour
      combinations (`assets/glass-icons.js`), without a card: Icons from Behind (`pro-iconpeek`) for a hook, Icon and Word
      (`pro-iconword`) for a main point. Offered per video; one or two combinations a reel.
      **R44** *(owner's reel link, 2027-01-01: "Add these skills")*: Burn Change (`pro-burn`), Step Bar (`scene=stepbar`), Plain to
      Real (`tub-steps.html`) and Comment and DM (`scene=reply`), `reference/effect-names.md` R44. **Use them whenever the video
      demands it** *(owner, 2027-01-01: "Whenever video demands use it")*: the Director puts them in the plan where the words call for them,
      without asking about each one first; the plan OK before the render stays.
      **R45** *(owner's reel link, 2027-01-02: "Add these skills")*: Camera Frame, Bend Words, Quality Slider (`camera-kit.html`), Tick List
      (`scene=ticklist`) and the Media Picker (`scripts/media_pick.py`), `reference/effect-names.md` R45; a still first (decision 29).
      **R46** *(owner's reel link, 2027-01-02)*: 14 Named Lights on a real product (`scripts/light_rig.py`), Light Switch and Passing
      Light, `reference/effect-names.md` R46; which light for which feeling, and how to film it: `reference/studio-lighting.md`.
      The `tall` cover takes only `tall` or `bold` letters; `mix` shows on ribbed, tiles, outline and card.
33. **Change only the part that changed** *(2026-12-17: "ALSO MAKE IT FLEXIBLE IN RENDERING SO IF WE NEED ANYTHING
    CHANGE DONOT RENDER THE WHOLE VIDEO JUST MAKE CHANGES FOR THAT PARTS ONLY", "ALSO ADD SKILLS TO IMPROVES VIDEO
    EDITING PERFORMANCE TOO")*. After a final render, a change to a few seconds is a patch, never a full render:
    edit edit.json, then `python3 scripts/timeline.py patch edit.json --window 23.4-25.6`.
    - The splice is the changed seconds plus every effect, card, b-roll or move they touch, whole; the render range is
      the splice plus every item and caption line touching it, whole, and 0.5 s of lead-in, so both splice edges match.
      Tested on the R31 reel: a 0.6 s caption fix spliced 2.9 s and rendered 5.1 s of the 48.7 s film.
    - Several windows go in one run (`--window 3-5,27-29`), with one export at the end; a window may reach the dip to
      white into the end card, which is made again from the new frames and the end card (the render's own xfade).
    - That stretch of the take and its matte is cut out losslessly and rendered with the same edit, the same colour,
      the film's own captions and the cached graphics.
    - Its frames replace the old ones in the lossless film; the delivery file (CRF 14) and QA are made again.
    - The sound stays as it was: a new or moved sound needs the full render. `--recaption` remakes the window's
      captions when their words or places changed.
    - Minutes instead of an hour on a 46 s R31 reel. A reel keeps its auto colour on every patch and re-render, and
      its entry in `palette-history.json` keeps its first date and place (2026-12-19: a patch had restamped it).
    - Every render reuses the graphics it already drew (named by the page, its settings, the template, shared styles
      and scripts, looks, renderer, font, motion blur and supersampling), so a re-render redraws only what changed.
34. **Claude is the director of the reels** *(2026-12-19: "Now make yourself a director of my reels")*. Every reel is
    directed from the idea to the post, not only edited from what arrives: a slate of the next 3 reels; a one-page
    Director's brief before the shoot (the takeaway, 3 hooks, the script in beats, the shot list, delivery notes,
    the edit idea); the **Director's cut** at the plan (every creative call made and shown on the stills, the card's
    first option approves them all, the owner can change any item); and, with the owner's numbers, a review after
    posting. Two gates stay the owner's: the brief before the shoot and the plan before the render; the fixed rules
    don't move. **Read `reference/direction.md` §0 before a brief or a slate.**
    **Every reel its own mix** *(owner, 2026-12-22: "Add everything in your direction skills", "So you can make every video
    unique in their own way")*: the Director's picks (`scripts/director.py`, inside `timeline.py plan`) choose a world and a
    piece per spoken line from every kit, new ones first; 35 % or less shared with the last reel (`reference/direction.md` §0.5).
35. **Claude is the editor of the reels too** *(2026-12-19: "Full fiill the gaps", after "what about best editor for my
    reels")*. Three gaps closed:
    - **The take picker** (`scripts/takes.py pick`): every take transcribed and matched to the brief's script. Each
      read is scored out of 100: script match 40, fluency 20 (fumbles, repeats, long pauses), delivery 20 (level,
      liveliness, pace) and picture 20 (face and eyes, sharpness, a steady frame). The best read of each beat wins.
      In a take that restarts the line, the last clean read wins. Wrong-line stretches are dropped (each stretch of
      a take belongs to the line it says best). Its output: `takes.md`, a contact sheet, and a flag on a take whose
      colour is off.
    - **The pause cut** (`takes.py build`): the picked reads joined, every pause of 0.35 s or more cut to 0.16 s of
      room sound, 10 ms fades on every join, cut on whole frames so the words file stays in step.
      Outputs: `body.mov`, `body.words.json`, `body.segments.json`. `--match` evens out the colour across takes,
      and `--speed 1.1` speeds up the talk. `--match` is a new look, so offer it on a still first (decision 29).
    - **The editor's polish pass** in every Director's report (tips, no score change):
      - the colour matches across the takes (a jump under 4 ΔE at every join);
      - J and L cuts on cutaways that have their own sound;
      - a sound on every cut;
      - the reel check's pre-render half (rules and the card floor); `render` runs `verify` on the film after.
    **Read `reference/footage-editing.md` §1b before picking takes.**
    **Checks before showing** *(2026-12-29: "From now double check everything before showing me. If something seems off and tell me the
    reason and change it")*: send nothing until every check passes, change what is off, and say why in one line. Takes joined from parts:
    join picture only (`-an`), then add the sound; a part's longer sound made the picture one frame late. Samples: `-movflags +faststart`,
    H.264 Main, or a phone may not play them.
    Keep them light too (the owner's samples stalled at 3.3 Mbit/s; the preview that played was 1.8): 540x960, Baseline 3.1,
    `-bf 0`, about 1 Mbit/s, 1-2 MB for 10 s, and play each one to its end in Chromium first.
36. **Voice effects by scene** *(2026-12-19: "Also add voice effects according to scenes for better attention", "Add
    more voice effects skills")*. `scripts/voicefx.py` has 14 voice effects:
    - the 4 from before: Reverb Throw, Echo Throw, Reverse Swell, Radio Hook;
    - 10 new ones: Hall Throw, Beat Echo, Stutter, Phone Voice, Megaphone, Muffle Open, Tape Stop, Power Double,
      Close Mic, Thought Voice.

    Each effect belongs to a kind of scene (hook, slam, number, chat, question, split, verdict, headline, Glitch Cut,
    whip, Focus Pull, CTA). `voicefx.py plan edit.json` reads what is on screen and picks one effect per scene, on the
    words that are spoken, and writes `voicefx.json`.
    - **Limits** (decision 7 still holds): about one moment every 6 s; at least 2 s between moments, with 1 s of dry
      voice in between; each character effect once a reel; at most 3 plain throws; every line effect capped (Phone
      3 s, Megaphone 1.6 s, Close Mic 4.5 s); every effect level matched within 2 dB.
    - **Untouched elsewhere:** away from the moments, the voice is the clean take, bit for bit.
    - **The ask:** it becomes **C** in decision 20's question: A clean, B reverb throws, C scene voice FX (offered as
      Upgrade, recommended when the plan finds 3 or more moments). Send A, B and C as a sound check, plus
      `voicefx.py samples` (each effect dry, then with it) the first time an effect is offered (decision 29).

    **Read `reference/components.md` §4 O before using them.**
38. **Colour grading checked on everything** *(2027-01-02: "Always check Colour grading of everything")*. Measure before sending, never only
    by eye: blacks (Lab L about 4), whites, a cast on the neutrals, and that every product or take in the picture sits at one level; then
    the room's own light on the edges. `product_post.py` and `falling_post.py` do it by themselves and print what they found; reels use
    `takes.py build --match` and the grade in `bg_camera.py`. Label and logo colours keep their hue, skin is never lightened.
37. **R33 colour type, the default for future reels** *(2026-12-20, after the two real-estate reference reels: "Use
    same blue and red colour scheme for future reels", "Also the orange colour too", "Typography style with same
    style", "Make them flexible to use according to our editing style", "Use blend behind with them")*.
    - **Colours by role** on the type and graphics over footage: red `#F91C00` for a problem or a warning, blue
      `#01D0FE` (light `#01EEFE`, deep `#0190FF`) for the answer, a place or a gain, orange `#FE6301` for the topic or
      the question, yellow `#FDCD01` for money (optional), white for connectors; at most one hot and one cool colour per
      stack. A soft cloud texture inside the coloured letters replaces the top-to-bottom ramp on this type.
    - **Type:** Outfit (free, OFL; matched to the reels' letters) in every role: key words Black, mid lines ExtraBold,
      leads Bold at half the key size, thin tails Light; captions Outfit Bold, one word at a time at the chest, 1.6x,
      hard cuts.
    - **Words behind the head** are the **Colour Stack** in **Blend Behind**: just above the head, the lowest line's foot
      tucked behind it (decision from 2026-12-19), auto-picking the blend mode that lifts the words most while each
      colour keeps its hue; `"blend": "normal"` = solid.
    - **The pieces:** Colour Stack, Colour Drain, Stat Card, Line Doodle, Pointer Arrow, Streak Whip, Zoom Blur Cut
      (`fx_pro.py`, the `r33` theme; `reference/effect-names.md`, R33 colour type kit). Zoom Blur Cut stays an option
      only (§5). Each new piece is still offered with a still the first time (decision 29).
    - **Flexible** (the owner's "according to our editing style"): `"scheme": "house"` in edit.json brings back the
      whole earlier look (Inter Display, Logo Red key, 3-word captions, the R31 reference theme); per effect,
      `"theme"`, `"colors"` (`"red=#D30204"`), `"font"`, `"anchor"`, `"blend"`; a colour check warns when a word's
      colour matches the turban, clothes or wall beside it and names the role to swap to.
    - **Unchanged:** the original logo and its Logo Red (end card, cover brand), the glass cards' own skins, the style
      question (Glass UI or House) for the cards, and every Fixed rule. It replaces, for type and graphics over footage,
      Logo Red as the key colour (decision 4), the white scheme at 70 % for big words, the per-reel auto colour (decision
      31, now `"accent": "auto"` only on request) and Inter Display as the face (decision 26's default). Details:
      `reference/style-references.md`, R33.
    - **Clear 2D glass words and auto colours** *(2026-12-22: "remove thin outline and use clear glass", "Use A"; "according to
      the coloure used in the video auto adust the coloure scheme")*: picked for the pre-workout reel, offered for others.
      `"finish": "glass2d"`, `"colors": "auto"`, `"opacity": 0.8`, `"white_opacity": 1` on `pro-colorstack`
      (`reference/effect-names.md`, Auto Colours / Glass Colours).
    - **Light rooms, font C and Canvas Story** *(2026-12-22, the pre-workout v3 reel; options, offered for others)*:
      - the light realistic room with the 3D camera: `rvm_matte.py` (sharper cut-out), then `bg_camera.py` (rooms per shot,
        parallax push, whole-video grade): "Use light background", "3d camera effects", "Improve background removal".
      - the living room *(2026-12-25: "Make background seems alive for transition as well as side affects")*: `bg_camera.py --alive`
        with one wide photo and a `--crop` per place (`scripts/bg_alive.py`); `--correct` when the face comes out too bright.
      - real ribbed glass rooms *(2026-12-28: "Make the glass more realistic", then "We can try it our future reels")*:
        `bg_camera.py --bg glass:daylight --look none` behind the speaker, `bg_glass.py shelf` for hooks, b-roll and products. Ray
        traced glass with a real scene behind it; its light moves and also lights the speaker. Offered per video with a still. A drawn
        version came first and the owner did not like it: don't draw glass, render it (`scripts/glass_scene.py`).
      - glass light that follows the clothes *(2026-12-29: "according to the clothing colour", "background glass reflection")*: three dark
        rooms after the owner's references, `--bg glass:glow`, `glass:wave`, `glass:spikes`. The light reads the turban: `:contrast` (default,
        the opposite colour, so the head stands out), `:match` (the same colour) or `:#RRGGBB`. Offered per video with a still; words go white.
      - the room follows the side light *(2026-12-29, "Blue purple is the side light")*: a coloured side light on the speaker is part of
        the look. `light_read.py` reads its side and colour, and `glass:wave:#4E47FF:left` gives the room the same; offer it beside the owner's colours below;
        for the protein reel the owner picked blue: `glass:wave:#1E78FF:left` ("Use this glass setup for background").
        The same day it became blue to pink and dramatic ("Use blue to pink glass", "more attention grabbing"): add
        `--live 1.7 --live-colour "#FF2E7E" --hits <big words>`. On pink, orange type is weak: use yellow.
      - owner's glass colours *(2026-12-29, "Ok")*: teal `#00A3A3` for the next reel, blue `#1E78FF` for the one after, so two reels in a row
        never look the same (maroon turban). Green suits food topics, violet sleep and night; not amber (skin) or red (the turban sinks).
      - colours checked against the wall and the person *(2026-12-29: "check the colour combinations which suits accordingly the background as
        well as person appearance")*: the light must stand clear of the turban and of the skin, so amber is never picked by itself (it
        sits on the face's own colour; blue, teal and green turbans get a cool light), and the wave room falls off behind the big words.
        Words: `stress.py` measures what is behind each stressed caption and turns red or orange under 2.5:1 to the scheme's yellow
        (`"keep": true` on a word keeps its colour); big words over the head at `"width": 0.79` so a zoom hit never pushes them to the
        edge. `bg_camera.py` also opens small gaps in the clothes where the old wall shows (`see_through`).
      - font C, `"font": "inter-tight"`: a small SemiBold lead, a big bold key word, very tight; card red `#FC472D`, blue
        `#0060CC`, ink `#1E2530` leads. Captions 1.9x with no outline (`"outline"`, `"track"`, `"chest_y"`): "donot use thin
        outline for captions", "Double check the typography and captions size for better visibility".
      - **Canvas Story** (R34, `templates/canvas-kit.html`), from the owner's three links: "Deep research and learn skills from
        the links", "mold them accordingly our taste". Details: `reference/style-references.md`, R34.
      - **Blurred room behind b-roll** ("Also use blur background", "For b rolls"): Canvas Story takes `"room"` (a photo, blurred
        and veiled); any other beat takes `"room": "rooms/K1.jpg"`. Use the empty room, never the speaker's smeared face.
      - **Colour check** ("Also check the colours combinations"), contrast measured on the real backgrounds: card red `#FC472D`
        on the hoodie and on black; deeper red `#DC2211` on a light wall (4.2, was about 3.3); blue and ink on light; words on
        the hoodie are white, never ink. A slide aside smears a replaced room's edge: use words behind the head instead.
    - **Smoked Glass UI** *(owner, 2026-12-22: "Also make glass ui smoke", "Medium smoke")*: every Glass UI card and pill has a
      dark charcoal body, 0.55, over the same lens, bright rim and sheen, so white words read on a light room. It replaces the
      fully clear Glass UI glass. `"glass_smoke"` in edit.json or on one card: 0 clear, 0.35 light; `"glass_wisps": 1` adds
      drifting smoke. A reel rendered before stays clear on a patch. House Liquid Glass, big type and captions are unchanged.
    - **New Canvas Story pieces** (R35 to R39 and the check of every UI animation in all eight links; owner, 2026-12-22:
      "Check ui motion and animations", "Check every ui animations in every link"), plus the Speaker Card on footage, offered
      per video: `reference/effect-names.md`, R35 to R39.
    - **Faster, more accurate renders** *(owner, 2026-12-22: "Improve skills to increase rendering speed and accuracy")*:
      an R31/R33 effect or a card redraws only its own seconds and the rest is copied bit for bit (`timeline.py windowed()`);
      graphics are drawn two at a time and reused when nothing in them changed; a blurred room is blurred once, not on every
      frame. Details and measured numbers: `reference/workflow.md`, "Render speed".
    - **One font everywhere** *(owner, 2026-12-24: "Typography fonts remains same as previous ones", "Transform all the
      effects and ui motions graphics with same font")*: Inter Display with its letters close (`"font": "inter-tight"`, Bold key
      words, Medium small words) is the default in every effect, card, motion graphic, 3D scene and caption. It replaced Outfit
      and the Anton, Bebas, Montserrat, Archivo, Geist, Saira and serif parts. From a new link take the motion, never the
      font, unless the owner asks. Another face only when a video names one (`"font"`, `--font`, `?pair=anton`). Covers and
      posters keep their own type. Tall Stack now sits above the head, because wide letters can't show round the face.
    - **Blurred room behind UI cards and b-roll** *(owner, 2026-12-24: "Use blur background for ui cards and b rolls")*, the
      default in both styles until 2026-12-29 (`"room_blur"`, `scripts/room_blur.py`). **Since 2026-12-29 the blur is for b-roll
      only** (owner: "Don't blur the background", "U can use blur background for b rolls only"): the room behind the speaker
      stays sharp, under a card too; `"room_blur": true` brings the card blur back:
      - **UI cards:** while a card is up, the real room behind the speaker goes soft (0.35 s in and out) and the speaker stays
        sharp. Cards less than 1 s apart share one blur. It needs the speaker's matte; the render makes it once if missing.
      - **B-roll graphics:** every page, Canvas Story and the Flow Kit too, sits on the speaker's own room, blurred, with the
        speaker filled out of it. Its brightness follows the take: dark under white words, light under ink ones. In House it
        replaces the white stage.
      - **Off:** `"room_blur": false` (the reel or one card), `"room": "stage"` (one beat); a number sets the blur size (20).
        A reel rendered before keeps its look on a patch. Uploaded b-roll clips are not blurred.
    - **Flow Kit** (R40 to R42, 2026-12-24) and **colours that follow the wall** *(owner: "Also double check the colour
      combinations too")*: on a pale wall white turns ink and red, blue, orange and yellow take deeper tones (about 4:1); a
      colour given by hand is kept. `reference/effect-names.md`, R40 to R42.
    - **The 50 editing skills** (R43, 2026-12-27; owner, with the reel: "Upgrade yourself"): all 50 mapped to our tools in
      `reference/editing-skills-50.md`. New, each offered on a still or a sample first (decision 14): the colour desk
      (`grade.py`; it never changes how light a person's skin is), the Speed Ramp, room tone and the Typed List. The
      Director's report now checks the spread of shot lengths and names the slowest 10 % of the reel.

## Current defaults (one row per default)

What every edit uses unless the owner says otherwise. When the owner picks an upgrade (decision 15), change its row
here and add the dated line under decision 15; "only this video" changes neither.

| Part | Current default | Since | Rule |
|---|---|---|---|
| End card and logo | left out; offered as a question | 2026-11-27 | 1 |
| Background | the real one; removed only on the owner's ask (the ink studio, `--bg ink`, only when the owner says so; 2026-12-12) | 2026-11-25 | 2 |
| Blurred room | behind b-roll graphics only; the room behind the speaker stays sharp (`"room_blur": "broll"`) | 2026-12-29 | 37 |
| Glass | clear Liquid Glass 0.9, lens 0.12 (about 1.14×), rose to ice tint, ink text, no shadows or glow; Glass UI: clear 0.9, no tint, medium smoke 0.55 (`"glass_smoke"`), white words; every moving part glass (glass fills, `.nh-lens`); in Glass UI every b-roll beat, transition and cut-out on the blurred room | 2026-12-13 | 3, 25, 27, 28, §4 A |
| Style over a talking head | asked before every video, with the style sheet: Glass UI (recommended; `glass-ui.html`, icon tiles, Glitch Cut, Light Wipe; every other card, the 3D UI and the motion kit in the Glass UI skin, b-roll beats in the speaker's blurred room) or House Liquid Glass; the render waits for it | 2026-12-11 | 25 |
| Accent | R33 colours by role on type and graphics over footage: red `#F91C00` problem, blue `#01D0FE` answer or place, orange `#FE6301` topic or question, yellow `#FDCD01` money, white connectors; Logo Red `#D30204` stays on the logo's own parts; `"scheme": "house"` = Logo Red key | 2026-12-20 | 37, 4, §2 |
| Gradients | brand ramps on type, fills, icons, glass and captions | 2026-11-26 | 5, §2 |
| Type | Inter Display, letters close, in every effect, card and caption (`inter-tight`: key Bold, small words Medium; Outfit before 2026-12-24); another free face per video (`"font"`, asked in the plan) | 2026-12-20 | 37, §3, 26 |
| Big type, ribbons, beams | the Colour Stack (`pro-colorstack`): just above the head, foot tucked behind it, in Blend Behind (auto mode that keeps each colour's hue; `"blend": "normal"` = solid); under `"scheme": "house"` the white scheme at 70 % with red from the logo's H | 2026-12-20 | 37, 15 |
| Cover | the panel cover with a smile (`cover_frame.py smiles`, `frame --no-escape`, then `panel --three`): white side, stacked headline, cracked red panel; the editorial cover on request | 2026-12-26 | 32 |
| Captions | R33: Inter Display Bold (Outfit before 2026-12-24), white, one word at a time on hard cuts, at the chest, 1.6x, bare, Roman script, never repeating a big word on screen; under `"scheme": "house"`: Inter Display Bold 63, about 3 words beside the head (Glass UI: typed in, light red key word) | 2026-12-20 | 37, 6, 25, §6 |
| Look | asked before each final render: `liquid`, `aura-rose` or `aura-red` | 2026-11-28 | 13 |
| Cards | below the chest, above y 1500, glass on the calm side (`freespace.py`) | 2026-12-03 | 18, 19 |
| Big numbers and words | room made on a tight shot: Frame Down (`--frame down`) or Frame Escape | 2026-12-10 | 24 |
| Small text | bare, no glass; sources 28 px or more, labels and notes 30 px or more | 2026-12-03 | 17 |
| Bottom blur | only while something sits low on a busy band | 2026-12-03 | 19, §4 E |
| Moves | Whip Slide on 2-3 topic joins, one Slide Aside and Back; in the Glass UI style up to 2 Glitch Cuts and 1 Light Wipe on joins; no zooms | 2026-12-11 | 14, 25, §5 |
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
1. **Probe:** `python3 scripts/encode.py check take.mp4`; below full HD, ask for the original camera file first. Check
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
