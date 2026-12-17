# Direction: the director's playbook for attention (owner, 2026-12-03)

The owner asked for "direction skills" and a "director skill for editing improvement": every reel is directed for
attention before it is edited, and checked by `timeline.py direct edit.json` (the Director's report) before the beat
chart goes to the owner. The rules come from the owner's 24 reference reels (`style-references.md`, R1–R24, measured
frame by frame) and the deep research on them (captions near the speaker help; most "retention rules" are platform
self-report or creator folklore, so the targets below are craft targets, not promises).

Liquid Glass still wins: no zoom punches, flash frames or glitches; whips only as the Whip Slide on a join between takes
(owner, 2026-12-03); every number with a unit and a source.

**Moves (owner, 2026-12-03).** A Whip Slide on 2-3 joins that change topic turns jump cuts into energy (R3); a Slide
Aside and Back gives one spoken two-word phrase the whole open side (R3 "WEIGHT TRAINING"). Both count as new pictures
and sound beats in the Director's report. Never under a glass card or a lockup, never across a join (slide aside).

## 1. The hook (0–1.5 s): earn the next second

| Do | Measured in the refs | Our tools |
|---|---|---|
| Speak the hook from frame 0, no intro, no logo | all voiced refs | trim to the first syllable (piece prep) |
| A pattern interrupt on frame 0: sound and picture together | R24 B&W + selection box, R19 number slam | `sfx` **boom** at 0.0; Glass Halo, Word Behind or Depth Scatter |
| The hook word big, filling on its spoken syllable | R24, R19, R23 (±0.03–0.13 s) | lockup caption `fill`, Slam Hook |
| A riser into the hook word and a hit on it | R19, R20, R21 | `sfx` riser + thud on the same cue |
| An open loop: a question or a surprising number the reel answers later | R0/R19 "record", R21 "tip three could save you thousands" | script beat; lockup punch |
| First visual change by 1.5 s | all five R19–R23 | any beat, lockup or overlay start, or an effect's word landing (`word_at`, counted since 2026-12-14) |

## 2. Retention: keep changing, keep promising

- **A new picture every 1.5–2.5 s** in the body (R19 1.5–1.9 s, R22 1.0–1.2 s, R23 1.0–1.4 s). A jump cut between
  clips, a lockup caption swap, a card popping in or a beat all count. Nothing still for more than 3 s.
- **A re-hook every 5–7 s:** a new question, a number, a "but", a reveal. Mark it with a beat (card, big word, sound).
- **Show what you say:** a related graphic within 0.5 s of each concrete noun or number (R23): Icon Row, Card Fan,
  Selection Frame, Fill Dial, real product photos.
- **One idea per beat, one focal point per frame:** never a card and a big word fighting for the same zone.
- **Escalate:** each beat a little bigger than the last (problem → stakes → proof → payoff).
- **Payoff at about 60–75 %** of the length, then the call to action.

## 3. Sound direction

- **boom** on frame 0; **riser → thud** into the hook word; **whoosh** on scene changes; **pop / tick** on each card
  element; **swish** into the end card; **glass** on the logo.
- 2–5 sound beats per 10 s; never one on every word (R20's clicks are the counter-example).
- Original music 18 dB under the voice (owner), swells into each scene change (`score.py --cuts`), resolving on the logo.
- Optional: drop the music for 0.5 s before the key number, back with a whoosh on it (R19).

## 4. Text direction

- Lockup captions (lead-in + punch) low, over the bottom blur band (owner, 2026-11-30); the punch fills on its word.
- Never repeat on a caption what a card already says; hand over to the card.
- Big words: 1–3 words, ≥ 75 px from the sides, inside 13.5–78 % of the height.

## 5. The ending

- The call to action in the last 3–4 s, spoken and on screen (Follow card), then the end card when the owner wants one.
- Or a loop: the last line leads back into the first (R20).

## 6. The Director's report (`timeline.py direct edit.json`)

Scores the plan out of 100 and lists fixes with timestamps:

| Check | Target |
|---|---|
| Hook: a sound on frame 0 | a boom / thud / whoosh at 0–0.1 s |
| Hook: a visual element in the first 0.5 s | an overlay, effect or lockup starting by 0.5 s |
| First visual change | by 1.5 s |
| Longest stretch with no new picture | ≤ 3 s (jump cuts listed in `"cuts"` count) |
| Average picture change | ≤ 2.5 s |
| Re-hooks | a beat (card, big word, effect, b-roll) at least every 7 s |
| Sound beats | 2–5 per 10 s, none closer than 0.15 s |
| Caption cover | captions or lockups on screen for ≥ 55 % of the reel |
| Call to action | a CTA card or end card in the last 4 s |
| Cut pace (tip) | a cut every 4 s or less (R25 every 2.2 s, R26 every 1.8 s; measured 2026-12-10) |
| A sound on every cut (tip) | every b-roll cut has a transition sound or an sfx cue (R25 97 %, R26 84 %) |
| Montage burst (tip) | 3+ quick shots (0.35-0.5 s) in the last 8 s before the CTA (R25 12 in 4.1 s, R26 9 in 3.7 s) |
| Rule check | `timeline.py check` has no FAIL |

Tips print as TIP and don't change the score. Run it after every plan change; show the owner the report with the beat chart.
