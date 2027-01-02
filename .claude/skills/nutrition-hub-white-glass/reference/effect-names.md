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
| Word Behind | One huge word slams in behind your head on the real background (a hook) | `fx.py behind --word SALARY` (white; `--color red`), needs a matte. Options per video (2026-12-10, from R28/R29): `--font anton` (heavier, like R29's BRANDS), `--font serif` / `serif-italic` (Instrument Serif, the case as written, like R28's "Viral"), `--reveal type` (Typed Word Behind, below) |
| Typed Word Behind | The big word types on behind your head a letter every 0.035 s (R28: 15 letters in 0.42 s), a Logo Red cursor bar riding its edge, which blinks twice and goes (R28 "congratulations", 2026-12-10; an option per video) | `fx.py behind --word CREATINE --reveal type` (any `--font`), needs a matte; typing |
| Behind Sequence | A new big word behind the head on each spoken phrase, each landing in 0.22 s with a hit (R26's opening: AI → Generate → AD FILMS → CINEMATIC → BIG BRANDS, a word every 1.0-1.6 s; deep research 2026-12-10) | `fx.py escape\|behind --seq "PROTEIN@0.8\|DAILY@2.0\|GOALS@3.2"` (times in the video); edit.json effect `"seq"` |
| Photo Frames | Your own photos behind the speaker: `grid` = up to 6 white-framed photos around and above the head, each a white card first, then the photo (R25's opening); `strip` = an ink film strip with sprocket holes at chin level, photos in black and white, sliding in and drifting (R26 at 11 s) (2026-12-10) | `fx.py frames --images a.jpg,b.jpg,c.jpg --layout grid\|strip`, needs a matte; a shutter (grid) or whoosh (strip) |
| Sticker Outline | A thick porcelain outline pops round you (springs in over 0.3 s, holds, pulls back at the end), like a sticker cut-out (R27, 2026-12-10; an option per video, decision 24) | `fx.py outline --color white\|red\|sky`, needs a matte; a pop |
| Text Inside Body | Your silhouette fills with rows of your spoken words on ink, Anton capitals and serif italic lines drifting in turns, the key word in Logo Red (R27, 2026-12-10; an option per video) | `fx.py textbody --text "the spoken line" --word PROTEIN`, needs a matte; a swish |
| Colour Pop | The room turns black and white in 0.15 s while you stay in full colour; back in 0.2 s at the end. `--tone highkey` washes the room pale instead (R28, 2026-12-10; an option per video, decision 24) | `fx.py colorpop --tone bw\|highkey`, needs a matte; a thud. Pairs with Word Behind run after it |
| Spotlight Beam | The room dims to ink and a white beam (70 %, the White Scheme) drops from the top behind you at an even speed in 0.33 s (R29, frame by frame); one word lands huge behind your head inside it (R29 "Choose US", 2026-12-10; an option per video) | `fx.py spotlight --word CHOOSE`, needs a matte; a swish, then a thud on the word |
| Ribbon Behind | A thick red ribbon (the recommended red from the logo's H, at 70 %) grows along an S curve behind you in 0.35 s with the porcelain Sticker Outline round you; its tail leaves at the end. `--shape band`: one straight diagonal band instead (R29 ribbon, R28 band, 2026-12-10; an option per video; never the logo on it) | `fx.py ribbon --shape ribbon\|band`, needs a matte; a swish |
| Silhouette Flash | Your outline fills solid porcelain for one frame and half for the next (R29: one white frame, one blended), then the edit cuts (R29, 2026-12-10; a flash, so only on the owner's pick, once a reel at most) | `fx.py silhouette` (the flash ends --at, or sits at --word-at), needs a matte; a whoosh |
| Dust Out | A word above your head (Anton, white to ice, cap about 0.085H like R29's slam words; it passes behind your head when the space above is short) crumbles left to right into Logo Red dust that drifts up and fades, about 1.4 s: for a myth, habit or excuse being let go (R29 "YOUR BRAND", 2026-12-10; an option per video) | `fx.py dust --word "JUNK FOOD" --word-at 1.0`; a pop, then the fizz |
| Big Number Behind | One huge number (Montserrat Black, the recommended red from the logo's H, at 70 %) lands behind your head in 0.28 s; its unit types on beside your head and the source sits bare at the floor, both in ink on a light wall (R29 "3 months", 2026-12-10; an option per video; rule 9: unit and source always). Sized like theirs (a digit about 0.44H with Frame Down; the head may hide its lower 35 %) | `fx.py bignum --word 3 --text "g a day" --source "Source: ..."`, needs a matte; an impact, then typing. `--stroke` gives the Outline Number (below); `--font serif` sets it in Instrument Serif, filled, like R29's real "5" (a filled high-contrast serif, frame check 2026-12-10); `--color ink` gives ink to deep red, for a light room only (it warns on a dark one) |
| Outline Number | The big number drawn as a red stroke only (the same red), no fill (our own variant, 2026-12-10: R29's "5" turned out to be filled, see `--font serif` above; an option per video) | `fx.py bignum --word 5 --text "g a day" --source "..." --stroke` (`--color white` for a white stroke) |
| Words Across | 2-4 heavy words land one at a time, 0.22 s apart, spread across the frame on one line above your head; the last word in the recommended red, the others white (all white with `--color white`) (R29 "THAT'S A PROBLEM", 2026-12-10; an option per video) | `fx.py across --words "THAT'S,A,MYTH"` (a matte file finds the top of the head; behind it when there's no room, or add `--frame down`); a tap per word, a thud on the last |
| Side Panel | An ink panel slides in behind you over the half of the frame away from your face; a small line types on, then the big line in Instrument Serif (a letter every 0.045 s; R29: 0.042 s). The words fit the free column beside your head (a word a line, shrunk to fit). A second pair slides the panel across to the other side (R29 "We do BRANDING", 2026-12-10; an option per video) | `fx.py panel --text "Let's talk|Creatine;The real|daily dose" --word-at 2.5`, needs a matte (`--frame down` widens the column on a tight shot); with one pair `--word-at` is ignored (there is no slide across; it crashed before 2026-12-14); a whoosh, typing |
| Icon Pop | 2-4 Logo Red icon discs pop out of your head one by one along dotted white arrows, each word above its disc, spaced to fill the window (0.4-0.75 s apart; R28: 0.75 s); discs 210, 184 or 156 px for 2, 3 or 4 icons, about R28's 216 px (R28, 2026-12-10; an option per video; our own icons) | `fx.py iconpop --words "Sleep,Water,Protein" --icons moon,drop,dumbbell` (a matte file clears the turban); a pop per icon |
| White Scheme at 70 % (the default) | The big type, ribbon or light beam laid in at 70 %, so the room shows through (owner, 2026-12-10: "Use current with some transparency", "Use 70 with colour gradient with orginal logo colour scheme", "Also use some light shade of red", "Commit and push the white colour scheme don't add golden instead of use white", "Use the recommended setting"; it replaced the solid fills). Big words and the beam white to ice; big numbers, Words Across' key word and ribbons in a red from the logo's H, the recommended shade for the room (fx.py reads the frame): light on a red or dark room, deep on a light one; a word on the white Frame Escape stage in the whole H's red. No gold. Shades of red by hand (`--red`): blush, light, bright, deep, wine (shades sheet, 2026-12-10). Units, sources, labels, captions and the cursor stay solid in their own colours | the default on `behind` (slam and typed), `escape`, `bignum`, `across`, `spotlight` (word and beam), `ribbon` and `dust`. Options per video: `--red blush|light|bright|deep|wine`; `--opacity 0.9` (0.2-1, 1 = solid); `--scheme house --opacity 1` (the solid look before: white words, Logo Red the rest); edit.json `"red"`, `"opacity"`, `"scheme"` |
| Glass Type | An option per video: the big type, ribbon or light beam made of clear Liquid Glass instead of a filled ramp: the room seen through each letter is bent at its rim, lit, tinted rose to ice and glossy, with no fill, shadow or glow (owner, 2026-12-10: "Use glass effects for typography", "Glass effects for ribbon and light beams too"). `red` lays the Logo Red ramp into the glass at 45 %. Clear glass reads best on a dark or busy room; on a light room it reads faintly (fx.py says so) and red glass reads better. Units, sources, labels and captions stay bare (decision 17); the cursor and the dust stay solid red | `--glass clear` or `--glass red` on `behind` (slam and typed), `bignum`, `across`, `spotlight` (word and beam), `ribbon` (ribbon and band) and `dust`; edit.json `"glass": "clear"`. About 0.25 s a frame for a word, 0.8 s for a full-height beam (4 cores) |
| Frame Down | Room for a big number or word: 0.35 s before it lands you scale down (to 0.72) toward the bottom of the frame over a clean plate of your own room, with a soft lens blur. The number or word sits over your head, and you come back up after it (owner, 2026-12-10: "frame down or frame escape ... more coverage") | `--frame down [--scale 0.72]` (the Spotlight Beam's word then sits over the head too, the turban touching its foot; before, the head hid its middle, 2026-12-14) on bignum, behind, spotlight, dust, colorpop, ribbon, iconpop, outline, across, panel; needs a matte video; a soft whoosh each way. Frame Escape (`escape --word`) is the other way |
| Depth Scatter | One big word behind the top of the head, one in front on the chest | `fx.py scatter` (`--word-at` lands the second word on its spoken word; `--matte matte.mp4` from `person_cutout.py --matte-out` for a clean outline) |
| Sticky Text | A sticker that follows the speaker | `fx.py sticky` |
| Slide Aside and Back | You slide over (0.4 s, motion blur), the room carries on and frosts on the open side, and one big word rises in there on its spoken word; it can switch to a second word; then you slide back (R3 "WEIGHT TRAINING", owner's OK 2026-12-03) | `"moves": [{"move": "aside", "start": 25.2, "end": 28.75, "words": [{"text": "Weight\|training", "at": 25.4}]}]` (`slide.py --aside`); `side`, `shift` (0.32), `dur` (0.4), `y`, `"color": "sky"` (Bebas in the sky grade; set for you with `"type": "sky"`, 2026-12-14); inside one take. On a pale wall `"color": "ink"` (2026-12-25): the reels' own type as written, a line ending in `:red`, `:blue` or `:orange` takes that colour, and the room stays light. 3D Camera Captions: an `"accent"` of `#1E2530` is ink without a halo |
| Green Screen | The room behind becomes the stage, a blur or a clip | `fx.py bgswap` |

## Overlays

| Name | What it is | Where |
|---|---|---|
| Headline Wall | Real headlines on clear glass cards that swing in around the speaker in 3D (default since 2026-12-06; `?ui=flat` for the old porcelain) | `templates/headline-wall.html` (`?cards=Headline with *mark*\|Outlet · 29 Oct 2025\|x\|y\|rot;…`: real headlines only, quoted as published; `?w=420&size=34` for a close shot; `?start=`, `?stagger=`, `?hold=`) |
| Phone Mockup | A phone beside the head with a real screenshot or photo | `templates/phone-mockup.html` (`?screen=/abs.png`, `?side=`, `?top=`, `?scale=0.85` for close shots, `?start=` and `?hold=` to fit a spoken line, `?inset=130` on the right to keep clear of the Reels like/comment/share buttons) |
| UI World | Glass app cards act out a task | `templates/ui-world.html` |
| Chat Takeover | A chat: pick a contact, type, send, reply (above the head or full screen) | `templates/chat-takeover.html` (`?message=`, `?reply=`, `?kicker=`, `?label=` (keep "Example chat" unless the chat is real and shared with consent), `?hold=`, `?cps=34` to fit the typing to the spoken line, `?pace=0.6` runs every step faster, 0.4-1, 2026-12-14; full screen draws 1.2x by default so the contact line clears the 30 px label floor, `?scale=` 0.8-1.4, 2026-12-14) |
| Scoop Drop | Realistic 3D b-roll (2026-12-14, creatine-water reel): a clear glass with a little water; a white scoop tips and pours fine powder, it clouds the water, ripples and settles in a heap. In the Glass UI style the glass and water refract the speaker's blurred room | `templates/studio-3d.html?scene=scoop` (`?level=0.16` water, `?drop_at=0.75`, `?dur=2.7`, `?grains=4200`); a b-roll beat; words on top as a Glass UI overlay; the stand-in when the owner's own scoop clip isn't there (decision 23) |
| Water In | Realistic 3D b-roll (2026-12-14): the camera pushes into a bundle of striated red muscle fibres; one turns to glass and shows creatine molecules, and blue water beads stream in round them while the fibre swells | `templates/studio-3d.html?scene=cell` (`?dur=3.1`, `?drops=46`, `?stripes=9`); a title pill and the source go on top as a Glass UI overlay |
| Comment Bubble | A comment types the keyword, then a reply with "Open link" | `chat-takeover.html?layout=comment` |
| Data Callout | A number with its unit and source on a glass card | `templates/overlay-callout.html` |
| Slam Hook | A big condensed word slams in, then a line ending on a serif accent | `templates/hook-slam.html` (`?slam1=Follow&line1=Nutrition Hub for&accent1=more.&support1=`, `?dur=2.2` for a short hook before a talking head; beat 2: `slam2`, `line2`, `accent2`, `chips=A\|B`) |

## Cuts and transitions

| Name | What it is | Where |
|---|---|---|
| Speed Ramp | A b-roll clip rushes to the moment that matters, slows on it and leaves, with motion blur (R43, 2026-12-27) | `scripts/ramp.py clip.mov out.mp4 --hit 1.8`; no speech; slow motion needs a 60 fps clip |
| B-roll Cutaway | Cut to b-roll on the word it shows, then back | `broll.py` |
| White Dip | A 0.4 s dip to white, into b-roll or into the end card | `broll.py --transition white` |
| Room Dip | The White Dip in the Glass UI style (2026-12-13): the picture melts into its own blurred, dimmed room and sharpens out on the other side, 0.4 s | `broll.py --transition white --room take` (`timeline.py` sets `--room` under `"style": "glass-ui"`) |
| Soft Dissolve | A 0.25 s dissolve | `broll.py --transition soft` |
| Before + After | A light bar wipes from before to after (edits and products only) | `fx.py wipe` |
| Watch the Line | Before + After in R18's attention style: the line keeps swinging with a glass handle, labels and a headline pill on top | `fx.py wipe --mode line --words "Before,After" --text "Same reel. Watch the line."` |
| Flick | A 1-frame (up to 1 s) shot of a photo or clip in a quick montage, with a dry shutter click; at most 3 a second (photosensitivity) (R25, on the owner's ask, 2026-12-10) | b-roll entry `"flick": true` |
| Triple Stack | Two or three clips one above the other with porcelain seams, for an event montage (R26, 2026-12-10) | b-roll entry `"layout": "stack"`, `"files": [a, b, c]` (`"seam"` 4) |
| Focus Pull | The frame defocuses into the cut and sharpens out of it over 0.5 s, with a soft air whoosh (R26, 2026-12-10) | b-roll `"transition": "focus"`, or `broll.py --transition focus` |
| Flash In | The new shot opens over-exposed and settles in 0.24 s, an impact on the cut (R26's 22.6, 34.0 and 40.6 s cuts; an option only on the owner's pick: motion.md bans flashes by default; under 3 a second) | b-roll `"transition": "flashin"` |
| Light Leak | A soft colour flare sweeps left to right across the cut in 0.5 s, a whoosh riding it (R26 at 26.4 s; an option only on the owner's pick) | b-roll `"transition": "leak"`, `"leak_color": "red"` (Logo Red highlight), `"sky"` (with Sky Type) or `"ice"` |
| Stripe Wipe | Diagonal Logo Red and porcelain stripes sweep in from the top left, scroll over the cut and part again in 0.68 s; a swish in, a lighter one out (R27, 2026-12-10; an option per video, decision 24) | b-roll `"transition": "stripes"`, `"stripe_color": "red"` or `"ink"` (`broll.py --transition stripes`); in Glass UI the porcelain bands turn clear over a blurred copy (`--room`, 2026-12-13) |
| Split Stack | The example on top, you below, a thin porcelain seam between: the face stays on screen while the example plays (R25, 2026-12-10) | b-roll entry `"layout": "split"` (`"share"` 0.5, `"face"` 0.33, `"seam"` 4) in `broll.py` or `edit.json` |
| J-Cut / L-Cut Sound | A b-roll clip's own sound under your voice, starting before its picture (J: hear it first) or ringing on after the cut back to you (L) (R25, 2026-12-10) | b-roll entry `"nat": -16, "j": 0.5, "l": 0.6`; `sfx.py --broll plan.json` mixes it |
| Whip Slide | The take pushes off sideways and the next one pushes in, with real motion blur, in 6 frames (0.2 s), on a join between two takes; a swish on it (R3, owner's OK 2026-12-03) | `"moves": [{"move": "whip", "at": 6.2, "dir": "left"}]` (`slide.py --whip 6.2`); it finds the exact join within 4 frames |
| Glitch Cut | 8 frames on a cut (5 before, 3 after): slices slip sideways, the colour channels split, coloured blocks flicker; a digital stutter (R30, the owner's Glass UI style, 2026-12-11) | `"moves": [{"move": "glitch", "at": 10.6}]`, or `slide.py --glitch 10.6` |
| Light Wipe | A white plane sweeps in diagonally from the top right, holds white for 2 frames with the next shot showing through, then clears (5 frames); a swish (R30, 2026-12-11) | `"moves": [{"move": "flash", "at": 50.7}]` (`"dir": "right"` starts top left), or `slide.py --flash 50.7` |
| Pull-back Reveal | The picture pulls back (keeping its 9:16 shape) into an editing screen | `fx.py pullback` (`--text "Remember: not every supplement"` puts the spoken line in the editor's title bar; `--items` + `--list-title` set the numbered side list, e.g. the reel's chapters) |

## Captions and type

| Name | What it is | Where |
|---|---|---|
| Typed List | A bold title stays while a short numbered list types in under it, group by group, on the spoken words (R43, 2026-12-27) | `templates/type-list.html?data=...`; put the group times in the overlay's `"beats"` |
| Matched Captions | Bare words, coloured to suit the video | `captions.py --match` |
| Serif Accent | One italic serif word per caption | `captions.py --serif-words` |
| Wipe Reveal | A headline wipes on left to right behind a soft edge in 0.26 s a line (R26's "BIG BRANDS", measured 2026-12-10) | `?enter=wipe` on `scene=event` and `scene=name` |
| Low-Key Grade | R26's grade: deep blacks, clean neutral highlights, high contrast, saturation down a fifth, mids a touch warm; for a bright, evenly lit take (the rule check warns on a dark one) | `"grade": "lowkey"` in edit.json (b-roll follows; stills keep their label colours) |
| Soft Glow Grade | A colour grade with a little soft glow (owner, 2026-12-12): a soft film curve (blacks lifted a touch, highlights eased) and a highlight glow like a light diffusion filter, only on the bright parts (turban folds, white lines, prints, catchlights). **Warm** (cool shadows, warm highlights; for a warm room and skin) or **Clean** (neutral, a little misty). Footage only: glass, words and paper scenes sit on top, so no glow touches type. An option per video | `"grade": "glow"` or `"glow-clean"` in edit.json, `"glow": 0.3-0.7` the strength (0.45); footage b-roll follows; adds about 5 s of render per 1 s of take |
| Sky Type | R26's display type: condensed Bebas capitals in a diagonal sky-blue grade with a pale glint, names in italic, the word behind the head fading at its foot; the red accent word stays red (owner's ask, 2026-12-10) | `"type": "sky"` in edit.json, `?type=sky` on a template, `fx.py behind\|escape --color sky`; the Slide Aside word and the Side Panel line take it too (2026-12-14; look.md §3) |
| Paper Pills | Ink words on a porcelain box, the key word Logo Red: R26's white caption boxes in the brand (2026-12-10) | `captions.py --style paper` (`"style": "paper"` in edit.json) |
| Black Pills | White words on a black box, the key word yellow (R25; an option on the owner's ask, 2026-12-10) | `captions.py --style pill` (`--accent` changes the key colour) |
| Lockup Captions | A small lead-in line over one big punch word or two, above the head; the punch shows as a ghost and fills on its word (R3, R21, R24; 2026-11-30) | `"lockups"` in `edit.json` → `templates/lockup-captions.html` |
| Bottom Blur Band | The bottom of the frame softly blurs, only when needed | `bottom_blur.py --plan` |
| Background Drama | The room behind the speaker goes darker, deeper red and more contrasty, falling off to the edges like a spotlight; the person keeps the studio grade (owner, 2026-12-03: Medium) | `"bg_grade": "medium"` (`bg_drama.py`, levels medium, strong, max) |
| Radio Hook | The hook's set-up line looks and sounds like a small speaker: ink bars top and bottom, muted colour, soft contrast, fine grain, the voice band-limited; on the punch word the frame and the voice open to full together, with a drum and the score's punch (owner, 2026-12-06: "ALSO USE EFFECTS FOR HOOK TO MATCH THE VOICE EFFECT") | `{"effect": "radio", "start": 0, "end": 2.6, "word_at": 2.2}` (`fx.py radio`, `--bars 0.09`) + `voicefx.py --radio 0-2.2` + a drum and a music punch at word + 0.04 s |
| Head Ring | Captions behind the head in 3D (owner, 2026-12-06: "CAPTIONS BEHIND THE HEAD WITH 3D EFFECTS"): a ring of the spoken word turns round the head; its near half crosses the middle of the turban in front, its far half goes behind the head and shows small and mirrored at both sides. For close framing with no room above the head (turban top under the 250 px safe line). Tested on the work-stress reel: `cy` 0.245, `tilt` 10, `r` 0.37, speed 14 with `start` set so the word is centred mid-line; one word x4-6 (STRESS, CHAA) or a two-word phrase x3 at size 54; the low lines end as the ring arrives so the screen reads top to bottom | camera-captions page with `"ring": {..., "accent": "red", "sfx": false}`, rendered `&layer=back` with `"behind": "matte.mp4", "front": true` |
| Front Camera Captions | 3D Camera Captions from the front angle (owner, 2026-12-18: "Front angle with 3 d effect", Muscle Pro reel as the reference, "Depth right"): words fly in from depth and face the lens; the camera only pushes (Camera Push, rising as it pushes so chest words grow in place) or trucks, never pans; one hero word behind the head, placed just above the head with only its foot tucked behind it, about 15-20 % of the letter height (owner, 2026-12-19: "Behind the head just above the head (bottom just landed behind the head)"; measure the head top on the matte and the word's box on the back layer, as the pre-workout label reel did: LABEL y 0.159, HAMESHA 0.175, PRE-WORKOUT 0.194 at z -200 for a head top at y 410-435); the Muscle Pro depth (drop shadows 0 3 10 .55 and 0 1 2 .35); Inter Display Bold in capitals (owner's pick, 2026-12-18, as the Muscle Pro reel; `?case=asis` keeps the words as spoken), the key word in the video's own key colour. Only the text camera moves; the footage never zooms (§5). Offered in each plan as the recommended caption style, per video (owner, 2026-12-18). Tested on the test reel 5.4–9.9 s: loud 80–104 px, quiet 46 px, chest lines at y 0.655–0.74 (clear of the lapel mic), all inside x 72–1008, y ≤ 1500 | `templates/camera-captions.html` with `pan` 0 in every camera key, `?font=inter-display` (`anton` default, `inter`), `?case=upper` or `asis`, `"accent": "#7EEAF7"` (a hex key colour) or `"red"`; overlays as for the Muscle Pro reel (`layer=back` + `"behind": "matte.mp4"`, `"front": true`) |
| Dramatic Score | Original music in a dark cinematic style: taiko drums, a driving sixteenth-note bass, braams, a hit on every cut and a build in the second half (owner, 2026-12-03) | `score.py --mood drama` |
| Energy Score | Original music, bright and driving: a four-on-the-floor kick, claps on 2 and 4, offbeat open hats, a pumping offbeat bass (Am · F · C · G) under pads that duck on every kick, a sixteenth FM pluck, a riser and crash into every cut; punches land a kick, clap, crash and stab on the word. Sits 11 dB under the voice (owner, 2026-12-12: "Also add vfx and background sound", "To make video more energetic"; an option per video) | `score.py --mood energy`; edit.json `"music": {"mood": "energy", "under": 11, "punches": [...]}` |

## 3D, product and ending

| Name | What it is | Where |
|---|---|---|
| 3D Molecule | Creatine, caffeine and 15 more as ceramic and glass models | `templates/molecule-3d.html` |
| Product Hero | The real product photo in a 3D studio | `templates/product-hero-3d.html` (`?photo=`, `?kicker=`, `?headline=`, `?chips=` label facts) |
| End Card | The original logo, contact details and call to action | `templates/reel-9x16.html --from 8.15` |
| Protein Film | A protein or enzyme from a real structure (GPU computer) | `molecular-film` skill |

## Motion kit (from R8–R27)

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
| Icon Row | `icons` | Real photos in round frames on glass tiles pop in one by one on their words, each with a name and an amount; a source pill under the row (from R21 and R24's icon chips, 2026-11-30) | `items=Tuna\|≈ 750 g;…`, `imgs` (absolute paths), `times`, `source`, `size`, `top` (the row's top edge, share of the height); add `"beats"` (the same times) to the overlay so each pop counts as a new picture. `out=2.1` (with `hold=0`): the row sinks and fades from that second, so it leaves before a cut; an empty amount (`Samose\|`) shows the name alone on a shorter tile (2026-12-14) |
| Card Fan | `fan` | Real photos on glass cards deal out in a fan from behind your head (from R23, 2026-11-30) | `imgs`, `labels`, `at`, `spread` (degrees), `radius`, `pivot`; give the overlay `"behind": "matte.mp4"` |
| Glass Halo | `halo` | A tall clear glass tile rises from behind you, with a lead-in line and a punch word that fills on its word (from R20, 2026-11-30) | `lead`, `punch`, `fill`, `at`, `w`, `h`, `y`; give the overlay `"behind": "matte.mp4"` |
| List Tracker | `tracker` | Over footage: numbered glass tiles 01–0n land in a row; the current one fills Logo Red with a white numeral, the ones before get a small red check; the item's name in a glass pill, a bare kicker above (from R25, 2026-12-10) | `n` (tiles, 2–8), `at` (the current item, 1–n), `on` (seconds: when its tile turns red), `name`, `kicker`, `top` (the chest line from `freespace.py`; the block shrinks to end by y 1500) |
| Countdown Chip | `countdown` | Over footage: a round glass chip with a Logo Red ring that runs down and mm:ss in the middle, the numerals red for the last 5 s; tick, tock on the last seconds and a soft ding-dong at 00:00, then it holds 00:00 for 0.7 s (from R25, 2026-12-10) | `from` (seconds), `dur`, `x`, `y` (kept under the top 250 px), `size` (140), `tick` (last seconds that tick, 3; 0 = none) |
| Number Slam | `number` | Over footage: a small "Number" kicker, a huge condensed numeral with "/ 5", the title on a pill; Logo Red on glass, or `color=yellow` for R25's yellow on a black pill (on the owner's ask, 2026-12-10). `count=1` counts the numeral up (R26's "15 years", "600+"), and a stat then needs `source=` or it reads "Source: [SOURCE NEEDED]" | `n`, `of`, `title`, `kicker`, `color` (red, yellow), `y` (top, kept under 250 px), `dur`, `count`, `source` |
| Event Title | `event` | Over event footage the owner uploads (decision 23): lines stack one by one in Anton, the first small, the last Logo Red on the stage (white to ice over footage), then a red pill (R26's "2-DAY HYBRID FILMMAKING [Workshop]", 2026-12-10) | `lines` (`a\|b\|c`, up to 4), `pill`, `align` (left, center), `y` |
| Name Title | `name` | The name big in Anton, the role line under it rolling through its words in Montserrat tracked capitals (R26's "DEVANG SINGH / DIRECTOR → CO-FOUNDER", 2026-12-10) | `name`, `roles` (comma list), `every` (s per role), `y` |
| Follow Button | `follow` | Over footage: the handle and a Logo Red "Follow" pill; a pointer taps it and it turns into a glass "Following" pill with a red check. Our own button, never a copy of an app's (R25, 2026-12-10) | `handle`, `line` (a bare line above), `note` (a bare 30 px line under it, wraps balanced: the varied-diet line; 2026-12-12), `label`, `done`, `at` (the tap), `y` |
| In Action | `inaction` | Over a Split Stack: an "In action" chip over the example and timed pills on the seam ("You hear it", "Then you see it"); `style=dark` for black pills. Your own clips only (R25, 2026-12-10) | `label`, `pills` (`a\|b`), `times`, `y`, `seam`, `style`, `dur` |
| Timeline Card | `tracks` | Full screen: an editing timeline drawn big (V1 you, the clip, you; A1 your voice; A2 the clip's sound early or late), a playhead sweeps, the title names the cut; glass, or `theme=dark` for R25's dark editor (2026-12-10) | `mode` (j, l, jl), `title` (`*part*` in red), `theme`, `labels`, `dur` |
| Logo Montage | `logos` | Full screen: brand logos cut in one by one on a glass tile, then all in a grid, a tap on each. Only brands you stock, their own files, never altered; label "Brands we stock", never an endorsement (R25, 2026-12-10) | `imgs` (absolute paths), `each` (s, 0.25 at least), `label`, `grid` |
| Selection Frame | `select` | Full screen: a clear box with Logo Red corner handles closes onto the real product photo, a red scan line passes, then the box lifts into a glass title card; label facts under the product (from R24, 2026-11-30) | `img`, `kicker`, `title`, `chips` (label facts only), `at` |
| Pictogram | `picto` | Overlay: a glass card, a big number counting up to a percentage and 10 or 20 person icons filling in Logo Red one by one, a tick on each; the label inside, the source line under it (R27, 2026-12-10; an option per video, decision 24) | `value` (0-100), `n` (10 or 20), `label`, `source`, `top`, `x` |
| Receipt | `receipt` | Overlay: a paper receipt with a torn bottom edge rises beside you: a serif title, the items line by line with a tick each, a bold total in Logo Red, then a stamp ("ON TRACK") thuds onto the header, never over a value (R27; an option per video) | `title`, `items` (`Name\|value;Name\|value`), `total` (`Total\|69 g`), `stamp`, `source`, `x` (0.7), `top`, `w` (470) |
| Comment Badge | `badge` | Overlay: a porcelain disc inside an ink ring of turning words ("NUTRITION HUB · KHANNA · COMMENT GUIDE"), with COMMENT, the word and a serif line; a glass comment bubble can pop beside it (R27's end-card call to action; an option per video) | `word` (GUIDE), `line`, `ring`, `bubble` (1 or 0), `x`, `y`, `size` (380, the smallest, so the ring words stay at 30 px); over the speaker it sits low (ending by y 1500) with the bubble beside it |
| Series Header | `series` | Overlay at the top for a numbered series: a segmented progress bar, "● NUTRITION HUB", "SERIES 01 — 03 / 10", the topic in Inter with its last word in serif italic, and a Logo Red category line (R27's header; an option per video) | `name`, `cat`, `n`, `at`, `vol`, `fill` (s), `y` (0.135) |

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

## Glass UI kit (R30, 2026-12-11)

The owner's reference reel R30 ("Client ghosted your payment?") rebuilt in code, on the owner's ask: "That style
exactly i want", "also the colours of the icons used in it", "I like top portion glass setting". One template,
`templates/glass-ui.html?scene=NAME`. Glass pills and cards in **smoked clear glass** (glass.py strength 0.9, medium smoke 0.55 since 2026-12-22, no tint, no
gradient, lens 0.12; the owner picked it on 2026-12-11 over the 70 % glass, strength 0.7 with a 30 % tint, which stays
an option: `"glass_tint": 0.3, "glass_strength": 0.7`; over light footage add `"glass_white_words": true`, a dark
dimming layer behind the words), **white words**, and
app-style icon tiles in the reference's own colours (green, blue, purple, sky; also orange, teal, indigo, pink, red,
`logo` = Logo Red, `dark`). Icons are Lucide (ISC, `assets/vendor/lucide/`; names at lucide.dev/icons). The style is
asked before every video, with the style sheet (`timeline.py styles`; owner, 2026-12-11: "make it flexible. ask me the
style then render video"; decision 25). When the owner picks it, it sets aside three house defaults: ink words on the
glass, brand-only gradients on icons, and the ban on glitches and flashes (§5). Ask for it as "Glass UI style", or by the names below.
In the Glass UI style every other glass goes Glass UI too (owner, 2026-12-11: "Also make every previously glass house
style into new glass ui", "Also the 3d ui", "Also for motion kits as well as in b rolls"). Motion-kit and 3D UI
overlays, chat and callouts take the **Glass UI skin** (clear glass, white words). Full-screen beats in the b-roll
track sit in the **Glass UI Room**: the speaker's own room at that moment, blurred and dimmed, with clear glass and white
words. `"beat_room": "ink"` gives the dark ink studio instead; `"room": "stage"` keeps one beat on the white stage.
The captions go Glass UI as well: the **Type-On Caption** below (owner, 2026-12-11: "Also make the captions match
Glass UI").

| Name | Scene | What it is | Main parameters |
|---|---|---|---|
| Island Pop | (every pill) | How each glass pill is born: a small bright drop stretches into the pill in 0.2 s, the milky white clears to glass in 0.4 s, the words appear inside it as it grows (measured 5-6 and 10-12 frames at 30 fps); an "island" bloop | - |
| Glass Stack | `stack` | Pills under the chest, one per spoken beat, each an icon tile and a word ("No advance / No security / Just a promise") | `items=icon:colour:Words,…`, `at=0.2,0.9,1.6` (s), `top`, `x`, `floor` 1500 (shrinks to fit), `out`, `source` (a bare source line under it, 2026-12-12); `hot=90 %+|~80 %` + `hot_at=1.8,6.2` light that part of a pill in the key red #FC472D with a small pop as it is said (one entry per pill, 2026-12-12); `mark=x,check` + `mark_at=` stamp a verdict per pill (2026-12-14): a red ✕ that slams on and strikes the words through (a myth, a stamp sound) or a green tick (a checklist, a check sound); `pops=first` lets the later pills land silently while the ticks and stamps carry the sound, `pops=none` silences every landing (2026-12-14: holds a busy reel under 5 sound beats per 10 s). A stack fitted to the floor shrinks its rows' height, not their width, so the words keep their size and a stamp never covers them (2026-12-14) |
| Hook Pill | `hook` | One huge word in a glass pill that opens from a thin line, small words scattered above and below it | `word`, `above`, `below`, `tail`, `at`, `y`; `word_op=0.8`, `small_op=0.7` make the big word and the small words a little see-through (owner, 2026-12-12: "Use 80 and 70 %") |
| Fill Card | `fill` | A glass card: a picture fills left to right behind a wavy edge while the % counts (mint); the rest can turn red with a curved arrow, then an icon pops on it. Never a banknote: our own ₹ plate, or `img=` | `kicker`, `title`, `pct`, `count_at`, `count_dur`, `rest_at`, `pop=icon:colour`, `img`, `source` |
| Label Card | `label` | A back label rebuilt in clear glass (2026-12-12, protein-label reel): kicker "Example label", title, serving line, value columns; the spoken row sweeps light red, a formula line counts its result, a light ring on one value. `text=` makes it the ingredient list: phrases swept light red (`mark`) or red (`flag`), an icon-tile tag under it. Our own card, never a brand's label | `rows=Name\|serving\|per 100;…`, `cols`, `sub`, `hl`, `hl_at`, `formula`, `result`, `unit`, `count_at`, `glow=row:col`; `text`, `mark`, `flag`, `mark_at`, `flag_at`, `tag=icon:colour:Words`, `tag_at`; `top`, `floor`, `source` |
| Connect Card | `connect` | Dark smoky glass that opens from a line: two icon tiles, pulsing dots between them, a label; `label2` crossfades the label to a second line with a tick (a new picture inside a long card, 2026-12-12) | `left=icon:colour`, `right=…`, `label`, `label2`, `label2_at`, `top`, `x` |
| Comment Pill | `cta` | One or two small lead lines (key words in sand), then the comment word in a glass pill with a chat tile | `word`, `lead=line 1\|line 2`, `key=list,comment`, `y` (the pill's centre) or `top` (where the first lead line starts, like the other cards; before 2026-12-19 a `top` here was ignored); `note` (a bare 30 px line under the pill, wrapped balanced: the varied-diet line on a supplement reel without an end card; 2026-12-19), `note_at` |
| Sand Word | `word` | One huge warm sand word with small words above and below (no glass) | `word`, `lead`, `tail`, `color=sand\|white\|red\|blush` |
| Icon Float | `float` | Dark tiles with red icons floating around the head; pair it with Word Behind for the reference's hook | `icons`, `pos=x:y,…` (shares of the frame) |
| Notify Stack | `notify` | Colourful notification pills (orange, purple, indigo, teal) stack and recentre, on our own wood-and-cutting-mat desk (`bg=mat`) or over a top-down shot | `items=icon:colour:Words,…`, `at`, `bg` |
| Bottom Shade | `shade=1` | The reference's dark floor: the lowest fifth of the frame darkens while the scene is on | on any scene |
| Type-On Caption | (captions) | The Glass UI caption: bare white Inter Bold tracked tight, each word typed in as it is spoken, the key word light red #FC472D, a connector word small on a lead line above with its letters typed in (§6) | `captions.py --style glass`, automatic under `"style": "glass-ui"`; `"lead": "sans"\|"serif"\|"none"`, `"type_on": false` |
| 3D Glass UI | `d3=1` | Any Glass UI scene in 3D (2026-12-12, protein-label reel: "Use 3d", "Captains and ui"): the card swings in from about 60° (a slight overshoot), rests turned 16° to the left (owner, 2026-12-12: "make them tilted in the left side"; the card slopes down to its left), leaning back 6°, drifts gently and turns away as it leaves; real glass bends the footage through the turned card. The turned card keeps its top on the chest line and stays above y 1600 (the blur slot) and inside the safe width x 72-1008, so the position rules hold as for a flat card. On its own stage the room stays still behind it | `d3=1`, `d3_turn=` (degrees, default 16), `d3_dir=left\|right\|head` (head: each card faces the speaker) |
| 3D Captions | (captions) | Every caption in 3D (2026-12-12: "Make used captions in 3d"): it swings in from 88° in 0.26 s and rests turned 28° toward the head (a centred line tips back 18° and turns ±12°), then drifts a few degrees while it holds; libass draws it in perspective round the line's own centre. Works with the Type-On Caption | `captions.py --d3`; edit.json `"captions": {"d3": true}` |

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
| Ink Studio | You cut out onto the product posts' deep ink, a cool spotlight behind the head, faint stripes (owner's pick for the next video, 2026-12-10) | `person_cutout.py take.mp4 out.mp4 --bg ink`; a few seconds only: `fx.py bgswap --bg ink` |
| Clear Voice | Clearer, natural voice: less mud, more presence, light denoise | `voice.py take.mp4 clean.mp4` (`--ab 0-10` to compare) |
| Word Bridge | A word stays on screen across a cut (R8's match cut) | a Tracking Reveal or a caption that spans the b-roll cut |
| Frost Wipe | A soft white band sweeps across a cut with a snow gust (the winter film's transition) | `templates/winter-wellness.html` |
| High Quality | Full HD in one compact file: CRF 4 steps, CRF 14 delivery (visually the same as the old CRF 2 master at a quarter of the size; 2026-12-17), AAC 320k, -14 LUFS (the default) | `encode.py deliver` (automatic in `timeline.py render`) |
| Handle Check | Where the owner's handle and look-alikes exist (Sherlock); sends the names to those sites, so only on the owner's ask | `bash scripts/handle_check.sh --online` (without it, a dry run) |
| Live Glass | The light behind the dark ribbed glass moves: a beam crosses the ribs, blue travels to a second colour, a swell on the big words (owner, 2026-12-29). `bg_camera.py --bg glass:wave:#1E78FF:left --live 1 --live-colour #FF2E7E --hits 5.4`; `--live 1.7` = dramatic: the room dims for a breath, then bursts on the word (the owner's pick, blue to pink) | `scripts/bg_glass.py`, `scripts/bg_camera.py` |
| Reeded Glass, Hammered Glass, Fade Glass | Three ray-traced glass rooms from the owner's glass pictures (2027-01-02). **Reeded Glass**: fine uneven reeds (4-13 px at 1080) smear a warm room into vertical streaks: a window top left, a row of small lamps and a lower copper row. **Hammered Glass**: black hammered glass, grey light from the top left, the texture about 4.5 px. **Fade Glass**: 29 wide round flutes, white above fading to black below, the light line curving up on the right. Behind the speaker `bg_camera.py --bg glass:reed` (or `:hammered`, `:fade`; `:#RRGGBB` for the key light, a second for the other); alone `bg_glass.py reed --still wall.png`. Offered per video with a still (decision 29) | `scripts/bg_glass.py`, `scripts/glass_scene.py` |
| Person Colour | Colour correction of the speaker only, the background untouched: gives back the skin warmth a background change washes out, a whiter collar, a little depth; never lighter skin (owner, 2026-12-29: "Also colour correction of the person"). Run it after `bg_camera.py`, before the plan; `--still 2` shows it first | `scripts/person_color.py` |

## Sound

Sound effect names: **boom** (a dramatic opening hit on the first frame, 2026-11-30), **thud** (slam), **riser**, **whoosh**, **swish** (white dip), **pop** (card), **tick** (pill),
**glass** (end-card logo). More of the kit (2026-12-04): **tap**, **type**, **notify**, **scroll** (phone and UI);
**fact**, **myth**, **stamp**, **count** (verdicts and numbers); **shutter** (freeze frame, before-and-after);
**drop**, **sparkle** (liquid glass, shine); **fizz**, **rattle**, **lid** (the product); **reverse**, **impact**,
**heartbeat** (big moments). For the R25 tools (2026-12-10): **split** (a Split Stack opens; `"v": 1` closes),
**check** (a check mark), **clock** (a countdown's last seconds), **timeup** (00:00). R26 (2026-12-10): a Focus Pull
takes a soft **whoosh** 0.2 s before the cut, a Triple Stack a **split**. R30 Glass UI (2026-12-11): **glitch** (a
Glitch Cut's digital stutter) and **island** (a pill grows out of a drop; a run steps up). Run with `sfx.py`.


Voice effect names (decision 36, 2026-12-19, `scripts/voicefx.py`, components.md §4 O): **Reverb Throw**, **Echo
Throw**, **Reverse Swell**, **Radio Hook**, **Hall Throw** (last word), **Beat Echo** (into a whip), **Stutter** (after
a Glitch Cut), **Phone Voice** (a chat or DM line), **Megaphone** (an announcement said aloud), **Muffle Open** (a Focus
Pull), **Tape Stop** (a myth's last word), **Power Double** (a headline), **Close Mic** (a question, the CTA), **Thought
Voice** (an inner thought). `voicefx.py plan edit.json` picks them per scene; asked as C in the voice question.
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
| iPhone kit | The reel for Premiere on iPhone: the reel without captions, voice, music and SFX as separate files, a see-through test card, the captions as SRT and the caption font (`timeline.py export --to iphone`, 2026-12-15) |
| Export to Premiere | The reel as an Adobe Premiere Pro project: every layer on its own track (glass cards and captions with alpha), voice, music and SFX stems, markers, captions as SRT and the house grade as a LUT (`timeline.py export --to premiere`, 2026-12-14) |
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
| Publishing Pack | The post-text draft after every reel (`pack.py draft`, then `pack.py build`); the carousel (2160x2700, `--carousel`) and YouTube thumbnail (3840x2160, `--thumbnail`) only when the owner asks (2026-12-13) |
| Product Frame Escape | The house product image (2026-12-04): the real product breaking out of a white-rimmed ink card, the name huge and red behind the lid, a centre blur behind the ingredients line, the logo and contact plate (`product_frame.py make`, decision 21) |
| Product Posts | Eight Instagram posts that adapt to any product (2026-12-24): Pill, Colour room, Side panel, Big question, Sideways number, Spotlight, Leaning pack, Rings; glass cards, English only | `python3 scripts/product_post.py new photo.jpg --work work`, then `make work/product.json` (`reference/product-images.md`) |
| Reference Study | A reference reel studied frame by frame (captions, transitions, movement, sound), saved as an R-number in the reference library (`reference/style-references.md`, R1–R31) |
| Deep Research | Reference reels checked against the web and published research: what is proven, what is folklore (the `deep-research` skill) |
| Pressure Word | The voice leans in on one word: about 3 dB louder, fuller and clearer, no echo (owner, 2026-12-29: "pressure words"). `voicefx.py --press 29.45-29.84` |
| Film Look | A quiet cinema finish over the whole reel (owner, 2026-12-29: "make it cinematic with final rendering"): soft contrast, cool shadows, a touch of warmth in the lights, darker corners, a hair of still grain. Skin, turban, clothes and the graphics' own colours are held, whites stay white; no black bars, no glow | `scripts/film_look.py in.png out.png` for a still; in a reel `"film": 1` in energy.json (tempo.py), 0.5 = half |
| Giant Question Mark | A huge outlined "?" behind the head with two outline copies turning in depth (owner, 2026-12-29) | `camera-captions.html?case=asis` with `"behind"`; per group `outline`, `opacity`, `turn`, `bleed`; `"cut": true` in the data ends it on a hard cut |
| Powder Shaker | Paper-cut b-roll: the scoop pours protein powder into a shaker beside the tub, with the spoken question above (owner, 2026-12-29) | `paper-cut.html?scene=powder` |
| Neon Synth | Dark synth pads, a pulsing bass, a glassy arpeggio, a half-time beat with a deep sub; a silence and a hit on each big word. Made to go with the blue and pink glass room (owner, 2026-12-29: music that "suits the overall theme"). `score.py --mood neon`, `"music": {"mood": "neon", "under": 14}`, `tempo.py --mood neon --bpm 120`. For the protein reel the owner heard neon, cinematic and energy and took the cinematic one (`drama`) |
| Acoustic Music | Fingerpicked guitar, soft strums, light cajon, made in code (owner, 2026-12-29). `score.py --mood acoustic`, or `"music": {"mood": "acoustic", "under": 16}`; `acoustic-drama` = a driving minor-key guitar with low strings and big drums (`tempo.py --mood acoustic-drama --bpm 120`). Not the owner's taste for reels (2026-12-29: "Don't use acoustic background music"): only on request |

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

## Depth Paper (2027-01-01, an option per video)

Paper-cut characters with a little 3D depth (owner: "Little feel of 3d", "For extra depth", "Not the whole 3d model"). Each
flat SVG piece becomes real cut paper in the same place on screen: thickness, soft cut edge, fibre, and a true shadow on the
piece under it. `scripts/paper3d_extract.cjs` writes the outlines, `scripts/paper3d.py` renders them (free `bpy`, set-up in its
header). Text stays in the page, on top. 5-25 s a still at 1080; for video render at 12 fps, as the Paper Cut kit does.
Full 3D models looked good but took 80-100 s a still: not used. Change the face with the line (worried, sleepy), not only smiles.

## Paper Cut kit (2026-12-12, an option per video)

On the owner's ask for the protein-label reel ("Use graphics animation if suitable / Paper cutouts"): full-screen
explainer cutaways made of cut paper, in `templates/paper-cut.html?scene=NAME`. Torn-edge pieces with fibre grain on a
warm sheet (#F7F2E8), brand papers only (white, cream, ink, Logo Red, deep red, rose, ice, slate), stopped down to
12 fps with a small re-placement wobble per step, like hand-moved stop motion. Paper pieces carry a soft paper shadow:
that sets aside "no drop shadows" for paper only; glass keeps none. The rule for a reel: **glass over the speaker,
paper for full-screen cutaways** (b-roll track, `"room": "stage"`). In the Glass UI style the paper pieces stand in the
speaker's blurred room instead (`bg=room`, added by `timeline.py`; owner, 2026-12-13: "use glass ui like background for
papercut animations"). Common: `bg=paper|ink|rose|room`, `kicker`, `fps`, `dur`.
On a dark sheet (`bg=ink`) or the room, the ink paper pieces drawn straight on the sheet lift a step so they don't
vanish (2026-12-21): the scale body turns slate with an ice plate, the tag pin slate, the second scissor blade ice.

| Name | Scene | What it is | Main parameters |
|---|---|---|---|
| Tub Flip | `tub` | A paper tub drops in, front label "25 g PROTEIN"; it turns round to the back label (serving rows) and a red "?" stamp lands | `big`, `word`, `rows=Name\|value;…`, `flip` (s), `tag_front`, `tag_back`, `kind` (the small line on the front, "WHEY PROTEIN"; set it for any other product) |
| Scoop & Scale | `scale` | A red scoop pours into a bowl on a kitchen scale, the display counts to the grams, a red tag pins on | `grams`, `fill_at`, `fill_dur`, `tag`, `tag_at`, `note` |
| Chain Cut | `chain` | A bead chain (amino acids) is snipped by paper scissors into short pieces that spring apart, a red tag ("Pre-digested") | `title`, `beads`, `tag`, `snip_at` |
| Paper Cut Plate | `plate` | *(2026-12-25)* A thali with two bars, one full and one short; paper foods land and fill the short one | `a`, `b`, `bar_at`, `bar_gap`, `foods`, `fix_at` |
| Paper Cut Pinni Box | `pinni` | *(2026-12-25)* Sweets drop into a box one by one, their ingredients on tags; `one=1` = a single one, then the lid shuts | `n`, `every`, `label`, `one`, `tag`, `lid_at` |
| Paper Cut Rajai | `rajai` | *(2026-12-25)* The quilt wins and the workout topples over | `win`, `lose`, `fall_at`, `tag_at` |
| Paper Cut Phone Away | `phone` | *(2026-12-25)* The phone slides aside under a night sky | `tag`, `tag_at`, `move_at` |
| Paper Cut Paani | `paani` | *(2026-12-26)* A red jug fills a glass; the tag lands on the word | `tag`, `tag_at`, `fill_at`, `fill_dur` |
| Protein Board | `board` | *(2026-12-29)* One food at a time lands (paneer, daal, eggs, a tub and scoop drawn in paper), its protein counts up on the spoken number, and its bar joins a board that stays from beat to beat, all on one scale | `rows=paneer\|Paneer 100 g\|18;…`, `now` (0 = the whole board), `at` (-1 = already there), `extra`, `extra_at`, `title`, `about=~`, `source` |
| Paper Cut Raat Scroll | `scroll` | *(2026-12-26)* A thumb flicks reel after reel under the moon, then the sun comes up (use `"room_tone": "dark"`) | `every`, `sun_at` |
| Cardboard Checklist | `checklist` | *(2027-01-02, owner: "Cardboard style", for the Tick List of "Asli ya Nakli?")* An overlay below the chest, not a cutaway: a kraft board with its flutes showing, a 7 px cut edge and a torn strip of liner, the title on masking tape, up to 5 rows; a blue marker tick lands in each box as it is said. It slides in from the left and out to the right, so it never crosses the captions or the y 1500 floor. The sheet is off unless `bg=` is given. Rows 37-38 px drawn | `items` (`a;b;c`, `icon\|words` read too), `title`, `at`, `times`, `out`, `y` (1058, the board's top), `w` (640), `size`, `tick` (`blue`, `red` or a colour) |

## Pro editor pack (R31, 2026-12-17, options per video)

Measured on the owner's four R31 reels and rebuilt exactly (`reference/style-references.md`, R31). The UI pieces take
the reference look by default and any house theme with `?theme=` (`house`, `glass-ui`, `red`, `ink`, `sky`) or
`?accent=#hex`; render them with `render.cjs --ss 2 --blur 4` (decision 30). Each is offered with a still or a sample
and used on the owner's OK (decision 29). In edit.json the footage pieces are effects named `pro-stack`, `pro-bgsplit`,
`pro-bgcard`, `pro-inset`, `pro-circle`, `pro-neon`, `pro-headline`, `pro-sweep` and `pro-xray`, the UI pieces are
overlays `pro-kit.html?scene=…`, and `"accent": "auto"` gives them all one key colour picked from the take (decision 31).

| Name | What it is | Where |
|---|---|---|
| Money Card | A white card, a grey label and a big pink-red value that counts up, a source line under it | `pro-kit.html?scene=counter&label=&to=&unit=&source=` |
| Selection Tags | Teal tags with square green corner handles, as if selected in an editor, flash in one by one | `pro-kit.html?scene=tags&items=A,B` |
| Emoji Chips | Dark glass chips with a 3D emoji; a hand drags each one in, lifted, and sets it down; `&kicker=LIKE` puts a word above, `&cursor=click` swaps the hand for an arrow that double-clicks | `pro-kit.html?scene=chips&items=biceps:24 g protein,…` |
| Question Card | A white question card with an emoji avatar and a reply pill; the answer can type in | `pro-kit.html?scene=question&q=&answer=` |
| Chat Bubbles | A grey and a blue chat bubble with big emoji avatars, curved tails; each bubble slides to its avatar in 3 frames | `pro-kit.html?scene=chat&rows=a\|…;b\|…` |
| Mosaic Tiles | Blue "?" tiles resolve from pixel blocks; each can flip to an answer (emoji and label) | `pro-kit.html?scene=tiles&answers=egg:Eggs,…&flip_at=` |
| Rolling Price Tag | A square blue price label in a grey frame; every digit rolls in its own column with motion blur | `pro-kit.html?scene=price&to=1499` |
| Feature Card | A tall white card: an icon in a turning orbit, a title, a bars or timeline panel, four icon tiles, a footer | `pro-kit.html?scene=feature` |
| Orbit Map | A photo or emoji in the middle of three rings, emoji satellites with label pills turning round it | `pro-kit.html?scene=orbit` |
| Tall Stack | 1-3 tall condensed lines behind the head, each stretched to the same width, a kicker above; lands hot (ice-cyan cooling to white) in the reference theme, `--enter rise` for the line-by-line rise, `--pull 1` for the focus pull before it; the echo: `--lines "PROTEIN\|PROTEIN"`. With little headroom (the head top above y 500), a whole stack behind the head loses its middle letters to the head: `--front 2 --top 0.161 --bottom 0.2355 --width 0.62` keeps line 1 above the head with only its foot tucked behind it and brings line 2 in front, under the chin (`--front-top`, `--front-h`; edit.json `"front"`, `"top"`, `"bottom"`, `"width"`; 2026-12-19, owner: "Behind the head just above the head", "check tall stack positions too"). `--blend auto` (edit.json `"blend": "auto"`) puts the lines behind the head, kicker included, in the Blend Behind scheme: a blend mode on the real wall, auto picking the mode that lifts them most (the person left out), and no room dim; the front line keeps its colour (2026-12-19, owner: "Use talk stack behind the word also in blend"; the pre-workout reel's KAJU YA took white Overlay, ΔE 36, matching its four Blend Behind words) | `fx_pro.py stack --matte [--blend auto]` |
| Split Background | The room behind the speaker splits into two plates along a slanted white line, a label on each; `--icons` pops an emoji or picture in under each label (0.17 of the width, kept clear of the head: an icon that would touch the turban slides out to the plate's edge); `--label-y 0.155` sets the labels' top (R31's 0.07 = y 134 sits under Instagram's top bar; 0.13 or lower clears it; edit.json `"label_y"`, 2026-12-19); `--label-at "0.12,2.61"` lands each label on its spoken word (edit.json `"label_at"`, with `"beats": [2.61]` so the planner counts the second moment; 2026-12-19) | `fx_pro.py bgsplit --labels "YES\|NO" --icons "samosa\|cup-straw"` |
| Card Behind | The room blurs and dims; a b-roll plays in a rounded card behind the head | `fx_pro.py bgcard --clip` |
| Viewfinder Inset | Corner brackets open and a b-roll inset focuses in while the speaker talks; `--behind` keeps the head in front | `fx_pro.py inset --clip --place top\|chest` |
| Shrink to Circle | The frame closes to a circle on the theme canvas with chips round it | `fx_pro.py circle --tags "A\|B\|C"` |
| Neon Echo Pass | The phrase lands in white condensed caps on a whip (2 frames), then echoes as a big cyan neon outline in a serif, wider than the frame (2 frames), before the caption | `fx_pro.py neon --text` |
| Decode Headline | On a full-frame cutaway the spoken line types in at the top through scrambled letters | `fx_pro.py headline --text --key` |
| Pixel Sweep | A band of pixel blocks crosses the frame in 0.55 s and carries the next shot in | `fx_pro.py sweep --at T` |
| X-ray Flash | 1 pixel frame, 3 inverted high-key frames and a white frame, then the cut | `fx_pro.py xray --at T` |

## Blend modes kit (R32, 2026-12-18, options per video)

From the owner's "blend modes" reference reel (measured in `style-references.md`, R32). Footage blends run in
`scripts/blend.py` (all in RGB); the UI pieces are in `templates/blend-kit.html` (`?theme=house|glass-ui|reference`).
Each is offered per video with a still and applied only on the owner's OK (decision 29). Sizes follow our own frame
rules, not the reference's (owner, 2026-12-18: "We can fix the size accordingly our requirements").

| Name | What it is | Command |
|---|---|---|
| Difference Words | One big lowercase word at a time in Inter Display Bold (owner's pick, 2026-12-18), letters touching, in Difference: white over a dark sweater turns light, over a light wall turns dark (the reference's hook, about 0.3 s a word) | `blend.py words take.mp4 take.words.json --modes 0:difference --to 4.8` |
| Normal Words | The same one-word captions in plain white; the reference switches Difference to Normal at 4.8 s, so the change itself is a beat | `--modes 0:difference,4.8:normal` |
| Overlay Words | The word takes the light and texture of what is behind it, so it looks part of the room | `--modes 0:overlay` |
| Blend Behind | Any of the word blends with the person in front (Word Behind + blend). In a reel: the spoken words one at a time, just above the head with their foot tucked behind it, the person in front; `"mode": "auto"` (default) measures the modes on the real frames and takes the one that lifts the word most off the wall (Difference on dark or light walls, Overlay on mid-tone ones; owner, 2026-12-19: "Also use blend behind", "Use flexible setting"); `"only": "1"` holds one word over the phrase ("Use proprietary"), `"key"` puts words in the accent. First used on "proprietary blend" in the pre-workout reel: "proprietary" alone, held over the phrase, in white Overlay on the tan wall (the owner's pick, 2026-12-19: "Use white overlay"; white Overlay ΔE 42 against Difference's 32, red Overlay 82 was offered). It can carry every word behind the head in a reel (owner, 2026-12-19: "Use blend behind (each word behind the head) with same blend behind colour scheme"): the pre-workout reel's LABEL, HAMESHA and PRE-WORKOUT left the 3D Camera Captions' back layer and joined "proprietary" as Blend Behind, lowercase Inter Display at one size (176 px there), each auto-picking white Overlay (ΔE 42); the 3D words in front stay in the camera captions. timeline.py renders all the reel's windows in one pass (`blend.py behind --spec`) and doesn't flag it as an effect used more than once | `--behind matte.mp4`; in a reel `"effect": "blend-behind"` (`blend.py behind`) |
| Screen Key | Drops a black background: light leaks, sparks, smoke, a dark UI card, a black-background graphic | `blend.py key take.mp4 leak.png --mode screen --x --y --w --at --dur --fade` |
| Multiply Key | Drops a white background: a scanned label, a handwritten note, a printed report, a white-paper graphic; best over light surfaces | `blend.py key broll.mp4 note.png --mode multiply` |
| Surface Words | Words lie in perspective on a floor, a table, a wall or a phone screen, one after another, in Overlay; `--matte` keeps the person in front | `blend.py surface broll.mp4 --quad "x,y x,y x,y x,y" --words a,b,c --times 0,0.3,0.6` |
| Mode Switch | A segmented pill ("Without \| With", "Myth \| Fact", "Raw \| Clean"); the selection jumps (reference) or slides in 0.16 s (house) on the spoken word, with a small press | `blend-kit.html?scene=switch&left=Without&right=With&at=` |
| Blur Fly-in | The pill flies up from the lower left in 0.42 s with motion blur (the reference's cut into the b-roll) | `blend-kit.html?scene=switch&in=fly`, rendered with `--blur 4` |
| Stacked Title | Two lowercase lines, letters touching, line 2 overlapping line 1 with a horizontal gradient; line 1 fades in, line 2 0.25 s later | `blend-kit.html?scene=title&l1=&l2=&x=&y=&size=` |
| Pixel Build | A card builds in from pixel blocks that refine to sharp in 0.4 s | `blend.py pixelin card.mov --out card_px.mov` |
| Doc Scroll + Word Chips | A page (a study, a label scan, a guide) scrolls up on an ink dot grid while each spoken word appears on a chip in the middle | `blend-kit.html?scene=doc&img=&words=&times=` |
| Comment CTA | A white dotted page: the words before it land big and red one at a time, "Comment" types in letter by letter, the keyword writes on in a marker face | `blend-kit.html?scene=comment&pre=if,you&key=PROTEIN&at=` |

## R34 Canvas Story kit (2026-12-22; an option per video)

One page, `templates/canvas-kit.html?data={...}` (the format is at the top of the file), used as a full-screen `"broll"`
entry, or as an `"overlays"` entry with `"stack": true, "glass": "none"` when a card on screen must stay under it.
Drop the words it says from the caption words file.

| Say | You get | Item |
|---|---|---|
| Canvas Story | Ideas on one big light canvas, a camera travelling from one to the next on the voice | the page |
| Word Rise | Each word rises out of a blur on its spoken time; small line, big key word (red problem, blue answer) | `words` |
| Object Drop | One real 3D object grows in with a soft shadow and floats | `img` |
| Select Box | A dashed box draws round a term, the letters filling in | `box` |
| Orbit Words | A ring draws, words sit on it one by one | `ring` |
| Branch Lines | Dashed lines draw from one idea to the next ones | `branch` |
| Pinned Note | A glass note swings from a red pin, its rows ticking in | `note` |
| Ribbon Road | A thick S-curve the camera follows down | `ribbon` |
| Ghost Word | A huge soft word slides behind | `ghost` |
| Glow Scene | The same words on black, for the warning: flat, no glow (owner, 2026-12-22: "Turn off the glow"; house rule 3). `"glow": true` brings the glow back, only when the owner asks | `"bg": [[0, "ink"]]` |
| Press Button | A stacked button, a cursor comes in and presses it | `cta` |

Canvas Story extras (2026-12-22): a note row can carry a value (`["Caffeine", 1.0, "200 mg"]`) with `"sub"` ("Per scoop (18 g)"),
`"row"` (its size) and `"source"` (bare, under the note); lines wider than 920 px shrink to fit. Comment Pill: `&key_color=red`
puts the lead's key word in the card red instead of sand.

### R35 and R36 Canvas Story pieces (2026-12-22; offered per video, item formats at the top of the template)

| Say | You get | Item |
|---|---|---|
| Clock Hand | A big dial whose hand ticks to the next word as it is spoken (R35) | `dial` |
| People Row | A row of people, some of them lit (R35) | `people` |
| Focus Frame | Camera brackets close on a word and it sharpens (R35) | `frame` |
| Timer Ring | A ring fills while its number counts up; needs a unit and a source (R35) | `timer` |
| Hexagon Callouts | Icon hexagons with a line to their label (R35) | `hex` |
| Sliding Pills | Pills come in from both sides in turn (R35) | `pills` |
| Drawn Loop | A hand-drawn loop round the answer (R35) | `loop` |
| Halo | A soft light behind an item (R35) | `halo` |
| Stacked Words | Thin, heavy and italic lines tucked together, each letter dropping up out of a blur, a line in a red box (R36) | `lockup` |
| Silver Number | #1, #2 in silver with a thin curve across the screen, for a list (R36) | `chapter` |
| Dashed Pointer | A dashed arc from a word to the thing it names (R36) | `pointer` |
| Label Spotlight | A white back label: one row sharp in a dashed box, the rest soft; its text shrinks to fit (R36) | `sheet` |
| Photo Breakout | A cut-out in one colour, head and shoulders out of the top of a white frame (R36) | `breakout` |
| Red Panel | A red panel opens upward from a line (R36) | `panel` |
| Oval Close | An oval of black closes on the frame at the end (R36) | `"iris": [t, 0.5]` |

### R37 to R39 pieces and the UI-motion check (2026-12-22; offered per video, item formats at the top of the template)

| Say | You get | Item |
|---|---|---|
| Number Steps | Number tiles slide in from the left, their lines type on (R37) | `steps` |
| Idea Chain | Icon and word, a dotted arrow, the next icon and word (R37) | `flow` |
| Light Box | A box with a light running round its edge; `"shape": "hex"` draws a hexagon (R37, R38) | `trace` |
| Tall Word Object | A tall narrow word standing behind an object (R37) | `tower` |
| Speaker Card | The speaker shrinks to a card, a big word stands behind it, pictures fan out (R38) | effect `pro-cardstage`: `"text"`, `"fan"`, `"wall"`, `"color"` |
| Gauge Needle | A half dial, its needle swings and settles (R38) | `gauge` |
| Punched Ticket | A ticket with a big word, a small line and an icon (R38) | `ticket` |
| Tile Fill | A grid of tiles fills, some turn red (R38) | `tiles` |
| Strike Out | A big word is struck through and greys (R38) | `strike` |
| Merging Circles | Two circles slide together into one (R38) | `merge` |
| Hourglass | Sand runs while the line is spoken (R38) | `glass` |
| Same Wall and Eye | A wall of the same card, an eye scans it, one stands out (R38) | `wall` |
| Icon Hub | Chips pop up round a centre, a line runs from each, then on to the result (R39) | `hub` |
| Dotted Wire | A dotted curve draws from one card to the next (R39) | `wire` |
| 3D Scroll Screen | A thick 3D page turns in, scrolls and zooms to a spot (R39) | `screen` |
| Cross and Tick List | Crosses for the wrong ways, ticks for the right ones (R39) | `checks` |
| Bar Card | A small UI card on a stack, its bar fills (R39) | `meter` |
| Crack | An object lands and cracks into pieces (R39) | `shatter` |
| Tap Flood | A pointer taps and a colour circle floods the screen | `tap` |
| Self-Building Page | A label draws its own lines, fills in, one row lights up | `build` |
| Three Into One | Dashed boxes funnel into one answer | `join` |
| Rolling Seal | A round seal rolls across and leaves a banner | `seal` |
| Icon Flip | Tiles flip to a tick as the pointer taps them | `coins` |
| Stair Words, Track Words, Zoom Words, Floor Words | Words climb into the line; wide letters close up; land from huge; stand up from the ground | `words` with `"enter": "stair"`, `"track"`, `"zoom"`, `"floor"` |
| Light Sweep | One glint across words or a picture | `"shine": t` on `words` or `img` |
| Floating Copies, 3D Turn-in | Soft copies float round an object; it turns in like a real thing | `img` with `"copies": 2`, `"turn3d": 70` |
| Hollow Word | Big outline letters behind the scene | `ghost` with `"outline": true` |
| Director's picks | A world and a piece per line for this reel, different from the last one | `director.py picks edit.json` |

## Blurred Room (2026-12-24; since 2026-12-29 behind b-roll only by default)

| Say | You get | Item |
|---|---|---|
| Blurred Room | The room behind the speaker goes soft while a UI card is up; b-roll graphics sit on the same room, blurred, without the speaker | automatic behind b-roll; behind cards with `"room_blur": true`; `false` turns it off, a number sets the blur (20) |

## R40 to R42 Flow Kit (2026-12-24; an option per video)

One page, `templates/flow-kit.html?scene=...` (options at the top of the file: `*red`, `^blue`, `|` new line, `;` between items,
`~` a space inside a marked phrase), used as a full-screen `"broll"` entry; it brings its own sounds. The font is the reel's own
(owner: "Typography fonts remains same as previous ones").

| Say | You get | Item |
|---|---|---|
| Giant Word Pass | A phrase of 2-4 words so big it runs off the frame, then shrinks to fit and hands over to one key word | `flow-kit.html?scene=giant` |
| Tile Fan | One 3D icon tile, then up to 6 topic cards fan out from behind it | `flow-kit.html?scene=fan` |
| Small Print Zoom | Your label photo; the camera dives into the small print and a frame marks the line | `flow-kit.html?scene=read` |
| Panel Stack | Glass panels land one over the other on their spoken words, on a dark red room | `flow-kit.html?scene=panels` (qa.py warns "near-black" on it: by design) |
| Word Depth Field | The key word sharp in the middle, the same word near and far around it, out of focus | `flow-kit.html?scene=field` |
| Rise from the White Page | A white page, the speaker rises into it, then the room paints in | `"effect": "pro-rise"`, 0.8 s, needs a matte; big words land from its start + 0.8 s |

**Colours follow the wall by themselves** (2026-12-24, owner: "Also double check the colour combinations too"): on a pale wall
(median luminance over 0.72) words behind or above the head change to tones that read at about 4:1 or more. White turns ink
`#1E2530`, red `#DC2211`, blue `#0072B0`, orange `#C94A00`, yellow `#9A6B00`. On a dark room the bright R33 colours stay. Scatter's
front word is the light red `#FC472D` on dark clothes. A colour given by hand is always kept.

## R33 colour type kit (2026-12-20; the default type style for new reels, decision 37)

Measured on the owner's two real-estate reels (`reference/style-references.md`, R33). The `r33` theme is fx_pro.py's
default: red #F91C00 for a problem, blue #01D0FE for the answer, a place or a gain, orange #FE6301 for the topic or the
question, yellow #FDCD01 for money, white for connectors, Outfit in every role (Inter Display with close letters since 2026-12-24) (owner, 2026-12-20: "Use same blue and
red colour scheme for future reels", "Also the orange colour too", "Typography style with same style"). Flexible: any
role takes another colour (`--colors "red=#D30204"`, `"colors"` in edit.json), any house theme (`"theme": "house"`),
any font family (`"font": "inter-display"`), and `"scheme": "house"` in edit.json brings back the whole earlier look.
In edit.json: `pro-colorstack`, `pro-statcard`, `pro-doodle`, `pro-pointer`, `pro-zoomcut`, `pro-streak`.

| Name | What it is | Where |
|---|---|---|
| Colour Stack | The R33 type: lines of mixed size in Inter Display (Outfit before 2026-12-24) (key words Black, filling about 84 % of the width; leads Bold at half that; mid lines ExtraBold; thin tails Light), each tucked into the one above, a key word in its role colour with a soft cloud texture. Default place: just above the head, the lowest line's foot tucked behind it (`"anchor": "eyes"` = R33's own place across the eyes, for a wide shot). Behind the head in **Blend Behind** by default (owner, 2026-12-20: "Use blend behind with them"): auto takes the mode that lifts the words most off the wall while each colour keeps its hue (pre-workout take: blue in Screen, red in Overlay); `"blend": "normal"` = solid. A line marked `:front` comes in front, under the chin. Entries as measured: smear (sideways in 3 frames with a heavy motion blur), rise (4-5 frames up out of a blur), drop, flicker (on-off-on), pop, fade; one sound per line. `"drain": 0.8` adds the Colour Drain. Warns when a word's colour matches the room or clothes beside it. Used as the reel's type style, so it may carry every phrase. *(2026-12-25)* Close letters never touch (0.022 em kept between them), and in Blend Behind a word keeps its colour over a dark shelf or plant on a pale wall. `"overlap": 0.02` keeps two lines apart, `"tuck": 0.05` lifts a word whose tail would hide behind the head | `fx_pro.py colorstack --matte --lines "Ik changa\|pre-workout:blue" --times 0,0.53`; edit.json `{"effect": "pro-colorstack", "lines": ..., "times": ...}` |
| Auto Colours / Glass Colours | Options for the Colour Stack (owner, 2026-12-22). `"colors": "auto"` (on one effect, or once at the top of edit.json) reads the take's own colours and moves the red, blue and orange a little so they stand clear of the wall, clothes, turban and skin; one red and one blue all through the reel, red stays a red, red and blue 14 % lighter (`fx_pro.py palette take.mp4` prints them). `"finish": "glass"` turns the coloured words into shiny coloured glass: a bevel, a top reflection, one glint; `"finish": "glass2d"` is the flat 2D glass (owner, 2026-12-22: "give glass tyography 2d appearence in glass"): clear, one straight reflection through the word, no outline, no frost, no depth. `"opacity": 0.8, "white_opacity": 1` lets the picture show through the coloured words only. `glass-ui.html?scene=cta&smoke=0.8` puts dark glass behind a comment card over a busy print | `fx_pro.py colorstack --matte --lines "Ik changa\|pre-workout:blue" --times 0,0.53`; edit.json `{"effect": "pro-colorstack", "lines": ..., "times": ...}` |
| Colour Drain | The frame, person included, goes black and white in 0.4 s while the stack's words keep their colour (R33 "investing billion$") | `colorstack --drain SECONDS` |
| Stat Card | A dark rounded card glitches in with an RGB split, its number counts up in 0.75 s, a label beside it, a rule and a small row under it (R33 189K views). Needs `"source"` (rule 9). Above the head, behind it, when every word clears the head; otherwise below the chest | `fx_pro.py statcard --value 200 --unit " mg" --label caffeine --source "EFSA 2015"` |
| Line Doodle | One clean red stroke draws on in 0.47 s and holds: a heart round the head that comes in from the left edge (R33), a circle round the head, an underline, or an arrow. No boil (§5) | `fx_pro.py doodle --shape heart\|circle\|underline\|arrow` |
| Pointer Arrow | A red arrow at the chest edge pops in and bobs toward the speaker (R33 #D70814 / #B80006) | `fx_pro.py pointer --side left\|right\|auto` |
| Zoom Blur Cut | A radial zoom blur: 3 frames rush in before the cut, the next shot settles in 4 (R33's exit from the neon icon). A camera zoom: offered per video, never a default (§5) | `fx_pro.py zoomcut --at T` |
| Streak Whip | A sideways whip with a blue light band across the chest, 4 frames each side of the cut (R33 b 11.7 s) | `fx_pro.py streak --at T` |
| R33 captions | One word at a time on hard cuts, white Inter Display Bold (Outfit before 2026-12-24) with a soft shadow, at the chest, 1.6x size, at least 0.5 s each; words a Colour Stack shows are handed over to it: the caption default under `"scheme": "r33"` (`"captions"` keys still override: `max_words`, `prefer`, `size`, `type_on`, `style`) | `timeline.py` (captions.py `--max-words 1 --prefer chest --no-type-on --size 1.6`) |

## Posters (R31 design images, 2026-12-17; stills, made and shown straight away)

| Name | What it is | Where |
|---|---|---|
| Sport Poster | A gym poster: the trust header with the original logo, a heavy italic title (black, then red), a slanted red ribbon, the cut-out person and product, red check rows, the contact strip. One big word = the hero layout (centred, the head in front of its middle letters); a second title line or check rows = the tile layout (title top left, the person lower right) | `poster.html?style=sport&title=&title2=&kicker=&ribbon=A\|B&checks=A\|B&photo=&product=&logo=1&phone=&handle=` |
| Swiss Poster | White page, a thin top rule with a label and dot tags, a huge tight headline (Red Hat Display Black) with `*words*` on a yellow highlighter in italic, the cut-out person at the bottom | `poster.html?style=swiss&layout=left\|center&head=Don't\|*overthink*\|your\|diet.&photo=` |
| Swiss Grid | Twelve short statements in a 3 x 4 grid, each with a small tracked label and highlighted words | `poster.html?style=grid&cards=label::text with *key*;;…` |

Render: `node scripts/render.cjs "templates/poster.html?…" --still 0.05 --size 1080x1350 --ss 2 --keep-ss --flat --out post.png`
(2160x2700; `--size 1080x1920` gives 2160x3840). `--flat` keeps the reference's flat highlighter and red; drop it for a
house theme. Themes: `reference` (the images' own colours: red #D10403, highlighter #FEEC03), `house` (Logo Red, brand
ink, a red highlighter with white words), `ink` (dark canvas). A real poster needs a proper cut-out photo (a studio
shot, arms crossed, as the images); a talking-head frame works with soft sides (`photo_fade`, on by default).

## Not available (they break the Liquid Glass rules)

Zoom-through Cut, Vertigo, Digital Zoom (zoom punches and camera zooms, §5); Doodle Boil (not the Liquid Glass
look); UI Tunnel fly-through (R11) and Dock Zoom (R14) (camera zooms); Neon Glow (R9, R13), Gradient
Smear (R12) and Pixel Sparkles (R10) (off-palette). The owner can change those rules to allow them.

## Films

| Name | What it is | Where |
|---|---|---|
| Winter Wellness | A 48 s premium 3D science reel: five nutrients (vitamin D3, vitamin C, zinc, omega-3, protein), cinematic camera moves, frost-wipe transitions, glass panels, original score, logo end card | `templates/winter-wellness.html` (`?samples=3` for motion blur and depth of field), `scripts/score.py` |
| Original Score | Music made in code at 120 BPM, landing on every scene change: no licence needed | `python3 scripts/score.py music.wav --dur 48 --cuts 5,12,19,26,33,40`; in a reel, `"music": {"mood": "drama"}` (or `"calm"`, `"energy"`) in edit.json mixes it in during the render |

## Gym Gang b-roll kit and Grade Match (2027-01-01, options per video)

**Gym Gang** is the owner's paper cast for short b-roll ("you can also use these charctores for b rolls in future reels"): `jeeta`
(curly hair, hoodie, headphones, phone), `cap`, `side`, `coach`, `dada`, plus jar, barbell, pixel shades, bed, table and a
speech bubble. All male, and no character wears a turban (owner, 2026-12-29 and 31). `scripts/paper_cast.py make <name> out.png`;
mood, mouth and arm are switches; `--depth` adds the Depth Paper thickness.

**Grade Match** (`scripts/paper_grade.py put bg.jpg cutout.png still.jpg --x --feet --h --sink`) sets a cut-out into a picture.
It was tuned on the owner's nine nature pictures ("Double check the colour grading from the images"). It measures the picture, then sets:

| What | From the picture |
|---|---|
| Black and white level | its 2 % and 98 % lightness |
| Tint of lights, shadows and feet | its brightest 8 %, darkest 8 %, and the ground under the feet |
| Exposure | bright ground = lit from the front; nothing bright on the ground = the shaded side, darker to the feet |
| Colour strength | its mean chroma; very strong colours are softened so nothing looks neon |
| Joins | a thin rim on the bright side, a little light wrap, a ground shadow, grass blades in the picture's colours (`--sink .05`; 0 on rock or wood) |

Skin takes half the tint and keeps its hue. The background is never changed. Use only backgrounds that are free for business use
(own photos, Pexels, Mixkit): pictures from Pinterest or with an AI watermark are references for the grading only.

## Glass Icons (2027-01-01, owner: "check these icons style in glass style and also colour combinations")

A bright solid shape behind, frosted glass in front that blurs it, a thin light rim. Our own drawings (`assets/glass-icons.js`), sharp at any
size; the references' shadow and glow are left out (rule 3). An option beside the flat icon tiles, offered per video.

- Use: in any `glass-ui.html` piece with icon tiles write the icon as `g-name` and the colour as a combination: `scene=stack&items=g-tub:redblue:Protein,g-water:blue:Paani`. Elsewhere: `glassIcon(name, combo, size)`.
- Icons: `tub scoop capsule dumbbell water genuine label report winter timing diet question`.
- Combinations: `sunrise` orange + ice blue, `blue` blue + white, `sky` sky + sky glass, `deep` sky + deep blue (these four measured from the references), `redblue` red + ice blue, `bluered` blue + red, `lime` yellow + green, `berry` pink + violet.
- Without a card (2027-01-01, owner: "Use peeking from behind and one big icon"): the two picks below, moving (`scripts/glass_icons.py`). `scene=float&icons=g-tub:redblue,g-water:blue&pos=0.15:0.33,0.88:0.33` floats small ones beside the head. Keep icons and words off the turban and the clip-on mic.

| Say | What it does | edit.json |
|---|---|---|
| Icons from Behind | 1-3 big icons slide out from behind the head (left, right, above), sway and slip back: the hook (needs the matte; 1.5-3 s) | effect `pro-iconpeek`: `"icons": "tub:redblue\|dumbbell:deep"`, `"times": "0.05,0.2"` |
| Icon and Word | One icon pops on the chest, its word slides out beside it: a main point; the word leaves the captions while it shows (1.5-2.5 s) | effect `pro-iconword`: `"icons": "genuine:lime"`, `"text": "Genuine"`, `"times": "0,0.12"`, `"y"` (the middle, a share of the height) |

- Over footage keep to 1-2 rows, so each icon is 110 px or more: smaller, the glass layer is lost.

## Topic Scene and 3D Black and White Scene (2027-01-01, owner: "I want to use newly added styles in reels")

The two depth covers, moving, over the speaker (needs the matte). The room stays sharp and only changes colour; the speaker keeps their own
colour and brightness; 3D props fly in behind the head, beside the words and close to the lens. The scene's words land on the spoken words
and are the caption: captions step aside by themselves with a words.json; with an .srt take those cues out. Once or twice a reel, 2-6 s each:
Topic Scene for the hook or the main question, 3D Black and White for a warning or a this-or-that.

| Say | What it does | edit.json |
|---|---|---|
| Topic Scene | The room goes dark and calm, the first line in white, the question in a colour bar | effect `pro-topicscene`: `"lead"`, `"text"`, `"times": "1.0,1.8"` (seconds after the start: lead, text), `"bar"`: blue, red, orange, green or a hex, `"objects": "scoop|dumbbell"` |
| 3D Black and White Scene | The room goes grey, a dark strip, the key word stamps in as a white-edged sticker, a colour strip under it | effect `pro-bwscene`: `"lead"`, `"text"` (1-2 words; `|` = a second line), `"chip"`, `"times"` (lead, text, chip), `"objects": "capsule|scoop|dumbbell"` |

Objects: `capsule`, `scoop`, `dumbbell` or see-through PNGs of the topic's own products; never a real brand beside "nakli" (the check stops it).

## Step Ladder and Headroom (2027-01-01, options per video)

From the owner's Pinterest reference (a 43 s talk whose five steps stay on screen and light up as they are said).

| Name | What it does | How |
|---|---|---|
| Step Ladder | Numbered steps climb from red to green above the head, all there from the start. The spoken step fills with its colour, done steps get a tick, and a pack beside them fills in one part per step | `glass-ui.html?scene=ladder&title=&items=a;b;c&times=1.2,4.8,…&pack=PROTEIN&parts=seal,fssai,batch,sticker,code` (3-6 steps, `times` = when each is said; `top` 215) |
| Headroom | The whole picture slides down and the clean wall above the head stretches to fill the top, so the ladder has room and nothing is patched. Plain, blurred or vertically ribbed walls only | `scripts/headroom.py take.mp4 out.mp4 --at 12-30 --down 240 --wall 430` before the other tracks |

Keep each step to 3 words, give every step 1.5 s or more, and leave the captions at the chest. The pack is a drawn example, never a real
brand. The five checks help a buyer; they don't prove a product is genuine, so the script must not promise that. The importer sticker is
for imported products only.

## Plant Room (2027-01-01, background option per video)

The background style of the same reference: a dark ribbed wall, one big plant lit from the side, dark corners. The owner asked for it with
our ribbed glass as the wall ("make background wall with same glass background effect that you recently used").

1. Wall: `bg_glass.py wave --colour "#00B8C4" --colour "#1E78FF" --still wall.png` (teal), or `#1E78FF` and `#FF2E7E` (blue to pink);
   a plain ribbed wall from `bg_plant.py wall.png --no-plant` (Blender's python).
2. Plant: `plant_room.py wall.png plant.jpg room.png --flip --dim .55 --blur 9 --x .00 --h .82 --bottom 1.06 --bright .62 --px .02` for a photo on a plain grey or white backdrop, or a whole room
   with our own 3D plant from `bg_plant.py room.png`. **Place** (owner, 2027-01-01: "double check the
   positions of the plants behind me"): at the frame's edge, each leaf smaller than the head, a clear gap to the turban, no leaf pointing at
   the face or showing on the far side of the neck, leaves going behind the shoulder, the brightest light away from the face.
3. Speaker: cut out with `person_cutout.py`; warm key on the plant's side, the far side a little darker. In a reel, a picture of unknown rights
   stays a reference: use a free plant photo, the owner's own, or the 3D plant.

### Leaf Depth: the plant room alive (2027-01-01, option per video)

Owner: "use depth scatter, sometimes leaves visible and sometimes they blur", "background should look real and alive".
**The living glass alone is the default** (owner, 2027-01-01, on the sample: "With leaves it seems artificial"). Leaves only when the owner asks:
`--leaves far` (one dark, blurred plant behind) or `--leaves full`.

`leaf_depth.py person.mov matte.mp4 plant.jpg out.mp4 --leaves full --near near.jpg --focus "0:soft,1.5:sharp,3.6:soft,5.2:sharp"`

- **Depth**: the glass wall, the plant's shadow on it, the plant, the speaker, then a few dark leaves near the camera in two corners.
- **Focus pull**: the plant comes up sharp while the near leaves go soft, then the other way round, 0.7 s each. The speaker stays sharp.
  Pull on a new thought, every 2 s or slower; "soft" while a card or a big word is up, so nothing competes with it.
- **Alive**: light crosses the glass, leaves sway from the stem, the shadow moves with them, fine dust in the light.
- Near leaves stay dark and off the face; drop the top one (`--near` off) when captions or a card need the top of the frame.
- A scrap of the old room at an elbow: `--clean`. One frame first: `--still 2.5`.

**Colours** (owner, 2027-01-01: "colours grade the whole things", "make them flexible according to different attires", "add these colours
combination and colour tones", "for background too"). `--colours auto` (default) reads the turban and the clothes and picks the room
furthest from both; it prints the next best. Or by name:

| Room | `--colours` | Glass | Words on it: main, key, second |
|---|---|---|---|
| Teal Blue | `teal-blue` | #00B8C4 #1E78FF | R33 colours |
| Blue to Pink | `blue-pink` | #1E78FF #FF2E7E | R33 colours; not with rose, pink or wine clothes |
| Night Blue | `night` | #014EEA #175CD8 | #FFFFFF #4FD521 #4290F5; black clothes, with a thin rim of light |
| Ice Blue (light) | `ice` | white to #A0D6FD, #2463EB rising from the bottom | #2463EB #2B8A0E #10214A |
| Steel + Cyan | `steel` | #7F97A6 #04A7ED | #FFFFFF #04A7ED |
| Slate | `slate` | #637A82 #8FA9B2 | #FFFFFF #04A7ED |
| Ember Orange | `ember` | #D9561A #F08A3C | #FFFFFF #FFD9A8; white or dark clothes |
| Warm Gold | `gold` | #D08A2A #EDBF73 | #FFFFFF #EDBF73 |
| Sky + Orange | `sky-orange` | #2580E0 #F35F2D | #FFFFFF #FF8A5C |

Also `teal-violet`, `blue-violet`, `violet-pink`, `amber-red`, `blue-amber`, or two colours of your own.
Grade: `--grade rich` (default), `natural`, `off`: one grade over speaker, leaves and glass; clothes keep their own colour, violet set light is
turned back only where the take has it, and the skin stays as light as the camera saw it (within 1 L on four takes; check it on a new one).
Tested on red + rose, pink + wine, orange + black and crimson + black jacket.

## R44: Burn Change, Step Bar, Plain to Real, Comment and DM (2027-01-01, owner's reel link: "Add these skills")

The owner's standing OK (2027-01-01: "Whenever video demands use it"): put them in the plan whenever the words call for them (a list of
checks or steps, before and after, a join into b-roll, a comment call), no separate question; a still in the plan, and the plan OK stays. Best together: an "Asli ya Nakli?" reel, 30-40 s with at most 5 steps, as b-roll between the speaker's parts.

| Say | What it does | edit.json or page |
|---|---|---|
| Burn Change | At a cut the next shot burns in over the last frame, behind a ragged bright edge that starts at one point (1 s). For joins into or out of b-roll, 1-3 a reel; the old shot stands still while it burns | effect `pro-burn`: `"at": 12.4`, `"start"`, `"end"` (at + dur), `"dur"`, `"x"`, `"y"` (where it starts), `"color"` |
| Step Bar | Thin segments count the steps at the top, the step's name big, one small line. Words only, no glass | overlay `glass-ui.html?scene=stepbar&steps=Seal\|line;-Problem line;...&times=` ("-" = no segment) |
| Plain to Real | A toy tub turns into a complete one, one check at a time, the camera moving to each; finished tub first, then the toy, then the steps | b-roll `tub-steps.html?steps=part\|Title\|line;...&times=&dur=` Parts: `final toy plain seal label fssai batch expiry importer say` |
| Comment and DM | "Comment karo", the word big, a comment bar types it and ticks, a new-message card arrives. Over a blurred b-roll (`blur_at=` on the tub page) | overlay `glass-ui.html?scene=reply&word=LABEL&msg=...` Only when the owner will really send the DM |

- The tub is our own drawing: no brand, "SAMPLE LABEL", numbers as X. Never draw the FSSAI logo or a real-looking licence number.
- Say what to check; no single check proves a product genuine.
- Captions go off by themselves while the tub page is on (a words.json; with an .srt leave those seconds empty).
- The same burn for any canvas page: `assets/burn.js`.

## R45: Camera Frame, Bend Words, Quality Slider, Tick List, Media Picker (2027-01-02, owner's reel link: "Add these skills")

The reel names five skills for editing with Claude; its own files go out by DM only and are not public. What each one does, and ours:

| The reel's skill | Ours |
|---|---|
| Animation (smooth, not jerky) | eased moves with motion blur in every template (`render.cjs --blur 4`) and the four pieces below |
| Media Picker | **new:** `scripts/media_pick.py edit.json --out picks.md --sheet icons.png`: per spoken line our own scene, a free PNG and the shot to film |
| Sound Design | `sfx.py`, `score.py`, `voicefx.py` |
| Taste | `director.py` and `layout_plan.py` in every plan |
| Editable Export | `timeline.py export edit.json --to premiere` |

| Say | What it does | edit.json or page |
|---|---|---|
| Camera Frame | Corner marks, a running time code and a zoom dial that turns with the shot's real zoom. For a hook, 3-6 s, once a reel | overlay `camera-kit.html?scene=finder&zooms=0:1,1.2:1.3&dur=` (the same numbers as the real zoom) |
| Bend Words | Caption words on a curve over the head or across the chest; the key word gets a select box in its role colour | overlay `camera-kit.html?scene=bend&data={"lines":[...],"end":}`; captions off meanwhile |
| Quality Slider | A pointer climbs a scale as the words say it | overlay `camera-kit.html?scene=quality&labels=Kamzor,Theek,Vadhiya&stops=0.2:0,1:1,1.8:2`. Words, never made-up scores |
| Tick List | A glass title and up to 5 rows, each turns to a green tick as it is said | overlay `glass-ui.html?scene=ticklist&items=icon\|words;...&times=`; full size over a blurred b-roll, `size=.66&w=720&y=1075` under the chest (`size=.6&w=720&y=1058` keeps it above y 1500); `"glass_border": 0` on the overlay = the glass without its rim line and edge glow (owner, 2027-01-02) |

- Keep the words off the face and the mic: when the shot zooms, the mic moves too, so check a still at the closest zoom.
- On an orange wall use `color=yellow`; on a pale wall `tone=ink`.
- New: a still first, then the owner's OK (rule 14).

## R46: Named Lights (2027-01-02, owner's reel link: "Just adopt the skills of camera lighting")

Measured on the link (50.9 s, 24 fps, 16:9): 14 lights, 2.0 s each, the same seat and lens; the picture cuts hard.
Only the lighting was adopted (the owner's words); its big numbers and names were not.

| Name | What it does | How |
|---|---|---|
| **Named Lights** | 14 real lights on one product: high key, low key, top, rim, neon, under, silhouette, golden hour, blinds, candlelight, moonlight, passing, red, volumetric | `scripts/bpy.sh light_rig.py cut.png OUT --lights "rim light,red" --w 1080 --h 1920 --spp 48`; what each is for: `reference/studio-lighting.md` |
| **Light Switch** | the same product cuts from light to light on the beat (a click on each cut) | 2-4 rig pictures, hard cuts, 0.5-2 s each; same `--w --h` so nothing moves |
| **Passing Light** | the lamp travels across the product | `--lights "passing light" --at 0` ... `1`, one picture a frame |

Ours differs: 9:16 or 3:4, a real pack instead of an AI person, no film names. Product b-roll only; a still first (decision 29).
