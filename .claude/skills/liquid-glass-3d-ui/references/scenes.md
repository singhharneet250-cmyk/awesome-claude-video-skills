# 3D UI scenes: parameters, defaults and timings

`templates/ui-3d.html?scene=NAME&param=value&…` in `nutrition-hub-white-glass`. Lists use `;` between items and
`|` between an item's name and its line (`items=Whey|Serving size;Creatine|Monohydrate`). Times are seconds from
the start of the scene. Sizes scale with the frame, so every scene also lays out at 16:9 (`--size 1920x1080`).

## Common to every scene

| Param | Default | Effect |
|---|---|---|
| `pair` | (Inter) | `sans`: Anton for big heavy type, Montserrat for the rest (owner, 2026-12-03) |
| `t` | — | freeze on one moment (a still for a browser preview) |
| `kicker`, `text` | per scene | the red kicker and the ink headline (full-screen title, or the card's own words) |
| `source` | — | a bare source line (no glass on small text), required wherever a number shows |

**Overlays only** (`tilt`, `flip`, `phone`, `fold`, rendered with `--transparent`):

| Param | Default | Effect |
|---|---|---|
| `x`, `y` | `0.5`, `0.64` (16:9: `0.68`) | the card's centre as a fraction of the frame: below the chest, on the calm side |
| `slot` | — | `blur`: into the bottom blur band (63–85 % of the height, shrunk to fit); `top`: the top band |
| `scale` | `1` | 0.6–1.2 |
| `hold` | `0.6` | seconds held after the motion before the brand exit (0.4 s ease-in to 98 %) |

Full-screen beats have no exit: they are cut away from like b-roll.

## tilt: Tilt Card (overlay)

| Param | Default |
|---|---|
| `kicker` | `Label check` |
| `text` | `Protein per scoop, not per tub.` (up to 66 px, shrinks so the longest word fits) |
| `sub` | `Read the serving size first.` (empty drops it) |
| `turn` | `left`: the card faces left (its right edge nearer). `right` mirrors it |
| `dur` | `3.2` |

Timing: the card swings in at 0.12 (spring, about 0.6 s to settle) from rotateX 40° / rotateY 36° to 6° / 9°, then
drifts ±2°. Kicker 0.37, headline words 0.42 (55 ms stagger), sub 0.67, red dot 0.57, light sweep 0.67–1.57.
Depths: dot 64 px, headline 46 px, kicker 34 px, sub 22 px in front of the glass.
Sounds: `swish` 0.16 (−6 dB), `sparkle` 0.72.

## flip: Flip Card (overlay)

| Param | Default |
|---|---|
| `front`, `frontlabel` | `Bigger tub, better deal.`, `Myth` (slate cross) |
| `back`, `backlabel` | `Compare the price per serving.`, `Fact` (red check) |
| `at` | `1.6`: when the turn starts. Set it so the Fact lands (at + 0.8) on the spoken word |

Timing: in at 0.1 (rotateX 34° → 4°), turn `at` → `at + 0.8` (ease in-out, a 46 px lift and 8° tip at the middle),
check badge on landing, light sweep on the Fact. Length `at + 2.2`.
Sounds: `pop` 0.12, `myth` 0.45, `swish` at `at` (−6 dB), `fact` at `at + 0.76`. Render with `--blur 3`.

## phone: 3D Phone (overlay)

| Param | Default |
|---|---|
| `side` | `right`: the phone stands right of the speaker and turns toward them; `left` mirrors (overlay only; full screen it is centred) |
| `items` | `Whey protein\|Serving size;Creatine\|Monohydrate;Electrolytes\|Sodium per serving;Multivitamin\|Daily value;Fish oil\|EPA + DHA;Oats\|Fibre per serving;Peanut butter\|Ingredients` (up to 9) |
| `pick` | `Fish oil`: the row that is tapped (the feed scrolls to bring it to the middle) |
| `kicker`, `text` | `MY LIST`, `Your stack` (the screen's own header) |
| `notify` | `Added to your list` (the banner) |
| `screen` | a real screenshot (absolute path). The screen then scrolls through it; no tap |
| `dur` | `4.4` |

Timing: turns in 0.08 (from 50° to 16°, sliding in from its side), feed scrolls 1.15–2.05, touch arrives 1.85,
tap 2.35 (press, ripple, red check, red ring on the row), banner drops 2.8.
Sounds: `swish` 0.1, `scroll` 1.15, `tap` 2.35, `notify` 2.8.
Size: 300 px wide over footage (bottom about y 1467), 470 px full screen (380 px at 16:9).

## fold: Fold Reveal (overlay)

| Param | Default |
|---|---|
| `kicker`, `text` | `Label check`, `Three things to check.` |
| `items` | `Serving size per scoop;Ingredients in order;Batch code and expiry` (2–5 rows, `;` between) |
| `y` | (none) the card's bottom sits on 77.5 % of the height (y 1488), its top no higher than 42 % |

Timing: header in at 0.1; row *i* unfolds at 0.62 + 0.36·*i* (0.62 s, from folded up behind the row above),
check pops at +0.4. Length: last row + 1.8.
Sounds: `pop` 0.12, `tick` per row.

## stack: Layer Stack (full screen)

| Param | Default |
|---|---|
| `kicker`, `text` | `Label check`, `Read it layer by layer.` |
| `items` | `Brand\|Front of pack;Serving\|Size and count;Ingredients\|In order of weight;Batch\|Code and dates` (top to bottom, up to 5) |
| `pick` | `Ingredients` (a name, a number from 1, or `none`) |

Timing: sheets drop from the bottom up at 0.45 + 0.2·*k* (spring), each label slides in 0.2 s after its sheet;
the pick at the last drop + 0.75: the others dim to 45 %, red dot and light sweep on the pick. Slow drift of the
whole stack (rotateZ −43° → −37°). Length: pick + 1.5.
Sounds: `drop` per sheet (a run), `tick` on the pick.

## carousel: Card Carousel (full screen)

| Param | Default |
|---|---|
| `kicker`, `text` | `Your stack`, `One thing to check first.` |
| `items` | `Whey\|Protein per scoop;Creatine\|Monohydrate;Omega-3\|EPA + DHA;Vitamin D3\|IU per serving;Electrolytes\|Sodium + potassium;Multivitamin\|Daily value` (3–8) |
| `pick` | `Creatine` (a name or a number from 1) |

Timing: the ring turns 3–5 steps (one card each: 0.38 s ease in-out, 0.1 s rest) from 0.55 and lands on the pick,
which lifts 24 px and takes the red dot; the others dim. Length: landing + 1.5.
Sounds: `whoosh` 0.2 (−8 dB), `tap` per step, `pop` on landing. Render with `--blur 3`.

## bars: 3D Bars (full screen)

| Param | Default |
|---|---|
| `kicker`, `text` | `Protein per scoop`, `Compare per scoop.` |
| `items` | `Brand A\|24;Brand B\|21;Brand C\|27` (name\|value, up to 5; decimals are kept as written) |
| `unit` | `g` |
| `pick` | the largest value (a name, or `none`) |
| `source` | **required**. Without it the frame shows a red `EXAMPLE NUMBERS` warning and the QA sheet fails |

Timing: bar *i* grows from 0.5 + 0.14·*i* over 1.0 s while its number counts; the pick turns red 0.3 s after the
last bar lands. Length: + 1.5.
Sounds: `count` (lands when the numbers land), `tick` on the red.

## prism: Word Prism (full screen)

| Param | Default |
|---|---|
| `words` | `Read.,Compare.,Choose.` (2–4, comma separated; the last one is red) |
| `kicker` | `Before you buy` |
| `text` | (none) an optional headline above |

Timing: in at 0.15; each word holds 0.62 s; each roll takes 0.6 s (ease in-out). Length: last roll + 1.3.
Sounds: `pop` 0.16 (−3 dB), `swish` per roll (−8 dB), `tick` on the last word. Render with `--blur 3`.
