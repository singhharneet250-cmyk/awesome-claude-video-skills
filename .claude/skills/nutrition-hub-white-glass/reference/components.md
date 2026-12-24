*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

Contents: **A** Liquid glass panels · **B** 3D science · **C** Data callouts · **D** Product hero (and chips) · **E** Bottom blur band · **F** B-roll cutaways · **G** Orbit · **H** Frame escape · **I** Chat takeover · **J** Head and hand motion · **K** R7 effect pack · **L** Motion kit · **M** Screen insert · **N** Remove background · **O** Clear voice · **P** 3D UI kit. Find one part with `grep -n '^- \*\*L ·' reference/components.md` and read only those lines.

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
  - **In the Glass UI style** *(2026-12-13, decision 28: "Glass ui blurred- room background for every animation style
    used in the b rolls")*: `timeline.py` runs `broll.py --room take` (or `ink` with `"beat_room": "ink"`). The white dip
    becomes a **room dip**: the picture melts into its own blur, dimmed like the beat room, and sharpens out of it,
    peaking on the cut. The Stripe Wipe's porcelain bands turn clear (white 22 %, the red bands 86 %) over a blurred copy
    of the cut. Split and stack seams are white 45 %. A cut-out still sits on the room at the cut, on a clear glass card,
    in place of the ice-mist stage. `"room": "stage"` on one entry keeps the porcelain. Every template in the b-roll track
    stands in the room too (decision 28). Tested on the owner's take (2026-12-13).
  - **Split Stack** *(R25, 2026-12-10)*: `"layout": "split"` on an entry shows the example on top and the speaker
    below, cropped around the face from the same take (never zoomed), with a 4 px porcelain seam. The face stays on
    screen, so a split may run up to 8 s, may sit in the hook, and doesn't count toward the face-gap and 45 % rules.
    `"share"` is the example's part of the height (0.35–0.65, default 0.5), `"face"` the eye line in the take (0–1,
    default 0.33; raise it for more headroom over a turban), `"seam"` the seam in px (0 = none). It always cuts in
    and out. Captions and bare words go on the seam or beside the head below, never over the example.
  - **Its own sound: J-cut and L-cut** *(R25, 2026-12-10)*: `"nat": -16` brings in the clip's own sound, 16 dB under
    the voice; `"j": 0.5` starts it that long before the picture (hear it first), `"l": 0.6` lets it ring on after the
    cut back to the face. `sfx.py --broll plan.json` mixes it (in over up to 0.25 s, out over 0.6 × the L). Stills
    and slow-motion clips are skipped (no usable sound). Without `"nat"` a b-roll stays silent, as before.
  - **Flicks** *(R25, on the owner's ask, 2026-12-10)*: `"flick": true` lets a shot run from one frame to 1 s, close to
    other shots, for a quick montage, with a dry shutter click. At most 3 start in any second (WCAG 2.3.1); `broll.py`
    refuses a 4th and the plan check fails it.
  - **Triple Stack** *(R26, 2026-12-10)*: `"layout": "stack", "files": [a, b, c]` puts 2 or 3 clips one above the other
    for the shot's length, porcelain seams between them (`"seam"`, default 4 px). Made for the event footage the owner
    uploads (decision 23): three moments of one event in one beat.
  - **Focus Pull** *(R26, 2026-12-10)*: `"transition": "focus"` blurs a copy of the cut in and out over 0.5 s, peaking on
    the cut, so the picture defocuses into the b-roll and sharpens out of it. Calmer than a white dip; a soft whoosh.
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
  - **Behind Sequence** (R26 opening, 2026-12-10): `fx.py escape --seq "PROTEIN@0.9|DAILY@2.1|GOALS@3.3"` (or
    `behind --seq`) swaps the word behind the head on the beat. The first word slams in as usual; each next word
    slides in from the right in 0.22 s with a short blur streak, and every swap carries a thud (first -2 dB, then
    -5 dB). Use 3-5 words that are the spoken line, and keep captions off while the words say it (decision 6).
  - **Photo Frames** (R25 opening and R26 at 12 s, 2026-12-10): `fx.py frames --images a.jpg,b.jpg,c.jpg --layout
    grid|strip`. `grid`: up to 6 white-rimmed photo cards pop in behind the head 0.07 s apart (a white card first,
    the photo fills it 2 frames later, a shutter on each). `strip`: an ink film strip with porcelain sprocket holes
    slides in at chin level and drifts, photos in grey, a whoosh. The person stays in front through the matte; the
    photos are the owner's own (the store, products, customers who agreed).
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
  | Headline wall | `templates/headline-wall.html`: clear Liquid Glass cards with a highlighted phrase swing in around the speaker in 3D (owner, 2026-12-06; `?ui=flat` for the old porcelain pop-in); `?pair=anton` in a sans reel; close shot: two cards side by side under the chest (`?w=440&size=31`) | Real headlines only, quoted, with outlet and date (§8); the template's example cards say "Example" |
  | Phone mockup | `templates/phone-mockup.html?side=left\|right&screen=/abs/shot.png`: a porcelain phone swings in beside the head | A real screenshot or product photo, never a redrawn label |
  | UI world | `templates/ui-world.html?preview=/abs/photo.png`: glass UI cards act out a task (prompt types, progress to 100%, filmstrip, preview ticks done) | Lower half, clear of the face |
  | Comment bubble | `templates/chat-takeover.html?layout=comment`: a comment types the keyword, then a reply with an "Open link" chip | The keyword is your real call to action |

  - Orbit (§4 G), frame break (§4 H, the frame escape) and the chat (§4 I) were already built.
  - Not built: zoom-through cut, vertigo and digital zoom (zoom punches and camera zooms, banned in §5), and
    doodle boil (a doodle look, not Liquid Glass). Adding it needs the owner to change that rule first. Paper cut
    was built on the owner's ask (2026-12-12, "Use graphics animation if suitable / Paper cutouts"): the Paper Cut
    kit, `templates/paper-cut.html`, full-screen cutaways only (effect-names.md, Paper Cut kit). In the Glass UI style
    it has no sheet (`?bg=room`, 2026-12-13, decision 28): the paper pieces stand in the speaker's blurred room, the
    words printed on the sheet turn white, and the ink beads and links turn slate. The scissors' finger holes are rings
    now, so they show whatever is behind.
  - Every pack effect runs through `timeline.py` like the others and writes its own SFX cue.
- **L · The motion kit (owner references R8–R16, 2026-11-26).** `templates/motion-kit.html?scene=NAME`: 21 short
  beats learned from the owner's motion-design references (two more, 2026-11-27, from the 16 tested films in the
  owner's awesome-claude-video-skills README: `reference/learned-tools.md`), rebuilt in Liquid Glass (porcelain, ink, one red
  dot carried through each beat, critically damped springs that never overshoot). Names and parameters:
  `reference/effect-names.md`; what each came from: `reference/style-references.md` (R8–R16).

  | Kind | Scenes | Use |
  |---|---|---|
  | Full-screen beats | `wheel` (Word Wheel), `menu` (Menu Switch), `count` (Count-up Bars), `split` (Word Split), `highlight` (Highlighter Sweep), `morph` (Shape Morph), `scroll` (Big Scroll), `ring` (Text Ring), `strip` (Photo Strip), `echo` (Echo Stack), `photos` (Photo Scatter), `dots` (Dot Grid: a sourced share as 100 dots, `?value=7&of=10` or `?pct=70`, `?text=`, `?source=` required), `panels3` (Three Panels: three choices as full bands, one turns red, `?items=Word\|line;…`, `?pick=`), `tracks` (Timeline Card, R25), `logos` (Logo Montage, R25: brands stocked only) | Render as MP4 and cut in like b-roll: `"template"` in an `edit.json` b-roll entry, or `broll.py`. 3–4.5 s each. `--transparent` is refused (ink type never sits bare on footage). |
  | Overlays | `toggle` (Toggle List), `prompt` (Prompt Box), `progress` (Progress Pill), `panels` (Spatial Panels), `tracking` (Tracking Reveal), `banner` (Comment Banner), `cta` (Comment CTA: a glass card, an red "Comment KEYWORD" pill and the handle, R18's ending), `lens` (Glass Lens: a round glass magnifier that glides to a spot in the footage, `?x=&y=`, `?to=`, `?label=`; give the overlay `"glass_lens": 0.35`), `dose` (Dose Picker), `dial` (Fill Dial), `week` (Week Strip), `tracker` (List Tracker: numbered glass tiles, the current one Logo Red, checks on the ones before, R25), `countdown` (Countdown Chip: a glass chip with a red ring running down, mm:ss, R25), and on the owner's ask (2026-12-10, options): `number` (Number Slam), `follow` (Follow Button), `inaction` (In Action) | Over the speaker with `--transparent` (real glass in the timeline), or full screen. Lower band by default, `?slot=top` for the top band, `?slot=blur` down in the bottom blur band (card between 63 % and 85 % of the height, shrunk to fit; owner 2026-12-03 "U CAN USE THE BLUR PORTIONS FOR CARDS"), `?scale=` 0.6–1.2. |

  - 16:9 for a TV or laptop: `--size 1920x1080`; every scene lays itself out for landscape.
  - Honesty: `count` needs a real number and `?source=`; photos are real (`?img=`, `?imgs=`); the copy in the
    template is example label-reading copy.
  - Not built (they break §5 or §2): the UI tunnel fly-through (R11) and the dock zoom (R14) are camera zooms; the
    neon glow looks (R9, R13), vivid gradient smears (R12) and multicolour pixel sparkles (R10) are off-palette.
    Their layouts are used instead.
  - *Glass tiles and sizes (2026-12-13, on the owner's room sheets):* the photo, logo and strip placeholders are glass
    tiles, frosted House glass on white and clear glass over the blurred room in Glass UI (no colour boost, so a red
    room doesn't tint them; white labels; before, white words sat on white tiles). The tiles' drop shadow is gone
    (decision 3). In Glass UI the Shape Morph's ink shape is clear glass and its slider knob a white ring; the knobs
    carry no drop shadow in either look. Kickers, card labels and the red SOURCE tag are 30 css (28-30 px drawn).
  - *Every motion is glass (decision 27, 2026-12-13: "make all the motions in glass"):* every red fill (bars, the
    highlight ribbon, sliders, switches, the progress and meter fills, the dose pick, clips on the tracks, the CTA pill,
    dots) is `--nh-red-glass`; every grey track `--nh-track-glass`; the old ink parts (the prompt button, the morph shape,
    the badge ring, the banner tag, the dark track lane) `--nh-ink-glass`; the receipt paper, the badge disc, week
    tiles, photo windows and the CTA's done state `--nh-tile-glass`. Free-standing parts over footage carry `.nh-lens`
    (real glass under them). The Wheel Pick gains a glass band behind the row it lands on. The CTA's red glass fades out
    under its clear done state. Fixed on the way, in Glass UI: Dose Picker's 1 g, 5 g and 10 g, the receipt's rows and
    the badge's GUIDE were white words on a white surface, and Event Title's ink words sat dark on the dark room.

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
  puts the speaker on the Liquid Glass stage (or `--bg ink|blur|white|picture|clip`) with a soft contact shadow and a
  light wrap.
  - `--bg ink`, the **ink studio** *(only when the owner says to use it; owner, 2026-12-12)*: the product posts' deep ink ramp
    (#3B5169 to #151D27, decision 21), a cool spotlight (#C4D8F2) behind the head and faint vertical stripes. White
    captions and clear glass read best on it. `fx.py bgswap --bg ink` gives it for a few seconds only.
  - **Clean-up** *(2026-12-10, on by default, `--no-clean` skips it; about 90 ms a frame)*: in a thin band inside the
    outline the colour comes from just inside the person, so the old wall's light (a red rim on the turban) goes;
    in the bottom 6 % the body runs off the frame's edge instead of stopping at a desk or chair arm under the elbow
    (that patch is painted over from the clothes above). The `--matte-out` matte stays the raw one for `fx.py`.
    Tested on the work-stress take at 9 s (red wall, desk corner): both flaws gone, same stills before and after. Two open models run locally, downloaded from huggingface.co on first use:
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
  - **Voice effects for attention (owner, 2026-12-06: "ALSO USE VOICE EFFECTS TO MAKE VIDEO MORE ATTENTION
    GRABING").** Still on a few moments only, every word clear, offered as B in the A/B check. `--radio S-E` puts the
    hook's set-up line through a small speaker (380 Hz–3.3 kHz, a little drive, a 35 ms slap, level matched) and opens
    the voice to full at E, where the score's first punch lands. `S-E:reverse` adds a reverse swell: the word's own
    reverb backwards rises into it (0.7 s, `--swell -9` to `-12` dB, not ducked), then the normal tail. On a tight cut
    with few gaps use `--wet -10 --duck 6 --swell -9` (work-stress reel: radio 0–2.2 s, echo on the hook's last word,
    reverse swells on the two slam words, throws on four more punch words).
  - **Voice effects by scene (owner, 2026-12-19: "Also add voice effects according to scenes for better attention",
    "Add more voice effects skills"; decision 36).** 14 effects, each made for a kind of scene, each on a few words
    only. All are level matched and capped in length, and the voice is untouched between them.

    | Effect | Scene | How | Command |
    |---|---|---|---|
    | Reverb Throw | a number and its unit, a key word on a tag card | 1.3 s plate under the word, ducked | `--throw S-E` |
    | Echo Throw | the hook word | plate + echoes at 190/380/570 ms | `--throw S-E:echo` |
    | Reverse Swell | a slam word, a word behind the head | the word's reverb backwards rises into it | `--throw S-E:reverse` |
    | Hall Throw | the last word of the reel (needs 1 s after it; else a Reverb Throw) | 2.4 s hall tail | `--throw S-E:hall` |
    | Beat Echo | the last word before a whip or a topic join | 4 echoes on the 120 BPM eighth notes, each darker | `--throw S-E:beat` |
    | Stutter | the key word after a Glitch Cut (0.17 s of pause before it) | its first syllable twice in the pause, building up | `--throw S-E:stutter` |
    | Radio Hook | the hook's set-up line | small speaker, opens to full at E | `--radio S-E` (≤3 s) |
    | Phone Voice | a chat or DM line, a quoted line | 300 Hz–3.4 kHz, a little drive, +1.5 dB | `--phone S-E` (≤3 s) |
    | Megaphone | an announcement said aloud (a sign's words, when spoken) | 500 Hz–4.5 kHz, drive, horn resonance | `--megaphone S-E` (≤1.6 s) |
    | Muffle Open | a Focus Pull | behind glass (450 Hz), opening to full by E | `--muffle S-E` (≤1.5 s) |
    | Tape Stop | the last word of a myth or a wrong habit (a pause after it) | slows to a stop, darker as it slows | `--tapestop S-E` (0.3–0.6 s) |
    | Power Double | a headline line, a Slide Aside phrase | two voices 21 and 33 ms behind, 8 and 11 dB under | `--double S-E` (≤2.6 s) |
    | Close Mic | a question to the viewer, the CTA | +3 dB under 160 Hz, +2 dB at 3.2 kHz, 2:1, +1.5 dB | `--close S-E` (≤4.5 s) |
    | Thought Voice | an inner thought, a craving | a small room 11 dB under, 150 Hz–6.5 kHz | `--thought S-E` (≤3 s) |

    - **The planner** (`python3 scripts/voicefx.py plan edit.json`) reads the effects, overlays, b-roll and moves in
      `edit.json` and the take's `.words.json`. It measures the pauses on the clean take (`body_B.mp4` reads
      `body.mp4`), puts each effect on the words that are said, and writes `voicefx.json` plus a table.
    - **The limits it keeps:**
      - about one moment every 6 s;
      - 2 s between moments (`--gap`), with 1 s of dry voice in between;
      - each character effect once (Phone, Megaphone, Muffle, Tape Stop, Thought, Stutter, Double, Beat);
      - at most 3 plain throws;
      - the hook first, then the CTA, slams, numbers, chats, headlines, questions, splits, verdicts, cuts and tags.
    - **What the scenes get:**
      - Stack, Word Behind, Big Number or Radio Hook in the first 3.5 s = the hook (Radio Hook on the set-up line,
        Echo Throw on the key word).
      - A chat overlay whose DM line is spoken = Phone Voice on that line, then a dry CTA and a tail on the last word.
      - The CTA without a chat = Close Mic and a tail on the last word.
    - `timeline.py plan` runs it, puts the table in `edit.plan.md` and asks A/B/C.
    - **Apply:** `python3 scripts/voicefx.py body.mp4 body_C.mov --fx voicefx.json` (or the flags above). It prints a
      level check per effect: a CHECK when one is more than 2 dB off the clean voice.
    - **Sound check:**
      - `python3 scripts/voicefx.py samples body.mp4 Voice-FX-Samples.mp4 --words body.words.json --fx voicefx.json`:
        each effect dry, then with it, on the owner's own words with a named slate. Send it the first time an effect
        is offered (decision 29).
      - The whole-reel C check: the preview's mix plus (C − A) × the voice's gain in the mix (fitted by least
        squares). Same music and SFX, -14 LUFS.
    - **Test reel (2026-12-19), 6 moments:**
      - Radio Hook + Echo on "grow";
      - throws on "meal" and "25-40 gram";
      - Thought Voice on "samose ya cold drink?";
      - Reverse Swell on "raho";
      - Phone Voice on "personal diet plan chahida hai";
      - a throw on "karo" (only 0.37 s after it, so no hall).

      Every effect lands within 1.5 dB of the clean voice, and away from the moments the voice is bit-for-bit the
      clean take. The old B throws (`--throw …`) give the same samples as before.
    - **Planner fixes from the pre-workout label reel (2026-12-19):** on its first run the planner found only 2
      moments, so it learned four things.
      - **Hook fallback:** when the hook's big word isn't spoken (a "KAJU YA MOONGPHALI?" stack over "Ik changa
        pre-workout te dry fruit mix…"), the Echo goes on the last content word of the first line, said 0.8–3 s in.
        Function words never get it ("te", "de", "vich", "karan", "buy"…). Radio Hook plays on the words before it.
      - **Verdicts:** a Glass UI `stack` counts as well as the chips, and so does a spoken no-word (nahi, na, galat,
        myth) in a chip or item. A Tape Stop ends 0.03 s before the next word, so it never drags into it.
      - **Warnings:** the first warn word (alert, savdhan, dhyan, warning, khatra, bacho) gets a Megaphone. It runs
        from 0.45 s before the word to 0.6 s after it, within its line, for at most 1.6 s.
      - **CTA:** when the last line has no CTA word, the CTA starts at the first CTA word in the last 4.5 s.
      - **Result on the label reel:** 6 moments and 8 effects, each within 2 dB of the clean voice:
        Radio Hook + Echo on "mix", Tape Stop on "nahi.", a throw on "label", Megaphone on "zaroor alert ho jao",
        Reverse Swell on "nahi!", and Close Mic on the CTA with a throw on "moongphali?".
      - **Two more fixes the same day:** a verdict word that lands as the chips fade (the card's 0.4 s fade-out) still
        counts (the window runs to the card's end + 0.5 s), and a Tape Stop never runs over a take join (`"cuts"`).
    - **Plan fixes from the same reel (2026-12-19):**
      - **Beat chart:** a caption or sound before the first beat (the 0.0 s boom ahead of a hook at 0.15 s) goes to
        the nearest beat, not the last one.
      - **Moments inside an effect:** `"beats": [2.61]` on an `effects` entry counts as new pictures, as on overlays
        and b-roll (the Split Background's second label landing on "kamm").
      - **One sound off a card:** `glass-ui.html?mute=3.83` drops that page's cue at 3.83 s (±0.06 s), and
        `motion-kit.html?sfx=0` silences a whole scene (the Glass Lens under the back label's own landing). These
        held the reel at 4.9 sound beats per 10 s; the Director's ceiling is 5.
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
  - *Checked and fixed on the owner's sheets (2026-12-13: "Double check and fix it", "Use glass effects"):*
    - **Place:** with no `?y=`, Tilt, Flip and Fold now land below the collar and end, source line included, by
      y 1500 (`floorY()`; before, Fold's top sat on the beard and Tilt's at the neck). The Fold rows are a little
      shorter so three rows fit that band.
    - **3D Phone in Glass UI:** the body is clear liquid glass (the room bends through it, real glass under
      `.nh-glass`), the screen smoky glass; the House phone stays porcelain. The feed scrolls under the camera notch
      and fades there, each row's words fit their width, and a soft scrim lifts the banner off the row under it. Its
      screen keeps phone-sized words (`data-mock`, skipped by the size check).
    - **3D Bars in Glass UI:** the front, side and top faces are clear glass (`.u3-barf`, `.u3-bars`, `.u3-bart`); the
      picked bar stays red.
    - **Every motion is glass (decision 27):** the House 3D Phone is a glass lens too (thin glass rings for the body,
      a frosted screen, glass rows); Flip's badges, Fold's checks and every red dot are red glass; 3D Bars are frosted
      glass in House with a red glass pick; the stack's slab edges and the prism's end caps are see-through.
    - **Small words:** every kicker, card number and bar label is 30 px or more as drawn (decision 17); the carousel's
      card number is 40 css because the ring tilts it away (drew 23 px at 30 css).
- **Check badge:** red gradient circle with a white tick (`.nh-check`) for fact lists.
