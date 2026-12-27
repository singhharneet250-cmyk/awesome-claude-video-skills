*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

## 5. Motion: physical, calm and intentional

| Primitive | Spec | Easing |
|---|---|---|
| 01 Glass reveal (`.nh-reveal`) | Opacity 0→100%, scale 96→100%, 0.6–0.9 s (default 0.75), edge-highlight sweep | ease-out `cubic-bezier(.22,1,.36,1)` |
| 02 3D float (`.nh-float`) | Y drift ±12 px, rotation ±3°, 2.0–3.0 s loop (default 2.6) | sine in-out `cubic-bezier(.37,0,.63,1)` |
| 03 Kinetic type (`.nh-type`) | Mask reveal per word, stagger 40–70 ms (default 55), 0.35–0.55 s each (default 0.45) | ease-out, **no bouncy overshoot** |
| 04 Slam (`.nh-slam`) *(approved 2026-11-25)* | Lands from 2.5× with a 14 px motion blur clearing to sharp, opacity in over the first 55%, 0.28–0.36 s (default 0.32). Only for the hook word in the first 0.6 s and for condensed slam words; at most one per beat | expo-out `cubic-bezier(.16,1,.3,1)`, settles exactly at 1, **no overshoot** |
| Exit *(derived)* | Reverse of the reveal: opacity →0, scale →0.98, 0.3–0.45 s | ease-in `cubic-bezier(.64,0,.78,0)` |

- GSAP equivalents: `power3.out` or `expo.out` for reveals, `sine.inOut` for float. Never use `back`, `elastic` or `bounce`.
- Remotion: `Easing.bezier(.22,1,.36,1)`. For springs use `{damping: 200}` with `overshootClamping: true`.
- Put the reveal and the float on different elements (a wrapper and its child), because both animate `transform`.
- **Transitions between shots** *(derived)*: a straight cut by default, a 0.3–0.5 s soft
  dissolve, or a 0.3–0.5 s **dip to porcelain white** (ffmpeg `xfade=transition=fadewhite`).
- **Whip Slide and Slide Aside and Back** *(owner's OK, 2026-12-03; decision 14)*: `scripts/slide.py`, run by
  `timeline.py` from `"moves"`. The whip pushes one take off and the next on in 6 frames with real motion blur, on a
  join only; the slide aside moves the picture 32% of the width in 0.4 s (motion blur, eased in and out, no
  overshoot), carries the room on from the picture's edge and frosts it, and one or two words rise in there.
- **Zooms on stressed words** (owner, 2026-12-26: "Make stress on words and try effects like zoom etc"): allowed when the owner asks for that reel, over the ban below: a punch to 1.07-1.16 on a word, a hit of 1.05 with a short shake as a big word lands, a slow push to 1.08; with `stress.py` captions and a 2.5 dB voice lift (`tempo.py --vfx`). Offered per video.
- **Banned:** whip pans inside a shot (the Whip Slide on a join is the exception), glitch or RGB split, camera zoom punches on footage, camera shake,
  flash frames, spins, bounces, light leaks, star wipes. A **Flick** (a 1-frame shot of real footage or a photo, R25, on
  the owner's ask 2026-12-10) is not a flash frame: at most 3 a second (WCAG 2.3.1), and `broll.py` refuses a 4th.
  **Flash In** and **Light Leak** (R26, deep research 2026-12-10: `"transition": "flashin"` / `"leak"`) are options that set
  this ban aside only when the owner picks them for a video: one soft flash per cut, never two within 0.34 s, and the
  rule check warns while they are in the plan. The **Glass UI style** (decision 25, 2026-12-11; asked per video)
  sets it aside: at most 2 **Glitch Cuts** and 1 **Light Wipe** a reel, on joins only (`slide.py`, `"move":
  "glitch"` / `"flash"`), with the Glitch Cut's own short sound. The 04 Slam is a *type* entrance only:
  never on the logo, cards, captions or footage.
- **Pacing for high-retention reels** *(derived)*:
  - The hook headline is readable by 0.6 s.
  - Introduce a new visual beat every 1.5–3 s.
  - Hold any text for at least 1 s plus 0.25 s per word.
  - Leave scenes fully before the next one reveals. Never overlap two glass reveals of different beats.
- **Rhythm measured from the owner's references** *(R8–R16, 2026-11-26; numbers in `reference/style-references.md`)*:
  - A new visual event (a cut, or motion starting after a hold) every **1.0–2.5 s** (median) in motion pieces;
    a talking head changes the picture every 4–6 s. `timeline.py check` warns after 6 s with nothing new.
  - Moves are short (**0.2–0.4 s** median), then the frame **holds 0.5–0.9 s**, rarely a fully still frame over
    1.5 s. Keep something alive in a hold (the float, a drift). `qa.py` warns on frozen stretches.
  - **Carry one element across every change** (the red dot, a word, the shape), the way R8 carries "CREATE"
    across a match cut and R16 morphs one shape through every state. No empty frame between beats.
  - Text that swaps inside a moving container gets its own exit and entrance timing, so letters never overlap.
  - A sound lands on about **half to two-thirds of the cuts** (R9, R10, R12, R13), not on every one. The references
    master at −13.6 to −15.4 LUFS integrated; ours stays −14 with a true peak under −1.5 (several references clip
    above 0 dBTP).
- **Springs and motion blur** *(learned from prompt-motion.com build notes)*: every value is a pure function of
  time. A spring is a closed-form, critically damped step (no overshoot); a value that changes target several times
  is the sum of one spring per change (`motion-kit.html`: `spring`, `springTo`). For delivery, render graphics with
  real motion blur: `render.cjs --blur 4` blends 4 sub-frames over a 180° shutter (or `"motion_blur": 4` in
  `edit.json`).
- **Sound effects** *(owner request 2026-11-25)*: SFX are calm, glassy and sparse, the sound of the
  motion above. `scripts/sfx.py` holds an original kit synthesised in code, so there are no samples
  and no licence to check.

  | Sound | Marks | Level under the voice |
  |---|---|---|
  | `thud` | a slam word landing (0.18 s into the 04 Slam) | 6 dB |
  | `riser` | the lead-in to a slam (optional; ends on the cue) | 14 dB |
  | `whoosh` | a dissolve or a scene change | 10 dB (13 on b-roll dissolves) |
  | `swish` | a dip to white, including into b-roll | 10 dB |
  | `pop` | a glass card or data callout appearing | 12 dB |
  | `tick` | a check pill, badge or list item (a run steps up in pitch) | 14 dB |
  | `glass` | the logo or end card | 11 dB |
  | `boom` | a dramatic opening hit on the first frame (2026-11-30) | 5 dB |

  **More of the kit** *(owner, 2026-12-04: "Add more sfx")*: 17 more original sounds, each with its hit on the
  cue. They are offered in the plan for the moments they fit (the beat chart names them); templates keep their own
  cue sheets until the owner picks a new sound for an effect (an **Upgrade**, decision 15).

  | Sound | Marks | Level under the voice |
  |---|---|---|
  | `tap` | a tap or click on a phone or UI: toggle, button, cursor (a run varies a semitone) | 15 dB |
  | `type` | words typing on (a run of keys, about 1 s from the cue) | 16 dB |
  | `notify` | a message, comment or notification arriving (chat takeover, comment) | 13 dB |
  | `scroll` | a scroll or flick through a feed or a list (phone, UI world, Big Scroll) | 15 dB |
  | `fact` | a FACT, a right answer or a result | 12 dB |
  | `myth` | a MYTH or a wrong answer (two soft falling notes, never a buzzer) | 14 dB |
  | `stamp` | a stamp or verdict landing (MYTH / FACT, approved) | 8 dB |
  | `count` | a number counting up; the ticks speed up and a small bell lands on the cue | 15 dB |
  | `shutter` | a freeze frame, a photo or a before-and-after | 14 dB |
  | `drop` | a liquid-glass drop: a card, a lens or a bubble forming (a run steps up) | 13 dB |
  | `sparkle` | a shine sweep or a glint on glass or a product | 16 dB |
  | `fizz` | effervescence: a tablet dissolving, electrolytes (about 2 s) | 17 dB |
  | `rattle` | capsules rattling in a tub (a product shake) | 14 dB |
  | `lid` | a tub lid twisting open; the pop lands on the cue | 12 dB |
  | `reverse` | a reverse swell into a reveal; ends on the cue | 13 dB |
  | `impact` | a big mid-reel hit: the key number or the reveal (shorter than `boom`) | 7 dB |
  | `heartbeat` | a heartbeat: tension, a heart-health point | 9 dB |

  **Sounds for the R25 tools** *(owner, 2026-12-10: "Add sounds in your skills")*: four more, and every effect now has
  its sound. The 3D templates (`molecule-3d`, `product-hero-3d`, `winter-wellness`) were silent and now write cue sheets too.

  | Sound | Marks | Level under the voice |
  |---|---|---|
  | `split` | a Split Stack opens: falling air and a soft seat on the seam; `"v": 1` closes it with rising air (`sfx.py --broll` adds both, the close 4 dB lighter) | 13 dB |
  | `check` | a check mark draws on: a pen stroke, then a small glass ring (List Tracker, Follow Button; a run steps up) | 15 dB |
  | `clock` | a countdown's last seconds, tick then tock (`"v"` 0 or 1; Countdown Chip, `?tick=3`) | 17 dB |
  | `timeup` | the countdown reaches 00:00: a soft glass ding-dong, never an alarm | 12 dB |

  Flicks (1-frame shots, `"flick": true`) get a dry `shutter` click, 6 dB lighter than the kit level.
  Every cut carries a sound (R25 38 of 39 cuts, R26 21 of 25, measured 2026-12-10): a white dip swishes in and out, a
  Focus Pull whooshes in and out, a **Flash In** lands an `impact` (-4 dB in, -8 dB back), a **Light Leak** rides a
  `whoosh` 0.25 s before each cut. Behind Sequence words each land a `thud`; Photo Frames open with a `shutter` (grid) or
  a `whoosh` (strip).
  A Focus Pull (`"transition": "focus"`, R26) gets a soft `whoosh` 0.2 s before the cut, 6 dB lighter; a Triple Stack a
  `split`. The new motion-kit scenes carry their own cues: Event Title a `tick` per line and a `pop` on the pill, Name
  Title a `pop` and a `tick` per role, Number Slam's count-up lands its `thud` at the end of the count.

  - The low sounds (`impact`, `heartbeat`, `stamp`) carry mid harmonics, so they still read on a phone speaker
    (measured above 300 Hz: as loud as `thud` or louder).
  - `riser`, `reverse`, `count` and `lid` build up to their cue, so a hit (`thud`, `impact`) may share it.
  - Listen to them all: `sfx.py --preview kit.wav`; export the WAVs for CapCut or Premiere: `sfx.py --kit sfx_kit/`.

  - **Where:** only on structure: slams, dips to white, pills, cards and the logo.
    - `render.cjs` writes a cue sheet (`<out>.sfx.json`) from the template's own animations.
    - `broll.py --plan-out` gives the b-roll moments.
    - Plain cuts into b-roll stay silent, and so do captions, kinetic type and ordinary cuts.
    - About one sound beat every 2 s at most; a run of ticks counts as one beat.
  - **Level:** each sound is set against the voice's measured loudness (above), and the mix is mastered to
    −14 LUFS. Music, when there is any, sits 18–22 dB under the voice, so SFX sit above the music.
  - **Banned:** cartoon boings, "vine boom" bass drops, record scratches, cash registers, glitch
    stutters (the Glitch Cut's own 0.3 s sound in the Glass UI style is the exception, decision 25), laugh tracks,
    camera-shutter clicks, and any sound on every word.
  - **Other libraries:** Epidemic Sound SFX only when the owner has a commercial plan that covers the
    business account. Keep the same placement and level rules.
