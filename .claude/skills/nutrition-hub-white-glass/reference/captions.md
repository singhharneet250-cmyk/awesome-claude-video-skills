*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

## 6. Captions *(derived)*

- **Caption words are bare: no glass, box, pill or panel behind them** (the owner's call, 2026-11-25).
  Inter Bold 62 with a soft blurred shadow for legibility, never a hard black outline.
  - **Footage (default):** white words with a soft dark shadow.
  - **Light walls and the white stage:** graphite ink words with a soft white glow. Use ink only
    where everything behind the words is light; over dark clothing or busy footage, use white.
  - **Busy light-and-dark backgrounds:** white words with a stronger shadow.
  - **Black Pills** *(R25, an option on the owner's ask, 2026-12-10)*: `--style pill` (`"style": "pill"` in
    edit.json): white Inter Bold on a black box, the key word yellow (`--accent "#D30204"` for Logo Red). It sets aside
    the bare-caption default for that video only; the owner decides if it ever becomes the default.
  - **Paper Pills** *(R26, 2026-12-10)*: `--style paper`: ink Inter Bold on a porcelain box, the key word Logo Red. The
    brand version of R26's white caption boxes; it reads on busy or dark footage where bare white words fight the
    background. Like Black Pills, an option per video. Both boxes take no blur, and `{top}`/`{low}` can sit right
    against the first word (`{top}Five cuts`; fixed 2026-12-10, it used to print "(top)").
  - **Another font** *(owner, 2026-12-11: "Make it flexible for different fonts use"; decision 26)*: `--font KEY`
    (`"font"` or `"captions": {"font"}` in edit.json) sets every caption style in a face from `assets/fonts/fonts.json`.
    libass sizes a face by its line box (win ascent + descent), so each face is measured (`scripts/fonts.py`) and set at
    the size that looks like Inter 62: Inter Display 63, Outfit 69, Anton 71, Montserrat 82, Plus Jakarta Sans 84,
    Poppins 91. Line breaks (`LINE_CHARS`), the caption fitter (`layout_plan.py` CHAR_W and sizes), the Glass UI
    tracking and the lead line's place follow the face. Faces with a tall line box (Poppins, Plus Jakarta Sans) set
    their two lines a little further apart. Inter's output is unchanged byte for byte.
  - **3D captions** *(owner, 2026-12-12: "Make used captions in 3d")*: `--d3` (`"captions": {"d3": true}`). Each caption
    swings in from a strong turn (88° beside the head, 72° tipped back when centred) in 0.26 s, then rests at 28° turned
    toward the head (a centred line: tipped back 18°, turned ±12° by turn) and drifts about 5° while it holds. The turn is
    `\frx`/`\fry` with `\org` at the caption's centre, re-injected after each `\r` so the gradient strips, the key word
    and the type-on all turn together. Place and size are unchanged, so the placement checks hold. Tested on the
    protein-label take: the swing reads at 2-4 frames, the rest is a soft perspective that stays easy to read.
  - **Bigger captions and depth** *(owner, 2026-12-17, on the first R31 test reel: "Increase captions size and add 3d
    effects for better visibility"; picked 1.6x from a size sheet of 1.0x to 1.8x)*: `--size 1.6`
    (`"captions": {"size": 1.6}`) scales the caption face and everything that follows it (line breaks, fitter, tracking);
    `--depth 7` (`"depth": 7`, in px) adds an extruded side in the key colour's deep shade (22 %) under and right of each
    word, with a thin outline and a 1.2 px soft edge in place of the wide shadow, so the letters read as solid 3D blocks
    over a busy room. Use with `--d3`, or alone for the front angle (below). Both are per-video options, offered on the
    size sheet; 1.0 and no depth stay the defaults. A fix came with it: the `{low}`/`{top}` cue path drew every caption
    at 62 px whatever the face; it now uses the face's measured size (Inter Display 63, as intended).
  - **Front angle** *(owner, 2026-12-18: "Make captions from front angle")*: `--depth` without `--d3`
    (`"depth": 7`, no `"d3"`): the depth stays, the turn goes and every line faces the lens. On the 1.6x test reel the
    turn pushed "anabolic window nu" to x 1026, past the safe edge; front angle kept all 27 captions inside x 72–1008.
    The same day's fix: the depth pass turned `\blur6` into `\blur1.2` before the turn was re-injected after each
    `\r`, so with `--depth` the words after a key word lost the depth, and with `--d3` the turn too ("Eh calories ta");
    every `\r` now gets them back. For the Muscle Pro style of 3D words (camera, words behind the head) see Front Camera Captions
    in `effect-names.md`.
  - **Glass UI captions** *(owner, 2026-12-11: "Also make the captions match Glass UI"; decision 25)*: `--style glass`,
    added by `timeline.py` itself when `"style": "glass-ui"` and the look is `liquid` (an aura look keeps its own
    caption colours, as its cards keep their skin). Still bare words in Inter Bold 62 with the house shadow, beside the
    head, `{top}`/`{low}` as always. What changes, after R30's caption (16.5–19 s):
    - **Colour:** near-flat white (white to #EEF2F6), like the untinted glass; the key word **light red #FC472D**
      (Logo Red lifted for a dark room, the red of the Glass UI room; R30's gold is never used). On a light wall the
      words go ink, the key word Logo Red.
    - **Type:** tracked tight (`\fsp-1.5` at 62 px, set inline: libass ignores the style's Spacing field), the font
      unchanged.
    - **Typed in as spoken:** each word fades in over 90 ms from 30 ms before it is said. Hidden words keep their place,
      so the line never shifts while it builds. `"type_on": false` in `"captions"` (or `--no-type-on`) shows each
      caption whole; the look sheet always shows it whole.
    - **Lead line:** a connector word that starts a caption (te, ki, par, fir, ate, and, but, so...) goes small on its
      own line above it, starting where the first word starts, its letters typed in: Inter SemiBold 40 at 85 % white
      (`"lead": "sans"`, the default; the owner picked it, option A, over the serif lead on 2026-12-11). At most 2
      words, 2 words always stay below, never on two captions in a row.
      `"lead": "serif"` is R30's own (Instrument Serif): it sets aside "no serif words in captions" (decision 6), so
      only on the owner's pick. `"lead": "none"` turns it off. Check on the stills that the lead clears the head.
- **Caption colours follow the video** (the owner's call, 2026-11-25). Always build captions with
  `--match <the video they go on>` (`scripts/caption_colors.py` does the analysis):
  - **Base:** read from the caption zone about twice a second. White for dark or mid footage,
    ink for light footage, and on mixed videos each caption follows what is behind it.
  - **Key word colour:** the video's own dominant colour, even a small accent (lime on a navy edit,
    green or mustard on a minimal white edit). It is re-coloured to a readable shade: bright on
    white words, deep on ink words (3:1 or better for large text).
  - **Fallback:** logo red (#D30204, the H's red; #FC2B16, its highlight, over dark footage) when the video has no clear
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
    follows the person as they move. Under `timeline.py` it also never covers an overlay while it shows, or an
    effect's big word: the top band each word effect fills (across and dust to y 360, bignum 600, escape 560,
    behind 760, spotlight 820) and, for an effect with a `"source"`, its source line (y 1420–1530). Added
    2026-12-14, after "vich ghatto-ghatt" sat on the 25–40 Big Number and "zaroor rakho" on GALTI #2. The words take the slot's own background: ink on a light wall,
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

**Steady places** *(2026-12-25)*: with an `.srt`, `timeline.py` keeps one-word captions in a fixed place: `{low}` over a Paper Cut scene or a
filmed cutaway (below the pieces), `{head}` (text bottom at y 535, just above the head) while a glass card is up, and the chest otherwise. A cue's
own tag wins; `"captions": {"steady": false}` turns it off. On a light room a placed caption turns ink.

**Tone follows the cut** *(2026-12-26, the winter reel)*: a word held over a cut kept the old shot's tone (ink on the dark jacket, white on the
paper b-roll; 11 of 135 captions). `scripts/caption_tone.py` runs just before the captions are burned in and switches words and halo together on
the frame the shot changes. Red key words, pills and Glass UI captions keep their own look.
