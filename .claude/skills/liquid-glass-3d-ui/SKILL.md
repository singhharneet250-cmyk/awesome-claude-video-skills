---
name: liquid-glass-3d-ui
description: "Use this skill when a Nutrition Hub reel, short, cover or product film needs an interface-style graphic with real depth in the Liquid Glass look. Examples: a glass card that tilts or swings in, a myth that flips to a fact, a 3D phone that scrolls and taps, a checklist that folds out, an isometric layer stack, a carousel ring of cards, isometric bars with counting numbers, or a rolling word prism. The skill renders frame-accurate video, or transparent overlays with real glass over the owner's footage, with sound cues and a QA sheet. Also use it for vague asks like \"make it more premium\", \"add motion graphics\", \"UI animation\", \"3D effect\" or \"make the cards pop\". Don't use it for real 3D objects such as molecules, proteins or product models (three.js or molecular skills), caption words in 3D around the speaker, flat 2D charts or curves, static carousel posts, or generic web or app code. Load nutrition-hub-white-glass first; its owner's standing decisions win."
---

# Liquid Glass 3D UI

Interface graphics with real depth, built for talking-head reels: a card that turns toward the light as it lands,
a myth that flips over into a fact, a phone that tilts in and scrolls, a checklist that unfolds row by row. The
depth comes from geometry, layering and light, not from drop shadows or camera zooms (both are off-brand), so
it stays clean, legible and premium on a phone screen.

Load `nutrition-hub-white-glass` first. Its **Owner's standing decisions** (logo, palette, glass, captions,
sound, plan-before-render, sources) win over anything here. This skill adds the 3D craft on top of them.

The template lives in the brand skill so the whole pipeline can use it (`timeline.py`, `broll.py`, `render.cjs`):
`nutrition-hub-white-glass/templates/ui-3d.html?scene=NAME`.

## When to use which

| The beat needs | Use |
|---|---|
| A card, checklist, chart or phone with **3D depth** (tilt, flip, fold, stack, ring, isometric) | **this skill** |
| A flat Liquid Glass beat: word wheel, toggle list, count-up bars, progress pill, CTA, lens | `motion-kit.html` (brand skill §4 L) |
| Caption words in 3D space around the speaker, words behind the head | `camera-captions.html` / `camera-3d-captions` |
| A real 3D molecule or the real product on a 3D floor | `molecule-3d.html`, `product-hero-3d.html` (three.js) |
| Frosted AI-tool cards (prompt typing, progress, preview) | `ui-world.html` |
| A protein or enzyme from a PDB structure | `molecular-film` |

## The scenes

| Scene | Kind | What happens | Best for | Sounds (auto) |
|---|---|---|---|---|
| `tilt` Tilt Card | overlay | glass card swings in from a 3D tilt, settles almost flat; kicker, headline and dot float at three depths (parallax); a light sweep crosses it | the key line of a beat, a tip, a definition | swish, sparkle |
| `flip` Flip Card | overlay | Myth on the front; turns over in 3D with a small lift; lands on the Fact | myth vs fact, before vs after, question vs answer | pop, myth, swish, fact |
| `phone` 3D Phone | overlay | porcelain phone with real thickness turns in from its side, feed scrolls, a touch picks a row (ripple, red check), a banner drops | "save this", app or checklist moments, a real screenshot (`?screen=`) | swish, scroll, tap, notify |
| `fold` Fold Reveal | overlay | header card drops in, rows unfold downward one at a time on hinges | 3–5 step checklists, "three things to check" | pop, tick per row |
| `stack` Layer Stack | full screen | isometric glass slabs drop into a stack with flat labels and leader lines; one is picked | anatomy of a label, layers of a routine, what sits on top of what | drop per sheet, tick |
| `carousel` Card Carousel | full screen | glass cards on a 3D ring step round and land on the pick, which lifts and takes the red dot | choosing one of many, "which one first" | whoosh, tap per step, pop |
| `bars` 3D Bars | full screen | isometric ceramic bars grow from a frosted floor while their numbers count; the pick turns red | sourced comparisons (per scoop, per serving) | count, tick |
| `prism` Word Prism | full screen | a glass prism rolls up one face at a time, one word per face; the last word is red | a 2–4 word rule: "Read. Compare. Choose." | pop, swish per roll, tick |

Every parameter, default and timing: `references/scenes.md`. Overlays work full screen too; full-screen beats
refuse `--transparent`, because ink type never sits bare on footage.

## Workflow

1. **Pick the beat from the script, not the effect from the list.** Find the spoken line the graphic serves and
   choose the scene whose motion says the same thing (a myth being corrected *flips*; a list being checked
   *unfolds*; a choice *turns and lands*). Three or four 3D beats in a 60 s reel is plenty: depth draws the eye,
   and on every beat it stops meaning anything.
2. **Write the copy short and honest.** Headlines of about 3–7 words, rows of 2–5. Every number has a unit and a
   source (`?source=`; `bars` shows a red EXAMPLE NUMBERS warning and fails QA without one). No cure claims. The
   built-in copy is example copy; replace it.
3. **Time it to the voice.** Overlays start on the spoken word (the `start` of the overlay in `edit.json`); `flip`
   turns at `?at=` (seconds into the scene) so the Fact lands on the word that says it; `?dur=` and `?hold=`
   stretch a scene to the line.
4. **Run the QA sheet and look at it**:
   `node scripts/ui3d_sheet.cjs "scene=flip&front=…&back=…" --transparent --bg still.jpg --out flip-sheet.png`.
   It renders the key frames and checks the build, the length, the sound cues, the safe area (overlays above y 1500,
   owner 2026-12-03), sources and small text. Fix every FAIL; read every WARN. Use a still of the real footage as
   `--bg` so the placement is judged against the speaker.
5. **Show the plan first** (CLAUDE.md 7): the beat chart, the timeline drawing, these sheets as the preview stills, and
   the style and look questions. In the Glass UI style (the brand skill's decision 25) the overlays take the Glass UI
   skin (clear glass, white words, the phone's screen in dark glass) and the full-screen beats sit in the speaker's
   blurred room; `timeline.py` does both (owner, 2026-12-11: "Also the 3d ui"). Offer any new look as **Upgrade** next to **Current** on the same still. Render only after
   the owner's OK.
6. **Render through the pipeline.**
   - Overlay: `{"template": "ui-3d.html?scene=flip&front=…&back=…&at=1.4", "start": 12.4}` in `edit.json` `"overlays"`.
     `timeline.py render` makes the two passes and lays real Liquid Glass over the footage (`glass.py`).
   - Full-screen beat: a b-roll entry, `{"start": 8.0, "end": 11.6, "template": "ui-3d.html?scene=stack&…"}`.
   - By hand: `render.cjs … --transparent --real-glass` and `--glass-mask`, then `glass.py take.mp4 out.mp4
     --content c.mov --mask m.mov --at 12.4`.
   - Add `--blur 3` (real motion blur) for the fast turns: `flip`, `carousel`, `prism`.
   - Sound: each render writes `<out>.sfx.json`, which `sfx.py` (and `timeline.py`) mixes from the house kit.
7. **Deliver** through the brand skill: `voice.py`, `encode.py` (CRF 2 master plus the CRF 12 copy), `qa.py`.

## Craft rules, and why

- **The camera never moves; the object does.** No push-ins, whip-ins or zooms on Nutrition Hub reels. All depth
  comes from the graphic turning, unfolding or stacking, so the speaker's frame stays calm.
- **Tilt to enter, flat to read.** A face turned more than about 12° from the camera reads slowly on a phone.
  Scenes swing in at 35–50° and settle at 4–10°, then drift by 1–3°, so they stay alive without hurting
  legibility. A new scene keeps that budget.
- **Depth from layers, thickness and light, never shadows.** Words float 20–70 px in front of their card
  (parallax as it turns), slabs and phones get real edges (stacked slices), and a light sweep crosses the glass as
  it settles. No drop shadow under glass, no glow beside words (owner, 2026-11-26).
- **Springs settle, they never bounce.** Critically damped springs and the brand ease curves, the same helpers as
  the motion kit, so a 3D beat and a flat beat cut together.
- **One red focal point.** Logo Red goes to the one thing the viewer should look at (the pick, the Fact, the last
  word). Everything else stays ink, slate and ice.
- **Glass never sits on glass**, except where the pieces are one object (a prism's faces, a fold's panels) or a
  ring seen through itself (carousel; full screen only).
- **Over footage, cards sit below the chest on the calm side, above y 1500.** `?y=` and `?x=` move them;
  `?slot=blur` puts a card in the bottom blur band (the band switches on only while it is there; brand §4 E);
  `phone` goes on the side away from the face (`?side=`).
- **No logo in these scenes, and no lookalike UI.** The logo only appears as the original file in an end card,
  after the owner says yes. Phone screens show our own Liquid Glass list or a real screenshot the owner supplied.
  Never mock up another company's app (Instagram, WhatsApp, Apple) or its icons.

## Building a new scene

Read `references/depth-craft.md` first. It covers perspective numbers, the flattening traps of CSS 3D (opacity,
overflow and backdrop-filter flatten `preserve-3d`), labels that follow 3D points, two-sided cards, hinged folds,
slab thickness, and the scene contract (`build()` returns `{dur, sfx, seek}`, every frame a pure function of time).
Add the scene to `SCENES` in `ui-3d.html`, then add it to `scripts/ui3d_sheet.cjs`, to `references/scenes.md` and to
the brand skill's effect names. Run the sheet in 9:16 and 16:9, over footage if it is an overlay, and show the owner
before it becomes a default.

## Files

- `scripts/ui3d_sheet.cjs`: QA contact sheet and checks (one scene, or `--all`; `--json` for a report).
- `references/scenes.md`: every scene's parameters, defaults, timings and cues.
- `references/depth-craft.md`: how the 3D is built, and how to add a scene without breaking the house look.
- `evals/`: test prompts for this skill (skill-creator format).
- The template: `../nutrition-hub-white-glass/templates/ui-3d.html`.
