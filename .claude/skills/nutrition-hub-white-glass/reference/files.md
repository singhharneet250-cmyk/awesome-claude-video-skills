*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

## Files

```
SKILL.md                       this guide
reference/*.md                 §1-§7, §9, §10, this list and decisions 16 and 21 in full (the router in SKILL.md)
assets/logo/nutrition-hub-logo.png   ORIGINAL logo (never modify)
assets/brand.css               tokens, components and motion primitives
assets/glass-icons.js         Glass Icons: 12 two-layer glass icons in 8 colour combinations (glassIcon(name, combo, size))
assets/signature.json         the signature set (decision 39, 2027-01-02): the recipe, caps and 10-reel run that timeline.py and director.py read
assets/gradients.js            brand gradients on type, fills and icons, added to every page by render.cjs; ?type=sky = Sky Type (R26)
templates/reel-9x16.html       full branded reel (edit the SCENE object); as an end card ("from": 8.15): ?cta= ?contact= ?note=,
                               ?duration=12.5 holds it longer so a long note (disclaimers) can be read (2026-12-14)
templates/cover-9x16.html      reel cover: a still from the reel + its title in the lockup style (lead + 1-2 big lines);
                               ?pair=sans (the owner's cover default since 2026-12-03): Anton slam + Montserrat tracked line,
                               kept inside the profile grid's 3:4 crop and off the face; ?guides=1 shows the crop;
                               ?front= (cut-out) puts the title behind the head (Word Behind), ?over= adds words in
                               front on the chest (Depth Scatter), ?badge=1 a red "!" at the end. Best quality: rebuild
                               the still from the 4K camera original and render with --size 2160x3840 (lossless PNG)
templates/overlay-callout.html transparent glass callout for footage
templates/hook-slam.html       10 s hook: Bebas slams + Inter lines with a serif accent + pills + logo; ?scheme= colour schemes
templates/chat-takeover.html   chat sequence overlay (R4): ?layout=top (above the head, ?bottom=), full (takeover) or comment (R7); ?pace=0.6 runs every step
                               faster so the chat fits a short spoken line (2026-12-14)
templates/headline-wall.html   R7: real headlines on porcelain cards pop in around the speaker
templates/phone-mockup.html    R7: a porcelain phone swings in beside the head with a real screenshot or photo
templates/ui-world.html        R7: glass UI cards act out a task (prompt, progress, filmstrip, preview)
templates/motion-kit.html      R8–R27 + tested films: the motion-kit beats and overlays by name (?scene=; R25–R26 added tracker, countdown, number, follow, inaction, tracks, logos, event, name; R27 picto, receipt, badge, series), springs, carried red dot
templates/ui-3d.html           8 Liquid Glass 3D UI scenes by name (?scene=): tilt, flip, phone, fold, stack, carousel, bars, prism (§4 P)
templates/camera-captions.html  3D Camera Captions: words standing in space round the speaker, a slow camera move (layer=back or front, data=)
templates/lockup-captions.html  Lockup Captions: a small lead-in line over one big punch word that fills on its word
templates/cover-cutout.html    cut-out covers: quote card, red paper poster, torn blue paper, ribbed glass, icon tiles, tall word, outline word, glass card (scripts/cover_cutout.py prep, make, combos: colour schemes and letter styles)
templates/cover-depth.html     the covers Topic Series and 3D Black and White (cover_any.py styles topic, bw3d): blurred products or 3D props in front of and behind the speaker
scripts/burn.py               Burn Change at a cut over footage (run by fx_pro.py / timeline.py); assets/burn.js = the same for canvas pages
templates/product-stickers.html  the sticker product post, 3:4 (reference/product-images.md, Sticker style)
scripts/falling_post.py       Falling Tubs product post (templates/falling-tubs.html): falling packs, or floating before real ribbed glass ("glass"); each pack graded; three lines, logo and contact
templates/camera-kit.html     Camera Frame, Bend Words, Quality Slider (R45), bare lines and words over footage
scripts/media_pick.py         Media Picker (R45): per spoken line our scene, a free PNG, the shot to film
scripts/light_rig.py          Named Lights (R46): 14 real lights on a product cut-out, ray traced (Blender as a module), graded
templates/tub-steps.html      Plain to Real: the 3D sample tub, one check at a time, with the Step Bar (assets/step-bar.js)
scripts/glass_icons.py        Icons from Behind and Icon and Word: Glass Icons with no card, moving (run by fx_pro.py / timeline.py)
templates/glass-icon.html      one see-through glass icon or word, for glass_icons.py
scripts/depth_scene.py        Topic Scene and 3D Black and White Scene: the two depth covers moving over the speaker in a reel (run by fx_pro.py / timeline.py)
assets/props3d/               our own Blender renders for covers, see-through PNG: capsule, scoop, dumbbell
scripts/cover_any.py           one brief (words, face, colours, letters) in any of the 17 named cover styles, or a product pack in nine 3:4 post styles; checks touching words, grid crop and face
templates/type-list.html       Typed List (R43): a fixed title, a short numbered list typing in under it per spoken group (data=, ?tone=ink, ?role=)
templates/glass-ui.html        Glass UI style (R30, decision 25) by name (?scene=): stack, hook, fill, label, connect, cta, word, float,
                               notify; white words, coloured icon tiles, Island Pop entries. A "+" in a ?param= is written %2B
templates/studio-3d.html       realistic 3D b-roll beats in a PBR studio (three.js, wg3d.js; 2026-12-14): ?scene=scoop (Scoop Drop),
                               cell (Water In); in the Glass UI style it draws the speaker's blurred room inside the scene so
                               the glass and water refract it; words go on top as Glass UI overlays
scripts/paper_cast.py          Gym Gang cast (2027-01-01): see-through PNGs of the five paper characters and the props for b-roll
                               (`make jeeta out.png --mood worried`, `sheet dir`, `--depth PY` = real paper depth)
templates/paper-cast.html, .js the characters' drawing code: jeeta, cap, side, coach, dada (all male, no turbans), jar, barbell …
scripts/paper_grade.py         Grade Match (2027-01-01): a cut-out takes the light, colour and contrast of the picture behind it
scripts/bg_plant.py            Plant Room (2027-01-01): a dark ribbed wall and a 3D plant lit from the side, built in Blender (--no-plant = the wall)
scripts/plant_room.py          Plant Room from a picture: cuts a plant out of a plain backdrop, lights it and sets it before any wall
scripts/leaf_depth.py          Leaf Depth (2027-01-01): a living plant room behind and in front of a cut-out speaker; the focus moves between the leaves
scripts/headroom.py            Headroom (2027-01-01): slides the picture down for a Step Ladder; stretches the clean wall above the head
scripts/paper3d.py             Depth Paper (2027-01-01): flat SVG paper pieces (scripts/paper3d_extract.cjs) → real cut paper with depth and shadows
templates/paper-cut.html       Paper Cut kit (2026-12-12): full-screen cut-paper cutaways at 12 fps (?scene=tub, scale, chain; 2026-12-25: plate, pinni, rajai, phone; 2026-12-26: paani, scroll)
templates/pro-kit.html         Pro editor pack UI (R31, 2026-12-17) by name (?scene=): counter (Money Card), tags (Selection Tags),
                               chips (Emoji Chips), question (Question Card), chat (Chat Bubbles), tiles (Mosaic Tiles), price
                               (Rolling Price Tag), feature (Feature Card), orbit (Orbit Map); the reference look by default,
                               ?theme=house|glass-ui|red|ink|sky or ?accent=#hex for any theme; ?at ?out ?x ?y ?scale ?top ?source;
                               render with --ss 2 --blur 4 (decision 30); window.__sfx carries its sound cues
templates/blend-kit.html       R32 blend-modes UI (2026-12-18) by name (?scene=): switch (Mode Switch: segmented pill, snap or
                               slide on the spoken word, ?in=fly Blur Fly-in, ?ink=1 for light rooms), title (Stacked Title),
                               doc (Doc Scroll + Word Chips, full screen), comment (Comment CTA with the marker keyword);
                               ?theme=house|glass-ui|reference; render with --ss 2 --blur 4
templates/poster.html          R31 posters (2026-12-17), after the owner's eight design images: ?style=sport (trust header with the
                               original logo, heavy italic title in black and red, slanted red ribbon, cut-out person and
                               product, red check rows, contact strip), ?style=swiss (top rule, huge tight headline, *words* on a
                               highlighter, person at the bottom; ?layout=left|center), ?style=grid (12 statements with labels);
                               ?theme=reference|house|ink, ?accent=; 4:5 and 9:16 via render.cjs --size, --ss 2 --keep-ss
assets/emoji/                  Fluent 3D emoji (MIT, LICENSE.txt), 64 WebP files listed in emoji.json, plus our own samosa.webp
                               (drawn 2026-12-17 in the same 3D style, marked "original"); ?emoji names in pro-kit
assets/themes.js               the R31 themes (reference = default, white, house, glass-ui, red, ink, sky): colours, fonts and canvases
assets/fonts/                  Instrument Serif Italic, Bebas Neue, Anton, Montserrat; R31 matched faces Geist, Saira ExtraCondensed,
                               PT Serif Bold Italic (2026-12-17); and for R31 Archivo (variable width), Big
                               Shoulders Display Black, League Gothic, Barlow Condensed Black Italic (SIL OFL 1.1); for R32 Permanent Marker (Apache 2.0,
                               the Comment CTA keyword), with licences and SOURCE.md
templates/molecule-3d.html     realistic 3D molecule (ceramic + frosted glass, studio light, real-camera blur)
templates/product-hero-3d.html real product photo in a 3D studio (shadow, reflection, parallax)
templates/winter-wellness.html 48 s 3D science reel (owner brief 2026-11-26): snow, generic softgels/tablets/powder, bone,
                               muscle, immune cells, citrus + vitamin C, zinc crystal, heart + membrane, BCAAs; frost wipes
assets/wg3d.js                 the 3D studio: PBR materials, light, shadow catcher, camera, builders
assets/molecules/              computed conformers of 17 supplement molecules (+ library.json of verified SMILES)
assets/vendor/three/           three.js r170 (MIT), vendored
assets/vendor/lucide/          Lucide icons 1.48.0 (ISC): window.LUCIDE, 1,854 icons, used by glass-ui.html
assets/looks/                  look skins (render.cjs --css): aura-rose, aura-red (decision 13); glass-ui (every house card, the
                               3D UI and the motion kit under the Glass UI style); glass-ui-room (full-screen beats in the
                               speaker's blurred room; timeline.py adds the room picture). The class mk-onglass marks words
                               that sit over a card but outside it, so the skins reach them
scripts/make_molecule.py       SMILES → verified 3D molecule JSON (needs RDKit)
scripts/render.cjs             HTML → MP4 / ProRes 4444 / VP9-alpha / PNG (Playwright + ffmpeg); --blur motion blur; --font KEY; real-glass passes;
                               --ss 2 supersampling (drawn at 2x, Lanczos back; 2026-12-17), --keep-ss keeps a still at 2x
scripts/captions.py            word timings / SRT → Liquid Glass .ass captions (+ .srt sidecar); --style pill (Black Pills) or paper (Paper Pills);
                               --style glass (Glass UI: typed in as spoken, light red key word, --lead sans|serif|none);
                               --font KEY (another face, sized to look like Inter 62; decision 26)
scripts/fonts.py               the font registry (assets/fonts/fonts.json): lists the faces and measures each one (size, width)
assets/fonts/fonts.json        the faces a video can use, with their libass and CSS names, files and tracking (decision 26)
scripts/caption_tone.py        captions keep their contrast over a cut (2026-12-26): white or ink, words and halo together, on the frame the shot changes; run by render
scripts/tempo.py               a faster, more energetic version of a finished reel (2026-12-26): picture and voice 1.15x at the same pitch, a 128 BPM energy score that hits the cuts and big words, ducked by the voice; about 3 minutes, no scene rendered again
scripts/vfx_pass.py            VFX over a finished reel from energy.json (2026-12-26): zoom blur, glitch, streak and light wipe on the cuts, zooms on the stressed words (punch, hit, push), coloured light behind the speaker on the big words; run by tempo.py --vfx, with an extra layer of sound effects
scripts/film_look.py           Film Look (2026-12-29): the cinema finish over a finished reel ("film": 1 in energy.json) or one still; skin and brand colours held
                               energy.json also takes "punch": [seconds], the music's hits by hand, for reels with 3D Camera Captions (2026-12-29)
                               timeline.py patch --no-export (2026-12-29): patches the lossless picture only, no delivery encode; captions that touch a
                               glass-ui card or a Stat Card go up to {head}, clear of the turban
scripts/stress.py              the stressed words of a finished reel (2026-12-26): the caption pops in 1.4x bigger and in colour on its word; run by tempo.py --vfx when energy.json has "words" ("lift" raises the voice 2.5 dB on them)
scripts/caption_colors.py      reads a video and picks caption colours to match it (used by captions.py --match)
scripts/bottom_blur.py         R6 bottom blur band for footage: progressive blur + dark or light fade (--auto follows the person)
scripts/broll.py               b-roll cutaways over a talking head: on spoken words or set times; cut, white dip, dissolve or Focus Pull (R26); Split Stack (R25), Triple Stack (R26), flicks; "need" entries ask the owner for footage (decision 23)
scripts/slide.py               moves on joins: Whip Slide, Slide Aside and Back, Glitch Cut, Light Wipe (also through "moves" in edit.json)
scripts/private_brand.py       the owner's handle and phone from the private reels repo; leaves them out when the file is not there
scripts/grade.py               the colour desk (R43): scopes, skin tone line, contrast, one colour at a time, a light window, a repeatable look
scripts/ramp.py                speed ramp for b-roll without speech, with motion blur (R43)
scripts/roomtone.py            room tone under the take, made from its own pauses (R43)
scripts/vsample.py             small sampled frames of a video, read once and shared by the caption tools (speed, 2026-12-27)
scripts/sfx.py                 original SFX kit (41 synthesised sounds; R31 added sub, air, pixel, xray, dclick, uiblip, crack, decode) + mixer: cue sheets, b-roll plans, levels under the voice, b-roll J/L-cut sound (R25), -14 LUFS master
scripts/person_color.py        colour correction of the speaker only, through the cut-out (skin warmth, white collar, depth); --strength 1 natural, 1.6 rich
scripts/score.py               original music made in code (no licence): 120 BPM pad, FM pluck arpeggio, bells, sub pulse, swells on cuts;
                               --mood drama: dark cinematic (taiko drums, sixteenth-note ostinato, braams, hits on cuts, a build);
                               --mood energy: bright and driving (four-on-the-floor kick, claps, pumping bass, pluck, risers; 2026-12-12)
scripts/bg_drama.py            Background Drama: the room behind the speaker deeper and richer, the person untouched (medium | strong | max)
scripts/png_kit.py             PNGs from open free sets (2026-12-18): Fluent 3D emoji (MIT), Fluent and Noto colour emoji
                               (MIT / Apache-2.0, sharp at any size), Lucide, Tabler, Phosphor, Material, IconPark and
                               Health icons in a brand gradient; photo cut-outs (BiRefNet) and SVG drawings; search and a
                               choice sheet; a <png>.json licence record beside each; --emoji saves one into assets/emoji;
                               CC-BY sets only with --credit-ok, CC-BY-SA never
scripts/timeline.py verify     the frame-by-frame reel check after every render and patch (2026-12-17); reads the card files
                               from timeline_work/overlays.json, which render and patch write (2026-12-19)
scripts/takes.py               the take picker and pause cut (2026-12-19, decision 35): pick scores every read of every beat
                               (script match, fluency, delivery, picture) and writes takes.md/.json/.jpg; build joins the
                               picks with pauses cut into body.mov + .words.json + .segments.json (--match, --speed)
scripts/light_read.py          how a take was lit: side light (side, colour), key, face level, the glass room that agrees (reference/studio-lighting.md)
scripts/transcribe.py          word timings for captions: IndicWhisper Punjabi (MIT, CTranslate2) with a draft Roman
                               Punjabi spelling per word; --lang hi/en for the regular Whisper (2026-12-17)
scripts/cover_frame.py smiles / editorial [--three] / check   the editorial cover (2026-12-17, decision 32): the
                               smile finder, the cover with its three colour samples, and the cover QA
templates/cover-panel.html    the panel cover (2026-12-26, decision 32): white side, card, word list, stacked headline, cracked colour panel; `cover_frame.py panel`
templates/cover-editorial.html the editorial cover: white studio, Red Hat Display headline, highlight block, Depth Scatter
templates/canvas-kit.html      Canvas Story (R34, 2026-12-22): ideas on one light canvas with a travelling camera: words, img, box,
                               ring, branch, grid, floor, note, ribbon, disc, ghost, cta, and the R35 to R39 pieces; looks paper, light, poster, ink
scripts/room_blur.py           Blurred Room (2026-12-24): video (soft room behind a sharp speaker) and still (the empty blurred room for a page); a hair of grain (under 2 of 255 levels) stops contour lines in the soft room (2026-12-26)
templates/flow-kit.html        Flow Kit (R40 to R42, 2026-12-24): giant, fan, read, panels, field; `rise` in fx_pro.py goes with it
assets/fonts/NHDisplay-*.otf   the house face for the video effects (2026-12-24): Inter Display Bold and Medium, SIL OFL 1.1, each
                               letter's width cut by 0.05 em and renamed, so Python draws the reel's close letters
scripts/rvm_matte.py           the sharper cut-out (RobustVideoMatting, about 0.2 s a frame), a matte video for the steps below
scripts/bg_camera.py           the speaker in a light photo room with a 3D camera push: several --bg with their own --crop and
                               --gain, --rooms per shot, --cuts, --down, --strength, --blur; writes the body and its matte;
                               --alive (a living room) and --correct (a take shot too bright or yellow), 2026-12-25
                               Saved rooms (owner, 2026-12-26: "Also saved the background image for the future reels too"): the
                               private reels repo, Backgrounds/ (photo + backgrounds.json with the settings); first one: "Crate Wall"
scripts/bg_glass.py            real ribbed-glass rooms with living light (2026-12-28): daylight behind the speaker through
                               bg_camera.py --bg glass:daylight, shelf alone as a clip for b-roll; glow, wave and
                               spikes = dark rooms whose light follows the clothes (2026-12-29); plates: private repo, Backgrounds/Real-Glass/
                               reed, hammered and fade = the owner's glass pictures (2027-01-02); `bg_glass.py pack EXR_DIR PLATES_DIR` makes
                               the PNG plates and plates.json from glass_scene.py's renders; NH_GLASS_PLATES = another plates folder
scripts/doctor.py              checks the whole system in one run (tools, Python modules, fonts, logo, doc paths, Blender, the reels repo,
                               disk; --fix installs what is missing, --quick in 2 s) (2027-01-02)
scripts/bpy.sh                 runs every Blender script (glass_scene, light_rig, paper3d, bg_plant) from one venv it sets up once (2027-01-02)
scripts/glass_scene.py         the 3D scenes behind those plates (Blender as a Python module): for a new glass scene
scripts/bg_alive.py            the living room behind --alive (2026-12-25): one wide photo, swaying leaves and lamps, drifting light
                               and dust, a pan along the wall with a warm light sweep where --rooms changes
scripts/preflight.py           the mistakes that once reached the owner, checked in every plan (2026-12-25): repeated caption
                               words, a missing numbered title, an over-bright face; add a check for each new kind of mistake
scripts/fx_pro.py              R31 pro editor pack on footage (2026-12-17): stack (Tall Stack), bgsplit, bgcard, inset (Viewfinder
                               Inset, --behind), circle, neon, headline (Decode Headline), sweep (Pixel Sweep), xray (X-ray Flash);
                               --theme, --accent, --font; writes <out>.sfx.json for sfx.py --cues
                               R33 colour type (2026-12-20, the r33 theme is the default): colorstack (Colour Stack, Blend
                               Behind by default, --drain for the Colour Drain), statcard (Stat Card, --source), doodle (Line
                               Doodle), pointer (Pointer Arrow), zoomcut (Zoom Blur Cut), streak (Streak Whip)
                               fx_pro.py palette take.mp4 --swatch pick.png: the auto key colour for a take (decision 31)
scripts/blend.py               R32 blend modes on footage (2026-12-18), all blends in RGB: words (one word at a time, big, from a
                               words.json, in Difference/Overlay/Normal that can change mid-reel, --behind matte for the person
                               in front), key (Screen drops a black background, Multiply a white one; --x --y --w --at --dur
                               --fade), surface (words lying in perspective on a floor, table, wall or screen, --quad, --matte),
                               pixelin (a card .mov or .png builds in from pixel blocks in 0.4 s), behind (Blend Behind as a
                               timeline step, "effect": "blend-behind": words just above the head, foot tucked, the person in
                               front, --mode auto picks the blend from the wall; only the window's frames touched; --spec runs
                               every window in one pass at one size, as timeline.py does for a reel; 2026-12-19)
scripts/fx.py                  person-aware effects: orbit (spheres or word chips around the head) and frame escape, plus the pack below;
                               --seq "WORD@t|WORD@t" swaps the word behind the head (Behind Sequence, escape and behind)
                               --frame down (2026-12-10): the speaker scales down over a clean plate of the room
                               (clean_plate: median of the uncovered room, gaps washed in) so big numbers and words have room
                               --font bebas|anton|serif|serif-italic and --reveal type (Typed Word Behind) on the big word (2026-12-10)
scripts/fx_pack.py             R7 pack for fx.py: sticky text, before + after wipe, pull-back reveal, depth scatter, green screen,
                               Photo Frames (frames --images a,b,c --layout grid|strip: photo cards or a film strip behind the speaker)
                               R27 (2026-12-10): Sticker Outline (outline --color white|red|sky) and Text Inside Body
                               (textbody --text "..." --word KEY: the silhouette filled with the spoken words)
                               R28/R29 (2026-12-10): Colour Pop (colorpop --tone bw|highkey), Spotlight Beam (spotlight),
                               Ribbon Behind (ribbon --shape ribbon|band), Silhouette Flash (silhouette), Dust Out (dust),
                               Big Number Behind (bignum --word --text --source [--stroke] [--font serif] [--color ink]), Icon Pop (iconpop --words --icons),
                               Words Across (across --words), Side Panel (panel --text "small|BIG;small|BIG");
                               Glass Type (--glass clear|red: the big type, ribbon or beam in Liquid Glass, glass_layer);
                               --opacity 0.2-1 (default 0.7, TYPE_OPACITY), --scheme white|house (default white: white words
                               and beam, red numbers, key words and ribbons, fx.SCHEMES) and --red blush|light|bright|deep|wine
                               (default: the recommended shade for the room, fx.room_red; fx.RED_SHADES)
scripts/person_matte.py        person mattes for fx.py: head shape from the face track, plain-wall key, or a matte video
scripts/motion_track.py        head (full frame rate) and hand tracking, gesture / hands-up / head-move moments, --preview
scripts/timeline.py            one edit.json timeline for the whole edit: check (rules + drawing), edit (drag-and-trim page), render (every step,
                               the music mixed in, then qa.py), music (the music and delivery again), export (.otio for DaVinci Resolve;
                               --to premiere: the Premiere Pro project folder, premiere.py)
scripts/premiere.py            Adobe Premiere Pro export (2026-12-14): Final Cut 7 XML, media with alpha layers, voice/music/SFX stems,
                               markers, captions .srt, the house grade as a .cube LUT, READ ME (timeline.py export --to premiere);
                               phone_kit(): the kit for Premiere on iPhone, which can't open the XML: the reel without
                               captions, AAC stems, a see-through test card, .srt, fonts (timeline.py export --to iphone)
                               (bottom_blur.py --layer: the band alone with alpha; sfx.py --stem: the sounds alone)
                               plan (2026-12-05): check + beats + direct + looks (+ --stills) in one go, writes edit.plan.md
scripts/cover_frame.py         the reel cover at 4K: find the camera-original frame, rebuild it with the reel's look, render, crop the 4:5 slide 1
scripts/pack.py                the publishing pack: draft pack.json from the edit, then the text (carousel and thumbnail only when asked: --carousel, --thumbnail)
scripts/product_frame.py       the product image (decision 21): cut the product out, the frame-escape card with the centre blur, the logo plate, the 4:5 post
scripts/product_post.py        eight Instagram product posts that adapt to the product (2026-12-24): cut-out, label colours, glass cards, self-check; uses templates/product-post.html
templates/timeline-editor.html the drag-and-trim timeline page timeline.py edit fills in (style locked; live rule checks; copy edit.json)
scripts/person_track.py        finds where the person is (face track) for auto caption placement and the blur band
scripts/layout_plan.py         picks the vacant slot around the person for each caption and when the blur band is needed
scripts/qa.py                  automated delivery QA (specs, loudness, logo hash, hues, frozen stretches, contact sheet);
                               --accent '#RRGGBB' allows the reel's own key colour (2026-12-19)
scripts/glass.py               real glass over footage: refraction, dispersion, frost, porcelain tint, rim light under each panel
scripts/screen_insert.py       put a beat on a real screen in footage (auto-detect, --corners, --track, glare and glow)
scripts/person_cutout.py       remove the background: MODNet every frame + BiRefNet-lite keyframe guide; stage, ink studio, blur, white, picture or clip; edge clean-up
scripts/voice.py               clear, natural voice: measured mud cut, presence and air lifts, light denoise, de-esser, compression
scripts/voicefx.py             voice effects (decision 36): throws, echo, reverse swell, radio + 10 scene effects; `plan` maps scenes to effects, `samples` makes the sound check
scripts/freespace.py           the chest line, the free (calm) side under it and whether the bottom blur is needed, per card window
scripts/textsize.cjs           small-text size check: every text under 44 px on a template frame, as drawn (floors 28 / 30 px)
scripts/encode.py              output: CRF 4 steps, the one CRF 14 delivery file (2026-12-17; no CRF 2), Lanczos enlarging, source check
scripts/handle_check.sh        Sherlock: where the owner's handle and its look-alikes exist on Instagram, YouTube, TikTok, Threads, X and more;
                               a dry run unless --online, which sends the names to those sites: only on the owner's ask
                               (2026-12-19); CSVs go to $HANDLE_CHECK_DIR, never inside a git checkout
reference/playbook.png         the original brand playbook sheet
reference/captions.ass         caption style for ffmpeg/libass
reference/footage-editing.md   tested ffmpeg recipes for real footage
reference/broll-shot-list.md   what to film in the store for b-roll, how to film it and how to name the files
reference/blender-mcp.md       Blender MCP (the repo's .mcp.json): one-time set-up on the owner's computer and the rules for using it
reference/openchatcut.md       OpenChatCut MCP (the repo's .mcp.json): timeline editing with draft approval, set-up, and the Liquid Glass rules inside it
reference/ghost-editor.md      ghost-editor on the owner's Mac: only its raw cut (retakes out) and its person matte for the frame escape
reference/effect-names.md      every effect, style, sound and tool by the name the owner uses, mapped to its command
scripts/director.py            the Director's picks (2026-12-22): every piece by its job, 10 worlds, the 35 % rule and the memory of past reels
                               (reel-history.json in the private reels repo): picks edit.json, catalog, log edit.json
reference/direction.md         the director's playbook for attention (hook, retention, sound, text, ending) and the
                               Director's report (timeline.py direct edit.json): run it on every plan before the beat chart
reference/style-references.md  the owner's reference reels: techniques, measured rhythm, colours and fonts, open decisions
reference/learned-tools.md     what was learned from prompt-motion.com and the tools the owner shared, and what was installed
reference/typography-pairings.md  the owner's font-pairing chart and font styles (2026-12-03), licences, free look-alikes
```
