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

## Owner's standing decisions (read before every edit)

Collected from the owner's messages, 2026-11-25 to 2026-12-03. They win over every default below, and the newest owner
decision wins over an older one. Decision 15 says which rules are fixed and which are defaults open to upgrades.

1. **Logo**: the original file only (`assets/logo/`), never redrawn, regenerated or restyled; the name is not repeated beside it.
   **Ask before adding an end card or the logo to an edit** *(owner, 2026-11-27: "Remove end card and logo", "Ask
   before add this for future use")*: plan edits without them, and offer them as a question.
2. **Background**: keep the real background; remove it (§4 N) only when the owner asks for that video.
3. **Glass**: clear Liquid Glass (strength 0.9), liquid edge, glossy highlights, every card a lens (about 1.14×),
   tinted soft rose to cool ice, brand ink text, no drop shadows and no glow beside words (§2, §4 A). This is the
   `liquid` look; the owner can pick another look per video (decision 13).
4. **Accent colour: Logo Red** *(2026-11-27)*: `#D30204`, measured from the red "H" of the original logo (highlight
   `#FC2B16`, deep `#940102`; text `#C40205`), replaces the old signal orange everywhere. The token names
   (`--nh-orange`, `ORANGE`) stay for compatibility and now hold the red.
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
   accent words in captions. When the key word's red sits on a red wall (contrast under 3:1), keep the red key word
   and use the stronger shadow (`--style strong`, `"style": "strong"` in edit.json) so a dark halo lifts it.
7. **Voice**: clear and natural (`voice.py`), never processed until it sounds robotic.
8. **Quality**: full HD at maximum quality, the biggest clean file the platforms accept (`encode.py`: CRF 4 steps,
   CRF 2 delivery, AAC 320k; owner 2026-11-27 "export size as maximum as possible"), -14 LUFS; ask for the original
   camera file, not a WhatsApp copy (§7).
   Every reel comes in two versions (owner, 2026-12-03: "Always make crf 2 version", "Crf 12 version"): the CRF 2 master
   and its CRF 12 copy (`encode.py light`; `timeline.py render` writes both, the copy as `<out>-CRF12.mp4`). Measured on
   the 33 s creatine reel: CRF 12 = 72 MB against 258 MB (SSIM 0.995, PSNR 51 dB vs the master, visually identical);
   CRF 16 = 31 MB, CRF 18 = 20 MB, CRF 20 = 14 MB (fits WhatsApp's 16 MB) on request. The CRF 12 copy is the one sent
   and linked to the owner for every future edit ("Make crf 12 for future edit"); the CRF 2 master is kept alongside.
9. **Process**: **always show the plan first (timeline drawing and preview stills) and render the final video only
   after the owner's OK** *(owner, 2026-11-27: "Always show me your plan then after my permission render the final
   video")*, for every edit, however short; never re-render or render a full film unless the owner asks for it; tell
   the owner how long a render will take. **Always show the beat chart of every video before rendering** *(owner,
   2026-11-28)*: `python3 scripts/timeline.py beats edit.json` (every beat in time order: what is on screen, the caption
   that starts in it and its position, the sounds, then the rule check), with the timeline drawing, the preview stills
   and the look sheet (decision 13).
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
    `edit.json`. They are the only whips: whip pans inside one shot, zoom punches, flashes and glitches stay banned (§5).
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
      - Never slip an upgrade into a final render unseen.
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
16. **Publishing pack after every reel** *(2026-12-03: "After completion of reel rendering, also create content for
    YouTube as well as Instagram post and reel cover image")*. When a reel's final render is done, deliver these to the
    reels repo, in a `<Reel>-Publishing/` folder:
    - **Every image at full resolution** *(owner, 2026-12-03: "in higher quality", "images for final output, also for
      cover images")*: the final files are 2x, never the 1080 copies: cover 2160x3840 PNG, carousel 2160x2700 PNG,
      thumbnail 3840x2160 JPG under 2 MB. The platforms scale them down themselves, and a 2x file comes out sharper.
    - **Reel cover**, 9:16 at 4K (2160x3840): `cover-9x16.html?pair=sans --size 2160x3840`, checked for the 3:4 grid
      crop, the safe line and the face. `scripts/cover_frame.py` does it in three steps:
      - `cover_frame.py frame --edit edit.json --at <s> --pieces piece_starts.json --src-dir src --out cover` finds
        the camera-original frame behind that moment of the take (the piece map, then a picture match within ±8
        frames; `--source clip.mov` searches one clip, nothing searches every clip in `--src-dir`) and rebuilds it at
        4K with the reel's look: the grade and the edit's correction, Background Drama, the frame escape
        (`--escape -0.6`, or `--no-escape`) and the bottom band. Writes `frame4k.png`, `front4k.png` (the head in
        front of the words) and `frame.json` (the match and the face box).
      - `cover_frame.py render cover.json --frame-dir cover --out <Reel>-Cover-4K.png`: cover.json holds the
        template's query (lead, punch, punch_style, slam, slam_tone, pair ...); it writes the 4K PNG and its 1080 copy.
      - `cover_frame.py crop <Reel>-Cover-4K.png --frame-dir cover --out Instagram-Carousel-1.png`: the 4:5 slide 1
        with the words and the head 100 px inside; when they don't fit it fails and says by how many pixels, so the
        cover is re-set tighter for the slide (punch y lower, slam_y higher, a smaller slam_px) and cropped again.
      - Tested 2026-12-03 on the creatine cover: it found IMG_0523 frame 4 and matched the delivered files to 1-2
        levels of 255.
    - **Instagram post**: a 4:5 carousel, 2160x2700 (1080x1350 drawn at 2x), 4-6 slides.
      - Slide 1 is the cover cropped to 4:5 (re-set the words a little tighter if they don't fit with 100 px to spare).
      - The other slides each carry one point of the reel, in the reel's order, on the porcelain stage. Each has a slate
        kicker, an Anton headline with one red line, Montserrat body, and ink-tick cards, pills or tiles.
      - The last slide carries the follow CTA (ink chip with a red dot) and the varied-diet line if supplements are
        named.
      - Footer `@NUTRITIONHUBKHANNA`, page numbers, no logo unless asked.
      - `scripts/pack.py draft edit.json --out pack.json` writes a first pack.json from the reel's cards in time
        order (a Big Scroll or a lockup → a headline slide, a number card → a number slide with its source, panels →
        tiles, joined by an Echo Stack with the same source, the CTA → the last slide with the follow line and the
        varied-diet line). It takes only the reel's own words; read and fix every line.
      - `scripts/pack.py build pack.json --out pack` draws slides 2+ at 2160x2700 and the thumbnail at 3840x2160
        (JPG stepped down from quality 95 until under 2 MB), their 1080 copies in `small/`, `Carousel-Overview.png`,
        and a first `Publishing-Text.md` (the file table, sources, alt text per slide; the captions are written by
        hand). Title lines wrap between words; a slide that overflows or would need titles under 72 px or body
        under 30 px fails. A number with no source line warns (unless an earlier slide sources it), and so does a
        supplement pack whose last slide has no varied-diet line. Tested 2026-12-03: it redraws the delivered
        creatine slides 2-5 pixel for pixel.
    - **YouTube thumbnail**, 16:9, 3840x2160 JPG, under 2 MB (quality 95 lands near 1 MB).
      - The speaker's crop from the cover frame sits on the right, its left edge feathered.
      - The backdrop is the frame's own stage with no person (never a blurred copy of the speaker), darkened toward
        the left in the bottom band's tone (11, 17, 24).
      - On the left go a small Montserrat line, the Anton slam word in red, and a Montserrat line.
      - `pack.py build` makes it from the cover frame (`"thumb": {"frame_dir": "cover", "lead", "punch", "tail"}`):
        the room above the head blurred, the head-to-chest crop from the face box on the right half.
    - **Text** (`Publishing-Text.md`):
      - Which file to upload where: the CRF 12 copy to Instagram, the CRF 2 master to YouTube.
      - The Instagram Reel caption, the carousel caption, alt text per slide and a pinned comment.
      - Three YouTube Shorts titles, the description (Roman Punjabi, one English paragraph, `#Shorts` plus two
        hashtags), tags, settings (language, category, made for kids, altered content) and a pinned comment.
      - Copy only what the reel says. Add no new numbers. If a number is used, it needs its unit and source. No cure
        claims. Add the varied-diet line when supplements are named, and "General jaankari, medical salah nahi".
      - Five focused hashtags on Instagram.
    - First example: `Protein-Muscle-Reel-Publishing/` in the reels repo (2026-12-03).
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
    The creatine reel took B (2026-12-03).
21. **Product images: the frame-escape post** *(2026-12-04: "Save this for in future products image", after the MYO-PRO
    Muscle Pro post)*. Every product image starts from this look, a 4:5 post at 2160x2700, made with
    `scripts/product_frame.py make` (or its `cut`, `frame` and `render` steps):
    - **Stage and card:** a light ice stage with a soft glow top left. A white-rimmed card (rim 16, radius 44 at 1080
      wide, lit rose top left to cool ice) holds a deep ink studio with a cool spotlight behind the product. The
      studio's **faint vertical stripes are wanted** (owner: "Add the faint vertical stripes"), so it is written
      without dither.
    - **Product:** the real photo, cut out and only scaled, never altered (§4 D). It is centred, and its lid breaks
      out over the card's top edge (frame escape), with the big red word behind the lid.
    - **Centre blur** (owner: "blur creatine hcl + citrulline section (in the centre portion)"): the product's base
      melts into a soft, mostly vertical blur across the centre of the card, behind the slam-lead line. It starts below
      the label's last line, so the label stays sharp. Then the base fades to ink for the slam.
    - **Words** (`cover-9x16.html`, Anton + Montserrat), all from the label:
      - lead: the brand, small and tracked ("MYO-PRO")
      - punch: the product name, huge and red ("MUSCLE PRO")
      - slam_lead: the key ingredients, tracked ("CREATINE HCL + CITRULLINE")
      - slam: one label feature, big and white ("CAFFEINE-FREE")
    - **Claims:** no claims the label doesn't make, and no numbers without a unit and a source.
    - **Bottom plate** (owner, 2026-12-04: "add nutrition hub logo and contact information in the bottom section"):
      near-opaque white glass with the ORIGINAL logo (440 px, checked by sha256), the phone (+91 99145 71175, from the
      end card) with a phone icon, and the handle with an "@" icon. No other brands' logos. The varied-diet line sits
      under it (decision 11).
    - **Do not reapply:** the owner looked at a "cleaner" pass (dithered studio, bevelled rim, rim shadow, orbs,
      deeper fade, bigger logo) and chose this first style instead (2026-12-04). Offer such changes only as an
      **Upgrade** beside **Current** (decision 15).
    - **Check every new product at full size:**
      - the lid over the big word
      - the label sharp above the blur: if the label has a line lower than 0.655 of the height, move `--blur` down or
        `--bottom` up
      - the slam lines clear
      - a white lid's top edge: use `--lid-arc 0.09` on a tub
    - **Photos:** a product on near-white, or a transparent PNG. Ask for a bigger photo when the script says it
      upscales.

## 1. Logo: always the original file

- **File:** `assets/logo/nutrition-hub-logo.png`. This is the original Nutrition Hub logo
  as supplied by the owner: a 1508×1043 transparent PNG with a 3D gold and red
  "NUTRITION HUB" wordmark and "KHANNA" underneath.
  - sha256 `1ceaeb7a9ca284fa859de4009237dc52d1827656518150a81f4de6922c20e28d`.
    Check it with `sha256sum` before you deliver.
- **Use only this file.** Never redraw, trace, vectorise, re-type, recolour, restyle,
  crop, stretch, rotate or "glass-ify" it, and never add a glow, stroke, shadow or outline.
  Its glow and shadow are already baked in. Never generate a logo with AI, and never
  screen-grab one from another image.
- The orange rounded-square "A" icon in `playbook.png` is **not** the logo. Never use it.
- If the file is missing or won't load, **stop and ask the user for the original.** Don't
  ship with a stand-in. `scripts/render.cjs` refuses to render when the logo fails to load.
- The logo already says "NUTRITION HUB · KHANNA", so don't set the brand name again beside it.
- The logo's gold and red belong to the logo only. Never sample them into graphics,
  type or captions. The system palette stays white, ice, ink and red.
- **Placement** *(derived)*: on porcelain or ice backgrounds, or on a near-opaque white
  glass plate over footage. Never on red, and never straight on busy footage.
  - Clear space: at least the height of the "KHANNA" line on every side.
  - Size by width. On a 1080-wide canvas: corner bug 280–340 px, end card 720–860 px.
    On 16:9 (1920×1080): end card 640–760 px.
  - The PNG has transparent padding (about 14% at the top and 4% at the bottom).
    Compensate with negative margins (see `templates/reel-9x16.html`), never by editing the file.
- **Logo motion:** glass reveal only (opacity plus scale 0.96→1). Never spin, bounce,
  float, flip or slam the logo.

## 2. Palette: a controlled, luminous palette

| Token | Hex | Role | Share of frame |
|---|---|---|---|
| Porcelain white | `#FFFFFF` | Canvas | 55% |
| Ice mist | `#EAF0F6` | Depth, panels, gradient floor | 20% |
| Graphite ink | `#202B38` | Type | 15% |
| Logo red | `#D30204` | Accent: fills, shapes, icons | 10% |

Supporting tones sampled from the playbook:

| Token | Hex | Use |
|---|---|---|
| Red as text | `#C40205` | Kickers and units only. Bold, 28 px or larger. |
| Red gradient | `#FC2B16 → #D30204 → #A80103` | Pills, check badges, bars |
| Slate | `#596879` | Body copy, source notes (5.7:1 on white) |
| Mist grey | `#8290A0` | Labels and meta only (3.3:1, so never essential info) |

**Gradient type and glass** *(owner, 2026-11-26, every future edit)*: the brand colours are drawn as gradients.

| Gradient | Stops | Where |
|---|---|---|
| Ink gradient | `#46668C → #202B38 → #121922`, top to bottom | Headlines, labels, card copy, chip words |
| Red text gradient | `#F23A24 → #D30204 → #9A0103`, top to bottom | Kickers, units, the accent word |
| Slate gradient | `#7C90A6 → #596879`, top to bottom | Body copy, sub-lines, source notes |
| Glass tint | soft rose `#FFD4CE` (lit corner) → white → cool ice `#C4D8F2` (far corner) | Every glass card, chip and handle |
| Captions | white → ice `#D6E3F2` over footage; the ink gradient on light walls; the key word lighter → its accent → deeper | Every caption line, top to bottom |
| Fills | each solid colour 26% lighter (top left) → itself → 8% deeper (bottom right); white → ice | Pills, buttons, toggles, bars, knobs, chips, icons |

- Type gradients run **top to bottom and repeat on every line**, so a line that animates word by word, or a
  paragraph on two lines, reads as one ramp. `render.cjs` applies them to every template (`assets/gradients.js`;
  `--flat` turns them off); `fx.py` draws chip and sticker words the same way (`fx.text_grad`).
- Text on a pill, chip or button (its own background) keeps its solid colour; white text on red stays white.
- Real glass over footage (`glass.py --grad 1.0`) is tinted and filters the light like coloured glass: peach on
  the lit side, ice on the far side; ink text still reads everywhere. `--grad 0` gives plain porcelain glass.
- **Everything else too** *(owner, 2026-11-26: "gradient colour scheme for overall things")*: every solid fill in a
  template becomes a soft diagonal gradient of itself, lighter top left and deeper bottom right (red pills,
  toggles, bars, markers, dots; ink buttons and banners; ice tracks; white knobs, chips and tiles going to ice), and
  red and ink SVG icons, rings and ticks take the same ramps (`assets/gradients.js`, every frame, so a colour that
  animates never pops). In the Python effects: stickers and badges (`fx.grad_shape`), the pull-back editor, and the
  orbit ring and wipe divider in the glass tint ramp (`fx.warm_cool`). Captions get a true top-to-bottom gradient on
  every line: white to ice over footage, the ink ramp on light walls, the key word in its own accent ramp (drawn as
  6 clipped strips per line; `captions.py --flat` for solid). `render.cjs --flat` turns the template gradients off.
- Gradients stay in the brand family: no rainbow, neon or off-palette colours, and never on the logo, photos or video.

- Use red sparingly: key metrics, active states and call-to-action details.
  Allow **one red focal point per frame** *(derived)*.
- No other hues: no greens, blues, neons or black backgrounds. Two exceptions: the logo, and a caption
  key word matched to the video's own colour (§6).
- **Alternate colour schemes** (owner request, 2026-11-25). `templates/hook-slam.html` also renders in
  four other schemes, chosen with `?scheme=`:
  - `charcoal`: the label reel's look (owner, 2026-11-24: white hues, charcoal cards on top): white stage,
    near-black type, charcoal cards with white words, the brand red
  - `mint`: white with green
  - `mustard`: cream with mustard
  - `navy-lime`: dark navy with lime
  Each keeps one accent colour, Inter plus the §3 accent faces, the motion rules and the original logo
  (on a white plate on navy, because the logo's KHANNA line is dark). Liquid Glass stays the default.
  Use another scheme only when the owner asks or to match a video's colours, and keep one scheme per video.
- White text on logo red fails contrast, so don't use it for words. Calls to action
  are ink text on a white chip with an red dot.
- The stage background is a soft gradient from white (top left) to ice (bottom right),
  plus large faint white discs for depth (`.nh-stage`, `.nh-orb`).

## 3. Typography *(Inter from the playbook, plus two accent faces the owner approved)*

Inter for everything (installed here at `/usr/share/fonts/opentype/inter`; use Google Fonts elsewhere),
plus two accent faces approved on 2026-11-25. Both are bundled in `assets/fonts/` (SIL OFL 1.1) and
loaded by `assets/brand.css`.
Sizes below are for a 1080×1920 canvas. Multiply by 0.85 for 1920×1080 (`.nh-landscape`).

| Style | Size / weight | Tracking | Colour |
|---|---|---|---|
| Display headline | 116 / 800, line-height 0.98 | −0.035em | ink |
| H2 | 72 / 800 | −0.028em | ink |
| Body | 40 / 500, line-height 1.45 | 0 | slate |
| Kicker | 28 / 700 UPPERCASE | +0.20em | red text |
| Label / meta | 24 / 600 UPPERCASE | +0.14em | mist |
| Data metric | 150–220 / 800, tabular numbers | −0.02em | ink, unit in red |
| Caption | 62 / 700 | 0 | bare words: white with a soft shadow on footage, ink on light backgrounds |

Headlines are short, sentence case and end in a full stop ("Creatine, explained simply.").

**Accent serif: Instrument Serif Italic** (`.nh-accent`)
- One word per line, and at most one per beat, inside an Inter headline or kinetic line:
  "Protein isn't the whole *story.*".
- Always red: #C40205 as text on light backgrounds, #D30204 over footage.
- Set it 1.3× the Inter words around it (the serif runs small).
- Only in headlines and kinetic lines of 60 px or more. Never for numbers or units, captions,
  body copy, labels or source notes. Numbers stay Inter so they read instantly.
- **Exception, captions (R6 typeface accent, owner request 2026-11-25) — withdrawn 2026-11-27, the owner keeps captions in Inter Bold (standing decision 6):** one word per caption may
  switch to Instrument Serif Italic **in the caption's own colour** (white or ink, not red), at about 1.3×.
  Use `captions.py --serif-words carefully,really`. Never on the coloured key word or on a number.

**Condensed slam: Bebas Neue** (`.nh-slam-word`)
- One word or one number on its own line, in capitals, 200–320 px, ink or red.
- At most one per beat and about one every 5 s, so it stays a hit.
- Never sentences, never on the same line as Inter, never in captions, and never with a unit
  ("33 g" stays an Inter data metric).
- In one frame, use either the slam word or the red serif accent as the red focal point, not both.

**Font pairing library** *(owner's references, 2026-12-03: "Add these typography and fonts style in your memory")*:
`reference/typography-pairings.md`. It holds the owner's pairing chart: ✓ serif + sans, serif + script, sans + sans,
sans + script and sans + serif; ✗ script + script and serif + serif. It also holds the rules the good pairings share
(one loud face and one quiet face, contrast in at least two ways, partner 15–35% of the hero's height, at most two
families per frame), the fonts from the screenshots by look with their licences, and free (OFL) look-alikes. Our
house pairings already follow the chart: Inter + Instrument Serif and Inter + Bebas Neue. A new display face from the library
is an upgrade option (decision 15). Offer it on a cover, title or thumbnail, next to the house version on the same
still, and only if it is free for business use.

## 4. Graphic components

All of these are implemented in `assets/brand.css`.

- **A · Liquid glass panels:** clear information cards with a thick rounded rim that bends the light and catches it
  (brightest top-left, a fainter line bottom-right), a lens edge and lower-edge thickness, no drop shadow and an
  18–28 px radius
  (`.nh-glass`, `.nh-glass--sm`). Inner corners are concentric (an element inside a panel takes the panel's radius
  minus its padding), and glass never sits on glass. Over footage they are real clear
  glass (`glass.py`, below); only the `"glass": "flat"` fallback goes near-opaque (`.is-transparent`). Numbers and headline words over footage sit on a panel;
  caption words (§6) and small text (sources, notes, handles, side lines: decision 17) are bare, with no glass. Over a
  talking head, cards sit under the chest line, on the calm side (decisions 18 and 19, `scripts/freespace.py`).
  - **Real glass over footage** *(owner reference "liquid glass", 2026-11-26)*: CSS blur only smears, and an
    overlay rendered on its own can't see the footage. `scripts/glass.py` does the glass at composite time:
    under every `.nh-glass` panel the footage is refracted through a rounded rim (IOR 1.5), split a little in
    colour at the edge, lightly frosted and tinted porcelain just enough for ink text (auto), with gloss: a crisp
    specular on the rim facing the light with a little bloom, a fainter line on the far rim, fresnel on every
    edge and a soft curved sheen across the face that moves with the panel. Two passes of the overlay feed it
    (`render.cjs --real-glass` and `--glass-mask`). `timeline.py render` uses it for every overlay; `"glass":
    "flat"` keeps the old near-opaque panels. `--strength` (or `"glass_strength"` on an overlay) is the iOS 27
    Liquid Glass slider: 0 opaque porcelain … **0.9 the house default (clear)** … 1 completely clear;
    `--variant regular` (0.4) is the frosted fallback for a long paragraph over very busy footage. `--liquid`
    (1.0) sets how far the 32 px edge bends the picture, `--gloss` (1.0) the highlights. **Every card is a glass
    lens** *(owner, 2026-11-26)*: `--lens 0.12` magnifies what is behind it about 1.14× in the middle, easing to 1×
    at the edge (text on it stays crisp); `"glass_lens": 0.3–0.4` on an overlay makes a magnifier (with the `lens`
    scene: zoom into a label or a detail; its tint is capped so the magnified picture stays clear). The orbit chips and the
    wipe handle (`fx.py`) get the same glass. Apple's guidance, followed here: clear glass is for components
    over photos and video (our cards over the speaker); keep it legible with a layer under the glass (iOS
    dims it for white text; ours is a light porcelain layer for ink text).
- **B · 3D science:** molecular science visuals with realistic materials and controlled
  detail. The SVG atom in `reel-9x16.html` is a stand-in; use a real 3D render:
  - **Small molecules** (creatine, caffeine, BCAAs, beta-alanine, carnitine, glutamine, arginine,
    citrulline, theanine, taurine, glycine, HMB, vitamin C, melatonin, curcumin):
    `templates/molecule-3d.html`. It is a physically based three.js studio (`assets/wg3d.js`): white
    ceramic carbon and hydrogen, frosted-glass heteroatoms, one red accent atom, studio reflections,
    a soft contact shadow, and real-camera motion blur and depth of field with `?samples=8`. The
    atom positions are computed conformers from verified SMILES (`assets/molecules/`, checked for
    formula and stereochemistry by `scripts/make_molecule.py`, which also adds new molecules), so say
    "3D model: computed conformer" on screen. Elements are told apart by material and size, never
    by hue (no CPK blue nitrogen or red oxygen).
  - **Proteins and enzymes** from a real PDB or AlphaFold structure: the `molecular-film` skill
    (Blender Cycles, on a GPU machine).
  - **A generated still**, only when neither fits, from this prompt base: *"translucent frosted-glass and white ceramic molecular model, one signal
    red (#D30204) accent atom, seamless white studio, soft diffused key light, gentle
    reflections, shallow depth of field, high-key, clean editorial, minimal"*.
  - Avoid: neon, dark backgrounds, sci-fi HUDs, lens flares, clutter, glowing particles.
- **C · Data callouts:** evidence-led, with clear units, a source note and red emphasis
  (`.nh-callout`, `.nh-metric`, `.nh-unit`, `.nh-source`, `.nh-callout__bar`).
  Keep text clear of the red bar. The playbook sheet itself clips text into it, so don't repeat that.
- **D · Product hero:** product spotlight with accurate packaging and soft reflections. Use
  real product photos or renders only. Never AI-regenerate or alter a label, logo, claim
  or flavour. Show the front label square-on and legible, on a white sweep with soft shadow.
  `templates/product-hero-3d.html` stands the real cut-out photo on a 3D studio floor. Its pixels
  are drawn unlit and un-tonemapped, so the label stays exactly as photographed. The realism
  comes from the light around it: a silhouette shadow, a contact shadow, a satin floor
  reflection and a slow ±6° parallax orbit. It refuses a photo with a solid background.
- **Chips:** `● FROSTED GLASS` style tags and the CTA (`.nh-chip`, `.nh-chip--cta`).
- **E · Bottom blur band (R6, owner request 2026-11-25).** The lower frame melts into a progressive blur
  (sharp to about 64% of the height, full blur by 76%) and a fade (from 72% to about 85% at the bottom edge).
  Desk clutter disappears and captions and cards above it stand out.
  - Footage files: `python3 scripts/bottom_blur.py in.mp4 out.mp4` (dark fade, the R6 look).
  - White-stage pieces: add `--tone light` to fade to porcelain instead.
  - HTML templates: the `.nh-bottom-blur` element (`.is-light` for white).
  - Run it after the grade and **before** captions and cards, so they stay sharp.
  - **Only when needed** (owner request, 2026-11-25). Don't run the band for the whole video by default.
    - Give `bottom_blur.py` the plan from `captions.py --position auto --plan-out plan.json` (`--plan plan.json`).
      The band then fades in over 0.3 s just while captions sit in a busy bottom band, and fades out after.
    - For animations placed in the bottom band (pills, cards, lower thirds), add their windows with
      `--when 3.0-5.5,12-14`.
    - Run with neither `--plan` nor `--when`, it covers the whole video. `--auto` starts it just under
      the person.
  - **The bottom band as a placement zone:** captions (`--prefer bottom`) and animations can sit there.
    The blur switches on under them when the background there is busy; on calm ground, no blur is added.
- **F · B-roll cutaways (R5, owner request 2026-11-25).** The voice keeps running while the picture cuts
  away to what is being said, then back to the face. `scripts/broll.py` does it; what to film is in
  `reference/broll-shot-list.md`.
  - **Sources, in order:**
    1. The owner's own store footage.
    2. Graphic b-roll made here: a 3D molecule (§4 B), the product hero (§4 D), a real product or
       label photo (a still gets a slow 4% push; a cut-out sits on an ice-mist stage).
    3. Licensed stock.
    4. AI video only with the owner's OK, never showing products, labels, logos, results or real
       people's bodies, and disclosed where the platform asks.
  - **Timing:**
    - Start the b-roll on the word it shows (`--words` + `--map label=label-closeup-01.mp4`), or at set
      times (`--at 3.2-5.0=file`).
    - Shots last 1.5–3 s (4 s at most), with at least 1 s of face between shots.
    - No b-roll in the first 1.5 s (the hook shows the face). Keep b-roll under about 45% of the runtime.
    - The script enforces these.
  - **Transitions:** a cut by default. Use `--transition white` (a 0.4 s dip to porcelain white, peaking on
    the cut, R5) for a change of topic, or `soft` (a 0.25 s dissolve) for calm pieces. Never zoom
    punch or glitch (§5); the one whip is the Whip Slide on a join between two takes (decision 14).
  - **Look:**
    - B-roll gets the same soft studio grade as the face shots, conformed to the reel's size and
      frame rate.
    - Label close-ups and product photos are never graded (`"grade": false`; stills are off by
      default), so packaging stays accurate.
    - HDR phone clips are tone-mapped.
  - **Sound and captions:** the b-roll's own sound is dropped and the voice track is copied unchanged.
    Captions stay on during b-roll; run `captions.py --match` on the cut, so colours match the b-roll too.
  - **Order:** grade → b-roll → bottom blur band → captions → end card.
- **G · Orbit (R5, owner request 2026-11-25).** Ceramic spheres (one logo red) burst out from behind the
  speaker's head onto a thin white ring, turn slowly (30°/s), then fold back behind the head.
  - Command: `scripts/fx.py orbit --at 3-6`.
  - A tilted ring (`--tilt 65`) is centred at the chin: its front half crosses the chest, its back half passes
    behind the head, and it never crosses the face.
  - Word chips (`--words "Whey,Creatine,Omega-3"`): up to 4 short words, Inter on frosted pills.
  - Occlusion: a head-and-shoulders matte from the face track hides what passes behind, and detected hands
    pass in front.
  - Use it for one signature beat per reel, 2.5–4 s.
- **H · Frame escape (owner request 2026-11-25).** The picture closes into a porcelain-bordered frame on the
  Liquid Glass stage, while the speaker's head and raised hands stay outside it.
  - Command: `scripts/fx.py escape --at 2-5`.
  - It needs a real outline of the speaker. Two sources:
    - `--matte wall` keys a plain, evenly lit wall (the "Free Space" set-up).
    - `--matte FILE` takes a matte video from CapCut ("Remove background") or Runway, white = person.
  - A busy room needs one of those files. The AI segmenter (MediaPipe) wasn't allowed to install in the
    cloud session.
  - Use it for a hook or a reveal, 2.5–4 s, at most once per reel.
  - **Make it break** *(owner, 2026-11-27: "Frame breaks didn't work")*: `--top -0.6` puts the frame's top edge at eye
    level, so the turban and head break out over it; with the old default (below the chin) the head only sits above a
    small box and nothing breaks. The frame and its word hold still (the median face in the window).
    `--word HEALTH --word-at T` adds a big Logo Red Bebas word on the stage behind the head; `--stage blur` keeps the room.
  - **Word Behind** (`fx.py behind --word SALARY`): the hook version without a frame, a huge white word slams in behind
    the head on the real background (04 Slam, thud). Captions then go in the top band (`captions.py --position top`).
- **I · Chat takeover (R4, owner request 2026-11-25).** `templates/chat-takeover.html`, rendered `--transparent`.
  - The sequence: a contact list → one contact picked (the rest blur away) → a message types out with an
    red caret → the red send button → typing dots → a reply.
  - `?layout=top` sits above the head: pass `?bottom=` (head top − 40 px) so it can't cover the face.
  - `?layout=full` takes over the frame with a frosted wash.
  - Honesty:
    - The "Example chat" label stays unless the chat is real and shared with the person's written OK, with
      their name and number hidden.
    - Never a WhatsApp or Instagram logo or look-alike.
    - Never a made-up customer testimonial.
- **J · Head and hand motion (owner request 2026-11-25).** `scripts/motion_track.py` follows the head at the
  full frame rate (face detection plus optical flow) and finds the hands (the speaker's own skin tone, movement,
  within arm's reach), with no model download.
  - It lists moments to time effects on: `gesture`, `hands_up`, `head_move`.
  - `--preview` draws what it found.
  - The orbit and escape use it automatically.
  - Reliable on a plain wall with contrasting clothes (R4: hands in 99% of frames, no false hands). Warm,
    busy rooms, wooden furniture and blonde hair can fool the hand finder (R5), so check the preview.
    The head track is reliable in both.
- **K · The R7 effect pack (owner request 2026-11-25).** From the owner's reference "16 video effects Claude can
  create" (`reference/style-references.md` R7). The Liquid Glass versions of the effects that fit:

  | Effect | How | Rules |
  |---|---|---|
  | Sticky text | `fx.py sticky --text "3–5 g a day" --badge 12 --anchor chest\|head\|hand`: a porcelain sticker that follows the speaker | 2–6 words; one sticker on screen |
  | Before + after | `fx.py wipe --before raw.mp4`: a white light bar sweeps right to left between "Before" and "After" chips. `--mode line` is the attention style of the owner's liquid-glass reference (R18): the divider keeps swinging with a glass ‹ › handle at chest height, labels at the top (`--words "Before,After"`) under an optional headline pill (`--text "Same reel. Watch the line."`) | Only edits, grades or product views. Never body, health or results comparisons (§8). |
  | Pull-back reveal | `fx.py pullback`: the picture pulls back into a Liquid Glass editor (title bar, side list, timeline with the take's real waveform), then pushes back in. The picture keeps its 9:16 shape at one scale (52%) all the way, so zoom out and zoom in match and the speaker is never stretched; the title bar sits inside the safe area. `--text` puts the spoken line in the title bar; `--items "Vitamin D3,Omega-3,…" --list-title "In this reel"` makes the side list the video's own, numbered (the default edit checklist means nothing to viewers) | — |
  | Depth scatter | `fx.py scatter --words "Label,first"`: the first word (white) behind the top of the head, the second (red) in front on the upper chest, both inside the safe area; letters fly in from scattered depths. Start it 0.6 s before the first word is said (it lands then); `--word-at` lands the second word on its own spoken word. Placement holds on the speaker's median face, so a print on a shirt can't pull it away. Give it a real cut-out (`"matte": "matte.mp4"` from `person_cutout.py --matte-out`): the head oval leaves round holes in the letters | Two short words only |
  | Green screen | `fx.py bgswap --matte wall\|FILE --bg clip\|image\|stage\|blur`: the room behind the speaker becomes another background | Needs a real outline. Backgrounds are your own, licensed or the stage; never memes or other people's footage. |
  | Headline wall | `templates/headline-wall.html`: porcelain cards with a highlighted phrase pop in around the speaker | Real headlines only, quoted, with outlet and date (§8); the template's example cards say "Example" |
  | Phone mockup | `templates/phone-mockup.html?side=left\|right&screen=/abs/shot.png`: a porcelain phone swings in beside the head | A real screenshot or product photo, never a redrawn label |
  | UI world | `templates/ui-world.html?preview=/abs/photo.png`: glass UI cards act out a task (prompt types, progress to 100%, filmstrip, preview ticks done) | Lower half, clear of the face |
  | Comment bubble | `templates/chat-takeover.html?layout=comment`: a comment types the keyword, then a reply with an "Open link" chip | The keyword is your real call to action |

  - Orbit (§4 G), frame break (§4 H, the frame escape) and the chat (§4 I) were already built.
  - Not built: zoom-through cut, vertigo and digital zoom (zoom punches and camera zooms, banned in §5), and
    paper cut and doodle boil (paper and doodle looks, not Liquid Glass). Adding them needs the owner to change
    those rules first.
  - Every pack effect runs through `timeline.py` like the others and writes its own SFX cue.
- **L · The motion kit (owner references R8–R16, 2026-11-26).** `templates/motion-kit.html?scene=NAME`: 21 short
  beats learned from the owner's motion-design references (two more, 2026-11-27, from the 16 tested films in the
  owner's awesome-claude-video-skills README: `reference/learned-tools.md`), rebuilt in Liquid Glass (porcelain, ink, one red
  dot carried through each beat, critically damped springs that never overshoot). Names and parameters:
  `reference/effect-names.md`; what each came from: `reference/style-references.md` (R8–R16).

  | Kind | Scenes | Use |
  |---|---|---|
  | Full-screen beats | `wheel` (Word Wheel), `menu` (Menu Switch), `count` (Count-up Bars), `split` (Word Split), `highlight` (Highlighter Sweep), `morph` (Shape Morph), `scroll` (Big Scroll), `ring` (Text Ring), `strip` (Photo Strip), `echo` (Echo Stack), `photos` (Photo Scatter), `dots` (Dot Grid: a sourced share as 100 dots, `?value=7&of=10` or `?pct=70`, `?text=`, `?source=` required), `panels3` (Three Panels: three choices as full bands, one turns red, `?items=Word\|line;…`, `?pick=`) | Render as MP4 and cut in like b-roll: `"template"` in an `edit.json` b-roll entry, or `broll.py`. 3–4.5 s each. `--transparent` is refused (ink type never sits bare on footage). |
  | Overlays | `toggle` (Toggle List), `prompt` (Prompt Box), `progress` (Progress Pill), `panels` (Spatial Panels), `tracking` (Tracking Reveal), `banner` (Comment Banner), `cta` (Comment CTA: a glass card, an red "Comment KEYWORD" pill and the handle, R18's ending), `lens` (Glass Lens: a round glass magnifier that glides to a spot in the footage, `?x=&y=`, `?to=`, `?label=`; give the overlay `"glass_lens": 0.35`), `dose` (Dose Picker), `dial` (Fill Dial), `week` (Week Strip) | Over the speaker with `--transparent` (real glass in the timeline), or full screen. Lower band by default, `?slot=top` for the top band, `?slot=blur` down in the bottom blur band (card between 63 % and 85 % of the height, shrunk to fit; owner 2026-12-03 "U CAN USE THE BLUR PORTIONS FOR CARDS"), `?scale=` 0.6–1.2. |

  - 16:9 for a TV or laptop: `--size 1920x1080`; every scene lays itself out for landscape.
  - Honesty: `count` needs a real number and `?source=`; photos are real (`?img=`, `?imgs=`); the copy in the
    template is example label-reading copy.
  - Not built (they break §5 or §2): the UI tunnel fly-through (R11) and the dock zoom (R14) are camera zooms; the
    neon glow looks (R9, R13), vivid gradient smears (R12) and multicolour pixel sparkles (R10) are off-palette.
    Their layouts are used instead.
- **M · Screen insert (R11, R15, R16).** `scripts/screen_insert.py plate.mp4 beat.mp4 out.mp4` puts a beat (render it
  at 1920x1080) onto a real screen in footage: the store TV, a laptop, a monitor. It finds a lit screen by itself
  (`--detect dark` for one that is off), or takes `--corners`; `--preview f.png` shows what it found. The screen
  keeps a little of its own glare and spills a soft glow in dark rooms. `--track` follows gentle handheld moves; for
  big camera moves, or a screen that runs off the frame, film locked off. Tested: R15's monitor and R11's monitor
  (locked off) look real; R16's handheld pull-back drifts after about a second.
- **N · Remove background (owner request, 2026-11-26).** **Off by default** *(owner, 2026-11-26: "do not remove
  background")*: keep the real room in every edit, and use this only when the owner asks for it on that video.
  Effects that need the person's outline (orbit behind the head, word behind the speaker) make a matte with
  `--matte-out` or `"matte": "head"` and never replace the background.
  `scripts/person_cutout.py take.mp4 out.mp4 --matte-out matte.mp4`
  puts the speaker on the Liquid Glass stage (or `--bg blur|white|picture|clip`) with a soft contact shadow and a
  light wrap. Two open models run locally, downloaded from huggingface.co on first use:
  - MODNet (Apache-2.0), every frame, for the fine edge (turban, beard, fingers), refined to the frame's own edges
    and steadied over time.
  - BiRefNet-lite (MIT), three keyframes a second, as the guide: furniture that touches the body (a counter, a
    chair) is kept out. It costs about 7 s a keyframe on a CPU (about 15 min for a 42 s take); `--guide 0` skips it.
  - `--preview f.png --at 12` shows matte, cut-out and result for one moment first. The matte feeds the orbit,
    frame escape and depth scatter (`"matte": "matte.mp4"`).
  - Tested on the owner's 42 s WhatsApp take (576×1024, busy room): BiRefNet-portrait was too heavy for this
    machine (13 s a frame, out of memory); MODNet alone kept a counter; a learned room plate ate the shirt; the
    keyframe guide is what works.
- **O · Clear voice (owner request, 2026-11-26).** `scripts/voice.py take.mp4 clean.mp4` measures the recording, then
  corrects only what it finds, gently: 80 Hz high-pass, light denoise sized to the noise floor, a mud cut, a presence
  lift around 3 kHz, a little air, a de-esser and 2.5:1 compression. `--report` shows the plan; `--ab 0-10` writes a
  level-matched before-and-after. Loudness is finished later (sfx.py, −14 LUFS). On the owner's take: presence
  (2–4 kHz) up 4.4 dB, noise still 23 dB under the voice.
  - **Run it on every take before `timeline.py`** (the cleaned file becomes `"source"`): the render does not clean the
    voice. The creatine take (2026-12-03) had not been: noise only 14 dB under the speech, 2–4 kHz 23 dB down.
  - **Voice throws (owner, 2026-12-03: "add voice reverb or other voice sound if needed").** Never a reverb on the whole
    voice (it stays dry, decision 7). `scripts/voicefx.py clean.mov out.mov --throw S-E[:echo] ...` throws a short
    filtered plate (300 Hz–6.5 kHz, 1.3 s) on 2–4 key words that already carry a hit (the hook word, a number, the last
    word before the CTA), at most one every 4–5 s; `:echo` adds three echo taps (190/380/570 ms) on the hook word only.
    The tails sit about 19 dB under the voice (`--wet -10 --duck 7`) and are ducked by it, so they bloom in the gaps
    and drop under the next words. Offer it as an Upgrade with an A/B sound check; list the throws in the plan.
- **P · 3D UI kit (owner request 2026-12-04: "Add more motion and ui graphics related skills with 3d effects").**
  `templates/ui-3d.html?scene=NAME`: 8 interface graphics with real depth in Liquid Glass, documented in the
  `liquid-glass-3d-ui` skill (when to use which, the workflow, the craft rules; `references/scenes.md` has every
  parameter, `references/depth-craft.md` how to build a new scene). The depth comes from the object turning, words
  floating in front of the glass, slab thickness and a light sweep, never from shadows or camera moves (§5).

  | Kind | Scenes | Use |
  |---|---|---|
  | Overlays | `tilt` (Tilt Card), `flip` (Flip Card: Myth turns over to Fact; `?at=` lands the Fact on its word), `phone` (3D Phone: our own list or a real screenshot, never another company's app), `fold` (Fold Reveal: a checklist unfolds row by row) | Over the speaker with `--transparent`; real glass through `timeline.py render` (the masks follow the 3D turn); below the chest, above y 1500; `?slot=blur`, `?x=`, `?y=`, `?scale=` |
  | Full-screen beats | `stack` (Layer Stack), `carousel` (Card Carousel), `bars` (3D Bars: `?source=` required; without it a red EXAMPLE NUMBERS warning shows and QA fails), `prism` (Word Prism) | Cut in like b-roll (`"template"` in an `edit.json` b-roll entry); `--transparent` is refused |

  - QA before the plan: `node ../liquid-glass-3d-ui/scripts/ui3d_sheet.cjs "scene=flip&…" --transparent --bg still.jpg`
    renders a contact sheet and checks the build, the length, the sound cues, the safe area, sources and small text
    (`--size 1920x1080` for 16:9, `--all` for every scene).
  - Render `flip`, `carousel` and `prism` with `--blur 3` (fast turns). Their sounds come from the house kit
    (`<out>.sfx.json`).
- **Check badge:** red gradient circle with a white tick (`.nh-check`) for fact lists.

## 5. Motion: physical, calm and intentional

| Primitive | Spec | Easing |
|---|---|---|
| 01 Glass reveal (`.nh-reveal`) | Opacity 0→100%, scale 96→100%, 0.6–0.9 s (default 0.75), edge-highlight sweep | ease-out `cubic-bezier(.22,1,.36,1)` |
| 02 3D float (`.nh-float`) | Y drift ±12 px, rotation ±3°, 2.0–3.0 s loop (default 2.6) | sine in-out `cubic-bezier(.37,0,.63,1)` |
| 03 Kinetic type (`.nh-type`) | Mask reveal per word, stagger 40–70 ms (default 55), 0.35–0.55 s each (default 0.45) | ease-out, **no bouncy overshoot** |
| 04 Slam (`.nh-slam`) *(approved 2026-11-25)* | Lands from 2.5× with a 14 px motion blur clearing to sharp, opacity in over the first 55%, 0.28–0.36 s (default 0.32). Only for the hook word in the first 0.6 s and for condensed slam words; at most one per beat | expo-out `cubic-bezier(.16,1,.3,1)`, settles exactly at 1, **no overshoot** |
| Exit *(derived)* | Reverse of the reveal: opacity →0, scale →0.98, 0.3–0.45 s | ease-in `cubic-bezier(.64,0,.78,0)` |

- GSAP equivalents: `power3.out` or `expo.out` for reveals, `sine.inOut` for float. Never use `back`, `elastic` or `bounce`.
- Remotion: `Easing.bezier(.22,1,.36,1)`. For springs use `{damping: 200}` with `overshootClamping: true`.
- Put the reveal and the float on different elements (a wrapper and its child), because both animate `transform`.
- **Transitions between shots** *(derived)*: a straight cut by default, a 0.3–0.5 s soft
  dissolve, or a 0.3–0.5 s **dip to porcelain white** (ffmpeg `xfade=transition=fadewhite`).
- **Whip Slide and Slide Aside and Back** *(owner's OK, 2026-12-03; decision 14)*: `scripts/slide.py`, run by
  `timeline.py` from `"moves"`. The whip pushes one take off and the next on in 6 frames with real motion blur, on a
  join only; the slide aside moves the picture 32% of the width in 0.4 s (motion blur, eased in and out, no
  overshoot), carries the room on from the picture's edge and frosts it, and one or two words rise in there.
- **Banned:** whip pans inside a shot (the Whip Slide on a join is the exception), glitch or RGB split, camera zoom punches on footage, camera shake,
  flash frames, spins, bounces, light leaks, star wipes. The 04 Slam is a *type* entrance only:
  never on the logo, cards, captions or footage.
- **Pacing for high-retention reels** *(derived)*:
  - The hook headline is readable by 0.6 s.
  - Introduce a new visual beat every 1.5–3 s.
  - Hold any text for at least 1 s plus 0.25 s per word.
  - Leave scenes fully before the next one reveals. Never overlap two glass reveals of different beats.
- **Rhythm measured from the owner's references** *(R8–R16, 2026-11-26; numbers in `reference/style-references.md`)*:
  - A new visual event (a cut, or motion starting after a hold) every **1.0–2.5 s** (median) in motion pieces;
    a talking head changes the picture every 4–6 s. `timeline.py check` warns after 6 s with nothing new.
  - Moves are short (**0.2–0.4 s** median), then the frame **holds 0.5–0.9 s**, rarely a fully still frame over
    1.5 s. Keep something alive in a hold (the float, a drift). `qa.py` warns on frozen stretches.
  - **Carry one element across every change** (the red dot, a word, the shape), the way R8 carries "CREATE"
    across a match cut and R16 morphs one shape through every state. No empty frame between beats.
  - Text that swaps inside a moving container gets its own exit and entrance timing, so letters never overlap.
  - A sound lands on about **half to two-thirds of the cuts** (R9, R10, R12, R13), not on every one. The references
    master at −13.6 to −15.4 LUFS integrated; ours stays −14 with a true peak under −1.5 (several references clip
    above 0 dBTP).
- **Springs and motion blur** *(learned from prompt-motion.com build notes)*: every value is a pure function of
  time. A spring is a closed-form, critically damped step (no overshoot); a value that changes target several times
  is the sum of one spring per change (`motion-kit.html`: `spring`, `springTo`). For delivery, render graphics with
  real motion blur: `render.cjs --blur 4` blends 4 sub-frames over a 180° shutter (or `"motion_blur": 4` in
  `edit.json`).
- **Sound effects** *(owner request 2026-11-25)*: SFX are calm, glassy and sparse, the sound of the
  motion above. `scripts/sfx.py` holds an original kit synthesised in code, so there are no samples
  and no licence to check.

  | Sound | Marks | Level under the voice |
  |---|---|---|
  | `thud` | a slam word landing (0.18 s into the 04 Slam) | 6 dB |
  | `riser` | the lead-in to a slam (optional; ends on the cue) | 14 dB |
  | `whoosh` | a dissolve or a scene change | 10 dB (13 on b-roll dissolves) |
  | `swish` | a dip to white, including into b-roll | 10 dB |
  | `pop` | a glass card or data callout appearing | 12 dB |
  | `tick` | a check pill, badge or list item (a run steps up in pitch) | 14 dB |
  | `glass` | the logo or end card | 11 dB |
  | `boom` | a dramatic opening hit on the first frame (2026-11-30) | 5 dB |

  **More of the kit** *(owner, 2026-12-04: "Add more sfx")*: 17 more original sounds, each with its hit on the
  cue. They are offered in the plan for the moments they fit (the beat chart names them); templates keep their own
  cue sheets until the owner picks a new sound for an effect (an **Upgrade**, decision 15).

  | Sound | Marks | Level under the voice |
  |---|---|---|
  | `tap` | a tap or click on a phone or UI: toggle, button, cursor (a run varies a semitone) | 15 dB |
  | `type` | words typing on (a run of keys, about 1 s from the cue) | 16 dB |
  | `notify` | a message, comment or notification arriving (chat takeover, comment) | 13 dB |
  | `scroll` | a scroll or flick through a feed or a list (phone, UI world, Big Scroll) | 15 dB |
  | `fact` | a FACT, a right answer or a result | 12 dB |
  | `myth` | a MYTH or a wrong answer (two soft falling notes, never a buzzer) | 14 dB |
  | `stamp` | a stamp or verdict landing (MYTH / FACT, approved) | 8 dB |
  | `count` | a number counting up; the ticks speed up and a small bell lands on the cue | 15 dB |
  | `shutter` | a freeze frame, a photo or a before-and-after | 14 dB |
  | `drop` | a liquid-glass drop: a card, a lens or a bubble forming (a run steps up) | 13 dB |
  | `sparkle` | a shine sweep or a glint on glass or a product | 16 dB |
  | `fizz` | effervescence: a tablet dissolving, electrolytes (about 2 s) | 17 dB |
  | `rattle` | capsules rattling in a tub (a product shake) | 14 dB |
  | `lid` | a tub lid twisting open; the pop lands on the cue | 12 dB |
  | `reverse` | a reverse swell into a reveal; ends on the cue | 13 dB |
  | `impact` | a big mid-reel hit: the key number or the reveal (shorter than `boom`) | 7 dB |
  | `heartbeat` | a heartbeat: tension, a heart-health point | 9 dB |

  - The low sounds (`impact`, `heartbeat`, `stamp`) carry mid harmonics, so they still read on a phone speaker
    (measured above 300 Hz: as loud as `thud` or louder).
  - `riser`, `reverse`, `count` and `lid` build up to their cue, so a hit (`thud`, `impact`) may share it.
  - Listen to them all: `sfx.py --preview kit.wav`; export the WAVs for CapCut or Premiere: `sfx.py --kit sfx_kit/`.

  - **Where:** only on structure: slams, dips to white, pills, cards and the logo.
    - `render.cjs` writes a cue sheet (`<out>.sfx.json`) from the template's own animations.
    - `broll.py --plan-out` gives the b-roll moments.
    - Plain cuts into b-roll stay silent, and so do captions, kinetic type and ordinary cuts.
    - About one sound beat every 2 s at most; a run of ticks counts as one beat.
  - **Level:** each sound is set against the voice's measured loudness (above), and the mix is mastered to
    −14 LUFS. Music, when there is any, sits 18–22 dB under the voice, so SFX sit above the music.
  - **Banned:** cartoon boings, "vine boom" bass drops, record scratches, cash registers, glitch
    stutters, laugh tracks, camera-shutter clicks, and any sound on every word.
  - **Other libraries:** Epidemic Sound SFX only when the owner has a commercial plan that covers the
    business account. Keep the same placement and level rules.

## 6. Captions *(derived)*

- **Caption words are bare: no glass, box, pill or panel behind them** (the owner's call, 2026-11-25).
  Inter Bold 62 with a soft blurred shadow for legibility, never a hard black outline.
  - **Footage (default):** white words with a soft dark shadow.
  - **Light walls and the white stage:** graphite ink words with a soft white glow. Use ink only
    where everything behind the words is light; over dark clothing or busy footage, use white.
  - **Busy light-and-dark backgrounds:** white words with a stronger shadow.
- **Caption colours follow the video** (the owner's call, 2026-11-25). Always build captions with
  `--match <the video they go on>` (`scripts/caption_colors.py` does the analysis):
  - **Base:** read from the caption zone about twice a second. White for dark or mid footage,
    ink for light footage, and on mixed videos each caption follows what is behind it.
  - **Key word colour:** the video's own dominant colour, even a small accent (lime on a navy edit,
    green or mustard on a minimal white edit). It is re-coloured to a readable shade: bright on
    white words, deep on ink words (3:1 or better for large text).
  - **Fallback:** logo red (#D30204, or #C40205 on ink words) when the video has no clear
    colour or its colour is already warm or red.
  - **Per caption:** a caption switches to red when the video's colour sits right behind it at
    that moment (a blue key word on a blue shirt would vanish). Tested on R6, where the blue shirt
    sends every caption to red.
  - Caption words only. The logo, glass cards, callouts, kickers, data metrics and the serif
    accent keep the §2 palette.
- **Captions hand over to big words, never repeat them** (standing decision 6): drop a caption, or cut it to the words
  the graphic doesn't show, while a slam word, a word behind the head, a Highlighter Sweep or a beat says the line.
  When positions must differ inside one video, start the cue's text in the .srt with `{top}` (text bottom y 330, just
  under the top safe line), `{low}` (text bottom y 1492, e.g. under a chest print inside a frame break), `{bottom}`,
  `{mic}` or `{chest}`; colours are read from that band. Check every caption on preview stills: clear of the face,
  hands, big words, cards and any print on the clothes, inside y 250–1500, reading top to bottom.
- One key word per caption (a number, a unit or a claim word) goes in that key-word colour.
  Don't use scale pops or bounces.
- Keep each caption to 2 lines at most, about 28 characters per line, on screen for 1–3 s.
- **Position** (`captions.py --position`):
  - **`auto`: captions use the vacant space around the person** (owner request, 2026-11-25).
    `scripts/layout_plan.py` tracks the face (`person_track.py`) and, for every caption, fits the text
    into five candidate slots:
    - left or right of the head, from the safe edge to 40 px off the face, at head-to-shoulder height
    - above the head
    - the chest, one face-height below the chin
    - the bottom band under the person
    It wraps and resizes the text from 62 px down to 46 px, at most 3 lines, and picks the calmest slot that
    fits, measured by edge energy behind the text, with side slots preferred and the chest and bottom last.
    It keeps the previous caption's slot unless another is clearly better, never covers the face, and
    follows the person as they move. The words take the slot's own background: ink on a light wall,
    white elsewhere, and a strong shadow on busy ground. Use it with `--max-words 2` or `3`.
    `--prefer left|right|top|chest|bottom` uses one slot whenever the caption fits there; for example,
    `--prefer bottom` puts captions in the blur band. With no face (a faceless video) it falls back to `bottom`.
  - `bottom` (default without a person): the text bottom at about y 1400 on 1920, above the platform UI.
  - `mic`: centred about 58%, for seated desk and mic shoots, above a bottom blur band (R6).
  - `chest`: centred about 50% (R5).
  `--match` reads the colours from the same band the captions sit in.
- **Talking-head recipe:**
  1. `python3 scripts/captions.py words.json --out c.ass --match graded.mp4 --position auto --max-words 3 --keywords protein --serif-words really --plan-out plan.json`
  2. `python3 scripts/bottom_blur.py graded.mp4 blurred.mp4 --plan plan.json`. The band fades in **only
     while** a caption sits on a busy bottom; with nothing there, the video is copied unchanged.
  3. Burn `c.ass` into `blurred.mp4` (below).
  Needs `pip install opencv-python-headless==4.10.0.84`. The 4.x line ships the face model; 5.x does not.
- Quick path: `python3 scripts/captions.py words.json --out captions.ass --srt captions.srt --keywords creatine,protein --match video.mp4`
  turns word timings (Whisper / faster-whisper JSON, Remotion captions, or an `.srt`) into
  captions that follow every rule above, using the `reference/captions.ass` style. It never
  splits a number from its unit, highlights the number first and a `--keywords` claim word
  second, and leaves a caption one colour when it has neither. `--match` picks the colours
  from the video. Without it, captions are white with an red key word; `--style` and
  `--accent #RRGGBB` override by hand. Burn in with
  `ffmpeg -vf "ass=captions.ass:fontsdir=<skill>/assets/fonts"`. That folder holds the serif; Inter comes
  from the system fonts, so Inter must be installed.
- For animated captions (kinetic type), build them as an HTML overlay of bare Inter words with a
  soft `text-shadow`, no chip or glass, and render it with `--transparent`.
- Source notes go in a glass callout (`templates/overlay-callout.html`), not in captions.
- **Talking-head kinetic captions** (one big key word plus small italic connector words, placed beside the head
  or in the top band) are specified in `reference/style-references.md` ("Captions: arrangement, font styles and
  placement"), measured from the owner's reference reels.

## 7. Formats and safe zones *(derived)*

- **9:16 reels, Shorts and TikTok:** 1080×1920 at 30 fps.
  - Keep text and logo inside x 72–1008, y 250–1500.
  - Nothing important in the bottom 420 px or the top 250 px.
- **16:9 product films and education:** 1920×1080. Use 96 px margins and `.nh-landscape`.
- **4:5 feed:** 1080×1350 with 72 px margins.
- **High-quality, full-HD output** *(owner, 2026-11-26, every future edit)*: deliver 1080×1920 (or the format's full
  HD size) as a clean master the platforms re-encode from. `scripts/encode.py` holds every setting:
  - **between steps:** x264 CRF 4, preset fast, so eight passes still end above the old delivery quality;
  - **delivery** *(maximum size, owner 2026-11-27)*: H.264 High 5.1, 8-bit yuv420p, **CRF 2, preset slower**, BT.709
    tags, capped at 100 Mbit/s, AAC **320 kb/s** at 48 kHz, `+faststart`; loudness −14 LUFS, true peak ≤ −1.5 dBTP.
    Measured on 8 s samples: a talking head about 27 Mbit/s (about 200 MB a minute; was 9.9 Mbit/s at CRF 14), a
    graphics reel about 9 Mbit/s; PSNR 58.7 dB against the source (was 50.9). Not CRF 0: true lossless switches to a
    profile phones, Instagram and WhatsApp can't play. `qa.py` reads the CRF x264 wrote into the file.
    `timeline.py render` ends with it; for any other output run `python3 scripts/encode.py deliver in.mp4 out.mp4`;
  - **enlarging:** Lanczos plus a light unsharp, never the default bicubic;
  - **source:** `qa.py --source take.mp4` (automatic in `timeline.py render`) warns when the take is below full HD.
    WhatsApp shrinks video to about 576×1024 at 1.3 Mbit/s, so ask for the **original camera file** (attached in
    WhatsApp as a Document, or by Google Drive) before editing: no encoder setting can put back detail the source
    never had;
  - **size caps** (WhatsApp 16 MB): make a copy with the `halfsize` skill from the delivered file; the master stays.

## 8. Content rules (evidence-led)

- Every number shows its **unit** and an on-screen **source note** ("Source: …").
- Never invent statistics, doses, studies or results. If the user gives no source, ask, or
  put `[SOURCE NEEDED]` in the draft and flag it.
- No cure, treat or guarantee claims, and no before-and-after promises. Keep the tone calm and factual.
- The copy in the templates is example content (the ISSN creatine position stand). Replace it.

## 9. Workflow for any video edit

**Plan every footage edit as one timeline** *(owner request 2026-11-25)*: an `edit.json` lists the take and
every track (b-roll, effects, overlays, captions, SFX, end card).
- `python3 scripts/timeline.py check edit.json --motion` tests it against the rules below and draws
  `edit.timeline.png`, an editor-style view with the hook zone, every track and the speaker's gesture moments.
  Show the owner the drawing before rendering.
- `python3 scripts/timeline.py beats edit.json` writes the **beat chart** (`edit.beats.png` and `edit.beats.md`): one row
  per beat (b-roll, effect, glass overlay, the speaker between them, the end card) with its time, what is on screen and
  its main words, the caption that starts in it and its position, and its sound cues (template ticks and whooshes
  included), then the rule check. Show it before every render (decision 9).
- `python3 scripts/timeline.py edit edit.json --motion` writes `edit.editor.html`, a drag-and-trim timeline the
  owner edits **before the final render**:
  - Clips move and trim, and each clip's content (which b-roll, orbit words, which sound) can change, but only
    among brand-approved choices. Colours, fonts and the caption look can't be edited.
  - The rules re-check live as clips move.
  - "Copy edit.json" brings the edit back, to save over `edit.json`.
- `python3 scripts/timeline.py render edit.json` builds the reel in the right order with the tested scripts
  and ends with `qa.py`. Overlays get real glass (§4 A); a b-roll entry with `"template"` renders a motion-kit
  beat (§4 L) and keeps its colours ungraded; `"motion_blur": 4` blurs every rendered graphic.
- **Music is part of the render** *(2026-12-03: the creatine master first came out without its score)*:
  `"music": {"mood": "drama", "under": 14}` in edit.json scores `score.py` to the edit and mixes it under the voice
  before the delivery encode, then sets the mix to -14 LUFS (two-pass). Its hits fall on the whips, b-roll starts and
  card starts (moments within 0.5 s count once), the intro on the first card's first beat, the ending at the CTA; give
  `"cuts"`, `"intro"`, `"ending"` to set them by hand, or `"file"` for a cleared track. `"under"`: 14 dB for drama,
  18 for calm. `python3 scripts/timeline.py music edit.json [--out try.mp4]` redoes only the music and the delivery
  from the last render (about 4 minutes, no full re-render).
- `python3 scripts/timeline.py export edit.json` writes `edit.otio` and `edit.srt`: the same edit as a real
  timeline (V1 speaker then end card, V2 b-roll and beats, V3 overlays, A1 voice, A2 every SFX as a clip, effects as
  markers) for **DaVinci Resolve** (File > Import > Timeline), Premiere or Kdenlive. Rendered media are named by what
  made them, so an old render is never picked up.
- The steps below still apply. The timeline is how they are written down and run.

1. **Read the brief and probe the footage:**
   `ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of compact in.mp4`,
   and `python3 scripts/encode.py check in.mp4`: below full HD (a WhatsApp copy), ask for the original file first.
2. **Check that the logo exists and matches its sha256.** If not, ask for it.
3. **Plan beats:** hook (0–3 s), evidence or value, and an end card or the logo only if the owner says yes when asked
   (standing decision 1). Choose components from §4.
4. **Build graphics** by copying a template from `templates/` and editing only its `SCENE` object
   and copy. Keep `assets/brand.css` as the single source of truth.
   - `reel-9x16.html`: a full-frame branded reel (hook → data callout → logo end card).
   - `overlay-callout.html`: a transparent glass callout to lay over footage.
   - `hook-slam.html`: a 10 s hook. Two condensed slam words 5 s apart, Inter lines ending on a serif accent
     word, check pills, then the original logo. Colour schemes via `?scheme=` (see §2).
   - `molecule-3d.html`: a realistic 3D molecule (pick it with `?molecule=<id>`). Set the copy in `SCENE`.
   - `product-hero-3d.html`: the real product photo in a 3D studio (`?photo=/path/pack.png`).
   - `headline-wall.html`, `phone-mockup.html`, `ui-world.html`: the R7 overlays (§4 K).
   - `chat-takeover.html`: a chat sequence (list → pick → typed message → send → reply), above the head or
     taking over the frame (§4 I).
   - `motion-kit.html?scene=NAME`: the 21 motion-kit beats and overlays (§4 L).
   - `ui-3d.html?scene=NAME`: the 8 Liquid Glass 3D UI scenes (§4 P; the `liquid-glass-3d-ui` skill).
5. **Render** (from this skill's folder):
   - Full video: `node scripts/render.cjs templates/reel-9x16.html --out out.mp4`
   - Overlay for footage: `node scripts/render.cjs templates/overlay-callout.html --transparent --out callout.mov`
   - End card only: `node scripts/render.cjs templates/reel-9x16.html --from 8.15 --out endcard.mp4`
   - QA still: `node scripts/render.cjs <page> --out frame.png --still 5.2`
   - With motion blur: add `--blur 4` (4 sub-frames per frame, 180° shutter; render time grows 4×)
   - Real glass over footage: `--transparent --real-glass` and `--transparent --glass-mask`, then `scripts/glass.py`
   - 3D molecule: `node scripts/render.cjs "templates/molecule-3d.html?molecule=caffeine" --out caffeine.mp4`
   - 3D product hero: `node scripts/render.cjs "templates/product-hero-3d.html?photo=/abs/pack.png" --out hero.mp4`
   - Add `&samples=8` to either for the delivery look (motion blur and depth of field). On a
     CPU-only machine a draft runs at about 0.5 s per frame and `samples=8` at about 8×;
     with a GPU it is much faster. Add `--transparent` for an overlay that keeps the shadow.
   - Preview a 3D template in a browser through a local server, because ES modules don't load from
     `file://`: `python3 -m http.server -d . 8000`, then open `localhost:8000/templates/molecule-3d.html`.
6. **Edit the footage:** reframe, grade, b-roll cutaways (§4 F), composite, caption, transition,
   end card, then sound effects and loudness (§5 Sound effects, `scripts/sfx.py`, run last). Follow
   `reference/footage-editing.md`; every recipe in it has been tested.
7. **QA before you deliver.** Run `python3 scripts/qa.py out.mp4` (add `--graphics` for an
   all-graphics piece, `--expect <s>` for the planned length). It checks format, codec,
   audio, faststart, loudness, the logo hash, stray hues and black frames, writes a
   contact sheet, warns on frozen stretches (rhythm), and exits 1 on any FAIL. Then look at the sheet and at
   full-size stills. Check that:
   - the logo is the original file, unaltered, with clear space and no name repeated beside it
   - at most one serif accent word per line and one slam per beat; the serif is never on a number
   - the palette holds 55/20/15/10, there is one accent focal point, and no stray hues (a matched
     caption key word may be the video's own colour; run `qa.py` without `--graphics` then). The brand's ink and
     slate gradients (hue 211-214°, saturation 0.5 or less) are not stray (2026-12-03); a saturated blue still is
   - no text is clipped, colliding with icons or bars, or outside the safe zones
   - motion has no overshoot, timings are within range, and beats don't overlap
   - every number has a unit and a source
   - the export specs match §7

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
| Captions in 3D around a talking head: depth groups, a hero word behind the head, a ring of words in front | `camera-3d-captions` skill (vendored, Apache-2.0, HyperFrames) | §6 type and colours; **no whip-ins, push-ins or camera zooms** (§5): depth, rings and words behind the head only |
| Interface graphics with real 3D depth: a tilt card, a myth-to-fact flip, a 3D phone, a fold-out checklist, an isometric stack, a card carousel, 3D bars, a word prism | `liquid-glass-3d-ui` skill (in-house, 2026-12-04; template `templates/ui-3d.html`, §4 P) | Built on these rules; QA sheet (`ui3d_sheet.cjs`) before the plan; no camera moves, no shadows, one red focal point |
| An animated science or maths diagram (absorption, a dose curve, a ratio, a graph that draws itself) | `manim-composer` to plan, then `manimce-best-practices` to build (vendored, MIT; `pip install manim`) | White or ice background, ink type in Inter, Logo Red #D30204 as the one accent, no shadows beside words, unit and source on every number; render a clip and place it with `timeline.py` |
| A small vector animation as a Lottie file (icon, check mark, loader, stat counter, lower third) for the app, the website, Remotion or HyperFrames | `text-to-lottie` skill (vendored, MIT; Skottie player in its `player/` folder) | §2 palette, §5 critically damped motion (no bounce), no shadows beside words; never the logo (use the original file as a layer) |
| A whole film made in OpenMotion Cloud (templates, recreating a reference, AI media) | `openmotion` skills (vendored, Apache-2.0), only with the owner's OK: the footage goes to their cloud and generation spends credits; connect from the owner's own app (this cloud session can't reach it) | All the owner's standing decisions; nothing it generates replaces the real logo, products or the owner's voice |
| An AI still or clip the owner can't film (generic b-roll: sunlight through an office window, vegetables on a table; a background plate or texture) | `open-generative-ai` skill (vendored, MIT; Flux, Midjourney, Kling, Veo, Sora, Seedance… through MuAPI), only with the owner's OK for that job: every generation spends MuAPI credits | Never the logo, products, labels, results or a real person's face or body (face swap and product shots are blocked); disclose AI; grade it and cut it in as 1-4 s b-roll |
| Ideas: 240 Claude motion videos with the prompt or skill behind each | prompt-motion.com (allowed in this repo's cloud environment; `reference/learned-tools.md`) | Borrow the technique, rebuild it in Liquid Glass |
| Finish or re-cut the edit on a desktop editor | DaVinci Resolve via `timeline.py export` (.otio) | Effects are markers; render them with `timeline.py render` |
| Royalty-free music | Mixkit (free licence covers social and ads, no attribution; check each track's licence page) or Epidemic Sound with a commercial plan | 18–22 dB under the voice |
| Building or fixing this skill's own tools (a new effect or script, a render bug, a multi-step change to the pipeline) | `superpowers` plugin (Jesse Vincent / obra, Anthropic Directory, MIT; added 2026-12-04: "Add superpower skill"): brainstorming, writing-plans, systematic-debugging, verification-before-completion, test-driven-development, code review | The owner's process wins (decision 9, CLAUDE.md 7): for a video, the plan is the beat chart, the timeline drawing and the stills, not its brainstorming Q&A. Its git skills (worktrees, finishing a branch) follow decision 12: commit only when the owner asks, merge to `main` only on a yes, never remove installed skills |
| Final check | `scripts/qa.py`, then §9.7 by eye | — |

**When a companion disagrees with this skill, this skill wins.** Take structure and
tooling from companions, never their look:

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

## Files

```
SKILL.md                       this guide
assets/logo/nutrition-hub-logo.png   ORIGINAL logo (never modify)
assets/brand.css               tokens, components and motion primitives
templates/reel-9x16.html       full branded reel (edit the SCENE object)
templates/cover-9x16.html      reel cover: a still from the reel + its title in the lockup style (lead + 1-2 big lines);
                               ?pair=sans (the owner's cover default since 2026-12-03): Anton slam + Montserrat tracked line,
                               kept inside the profile grid's 3:4 crop and off the face; ?guides=1 shows the crop;
                               ?front= (cut-out) puts the title behind the head (Word Behind), ?over= adds words in
                               front on the chest (Depth Scatter), ?badge=1 a red "!" at the end. Best quality: rebuild
                               the still from the 4K camera original and render with --size 2160x3840 (lossless PNG)
templates/overlay-callout.html transparent glass callout for footage
templates/hook-slam.html       10 s hook: Bebas slams + Inter lines with a serif accent + pills + logo; ?scheme= colour schemes
templates/chat-takeover.html   chat sequence overlay (R4): ?layout=top (above the head, ?bottom=), full (takeover) or comment (R7)
templates/headline-wall.html   R7: real headlines on porcelain cards pop in around the speaker
templates/phone-mockup.html    R7: a porcelain phone swings in beside the head with a real screenshot or photo
templates/ui-world.html        R7: glass UI cards act out a task (prompt, progress, filmstrip, preview)
templates/motion-kit.html      R8–R18 + tested films: 21 motion-kit beats and overlays by name (?scene=), springs, carried red dot
templates/ui-3d.html           8 Liquid Glass 3D UI scenes by name (?scene=): tilt, flip, phone, fold, stack, carousel, bars, prism (§4 P)
assets/fonts/                  Instrument Serif Italic + Bebas Neue (SIL OFL 1.1), with licences and SOURCE.md
templates/molecule-3d.html     realistic 3D molecule (ceramic + frosted glass, studio light, real-camera blur)
templates/product-hero-3d.html real product photo in a 3D studio (shadow, reflection, parallax)
templates/winter-wellness.html 48 s 3D science reel (owner brief 2026-11-26): snow, generic softgels/tablets/powder, bone,
                               muscle, immune cells, citrus + vitamin C, zinc crystal, heart + membrane, BCAAs; frost wipes
assets/wg3d.js                 the 3D studio: PBR materials, light, shadow catcher, camera, builders
assets/molecules/              computed conformers of 17 supplement molecules (+ library.json of verified SMILES)
assets/vendor/three/           three.js r170 (MIT), vendored
scripts/make_molecule.py       SMILES → verified 3D molecule JSON (needs RDKit)
scripts/render.cjs             HTML → MP4 / ProRes 4444 / VP9-alpha / PNG (Playwright + ffmpeg); --blur motion blur; real-glass passes
scripts/captions.py            word timings / SRT → Liquid Glass .ass captions (+ .srt sidecar)
scripts/caption_colors.py      reads a video and picks caption colours to match it (used by captions.py --match)
scripts/bottom_blur.py         R6 bottom blur band for footage: progressive blur + dark or light fade (--auto follows the person)
scripts/broll.py               b-roll cutaways over a talking head: on spoken words or set times; cut, white dip or dissolve
scripts/sfx.py                 original SFX kit (25 synthesised sounds) + mixer: cue sheets, b-roll plans, levels under the voice, -14 LUFS master
scripts/score.py               original music made in code (no licence): 120 BPM pad, FM pluck arpeggio, bells, sub pulse, swells on cuts;
                               --mood drama: dark cinematic (taiko drums, sixteenth-note ostinato, braams, hits on cuts, a build)
scripts/bg_drama.py            Background Drama: the room behind the speaker deeper and richer, the person untouched (medium | strong | max)
scripts/fx.py                  person-aware effects: orbit (spheres or word chips around the head) and frame escape, plus the pack below
scripts/fx_pack.py             R7 pack for fx.py: sticky text, before + after wipe, pull-back reveal, depth scatter, green screen
scripts/person_matte.py        person mattes for fx.py: head shape from the face track, plain-wall key, or a matte video
scripts/motion_track.py        head (full frame rate) and hand tracking, gesture / hands-up / head-move moments, --preview
scripts/timeline.py            one edit.json timeline for the whole edit: check (rules + drawing), edit (drag-and-trim page), render (every step,
                               the music mixed in, then qa.py), music (the music and delivery again), export (.otio for DaVinci Resolve)
scripts/cover_frame.py         the reel cover at 4K: find the camera-original frame, rebuild it with the reel's look, render, crop the 4:5 slide 1
scripts/pack.py                the publishing pack: draft pack.json from the edit, then the carousel (2160x2700), thumbnail (3840x2160) and text
scripts/product_frame.py       the product image (decision 21): cut the product out, the frame-escape card with the centre blur, the logo plate, the 4:5 post
templates/timeline-editor.html the drag-and-trim timeline page timeline.py edit fills in (style locked; live rule checks; copy edit.json)
scripts/person_track.py        finds where the person is (face track) for auto caption placement and the blur band
scripts/layout_plan.py         picks the vacant slot around the person for each caption and when the blur band is needed
scripts/qa.py                  automated delivery QA (specs, loudness, logo hash, hues, frozen stretches, contact sheet)
scripts/glass.py               real glass over footage: refraction, dispersion, frost, porcelain tint, rim light under each panel
scripts/screen_insert.py       put a beat on a real screen in footage (auto-detect, --corners, --track, glare and glow)
scripts/person_cutout.py       remove the background: MODNet every frame + BiRefNet-lite keyframe guide; stage, blur, picture or clip
scripts/voice.py               clear, natural voice: measured mud cut, presence and air lifts, light denoise, de-esser, compression
scripts/voicefx.py             voice throws: a ducked plate tail (and echo on the hook word) on 2-4 key words; the voice stays dry
scripts/freespace.py           the chest line, the free (calm) side under it and whether the bottom blur is needed, per card window
scripts/textsize.cjs           small-text size check: every text under 44 px on a template frame, as drawn (floors 28 / 30 px)
scripts/encode.py              maximum-quality output: CRF 4 steps, the CRF 2 delivery encode, Lanczos enlarging, source check
scripts/handle_check.sh        Sherlock: where @nutritionhubkhanna and its look-alikes exist on Instagram, YouTube, TikTok, Threads, X and more
reference/playbook.png         the original brand playbook sheet
reference/captions.ass         caption style for ffmpeg/libass
reference/footage-editing.md   tested ffmpeg recipes for real footage
reference/broll-shot-list.md   what to film in the store for b-roll, how to film it and how to name the files
reference/blender-mcp.md       Blender MCP (the repo's .mcp.json): one-time set-up on the owner's computer and the rules for using it
reference/openchatcut.md       OpenChatCut MCP (the repo's .mcp.json): timeline editing with draft approval, set-up, and the Liquid Glass rules inside it
reference/ghost-editor.md      ghost-editor on the owner's Mac: only its raw cut (retakes out) and its person matte for the frame escape
reference/effect-names.md      every effect, style, sound and tool by the name the owner uses, mapped to its command
reference/direction.md         the director's playbook for attention (hook, retention, sound, text, ending) and the
                               Director's report (timeline.py direct edit.json): run it on every plan before the beat chart
reference/style-references.md  the owner's reference reels: techniques, measured rhythm, colours and fonts, open decisions
reference/learned-tools.md     what was learned from prompt-motion.com and the tools the owner shared, and what was installed
reference/typography-pairings.md  the owner's font-pairing chart and font styles (2026-12-03), licences, free look-alikes
```
