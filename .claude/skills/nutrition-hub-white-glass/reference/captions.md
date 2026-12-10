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
