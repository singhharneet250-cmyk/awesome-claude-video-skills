# Effect and skill names (what the owner can ask for)

The owner asks for things by these names, for example: *"Free Space style, Word Orbit at the first gesture
(Whey, Creatine), Sticky Text '3–5 g a day', B-roll Cutaways with White Dip, End Card."* Each name maps to the
skill part listed here. Effects marked ✗ are not available because they break the Liquid Glass rules (§5).

**Say the name** (owner, 2026-11-27): the owner asks for anything on this page by its name ("add Word Wheel at
5 s", "Glass Lens on the label at 12 s", "Slam Hook in Mint"). Picture catalogue: `catalog/1-motion-kit.jpg`,
`catalog/3-templates-3d-films.jpg`, `catalog/4-all-skills-by-name.png`, and the colour scheme `catalog/colour-scheme.jpg` (sheet 2, the effects on the owner's own
footage, is kept out of this public repo).

## Talking-head styles

| Name | What it is | Where |
|---|---|---|
| Free Space | Captions sit in the empty space around the speaker | `captions.py --position auto` (§6) |
| Mic Blur | Desk-mic shot, captions at mic height, bottom blur band | `--position mic` + `bottom_blur.py` (R6) |
| Chest Line | One small caption at collarbone height | `--position chest` (R5) |
| Lockup | A big word with small words around it, beside the head | can be built (Skill Menu #1) |

## Effects around the speaker

| Name | What it is | Where |
|---|---|---|
| Orbit | White spheres (one red) circle the head | `fx.py orbit` |
| Word Orbit | Word chips circle at chin level, passing behind the head | `fx.py orbit --words … --tilt 65` |
| Frame Escape (Frame Break) | The picture shrinks into a frame; the head breaks out over its top edge, hands out of its sides | `fx.py escape --top -0.6` (edge at eye level: the real break; the old default 0.35 sits below the chin), `--stage blur` keeps your room, `--word HEALTH --word-at 4.3` a big red word behind the head |
| Word Behind | One huge word slams in behind your head on the real background (a hook) | `fx.py behind --word SALARY` (white; `--color red`), needs a matte |
| Depth Scatter | One big word behind the top of the head, one in front on the chest | `fx.py scatter` (`--word-at` lands the second word on its spoken word; `--matte matte.mp4` from `person_cutout.py --matte-out` for a clean outline) |
| Sticky Text | A sticker that follows the speaker | `fx.py sticky` |
| Slide Aside and Back | You slide over (0.4 s, motion blur), the room carries on and frosts on the open side, and one big word rises in there on its spoken word; it can switch to a second word; then you slide back (R3 "WEIGHT TRAINING", owner's OK 2026-12-03) | `"moves": [{"move": "aside", "start": 25.2, "end": 28.75, "words": [{"text": "Weight\|training", "at": 25.4}]}]` (`slide.py --aside`); `side`, `shift` (0.32), `dur` (0.4), `y`; inside one take |
| Green Screen | The room behind becomes the stage, a blur or a clip | `fx.py bgswap` |

## Overlays

| Name | What it is | Where |
|---|---|---|
| Headline Wall | Real headlines on clear glass cards that swing in around the speaker in 3D (default since 2026-12-06; `?ui=flat` for the old porcelain) | `templates/headline-wall.html` (`?cards=Headline with *mark*\|Outlet · 29 Oct 2025\|x\|y\|rot;…`: real headlines only, quoted as published; `?w=420&size=34` for a close shot; `?start=`, `?stagger=`, `?hold=`) |
| Phone Mockup | A phone beside the head with a real screenshot or photo | `templates/phone-mockup.html` (`?screen=/abs.png`, `?side=`, `?top=`, `?scale=0.85` for close shots, `?start=` and `?hold=` to fit a spoken line, `?inset=130` on the right to keep clear of the Reels like/comment/share buttons) |
| UI World | Glass app cards act out a task | `templates/ui-world.html` |
| Chat Takeover | A chat: pick a contact, type, send, reply (above the head or full screen) | `templates/chat-takeover.html` (`?message=`, `?reply=`, `?kicker=`, `?label=` (keep "Example chat" unless the chat is real and shared with consent), `?hold=`, `?cps=34` to fit the typing to the spoken line) |
| Comment Bubble | A comment types the keyword, then a reply with "Open link" | `chat-takeover.html?layout=comment` |
| Data Callout | A number with its unit and source on a glass card | `templates/overlay-callout.html` |
| Slam Hook | A big condensed word slams in, then a line ending on a serif accent | `templates/hook-slam.html` (`?slam1=Follow&line1=Nutrition Hub for&accent1=more.&support1=`, `?dur=2.2` for a short hook before a talking head; beat 2: `slam2`, `line2`, `accent2`, `chips=A\|B`) |

## Cuts and transitions

| Name | What it is | Where |
|---|---|---|
| B-roll Cutaway | Cut to b-roll on the word it shows, then back | `broll.py` |
| White Dip | A 0.4 s dip to white, into b-roll or into the end card | `broll.py --transition white` |
| Soft Dissolve | A 0.25 s dissolve | `broll.py --transition soft` |
| Before + After | A light bar wipes from before to after (edits and products only) | `fx.py wipe` |
| Watch the Line | Before + After in R18's attention style: the line keeps swinging with a glass handle, labels and a headline pill on top | `fx.py wipe --mode line --words "Before,After" --text "Same reel. Watch the line."` |
| Whip Slide | The take pushes off sideways and the next one pushes in, with real motion blur, in 6 frames (0.2 s), on a join between two takes; a swish on it (R3, owner's OK 2026-12-03) | `"moves": [{"move": "whip", "at": 6.2, "dir": "left"}]` (`slide.py --whip 6.2`); it finds the exact join within 4 frames |
| Pull-back Reveal | The picture pulls back (keeping its 9:16 shape) into an editing screen | `fx.py pullback` (`--text "Remember: not every supplement"` puts the spoken line in the editor's title bar; `--items` + `--list-title` set the numbered side list, e.g. the reel's chapters) |

## Captions and type

| Name | What it is | Where |
|---|---|---|
| Matched Captions | Bare words, coloured to suit the video | `captions.py --match` |
| Serif Accent | One italic serif word per caption | `captions.py --serif-words` |
| Lockup Captions | A small lead-in line over one big punch word or two, above the head; the punch shows as a ghost and fills on its word (R3, R21, R24; 2026-11-30) | `"lockups"` in `edit.json` → `templates/lockup-captions.html` |
| Bottom Blur Band | The bottom of the frame softly blurs, only when needed | `bottom_blur.py --plan` |
| Background Drama | The room behind the speaker goes darker, deeper red and more contrasty, falling off to the edges like a spotlight; the person keeps the studio grade (owner, 2026-12-03: Medium) | `"bg_grade": "medium"` (`bg_drama.py`, levels medium, strong, max) |
| Radio Hook | The hook's set-up line looks and sounds like a small speaker: ink bars top and bottom, muted colour, soft contrast, fine grain, the voice band-limited; on the punch word the frame and the voice open to full together, with a drum and the score's punch (owner, 2026-12-06: "ALSO USE EFFECTS FOR HOOK TO MATCH THE VOICE EFFECT") | `{"effect": "radio", "start": 0, "end": 2.6, "word_at": 2.2}` (`fx.py radio`, `--bars 0.09`) + `voicefx.py --radio 0-2.2` + a drum and a music punch at word + 0.04 s |
| Head Ring | Captions behind the head in 3D (owner, 2026-12-06: "CAPTIONS BEHIND THE HEAD WITH 3D EFFECTS"): a ring of the spoken word turns round the head; its near half crosses the middle of the turban in front, its far half goes behind the head and shows small and mirrored at both sides. For close framing with no room above the head (turban top under the 250 px safe line). Tested on the work-stress reel: `cy` 0.245, `tilt` 10, `r` 0.37, speed 14 with `start` set so the word is centred mid-line; one word x4-6 (STRESS, CHAA) or a two-word phrase x3 at size 54; the low lines end as the ring arrives so the screen reads top to bottom | camera-captions page with `"ring": {..., "accent": "red", "sfx": false}`, rendered `&layer=back` with `"behind": "matte.mp4", "front": true` |
| Dramatic Score | Original music in a dark cinematic style: taiko drums, a driving sixteenth-note bass, braams, a hit on every cut and a build in the second half (owner, 2026-12-03) | `score.py --mood drama` |

## 3D, product and ending

| Name | What it is | Where |
|---|---|---|
| 3D Molecule | Creatine, caffeine and 15 more as ceramic and glass models | `templates/molecule-3d.html` |
| Product Hero | The real product photo in a 3D studio | `templates/product-hero-3d.html` (`?photo=`, `?kicker=`, `?headline=`, `?chips=` label facts) |
| End Card | The original logo, contact details and call to action | `templates/reel-9x16.html --from 8.15` |
| Protein Film | A protein or enzyme from a real structure (GPU computer) | `molecular-film` skill |

## Motion kit (from R8–R24)

One template, `templates/motion-kit.html?scene=NAME`. Ask for them by name, for example: *"Word Wheel landing on
Creatine at 8 s, then Toggle List over me: Seal intact, Batch code scanned."* Full-screen beats are cut in like
b-roll (`"template"` in `edit.json`); overlays sit over the speaker in real liquid glass.

| Name | Scene | What it is | Main parameters |
|---|---|---|---|
| Word Wheel | `wheel` | A list rolls like a slot reel and lands on one word, with the red dot | `words`, `pick`, `kicker`, `note`; `roll=0.9&rest=0.9` for a fast chapter marker; `num=3` adds a big Logo Red chapter number that slams in as the wheel lands |
| Menu Switch | `menu` | A word list steps down; the dot travels; a glass card swaps per item | `items=Title\|line;…`, `imgs`, `step`, `times` (when each item lights up) |
| Count-up Bars | `count` | A big number counts up while bars rise (last bar red) | `value`, `unit`, `decimals`, `label`, `source` (required: a real source) |
| Toggle List | `toggle` | Switches flip on one by one in a glass card (overlay) | `items`, `title`, `times` (when each flips, e.g. `0.4,0.7`, to land on the spoken words), `slot=top`, `slot=blur` |
| Word Split | `split` | A line opens and a check, chip or photo springs into the gap | `text=Read the\|label`, `chip`, `img`, `under` |
| Highlighter Sweep | `highlight` | Words rise, then a red bar sweeps behind *the phrase* | `text=line\|*marked phrase*`, `size` (default 86; 150 for a short phrase) |
| Prompt Box | `prompt` | A question types into a pill, a cursor clicks send, an answer card rises (overlay) | `q`, `a` |
| Shape Morph | `morph` | One ink shape becomes check → button → slider → toggle (→ chart), never cut | `states`, `label`, `hold` |
| Big Scroll | `scroll` | One huge line slides across; its full stop is the red dot | `text`, `kicker`, `size` |
| Text Ring | `ring` | Words run round a slowly turning circle around a product photo | `text`, `img`, `caption` |
| Progress Pill | `progress` | A pill fills in steps (18% … 92% … 100%) then becomes a check (overlay) | `label`, `done` |
| Spatial Panels | `panels` | Glass cards float at the sides in 3D, turned toward the speaker (overlay; the replacement for orbit, which the owner dropped) | `items`, `imgs`, `text`, `dur`, `times` (when each card swings in; two cards sit one on each side; a short value like "Bones" reads big and always fits the card); `source` adds a source pill low in the frame for any number |
| Photo Strip | `strip` | A column of photos scrolls up between two words | `imgs`, `left`, `right` |
| Echo Stack | `echo` | The line lands, faint copies spread above and below (photo optional, washed white) | `text=LINE\|LINE`, `img` |
| Tracking Reveal | `tracking` | Small capitals slowly open their spacing; never still (overlay: in a chip) | `text`, `dur` |
| Comment Banner | `banner` | Two labels at the top: a topic tag and "Comment KEYWORD for the full guide" (overlay) | `top`, `line=Comment *WORD* …`, `dur` |
| Comment CTA | `cta` | A glass card, an red "Comment KEYWORD" pill and your handle (R18's ending; overlay) | `title`, `sub`, `keyword`, `handle`, `dur` |
| Follow Tap | `cta` + `pill=Follow&tap=1.1` | The same card with a Follow button that gets tapped and turns to "✓ Following" (owner's IMG_0428 edit, 2026-11-27) | `pill`, `tap` (seconds into the overlay), `after` (default "Following") |
| Glass Lens | `lens` | A round glass magnifier glides to a spot in your footage and magnifies it (overlay; give it `"glass_lens": 0.35`) | `x`, `y`, `to`, `size`, `label`, `from`, `dur` |
| Photo Scatter | `photos` | A headline in the middle; real photos pop in around it and drift outward | `imgs`, `text` |
| Dot Grid | `dots` | A sourced share made visible: 100 dots pop in, the share fills in Logo Red while the number counts up ("7 in 10" or "70%") | `value` + `of`, or `pct`; `label`, `text`, `source` (required for a real figure) |
| Level Meter (Sunlight Meter) | `meter` | A glass card with a sun and a "Sunlight" bar that drains, then an "Indoors" tag; shows a direction, no numbers (overlay) | `label`, `low` (the tag, default "Indoors"), `drain` (seconds in), `dur`, `icon=beads` (amino-acid beads that fall apart, for protein) |
| Steps | `steps` | A numbered ladder in a glass card; each step lights up (Logo Red number, a check) on its word (overlay) | `items=Exercise\|First;Diet\|Then;…`, `times`, `title`, `source` (a source line under the steps) |
| Dose Picker | `dose` | A glass card with options on an ice track; the Logo Red selection stretches (leading edge first) and lands on the picked one; full screen adds the value large (from Bencho's segmented pills; owner, 2026-11-29) | `items=1 g,3 g,5 g,10 g`, `pick`, `from`, `label`, `at`, `big=0`, `source`, `kicker` + `text` (full screen) |
| Fill Dial | `dial` | A ring of ticks fills Logo Red clockwise while the centre counts up to a value with its unit; marks under it light in turn (from Bencho's tick dial) | `value`, `unit`, `from`, `ticks`, `fill`, `at`, `marks=Week 1,Week 2,…`, `source` (required for a real figure), `size`, `kicker` + `text` |
| Week Strip | `week` | The days of the week light up one by one (Logo Red dots), then a routine row slides in with a red side bar and a check (from Transitions.dev's calendar) | `items`, `times`, `title`, `row=Creatine · 3 g\|Any time of day`, `row_at`, `source`, `kicker` + `text` |
| Three Panels | `panels3` | Three choices fill the screen as full bands (stacked on 9:16, side by side on 16:9); the one you pick turns Logo Red | `items` (`Word\|line;…`), `pick` (1–3, 0 = none), `times` (when each band comes in, e.g. `0,0.2,1.3`) |
| Icon Row | `icons` | Real photos in round frames on glass tiles pop in one by one on their words, each with a name and an amount; a source pill under the row (from R21 and R24's icon chips, 2026-11-30) | `items=Tuna\|≈ 750 g;…`, `imgs` (absolute paths), `times`, `source`, `size`, `top` (the row's top edge, share of the height); add `"beats"` (the same times) to the overlay so each pop counts as a new picture |
| Card Fan | `fan` | Real photos on glass cards deal out in a fan from behind your head (from R23, 2026-11-30) | `imgs`, `labels`, `at`, `spread` (degrees), `radius`, `pivot`; give the overlay `"behind": "matte.mp4"` |
| Glass Halo | `halo` | A tall clear glass tile rises from behind you, with a lead-in line and a punch word that fills on its word (from R20, 2026-11-30) | `lead`, `punch`, `fill`, `at`, `w`, `h`, `y`; give the overlay `"behind": "matte.mp4"` |
| Selection Frame | `select` | Full screen: a clear box with Logo Red corner handles closes onto the real product photo, a red scan line passes, then the box lifts into a glass title card; label facts under the product (from R24, 2026-11-30) | `img`, `kicker`, `title`, `chips` (label facts only), `at` |

For a TV or laptop screen, render any scene at 16:9 with `--size 1920x1080`.

**Card in the blur band** (owner, 2026-12-03: "U CAN USE THE BLUR PORTIONS FOR CARDS"): add `slot=blur` to any overlay and
the whole card moves down into the bottom blur band, between 63 % and 85 % of the height. A taller card shrinks to fit,
and the lowest 15 % stays clear for Instagram's name and caption. Keep the overlay's time inside `"bottom_blur"` `"when"`,
starting about 0.3 s before the card, so the band is fully blurred under it. `scale=` (0.6–1.2) sizes any overlay.
`slot=blur` measures the whole layer, so it shrinks a `layout=row` of cards to almost nothing: for a row, set `top=` to the
chest line from `freespace.py` instead (Muscle Pro reel, 2026-12-05).

**No scene sounds:** add `sfx=0` to any motion-kit scene and it places none of its own sounds; put the ones you want in
the edit's `"sfx"`. Use it when a scene's built-in sounds push the reel past 2-5 sound beats per 10 s (the Director's
report): on the Muscle Pro reel, the Selection Frame's three sounds became one whoosh on the cut (2026-12-05).

## 3D UI kit (2026-12-04)

One template, `templates/ui-3d.html?scene=NAME`; every parameter is in the `liquid-glass-3d-ui` skill
(`references/scenes.md`). Ask for them by name, for example: *"Flip Card at 12.4 s: Myth 'Creatine is a steroid.',
Fact 'Creatine is made from amino acids.', the Fact on 'amino acids'."* Overlays sit over the speaker in real liquid
glass; full-screen beats are cut in like b-roll.

| Name | Scene | What it is | Main parameters |
|---|---|---|---|
| Tilt Card | `tilt` | A glass card swings in from a 3D tilt and settles almost flat; the kicker, headline and red dot float at three depths; a light sweep crosses it (overlay) | `kicker`, `text`, `sub`, `turn=left\|right`, `dur` |
| Flip Card | `flip` | Myth on the front; the card turns over with a small lift and lands on the Fact (overlay) | `front`, `back`, `frontlabel`, `backlabel`, `at` (the Fact lands at `at` + 0.8 s) |
| 3D Phone | `phone` | A porcelain phone with real thickness turns in, its list scrolls, a touch picks a row, a banner drops (overlay) | `items=Name\|line;…`, `pick`, `notify`, `side`, `screen` (a real screenshot) |
| Fold Reveal | `fold` | A header card drops in, then rows unfold downward on hinges, a check on each (overlay) | `kicker`, `text`, `items` (2–5, `;` between) |
| Layer Stack | `stack` | Isometric glass sheets drop into a stack with flat labels; one is picked (full screen) | `items=Name\|line;…`, `pick` |
| Card Carousel | `carousel` | Glass cards on a 3D ring step round and land on the pick, which lifts and takes the red dot (full screen) | `items=Name\|line;…`, `pick` |
| 3D Bars | `bars` | Isometric bars grow from a frosted floor while their numbers count; the pick turns red (full screen) | `items=Name\|value;…`, `unit`, `pick`, `source` (required) |
| Word Prism | `prism` | A glass prism rolls up one face at a time, one word per face, the last word red (full screen) | `words=Read.,Compare.,Choose.`, `kicker`, `text` |

## Glass, screens and finish

| Name | What it is | Where |
|---|---|---|
| Liquid Glass | Glass panels over footage that really bend and light the video behind them; panels "materialize" | `glass.py` (automatic in `timeline.py render`; `"glass": "flat"` turns it off) |
| Clear Glass | The house default since 2026-11-26: see-through, ink text, no shadows | `glass.py` (default; `--variant regular` for the old frosted look) |
| Reference Rose look | The owner's reference grading: the glass tinted rose to mauve from inside with a soft bloom, white words; captions white to warm paper, rose key word | `"look": "aura-rose"` in `edit.json` (`assets/looks/aura-rose.css`, `captions.py --look`) |
| Red Grading look | The same grading in the brand reds: deep red to Logo Red glass with a red bloom, white words; captions white to warm paper, Logo Red key word | `"look": "aura-red"` |
| Look Sheet | One card and one caption from the video in all three looks, to ask the owner before the final render | `timeline.py looks edit.json` (`--at`, `--caption-at`) |
| Director's Report | Attention score out of 100 and timestamped fixes: hook sound and picture, first change by 1.5 s, no still stretch over 3 s, a re-hook every 7 s, 2-5 sound beats per 10 s, captions, call to action (owner, 2026-12-03; rules in `reference/direction.md`) | `timeline.py direct edit.json` |
| Beat Chart | Every beat in time order with what's on screen, its caption and position, and its sounds; shown before every render | `timeline.py beats edit.json` |
| Liquid Edge | The thick rounded edge bends the picture like a drop of water | `glass.py --liquid 1.0` (0 = flat slab) |
| Glossy Glass | Rim specular + bloom, a far-edge line, fresnel edges and a soft curved sheen | `glass.py --gloss 1.0` (0 = rim light only) |
| Lens Cards | Every glass card is a convex lens: what is behind it is magnified ~1.14× in the middle, easing to the edge | `glass.py --lens 0.12` (default; 0 = flat), `"glass_lens"` per overlay |
| Gradient Glass | Glass tinted soft rose (lit corner) to cool ice (far corner), filtering the light like coloured glass | `glass.py --grad 1.0` (default; 0 = plain) |
| Gradient Type | Ink, red and slate text as top-to-bottom gradients, repeated per line | automatic in `render.cjs` (`--flat` = solid); `fx.text_grad` for chips |
| Gradient Fills | Every solid fill (pills, buttons, toggles, bars, knobs, chips, icons) as a soft diagonal gradient of itself | automatic in `render.cjs`; `fx.grad_shape` in effects |
| Gradient Captions | Every caption line white → ice (footage) or ink ramp (light walls), key word in its accent ramp | automatic in `captions.py` (`--flat` = solid) |
| Glass Strength | The iOS 27-style slider: 0 opaque porcelain … 0.4 frosted … 0.9 house default (clear) … 1 completely clear | `glass.py --strength 0.6`, or `"glass_strength"` on an overlay |
| Screen Insert | A beat or clip playing on a real TV, laptop or monitor in your footage | `screen_insert.py plate.mp4 beat.mp4 out.mp4` (`--detect dark`, `--corners`, `--track`) |
| Motion Blur | Real motion blur on rendered graphics (4 sub-frames, 180° shutter) | `render.cjs --blur 4`, or `"motion_blur": 4` in `edit.json` |
| Remove Background | Only when asked (off by default, owner 2026-11-26): you on the Liquid Glass stage (or a blur, white, or your own picture or clip), no room behind | `person_cutout.py take.mp4 out.mp4 --matte-out matte.mp4` |
| Clear Voice | Clearer, natural voice: less mud, more presence, light denoise | `voice.py take.mp4 clean.mp4` (`--ab 0-10` to compare) |
| Word Bridge | A word stays on screen across a cut (R8's match cut) | a Tracking Reveal or a caption that spans the b-roll cut |
| Frost Wipe | A soft white band sweeps across a cut with a snow gust (the winter film's transition) | `templates/winter-wellness.html` |
| High Quality | Full HD at maximum quality: CRF 4 steps, CRF 2 delivery (the biggest file platforms accept), AAC 320k, -14 LUFS (the default) | `encode.py deliver` (automatic in `timeline.py render`) |
| Handle Check | Where @nutritionhubkhanna and look-alikes exist (Sherlock) | `bash scripts/handle_check.sh` |

## Sound

Sound effect names: **boom** (a dramatic opening hit on the first frame, 2026-11-30), **thud** (slam), **riser**, **whoosh**, **swish** (white dip), **pop** (card), **tick** (pill),
**glass** (end-card logo). More of the kit (2026-12-04): **tap**, **type**, **notify**, **scroll** (phone and UI);
**fact**, **myth**, **stamp**, **count** (verdicts and numbers); **shutter** (freeze frame, before-and-after);
**drop**, **sparkle** (liquid glass, shine); **fizz**, **rattle**, **lid** (the product); **reverse**, **impact**,
**heartbeat** (big moments). Run with `sfx.py`.

## Colour schemes

Liquid Glass (house, `?scheme=white-glass`), Charcoal Cards (`charcoal`), Mint (`mint`), Mustard (`mustard`), Navy + Lime (`navy-lime`): `hook-slam.html?scheme=`.
The colours of R8–R16 (warm off-white, peach and mint, lavender, forest green, neon) are recorded in
`reference/style-references.md` for reference; they are not Nutrition Hub schemes unless the owner adds one.

## Tools for the edit

| Name | What it does |
|---|---|
| Timeline | The whole edit in one `edit.json`, checked against the rules and drawn (`timeline.py check`) |
| Timeline Editor | Drag-and-trim page before the final render, with the style locked (`timeline.py edit`) |
| Final Render | Builds the reel from the timeline and runs the quality check (`timeline.py render`) |
| Export to Resolve | The same edit as a real timeline for DaVinci Resolve, Premiere or Kdenlive, plus captions as SRT (`timeline.py export`) |
| Rhythm Check | Warns when nothing new appears for over 6 s (`timeline.py check`) and on frozen stretches (`qa.py`) |
| Motion Tracking | Follows the head and hands, and finds gesture moments (`motion_track.py`) |
| Cut-out (Matte) | Plain-wall key, a cut-out video, or ghost-editor's matte (`person_matte.py`) |
| Raw Cut | Best take of each line from a long recording (ghost-editor, on a Mac) |
| B-roll Shot List | What to film in the store (`reference/broll-shot-list.md`) |
| Quality Check | Format, loudness, logo and colours (`qa.py`) |
| WhatsApp Size · Size Cap | Fit under 16 MB, or any exact size such as 150 MB for an app upload (`halfsize` skill, two-pass) |
| Photo Animation | A still picture brought to life in Liquid Glass: cut-outs float in, numbers count up, then the end card (Creatine on a Plate, 2026-11-29) |
| Private Download | The full-quality master in the owner's private GitHub repo (Git LFS), because the app has no download button |
| Post Copy | Instagram caption, YouTube title, description and tags for a finished reel (`social-media-skills`) |
| Cover 4K | The reel cover rebuilt from the camera original at 2160x3840 with the reel's look, then its 4:5 slide 1 (`cover_frame.py frame / render / crop`) |
| Publishing Pack | The carousel (2160x2700), YouTube thumbnail (3840x2160) and post-text draft after every reel (`pack.py draft`, then `pack.py build`) |
| Product Frame Escape | The house product image (2026-12-04): the real product breaking out of a white-rimmed ink card, the name huge and red behind the lid, a centre blur behind the ingredients line, the logo and contact plate (`product_frame.py make`, decision 21) |
| Reference Study | A reference reel studied frame by frame (captions, transitions, movement, sound), saved as an R-number in the reference library (`reference/style-references.md`, R1–R24) |
| Deep Research | Reference reels checked against the web and published research: what is proven, what is folklore (the `deep-research` skill) |

## Connected skills and apps

- **In the repo:** nutrition-hub-white-glass (the Liquid Glass system), **video-shotcraft** (124 shot recipes, the
  Ink Press promo, Freesound SFX; Apache-2.0), **Cinetic**, **Product Film**, **3D Camera Captions**, molecular-film,
  use-3d-software, halfsize, **Shorts** (claude-shorts: long video to clips, local and free), **Manim** (animated
  science diagrams), **Lottie** (small vector animations), **OpenMotion** (its cloud studio: only with your OK, credits);
  plugins **Remotion** and **HyperFrames** (`.claude/settings.json`); Blender MCP and
  OpenChatCut MCP; Sherlock (`Handle Check`).
- **Ideas library:** prompt-motion.com (240 Claude motion videos with their prompts; `reference/learned-tools.md`).
- **On the owner's computer, if wanted:** DaVinci Resolve (opens `timeline.py export`), pen.dev, Rive, ghost-editor
  (Mac), Blender with a GPU (Protein Film).
- **Plugins on the account:** IT Reelsmaker, Motion Reel, ffmpeg-llm, earshot, fonthound, social-media-skills (hooks,
  post captions, plans).
- **Connectors:** WhisperAI (transcripts); Clipzi and OpusClip (long video to shorts); Epidemic Sound (music, needs a
  commercial plan); ManyMotions, Runway and Picsart (AI media, credits: only with the owner's OK).

## Not available (they break the Liquid Glass rules)

Zoom-through Cut, Vertigo, Digital Zoom (zoom punches and camera zooms, §5); Paper Cut, Doodle Boil (not the
Liquid Glass look); UI Tunnel fly-through (R11) and Dock Zoom (R14) (camera zooms); Neon Glow (R9, R13), Gradient
Smear (R12) and Pixel Sparkles (R10) (off-palette). The owner can change those rules to allow them.

## Films

| Name | What it is | Where |
|---|---|---|
| Winter Wellness | A 48 s premium 3D science reel: five nutrients (vitamin D3, vitamin C, zinc, omega-3, protein), cinematic camera moves, frost-wipe transitions, glass panels, original score, logo end card | `templates/winter-wellness.html` (`?samples=3` for motion blur and depth of field), `scripts/score.py` |
| Original Score | Music made in code at 120 BPM, landing on every scene change: no licence needed | `python3 scripts/score.py music.wav --dur 48 --cuts 5,12,19,26,33,40`; in a reel, `"music": {"mood": "drama"}` in edit.json mixes it in during the render |
