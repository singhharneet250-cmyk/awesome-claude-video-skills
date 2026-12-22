*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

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
- `python3 scripts/timeline.py plan edit.json --stills` *(2026-12-05, the one command for every plan)* runs check,
  beats, direct, the style and look sheets and a compact font sheet in one go; `--stills` adds a fast preview render
  and one still per beat with the safe floor (y 1500) drawn, `--motion` the gesture track, `--no-looks` skips the
  sheets. It writes `edit.plan.md`: a one-line summary, the files to show the owner, what to fix first (rule FAILs and
  the Director's fixes) and the questions to ask in one question card (style, studio quality, look, font, voice A/B,
  end card or logo, upgrades). It exits 1 on a rule FAIL. The Director's report in it ends with the editor's polish
  pass (2026-12-19, decision 35): the colour across the takes, J and L cuts, a sound on every cut, the reel check.
  **Card floor in the plan** *(2026-12-19)*: `plan` and `check` measure every overlay on its own stills and FAIL a card
  whose body ends under y 1500 (decision 18, 8 px allowed; cards with `slot=blur` and full-frame graphics left out).
  Before, only the reel check after the render tested the floor. The body is alpha above 40: the pro-kit `reference`
  theme's soft shadow (5-12 % black, about 20 px under a card) doesn't count; on the R31 test reel it made the
  question card read y 1511 while its body ended at y 1490.
- `python3 scripts/timeline.py fonts edit.json` *(2026-12-11, decision 26)* writes `edit.fonts.png`: the first glass
  card and a caption from this video in every face of `assets/fonts/fonts.json` (`--fonts inter,poppins` for some),
  about 80 s. Set `"font"` (cards and captions) or `"captions": {"font"}` (captions only) to the owner's pick.
- `python3 scripts/timeline.py edit edit.json --motion` writes `edit.editor.html`, a drag-and-trim timeline the
  owner edits **before the final render**:
  - Clips move and trim, and each clip's content (which b-roll, orbit words, which sound) can change, but only
    among brand-approved choices. Colours, fonts and the caption look can't be edited.
  - The rules re-check live as clips move.
  - "Copy edit.json" brings the edit back, to save over `edit.json`.
- `python3 scripts/timeline.py render edit.json` builds the reel in the right order with the tested scripts
  and ends with `qa.py`. Overlays get real glass (§4 A); a b-roll entry with `"template"` renders a motion-kit
  beat (§4 L) and keeps its colours ungraded; `"motion_blur": 4` blurs every rendered graphic.
  **Card list** *(2026-12-19)*: a final render (and every patch) writes `timeline_work/overlays.json`, the exact card
  files each overlay used. Rendered graphics are named by the skill's current files, so after any skill update the reel
  check could no longer find a finished reel's cards and fell back to each card's whole-life box: on the R31 test reel
  that flagged a caption beside a chip that came later. The reel check reads the list first.
- **Music is part of the render** *(2026-12-03: the creatine master first came out without its score)*:
  `"music": {"mood": "drama", "under": 14}` in edit.json scores `score.py` to the edit and mixes it under the voice
  (`"mood": "energy", "under": 11` for a bright, driving beat when the owner wants more energy, 2026-12-12)
  before the delivery encode, then sets the mix to -14 LUFS (two-pass). Its hits fall on the whips, b-roll starts and
  card starts (moments within 0.5 s count once), the intro on the first card's first beat, the ending at the CTA; give
  `"cuts"`, `"intro"`, `"ending"` to set them by hand, or `"file"` for a cleared track. `"under"`: 14 dB for drama,
  18 for calm. **Punch lines** *(owner, 2026-12-06: "USE INTENSE MUSIC FOR PUNCH LINES ALSO")*: `"punches": [s, ...]`
  (or `"drums"`: every drum cue in `"sfx"` and an escape word with `"word_sfx": "drum"`) makes the score itself hit on
  them: the bed breathes out over the 0.45 s before, a reverse swell rises in, and a braam on the chord's root, a
  string stab and a sub land on the word (`score.py --punches`). Give the time the word lands (word + 0.12 s, with
  the drum); keep 2.5 s or more between them (the check warns). Drums on the punch words *(owner, 2026-12-06: "USE
  INTENSE BACKGROUND AND DRUMS VFS")*: `sfx.py` `drum` (one taiko hit) and `drums` (a ta-ka-DUM fill), with
  `"sfx": false` on those caption groups so their pops don't double them; `"word_sfx": "drums"` on a frame escape.
  18 for calm. `python3 scripts/timeline.py music edit.json [--out try.mp4]` redoes only the music and the delivery
  from the last render (about 4 minutes, no full re-render).
- `python3 scripts/timeline.py export edit.json` writes `edit.otio` and `edit.srt`: the same edit as a real
  timeline (V1 speaker then end card, V2 b-roll and beats, V3 overlays, A1 voice, A2 every SFX as a clip, effects as
  markers) for **DaVinci Resolve** (File > Import > Timeline), Premiere or Kdenlive. Rendered media are named by what
  made them, so an old render is never picked up.
- **Adobe Premiere Pro** *(owner, 2026-12-14: "Add adobe premiere")*: `python3 scripts/timeline.py export edit.json
  --to premiere` (`scripts/premiere.py`) writes `<out>-Premiere/`, a folder Premiere opens with File > Import:
  - `<out>.xml`, a Final Cut Pro 7 XML sequence at 1080x1920, 30 fps, plus `media/`. If the clips show offline,
    use Link Media > Locate on one file and the rest relink.
  - **V1:** the speaker, graded, one clip per camera piece.
  - **V2:** the render's b-roll, effects and moves, baked, only over their own seconds. Above it, the bottom blur
    band (decision 19) as an alpha layer (`bottom_blur.py --layer`): over the footage it gives the render's blur
    within 0.5/255.
  - **Above those:** each glass card as ProRes 4444 with alpha (real glass bent over the footage under each panel,
    the speaker in front where the card sits behind), front layers and lockups; then the captions as rendered
    (with alpha) and the end card (original logo, dipping in).
  - **Top track:** the finished reel, switched off, to compare.
  - **Audio:** A1/A2 voice, A3/A4 the original score already at its level under the voice, A5/A6 the SFX stem
    (`sfx.py --stem`).
  - **Also:** markers for the hook, effects and moves; `<out>.srt` for editable captions;
    `Nutrition-Hub-Grade.cube`, the house grade as a 33-point LUT for new clips (Lumetri > Creative > Look;
    measured within 0.8/255 of the ffmpeg grade); and `READ ME.txt`.
  - It renders the picture up to the moves (`render(plate_only=True)`), so it takes about as long as half a final
    render.
  - Ask before exporting and before the conversion below (decision 29). Every picture file in `media/` is BT.709,
    tagged (`premiere.to709`, 2026-12-15; `"bt709": false` in edit.json keeps them as rendered). Premiere reads HD video as
    Rec.709, and the render's untagged steps are BT.601, so without it Logo Red shows orange-red and skin warmer (the
    shift `encode.deliver` fixed for the delivery files on 2026-12-12). ProRes keeps its alpha; the colour decodes
    within 0.5/255 of before.
  - Premiere itself runs on the owner's computer, so the XML can't be opened in Premiere here. Instead it is
    checked by reading it back, and by rebuilding frames from its layers next to the finished reel.
    On the post-workout reel (2026-12-14) the rebuilt frames matched the reel.
  - Export from Premiere with Loudness Normalization at -14 LUFS, true peak -2 dBTP.
- **Premiere on iPhone** *(owner, 2026-12-15: "How did i open it in premiere pro for mobile ios app", then "Yes" to the
  kit)*: the phone app can't open the XML. Adobe's link between the apps runs one way, phone to desktop (on the
  desktop: File > Import > Import Premiere Mobile Project). So `python3 scripts/timeline.py export edit.json --to iphone`
  (`premiere.phone_kit`) writes `<out>-iPhone/`, plain files the app takes from the Files app:
  - `<out>-No-Captions.mp4` (the delivery CRF 14; one file since 2026-12-17): the Premiere package's layers minus the captions,
    the same dip to white into the end card, and the finished reel's own mixed sound. The 3D Camera Captions beat
    stays: it is an effect, not subtitles.
  - `Voice.m4a`, `Music.m4a`, `Sound-effects.m4a` (AAC 320k): one common gain so the three together sit near -14 LUFS
    with peaks under -1 dBFS; the balance is the reel's.
  - `Test-see-through-card.mov`: one glass card (ProRes 4444 with alpha) to learn whether the app keeps see-through
    video. Adobe documents no alpha support for the phone app (checked 2026-12-15), so the owner tests it; if it
    works, every card can go as its own layer.
  - `<out>-captions.srt`, `fonts/` (Inter Display Bold and SemiBold, SIL OFL; the app imports custom fonts) and
    `READ ME (iPhone).txt`.
  - It builds the Premiere package first when it isn't there, and needs the finished reel.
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
     slate gradients (hue 211-214°, saturation 0.5 or less) are not stray (2026-12-03); a saturated blue still is.
     `--accent '#4EE2F4'` allows the reel's own key colour (`"accent"` in edit.json, hue within 20°); `timeline.py`
     passes it (2026-12-19: the R31 test reel's auto Ice Cyan read as 7 % stray hue)
   - no text is clipped, colliding with icons or bars, or outside the safe zones
   - motion has no overshoot, timings are within range, and beats don't overlap
   - every number has a unit and a source
   - the export specs match §7

### Render speed and accuracy (2026-12-22)

- **Only the seconds that change.** `timeline.py windowed()` splits a step file at its one-second keyframes
  (`encode.CUTTABLE`: closed GOPs, no B-frames), runs the step on the middle part and joins the parts without encoding. Used
  by the `pro-*` effects with a start and an end, and by every glass or flat overlay. Measured on a 20 s take with a 1 s
  Colour Stack: 15.6 s instead of 58.2 s; the untouched seconds bit-exact (they lost about 59 dB PSNR per pass before).
- **Checked every time:** the joined file must hold every frame on its exact 1/30 s, else the step runs on the whole film.
  A bare h264 stream has rounded times, so the join sets them (`setts`); without that a later step skips frames.
- **Still whole-film passes:** the grade, `broll.py`, `slide.py`, `bottom_blur.py`, `fx.py` and `blend.py` effects, effects
  with `"colors": "auto"` (they read the whole take), the captions and the export.
- **Graphics:** `draw_all()` draws the beats and overlays two at a time and `draw_graphic()` reuses them on the next render. A graphic is
  written under a `part-` name and renamed when complete, so a stopped render never leaves a broken one to reuse.
- **Templates:** never put a big CSS `blur()` on something that moves or stays up: at `--ss 2 --blur 4` it is drawn 120 times a
  second. Blur a still picture once on a small canvas (`canvas-kit.html`, the room): about 4x faster, 38 dB from the old look
  and the same to the eye.
- **To check looks quickly,** render short windows of the edit with `--preview` instead of `plan --stills` on the whole film,
  up to three side by side. Don't run anything heavy beside a final render: four cores are shared.
- **Measured on the pre-workout v3 reel** (47 s, 30 fps): 40 minutes from start to checked file, 07:14 to 07:54; a 6.3 s patch 5 minutes.
- **Found on that reel and fixed:** a caption still up when a Canvas Story opens over the talk now ends there; a patch no
  longer stops when the bottom blur has a part before its window. A `ghost` word must fit the frame: about size 310 for 5
  capitals (520 cut "BLEND" to "BLEN").
