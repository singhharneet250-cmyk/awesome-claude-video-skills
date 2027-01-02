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

## 0. The director's role (owner, 2026-12-19: "Now make yourself a director of my reels"; decision 34)

Claude directs every reel from the idea to the post, not only the edit of what arrives. The owner approves at two
gates: the brief before the shoot, and the plan before the render. The fixed rules don't move (plan first, no render
unasked, units and sources, no cure claims, nothing paid without the OK, the original logo, privacy).

1. **The slate.** A running list of the next reels, 3 at a time, each with a working title, the one takeaway, the
   hook line and the series it belongs to. Built from the shop's questions and topics, never repeating a reel already
   made (the `*-Publishing` folders in the reels repo list them). Offered whenever a reel is delivered or the owner
   asks what's next. With vidIQ connected *(2026-12-21)* and the owner's OK on the credits, each topic is checked against what is trending and
   the outlier Shorts in health and supplements, and the review after posting reads the channel's own numbers there once the owner has linked the channel.
2. **The Director's brief** (one page, before the shoot), for the reel the owner picks:
   - **Idea:** the one takeaway in a sentence, who it is for, and the series.
   - **Three hooks**, one recommended: the first line (Roman Punjabi, 8 words or fewer), the picture in the first
     1.5 s (§1 below), the sound on frame 0.
   - **Script in beats:** 30-50 s, 7 beats or fewer; each beat a spoken line and what is on screen (card, effect,
     b-roll). Every number with its unit and source on screen; the varied-diet line on supplements, the doctor line
     where health conditions come in (§8 of SKILL.md). It is a draft in the owner's own way of speaking: the owner
     says it in their words.
   - **Shot list:** the A-roll (chest-up 9:16, eye level, a window or soft light in front, the phone close or a lav
     mic, a quiet room, the plain wall or the shelves with room beside the head for cards), each beat as its own take
     with a second try, and the b-roll to film (6-8 s each, steady, no people without consent) or to upload
     (decision 23). The script's beats become the take picker's `script.txt` (`takes.py pick`, decision 35,
     2026-12-19), so the best read of every beat is picked by the script, and a restarted line needs no new take.
   - **Delivery:** the energy, the pause before each number, where to point, and a real smile on the last line (the
     cover frame, decision 32).
   - **The edit idea:** the Director's cut in a line (style, look, colour, effects, music mood) and the cover line.
3. **The Director's cut** (at the plan). Claude makes every creative call: style, look, font, colour, voice A or B and
   the throw words, the effects and moves, the music, the end card, the cover. Each is shown on the plan stills, and the
   plan card's first option, **Director's cut (recommended)**, approves them all in one tap; the owner can change any
   item. A new effect or tool in the cut is shown on a still first, so the OK covers it (decision 29).
4. **After posting.** When the owner shares the numbers (views, average watch time, the retention graph, saves,
   shares, comments), a short review: where people stayed, where they left (by second, against the beat chart), and
   what changes in the next reel. Only the owner's numbers: none invented, and no promise of reach.

## 0.5 Every reel its own mix (owner, 2026-12-22: "Add everything in your direction skills", "So you can make every video unique in their own way")

Every piece in every kit is in one catalogue, sorted by the job it does, and each reel gets its own mix from it
(`scripts/director.py`; it runs inside `timeline.py direct` and `plan`).

1. **Pick a world first.** A world is a whole look (room, type, font, music, cuts): Light Room, Night Collage, Real Room
   Colour, Glass Lab, Paper Story, Pro Editor, Night Grid, White Studio, UI Flow, Clean Cards. The picker offers the one the
   last reels did not use; `"world": "ui-flow"` in edit.json keeps one. The owner's style and look questions still stand.
2. **Then a piece per line, by its job.** It reads the spoken lines (hook, warning, label, number, question, compare, time,
   answer, people, product, list, call to action) and proposes a different piece for each, new ones first, with a second
   choice beside it. Take 5-8 of them; the speaker's face carries the rest.
3. **The 35 % rule** (set aside during the signature run, decision 39, 2027-01-02: there about 70 % of the picks are
   the signature pieces and 1-2 are fresh). At most 35 % of a reel's pieces may be in the reel before it. The Director's report shows the share as a
   tip and names what to swap. Captions, the smooth zoom and other signature parts don't count. Measured when it was built: v2
   of the pre-workout reel shared 92 % of its pieces with v1, v3 58 % with v2.
4. **It remembers.** Every final render is logged in `reel-history.json` in the private reels repo; a patch only updates its row.
5. **The rules win over the picker.** A new piece is shown on a still first (decision 29), a number needs its unit and
   source, and the owner's ask beats any pick.

`python3 scripts/director.py catalog` lists every piece and where it was last used; `picks edit.json` proposes one reel's mix.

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
| Montage burst (tip) | 3+ quick shots (0.35-0.5 s) in the last 8 s before the CTA (R25 12 in 4.1 s, R26 9 in 3.7 s) |
| Rule check | `timeline.py check` has no FAIL |
| Varied shot length (tip) | the spread of shot lengths is 35 % of their average or more (R43, 2026-12-27) |
| The slowest 10 % (tip) | names the seconds with the fewest new pictures, words and sounds, to watch and cut first (R43) |
| Unique (tip) | 35 % or less of the pieces shared with the last reel (§0.5, 2026-12-22); in the signature run, about 70 % signature and 1-2 fresh (decision 39) |
| Polish: colour across the takes (tip) | the colour jump at every take join under 4 ΔE (decision 35, 2026-12-19) |
| Polish: J and L cuts (tip) | a cutaway with its own sound has `"nat"`, `"j"` and `"l"` |
| Polish: a sound on every cut (tip) | every b-roll cut has a transition sound or an sfx cue (R25 97 %, R26 84 %) |
| Polish: reel check before the render (tip) | rules and the card floor pass; `render` runs `verify` on the film after |

Tips print as TIP and don't change the score. Run it after every plan change; show the owner the report with the beat chart.
