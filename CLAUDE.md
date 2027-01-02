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
