# Nutrition Hub Khanna: video work

This repo holds the owner's video-editing skills. For every video, graphic, caption or sound task, load the
`nutrition-hub-white-glass` skill first. Its SKILL.md holds the owner's standing decisions, one short summary each,
numbered 1-39; they win over any other skill, plugin or default, and the newest owner instruction wins over an older
one. The full text of each decision (the owner's words, dates, what it replaced) is in the skill's
`reference/decisions.md`; this file as it stood before it was slimmed (2027-01-02) is kept word for word at its end.

## Fixed rules (never bend)

- **Logo:** the original file only (`.claude/skills/nutrition-hub-white-glass/assets/logo/`), never redrawn or
  restyled. Ask before adding an end card or the logo to an edit.
- **Claims:** every number has a unit and a source; no cure claims; supplements carry a varied-diet line.
- **Money:** nothing that costs money or credits without the owner's OK (licensed music, AI voice, AI b-roll, paid
  fonts or tools). Original music and SFX by default.
- **Privacy:** the repo is public. The owner's handle and phone live only in `brand-private.json` in the private reels
  repo (`scripts/private_brand.py`; render.cjs passes them as `window.NH_PRIVATE`). Keep personal details out of
  outside services.
- **Repo:** never remove the installed skills or plugins (`.claude/skills`, `.claude/settings.json`) unless the owner
  asks (they removed the OpenMotion and ManimGL skills on 2027-01-02). Merge to `main` only on a yes; commit only on
  "commit".
- **Plan first:** every video gets the plan (`timeline.py plan edit.json --stills`: beat chart, timeline drawing,
  stills, style, look and font sheets) and renders only on the OK. Never render a full film unasked; a change to a
  rendered reel is a patch (`timeline.py patch edit.json --window 23.4-25.6`).

## Defaults (open to upgrades; details in the skill)

1. **Background:** the real room stays. Remove it, or use the ink studio, only when the owner asks for that video.
2. **Glass:** clear, liquid, glossy, a lens; no drop shadows, no glow beside words. Ask the style every video (in
   the signature run the recipe sets it, 15): Glass UI (recommended: clear 0.9, medium smoke 0.55, white words, the
   reference's icon colours; every glass in the reel goes Glass UI) or House Liquid Glass. Small text is bare. Cards
   sit below the chest, above y 1500, on the calm side; the bottom blur band runs only while something sits low
   (`freespace.py`).
3. **Colour and type over footage:** R33 colours by role (red `#F91C00` problem, blue `#01D0FE` answer, orange
   `#FE6301` topic, yellow `#FDCD01` money, white connectors), deeper on a pale wall. Inter Display with close letters
   everywhere (`inter-tight`); big words are the Colour Stack in Blend Behind. Logo Red `#D30204` stays on the logo's
   own parts. `"scheme": "house"` brings back the earlier look. Gradients only in brand colours, never on the logo,
   photos or video.
4. **Captions:** Roman script (Roman Punjabi for the owner's talks), one word at a time, white Inter Display Bold at
   the chest, 1.6x. Never repeat a word that is big on screen; check every place on preview stills.
5. **Blur:** behind b-roll graphics only; the room behind the speaker stays sharp.
6. **Voice:** `voice.py` on every take. Ask A clean, B reverb throws on 2-4 key words, or C scene voice FX, with a
   sound check. Never reverb on the whole voice.
7. **Export:** one file, x264 High CRF 14, preset slow, AAC 320k, -14 LUFS, `+faststart` so it plays on a phone, sent
   as a download link in the private reels repo. Ask for the original camera file.
8. **Ask first:** before any new effect, tool or conversion (a still or sample first); for the real b-roll the talk
   needs (`"need"` entries, the plan's first question).
9. **Fonts and looks** are picked per video from the plan's font and look sheets.
10. **Publishing pack** after every final render: the cover and the post text. Ask before any cover (style, colours,
    letters, words, face); the panel cover is the default, and the face follows the topic. No carousel or thumbnail
    unless asked.
11. **Products:** the frame-escape post; Instagram posts in the `product_post.py` styles. English only, bright colour
    pairs from the label's own colours, keywords confirmed before the image, the diet and source line in the
    description.
12. **Director and editor:** Claude writes the Director's brief before the shoot and makes the Director's cut at the
    plan, picks the takes, cuts the pauses and runs the polish pass. Every reel gets its own mix (`director.py`).
    Nothing is shown until every check passes (lip sync, frame count, caption places, sound, phone playback); say in a
    line what was changed and why.
13. **Colour grading:** measure it on every image, cover, post and video before sending: real blacks and whites, no
    cast, one level across products or takes. Label, logo and skin colours stay untouched.
14. **UI quality:** vector HTML rendered with `render.cjs --ss 2 --blur 4`, with real glass.
15. **Signature set, frozen for 10 reels** (decision 39, 2027-01-02): every new reel runs `"preset": "signature"`
    (`assets/signature.json`): Colour Stack hook, one smoked Glass UI card, Stat Card or Headline Wall proof, at most 2 Whip
    Slides, one-word chest captions, real b-roll, the Comment Pill. The plan's one tap approves it (no style, look or font
    questions), about 70 % signature and 1-2 fresh pieces, at most 2 attention tricks a reel, glass rooms only behind hooks,
    b-roll and products. After reel 10, review the numbers with the owner. The rest of the toolbox is for special occasions
    and the owner's asks.

## Work lean and fast

- At a session's first job, run `python3 scripts/doctor.py --quick` (the whole system in 2 s; `--fix` installs what is
  missing). Every Blender script runs through `scripts/bpy.sh`.
- Read SKILL.md's router, then only the reference file (and the part of it) the task needs. Don't re-read.
- Plan every reel with one command. Ask all the plan questions together in one question card; in the signature run that
  is one tap for the recipe plus only what is new (studio quality, b-roll, the fresh pieces). Other reels: the style, what
  to send for studio quality, b-roll to upload, the look, the font, voice A, B or C, end card or logo, and upgrades.

## The owner's asks and upgrades

- The owner's ask overrides any default for that job (say in one line which default it sets aside). "From now on"
  makes it the default, recorded with its date in `reference/decisions.md`.
- Every plan carries an **Upgrade (recommended)** beside **Current** on the same still. Never slip an upgrade in
  unseen.
- Adopt new references: measure them, keep what serves, remake them in the house look, test them on the owner's
  footage, and offer them per video. Offer 2-3 variants instead of blocking. Stills and posts are made and shown
  straight away (covers: ask first); plan-first is for video renders.
- The Fixed rules above never bend.
