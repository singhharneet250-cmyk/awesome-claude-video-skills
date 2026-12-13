*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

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
  The gold stays the logo's own (owner, 2026-12-10: "don't add golden instead of use white"). The shades of red for
  the big numbers, key words and ribbons are measured on the H, as Logo Red is (decision 4; SKILL.md decision 15).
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
| Red as text | `#D30204` | The H's body red (owner, 2026-12-09; was `#C40205`). Kickers and units. Bold, 28 px or larger. |
| Red gradient | `#FC2B16 → #D30204 → #A80103` | Pills, check badges, bars |
| Slate | `#596879` | Body copy, source notes (5.7:1 on white) |
| Mist grey | `#8290A0` | Labels and meta only (3.3:1, so never essential info) |

**Gradient type and glass** *(owner, 2026-11-26, every future edit)*: the brand colours are drawn as gradients.

| Gradient | Stops | Where |
|---|---|---|
| Ink gradient | `#46668C → #202B38 → #121922`, top to bottom | Headlines, labels, card copy, chip words |
| Red text gradient | `#EF0706 → #FC2B16 (18%) → #FB0F0A (34%) → #D30204 (52%) → #9A0102 (70%) → #930102`, top to bottom: the H's own gloss (owner, 2026-12-09) | Kickers, units, the accent word, slam words |
| Slate gradient | `#7C90A6 → #596879`, top to bottom | Body copy, sub-lines, source notes |
| Glass tint | soft rose `#FFD4CE` (lit corner) → white → cool ice `#C4D8F2` (far corner) | Every glass card, chip and handle |
| Shades of red (big type) | from the H, top to bottom: blush `#FFE0D8 → #FC8A70` (a paler tint of its highlight); light `#FC7E62 → #FC472D → #FC2416 → #FB0E0A → #EC0206` (its lit top: the recommended shade on a red or dark room); bright `#FC2416 → #D30104 → #BD0104` (its middle); deep = the red text gradient (the whole H: the recommended shade on a light room); wine `#BD0104 → #930102 → #6A0102` (its shaded foot) | Numbers, key words and ribbons at 70 % (`--red`, else picked for the room; owner, 2026-12-10: "Also use some light shade of red", "Use the recommended setting") |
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
| Kicker | 30 / 700 UPPERCASE (was 28; decision 17, 2026-12-13) | +0.20em | red text |
| Label / meta | 30 / 600 UPPERCASE over footage or as a card label (decision 17; chips 30 since 2026-12-13); 24 only inside a phone mock | +0.14em | mist |
| Data metric | 150–220 / 800, tabular numbers | −0.02em | ink, unit in red |
| Caption | 62 / 700 | 0 | bare words: white with a soft shadow on footage, ink on light backgrounds |

Headlines are short, sentence case and end in a full stop ("Creatine, explained simply.").

**Another face per video** *(owner, 2026-12-11: "Make it flexible for different fonts use"; decision 26)*. Inter is
the default; `"font": KEY` in edit.json sets a video's cards and captions in another free face from
`assets/fonts/fonts.json` (`python3 scripts/fonts.py` lists them):

| Key | Face | Where | Note |
|---|---|---|---|
| `inter` | Inter | cards, captions | the default |
| `inter-display` | Inter Display | cards, captions | the recommended upgrade: Inter's display cut, crisper at these sizes |
| `poppins` | Poppins | cards, captions | round geometric, common in Indian reels; captions at 91 px look like Inter 62 |
| `outfit` | Outfit | cards, captions | clean geometric; given back 0.02em of the cards' tight tracking |
| `plus-jakarta` | Plus Jakarta Sans | cards, captions | friendly modern grotesk |
| `montserrat` | Montserrat | cards, captions | wide geometric, the covers' quiet line |
| `anton`, `bebas` | Anton, Bebas Neue | captions only | loud display faces; the cards keep Inter |
| `instrument-serif` | Instrument Serif | captions only | one weight; a serif caption only on the owner's pick (decision 6) |

The sizes and tracking in the table above stay as they are: render.cjs `--font` swaps the face (`--nh-font`) before
the page builds, so the templates measure their words in it. A face whose letters crowd at the house's tight tracking
gets some back (`"track"` in fonts.json). The numbers, kicker, labels and small text follow the same face.

**Accent serif: Instrument Serif Italic** (`.nh-accent`)
- One word per line, and at most one per beat, inside an Inter headline or kinetic line:
  "Protein isn't the whole *story.*".
- Always red: #D30204, the H's red (owner, 2026-12-09), on light backgrounds and over footage.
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

**Sky Type** *(R26, the owner's ask, 2026-12-10: "Adopt the colour grading of the typography used in the video. Behind
the head and other", "Typography")*: R26's display type, measured from its frames.
- **Face:** condensed capitals in Bebas Neue (R26's face is a Bebas-style condensed sans); names lean (italic).
- **Grade:** a diagonal sky gradient, deep sky on the left (#3896DE), sky (#5AB4E7), a pale glint band (#BEE6F8),
  bright sky (#70C4EE) and pale sky on the right (#96D6F3). Behind the head the word's lower part also fades into the room.
- **Kept:** the red accent word (one red focal point) stays Logo Red, now in Bebas; captions stay Inter Bold; small text,
  pills and the logo are untouched.
- **Switch:** `"type": "sky"` in edit.json (every template, plus `"color": "sky"` on the behind and escape words), or
  `?type=sky` on any template URL (assets/gradients.js does it), or `fx.py behind|escape --color sky`.
- **Reads best** over mid and dark footage, as in R26. On the white stage the glint is soft; keep big sizes there.
- It sets aside the brand ink/red type grade for the video it's used on (decision 22). Whether it becomes the default
  for every video is the owner's call.

**Font pairing library** *(owner's references, 2026-12-03: "Add these typography and fonts style in your memory")*:
`reference/typography-pairings.md`. It holds the owner's pairing chart: ✓ serif + sans, serif + script, sans + sans,
sans + script and sans + serif; ✗ script + script and serif + serif. It also holds the rules the good pairings share
(one loud face and one quiet face, contrast in at least two ways, partner 15–35% of the hero's height, at most two
families per frame), the fonts from the screenshots by look with their licences, and free (OFL) look-alikes. Our
house pairings already follow the chart: Inter + Instrument Serif and Inter + Bebas Neue. A new display face from the library
is an upgrade option (decision 15). Offer it on a cover, title or thumbnail, next to the house version on the same
still, and only if it is free for business use.
