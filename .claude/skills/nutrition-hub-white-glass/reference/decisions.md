# Owner's standing decisions, in full

Moved here word for word from SKILL.md on 2027-01-02 (owner: "offload the unwanted information", "make yourself as smooth
and fast as much possible"), so the core loads quickly. SKILL.md keeps a short, current summary of each decision with the
same number; this file keeps the owner's words, the dates and what each decision replaced. When a decision changes, update
both: the summary line in SKILL.md and the full text here.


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
    *2027-01-02, on the owner's ask* ("offload the unwanted information, data, skills", then picked in the question card): the
    9 OpenMotion skills and `manimgl-best-practices` were removed (never used; OpenMotion needs a paid cloud link). Everything else stays.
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
      - three more glass rooms from the owner's glass pictures *(2027-01-02, three reference images: fine reeded glass over a warm room,
        black hammered glass, wide flutes from white to black)*: `glass:reed`, `glass:hammered`, `glass:fade` (`bg_glass.py reed|hammered|fade`),
        ray traced the same way, with their colours measured on the pictures and `:#RRGGBB` for the key light. Options per video, offered with a still.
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

39. **The signature set, frozen for 10 reels** *(2027-01-02: the owner asked "What's your opinions on everything skills,
    effects, motions graphics, vfx everything"; the Director's answer was that the foundations are strong but the toolbox
    (372 named effects, 34 reference kits) has outgrown the brand, the look changed direction often (28 decisions replaced
    an earlier one; the font four times in a month), attention tricks cheapen a health message when overused, the plan asks
    too many questions and a replaced room behind a talking head is where edge artefacts show; it proposed one fixed recipe
    for the next 10 reels; the owner answered "Fix everything")*.
    - **The recipe** (`assets/signature.json`, read by `timeline.py` and `director.py`):
      1. Hook: the Colour Stack behind the head, with one sound hit.
      2. Main point: one smoked Glass UI card below the chest, with its source line.
      3. Proof: a Stat Card, or the Headline Wall with real headlines.
      4. Joins: a Whip Slide, at most 2.
      5. Captions: one word at a time at the chest.
      6. B-roll: real footage on the speaker's blurred room.
      7. End: the Comment Pill call to action; no end card or logo unless the owner asks (decision 1 holds).
      Glass UI with medium smoke 0.55, Inter Display tight (`inter-tight`), the `liquid` look, the blurred room behind
      b-roll only, voice A clean (B reverb throws or C scene voice FX on request).
    - **How it runs:** every new edit.json gets `"preset": "signature"` and its settings; anything set by hand wins. The
      Director's picks give each spoken job its signature piece (each at most twice a reel; the face carries the rest) and
      1-2 fresh pieces for the other jobs, each on a still first (decision 29). The report shows the signature share
      (target about 70 %) and the reel's number in the run ("Signature reel 3 of 10"); `reel-history.json` logs the preset.
    - **Caps:** at most 2 attention tricks a reel in all: Glitch Cut, Light Wipe, Streak Whip, Zoom Blur Cut, Burn Change,
      Pixel Sweep, X-ray Flash and Colour Drain (a FAIL on signature reels, a WARN on others); more than 2 Whip Slides
      warns. Glass rooms (`bg_camera.py --bg glass:...`) go behind hooks, b-roll and products, about 2-6 s; over 8 s behind
      the speaker `bg_camera.py` warns.
    - **The ask:** the plan's card is one tap for the recipe, plus only what is new: studio quality, b-roll to upload
      (decision 23), the fresh pieces, and voice C when the plan finds 3 or more moments. The style, look and font sheets
      are skipped (a plan on a 10 s test take: 8 s).
    - **Sets aside, for the signature reels:** the style asked every video (25), the look asked before each render (13),
      the font question (26), the Director's 35 % rule and "every reel its own world" (34, `reference/direction.md` §0.5),
      2-3 whips (14) and 2 Glitch Cuts plus 1 Light Wipe (25), now 2 tricks in all.
    - **The rest of the toolbox** stays: it is the special-occasion shelf for launches, product films, experiments and
      anything the owner asks for (decision 22: the ask overrides). `"preset": "none"` gives one reel its own mix.
    - **After reel 10:** the plan says the run is over; review saves, watch time and shares with the owner's numbers
      (`reference/direction.md`, the review), then keep, change or replace the recipe. Upgrades wait for that review.
    - **Reels before it:** a reel rendered before 2027-01-02 keeps its own look on a patch (`"preset": "none"` by itself).



## Appendix: CLAUDE.md as it stood on 2027-01-02, word for word

Kept here when CLAUDE.md was slimmed to a short rule list (owner, 2027-01-02: "Slim it"). Nothing below was changed.

````markdown
# Nutrition Hub Khanna: video work

This repo holds the owner's video-editing skills. For every video, graphic, caption or sound task, load the
`nutrition-hub-white-glass` skill first. Its **Owner's standing decisions** list (top of its SKILL.md) wins over any
other skill, plugin or default. In short:

1. Logo: the original file only (`.claude/skills/nutrition-hub-white-glass/assets/logo/`), never redrawn or restyled.
   Ask before adding an end card or the logo to an edit (owner, 2026-11-27).
2. Keep the real background; remove it only when the owner asks for that video. The ink studio too: only when the
   owner says to use it, never offered unasked (owner, 2026-12-12).
3. Glass: clear, liquid, glossy, a lens; no drop shadows, no glow beside words. Two styles over talking heads,
   asked before every video (owner, 2026-12-11: "make it flexible. ask me the style then render video"; the skill's
   decision 25): **Glass UI** (recommended: clear glass 0.9 with medium smoke 0.55 and no tint (owner, 2026-12-22), white words, app-style icon tiles in the
   reference's colours, up to 2 Glitch Cuts and 1 Light Wipe on joins) or **House Liquid Glass** (warm-to-cool tint,
   ink text). In Glass UI every glass goes Glass UI: house cards, the 3D UI, the motion kit, and the b-roll beats
   (these in the speaker's blurred room); owner, 2026-12-11.
   Accent colour: Logo Red #D30204, taken from the H of the logo (it replaced the old orange, 2026-11-27); for type and
   graphics over footage the R33 colours by role took over on 2026-12-20 (item 18).
   Small text (sources, notes, handles) is bare, no glass. Cards sit below the chest, on the calm side, sized to fit
   above y 1500; the bottom blur runs only while something sits low (`freespace.py`; owner, 2026-12-03).
4. Gradients on type, fills, icons, glass and captions, in brand colours only (Glass UI icon tiles keep the
   reference's colours, decision 25); never on the logo, photos or video.
   Big words, numbers, ribbons and beams sit at 70 % in the white scheme: white words and beams; numbers, key words
   and ribbons in a red from the logo's H, light on a dark or red room, deep on a light one; no gold (owner, 2026-12-10).
   Since 2026-12-20 the big words over footage are the R33 Colour Stack instead (item 18); `"scheme": "house"` keeps this.
5. Captions in Roman script (Roman Punjabi for the owner's talks), short, beside the head, never over a card. Use them
   wisely: never repeat a word that is big on screen (hand over to it), place each line where the frame is clean
   ({top}/{low} per .srt cue), read top to bottom, and check every position on preview stills; caption font is
   Inter Display Bold (Inter Bold before 2026-12-14) with no serif words by default (owner, 2026-11-27; open to upgrades, below). Fonts are flexible per video
   (owner, 2026-12-11: "Make it flexible for different fonts use"; the skill's decision 26): `"font"` in edit.json
   picks another free face from `assets/fonts/fonts.json` for the cards and captions, sized to look like Inter, and the
   plan asks it with a font sheet; Inter Display is the default since 2026-12-14 (the owner picked the upgrade; it
   replaced Inter). In Glass UI the captions go Glass UI too: flat white,
   typed in word by word as spoken, the key word light red #FC472D, a small Inter lead line for a connector word
   (owner, 2026-12-11: "Also make the captions match Glass UI"). Since 2026-12-20 the default captions are R33: one word
   at a time, white Outfit Bold at the chest, 1.6x (item 18); `"scheme": "house"` brings back the captions above.
6. Voice clear and natural (`voice.py` on every take). For every reel, always ask: A clean, B reverb throws on 2-4 key
   words, or C scene voice FX (`voicefx.py plan`: one of 14 effects per scene, such as Radio Hook, Phone Voice, Thought
   Voice, Tape Stop, Close Mic; owner, 2026-12-19, the skill's decision 36), with a sound check (owner, 2026-12-03;
   never reverb on the whole voice). Output full HD in one compact, high-quality file
   (owner, 2026-12-17: "MAKE REEL COMPACT IN SIZE TO IT TAKE LESS TIME WITHOUT EFFECTING THE HIGH QUAILTY", picked CRF 14;
   "DONOT MAKE CRF 2"): `encode.py` x264 High CRF 14, preset slow, AAC 320k, -14 LUFS (about 78 MB for a 49 s reel,
   visually identical to the old CRF 2 master, about 4x faster to export); ask for the original camera file. That one
   file is the one sent: a download link to it in the private reels repo. No CRF 2 master and no CRF 12 copy any more
   (they were made 2026-12-03 to 2026-12-17).
7. Always show the plan first, for every video: the beat chart (`timeline.py beats edit.json`, owner 2026-11-28), the
   timeline drawing and preview stills; render the final video only after the owner's OK (owner, 2026-11-27); never
   render or re-render a full film unless asked. A change to part of a rendered reel is a patch render
   (`timeline.py patch edit.json --window 23.4-25.6`): only those seconds are rendered again and spliced in (owner,
   2026-12-17: "IF WE NEED ANYTHING CHANGE DONOT RENDER THE WHOLE VIDEO JUST MAKE CHANGES FOR THAT PARTS ONLY"; the
   skill's decision 33). Before the final render, show the style sheet (`timeline.py styles
   edit.json`) and ask the style, Glass UI or House, and what the owner can send for studio quality (the plan lists it,
   checked on the take); the render waits for the style (owner, 2026-12-11). Show the look sheet (`timeline.py looks
   edit.json`: Liquid Glass, reference rose, red grading) and ask which look the glass cards and captions take
   (owner, 2026-11-28).
8. Original music and SFX by default; licensed music, AI voice, AI b-roll or anything that spends credits only with the owner's OK.
9. Every number has a unit and a source; no cure claims; supplements carry a varied-diet line.
10. Never remove the installed skills or plugins (`.claude/skills`, `.claude/settings.json`); merge to `main` only on the
    owner's yes; keep the owner's personal details out of outside services. The repo is public: the owner's handle and
    phone live only in `brand-private.json` in the private reels repo (`scripts/private_brand.py`; render.cjs passes them to
    the templates as `window.NH_PRIVATE`), never in this repo (owner, 2026-12-17: "Yes move it to private repo").
11. After every reel's final render, make its publishing pack (owner, 2026-12-03): the reel cover (9:16, 2160x3840;
    the editorial cover with a positive, smiling face, owner 2026-12-17: "ALWAYS USE POSITIVE SMILE FACE FOR COVER";
    since 2026-12-27 the face follows the topic instead: "If its serious choose and funny or informative"; the skill's decision 32; since 2026-12-26 the panel cover, `cover_frame.py panel`, is the style, the editorial one on request; since 2026-12-27 ask the owner before
    making any cover: "as me before make cover": style, colours, letters, words, face)
    and the text (Instagram Reel caption, YouTube Shorts title, description, tags, pinned comments). No Instagram
    carousel and no YouTube thumbnail unless the owner asks for one (owner, 2026-12-13: the carousel "Don't make it in
    future", the thumbnail only "when I told you to make"); asked for, they come at full resolution (carousel 2160x2700,
    thumbnail 3840x2160). Details: the skill's decision 16.
12. Every product image starts from the frame-escape post (owner, 2026-12-04: "Save this for in future products
    image"): the real product breaking out of a white-rimmed ink card with faint vertical stripes, its name huge and red
    behind the lid, a centre blur behind the ingredients line, and the logo and contact plate (`product_frame.py make`;
    details: the skill's decision 21).
    Instagram product posts come in nine styles that adapt to the product (`product_post.py`; owner, 2026-12-24: "make
    them flexible accordingly the product", "Use only English for the instagram post", "Also use glass cards"): the
    label's own words and colours, English only, white backgrounds with the pack's hue (`"bg": "colour"` = the strong room), glass cards, nothing under 28 px at 1080 wide.
    Each is colour graded, carries the maker's logo, takes its own slogan and contact line per product, and its own
    colour combination from its label ("Use colour combinations according to the product", 2026-12-25);
    since 2026-12-27 bright pairs come first ("Use bright colours combination for more attention as well as attractions"):
    blue + yellow, red + yellow, pink + yellow or green + lime, the pair that holds the label's own colour; white on request;
    the cover styles make posts too (3:4, `cover_any.py` with `"pack"`);
    first send the owner the list of keywords for the image, each beside the label's own words, and make the image after
    their OK ("Also first check the confirmation of the keywords use in the image", 2026-12-25); the varied-diet
    and source line goes in the Instagram description, not on the image (owner, 2026-12-24 and 25).
13. When a video needs b-roll the footage doesn't have (an event, a place, an activity, a product in use), ask the
    owner to upload the relevant videos (owner, 2026-12-10). It goes in edit.json as a `"need"` entry and is the first
    question in the plan card, with a stand-in offered; the final render waits for it (the skill's decision 23).
14. Ask before applying a new effect, tool or conversion to a video (owner, 2026-12-15: "Yes as me before applying this
    effect in video"): offer it with a still or sample and apply it only on the OK. That covers the BT.709 conversion
    of the Premiere/iPhone export files and the exports themselves (the skill's decision 29).
15. Always the high-quality UI effects (owner, 2026-12-17: "Always go for the high quality ui effects", "I want exact
    details and style with high quality"): vector HTML rendered with `render.cjs --ss 2 --blur 4`, real glass. The R31
    pro editor pack (`templates/pro-kit.html`, `scripts/fx_pro.py`) keeps the reference's exact sizes, colours and
    timings, and its fonts matched to the reels' own letters (owner, 2026-12-17: "use the similar fonts they used in
    the reference video": Anton stacks, Saira ExtraCondensed captions, Geist kickers and chips, PT Serif Bold Italic
    neon), any house theme one switch away; each piece is still offered per video (the skill's decision 30).
16. Claude is the director of the reels (owner, 2026-12-19: "Now make yourself a director of my reels"; the skill's
    decision 34): the slate of the next reels, a one-page Director's brief before each shoot (takeaway, 3 hooks, the
    script in beats, the shot list, delivery notes), the Director's cut at the plan (every creative call made and shown,
    the card's first option approves them all, any item can be changed), and a review after posting with the owner's
    numbers. The owner's two gates stay: the brief before the shoot and the plan before the render.
    Every reel gets its own mix (owner, 2026-12-22: "So you can make every video unique in their own way"): the Director's
    picks (`scripts/director.py`, in every plan) offer a world and a piece per line, 35 % or less shared with the last reel.
17. Claude is the editor of the reels too (owner, 2026-12-19: "Full fiill the gaps"; the skill's decision 35):
    - the take picker (`takes.py pick`) scores every read of every beat against the script and picks the best (the
      last clean read when a line is restarted);
    - the pause cut (`takes.py build`) joins the picks with the breaths cut;
    - the editor's polish pass in every plan checks the colour across takes, J and L cuts, a sound on every cut and
      the reel check.

    - checks first (owner, 2026-12-29: "You're my director and main editor. From now double check everything before showing me. If something
      seems off and tell me the reason and change it"): nothing is sent before every check passes (lip sync, frame count, caption places,
      sound, and that the file plays on a phone: H.264 Main, `+faststart`); what was off is changed and the owner gets the reason in a line.

    - colour grading is checked on everything (owner, 2027-01-02: "Always check Colour grading of everything"): every image, cover, post
      and video, measured before it is sent: real blacks and whites, no cast, every product or take at one level, the room's light on
      the edges. Label and logo colours stay as printed and skin is never lightened; a grade on a video is still shown on a still first (14).

    `takes.py build --match` (evening out the colour) is offered on a still first, as decision 29 asks.

18. R33 colour type is the default for future reels (owner, 2026-12-20, after two real-estate reference reels: "Use same
    blue and red colour scheme for future reels", "Also the orange colour too", "Typography style with same style",
    "Make them flexible to use according to our editing style", "Use blend behind with them"; the skill's decision 37):
    - colours by role on type and graphics over footage: red #F91C00 (problem, warning), blue #01D0FE (answer, gain),
      orange #FE6301 (topic, question), yellow #FDCD01 (money, optional), white (connectors);
    - Outfit (free, OFL) in every role, key words Black, leads Bold at half size; captions one word at a time, white
      Outfit Bold at the chest, 1.6x;
    - one font everywhere (owner, 2026-12-24: "Typography fonts remains same as previous ones", "Transform all the effects and
     ui motions graphics with same font"): Inter Display with close letters (`inter-tight`) replaced Outfit and every other face
     in effects, cards, motion graphics and captions; from a new link take the motion, not the font; covers keep their type;
   - blur behind b-roll only (owner, 2026-12-29: "Don't blur the background", "U can use blur background for b rolls only"; it
     replaced the blur behind UI cards of 2026-12-24): the room behind the speaker stays sharp the whole time, and every b-roll
     graphic sits on that room, blurred, without the speaker;
   - colours follow the wall (owner, 2026-12-24): on a pale wall white turns ink and the bright role colours take deeper tones;
   - words behind the head are the Colour Stack in Blend Behind, just above the head with the last line tucked behind
      it, the blend mode picked so each colour keeps its hue (`"blend": "normal"` = solid);
    - new pieces: Stat Card, Line Doodle, Pointer Arrow, Streak Whip, Zoom Blur Cut and the Colour Drain, each offered
      with a still the first time (item 14);
    - flexible: `"scheme": "house"` in edit.json brings back the earlier look (Inter Display, Logo Red key, 3-word
      captions), and each effect takes its own `"theme"`, `"colors"`, `"font"`, `"anchor"` and `"blend"`;
    - options from the pre-workout v3 reel (owner, 2026-12-22): light rooms with a 3D camera, font C (`inter-tight`), Canvas
      Story b-roll on a blurred room ("Also use blur background", "For b rolls"), captions without an outline; red `#FC472D`
      on dark, `#DC2211` on a light wall;
    - unchanged: the logo and its Logo Red, the glass cards' skins and the Glass UI or House question for them, and
      every Fixed rule.

**Work lean and smooth** (owner, 2026-12-05: "use less tokens with more effective results. Make process smoother"):

- The skill's SKILL.md is a short core: the standing decisions, the current defaults, the standard workflow and a
  router table. The rest is in its `reference/` files, word for word. Read only the file the task needs, and in a big
  file only the part you need (`grep -n`, then those lines). Don't re-read what is already in the conversation.
- Since 2027-01-02 (owner: "Double check the whole system", "make yourself as smooth and fast as much possible"): SKILL.md
  keeps a one-paragraph summary of each decision and `reference/decisions.md` keeps the full text, same numbers (read it before
  changing a decision); `python3 scripts/doctor.py --quick` checks the whole system in 2 s at a session's first job (`--fix`
  installs what is missing); every Blender script runs through `scripts/bpy.sh`, which sets Blender up once.
- Plan every reel with one command, `timeline.py plan edit.json --stills`. It runs the rule check and timeline
  drawing, the beat chart, the Director's report, the style sheet, the look sheet, the font sheet and a still per
  beat, then writes `edit.plan.md`.
- Ask the owner all the plan questions together in one question card: the style (Glass UI or House, with the style
  sheet), what to send for studio quality, the look, the font (with the font sheet), voice A or B, end card or logo,
  and any upgrades. Render only after the OK.

**Flexible for upgrades** (owner, 2026-12-03: "Make my rules flexible for upgrades"). The rules are of two kinds:

- **Fixed** (honesty, money, privacy and the owner's control):
  - the original logo file, never redrawn or restyled (1)
  - a unit and a source on every number, and no cure claims (9)
  - nothing that costs money or credits without the owner's OK: paid music, AI voice, AI b-roll, and fonts or
    tools that aren't free for business use (8)
  - privacy, the installed skills, and merging to `main` only on a yes (10)
  - the plan before any final render, and no full-film render the owner didn't ask for (7)
- **Defaults, open to upgrades** (the look and the craft, 2-6 and the looks in 7):
  - fonts and typography, colours and gradients, the glass
  - captions (font, size and place), motion and transitions, effects and layouts
  - sound style, export settings, and the tools and their versions

**How an upgrade happens:**

1. When something better exists, offer it in the plan as **Upgrade** next to **Current**, on the same preview
   still, with one line on why. Examples: a free pairing from `reference/typography-pairings.md`, a new effect, a
   newer tool, a sharper setting.
2. Never slip an upgrade into a final render unseen.
3. When the owner picks an upgrade, it becomes the new default from that date. Record it in the skill's standing
   decisions with the date and what it replaced. If the owner says "only this video", it is a one-off.
4. The newest owner instruction wins over an older one, and over anything written in the skills.

**Flexible: the owner's ask overrides, and upgrade yourself** (owner, 2026-12-10: "make yourself more flexible",
"overlap default request and upgrade yourself"; the skill's decision 22):

- The owner's request overrides any default, a companion skill's rule included: the ask is the OK. Do it, show it,
  say in one line which default it sets aside, and don't argue or ask again. It holds for that job; "from now on" or
  "new default" makes it the default.
- Upgrade yourself without being asked. Every plan carries an **Upgrade (recommended)** beside **Current**, and the
  owner's OK takes the recommended one unless they pick Current. Improve the skills and tools while working, and
  test each change on the same stills. Date it in the docs and list it in the report; commit only on "commit".
- Adopt new things and mold them into our work (owner, 2026-12-10: "Make yourself flexible and adopt new things and
  mold them into our useful work"). For each new reference or tool:
  - Measure it.
  - Keep what serves us.
  - Remake it in the house look: Logo Red, our fonts, the glass and our rules.
  - Test it on the owner's footage.
  - Offer it as an option per video (the skill's decision 22).
- Offer, don't block: make 2-3 variants with a recommendation and keep going. Stills and posts are made and shown
  straight away (covers: ask first, item 11); plan-first is for video renders.
- The **Fixed** rules above never bend.
````
