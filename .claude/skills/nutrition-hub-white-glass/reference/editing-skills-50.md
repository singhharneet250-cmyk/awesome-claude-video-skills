# The 50 editing skills, and where each one lives in our kit (R43, 2026-12-27)

From the owner's reference reel "Learn these Editing Skills" (10.8 s, 720x1280): five groups of ten. Its own advice is to
pick one and get good at it in a week, so a reel uses the few that serve it, never all fifty. **New** = built on 2026-12-27.
The colour correction, the light window, the ramp and the room tone are offered on a still or a sample first (decision 14).

## Colour
| # | Skill | Ours |
|---|---|---|
| 1 | Scopes | **New** `grade.py scopes`: parade, vectorscope, numbers |
| 2 | Log to Rec.709 | the BT.709 conversion (decision 29), asked first |
| 3 | White balance matching | `takes.py build --match` across takes; **new** `grade.py auto --like` across reels, by the skin |
| 4 | Exposure matching | `takes.py build --match`; the face check in `preflight.py` |
| 5 | Skin tone line | **New** `grade.py auto`: the skin's hue to 123 degrees, 8 at most; its lightness is never changed |
| 6 | Contrast curves | **New** `grade.py auto`: a curve that turns on the skin |
| 7 | HSL secondaries | **New** `"colors"` in look.json: one colour's hue, strength or light, the rest untouched |
| 8 | Power windows | **New** `grade.py window`: a soft oval of light on the face, 1.15 at most |
| 9 | Matching drone to camera | the same `--match`; no drone footage so far |
| 10 | A look you can repeat | **New** look.json and look.cube, used again with `--like` |

## Sound
| # | Skill | Ours |
|---|---|---|
| 1 | Room tone | **New** `roomtone.py`: made from the take's own pauses |
| 2 | Dialogue EQ | `voice.py` |
| 3 | Loudness targets | `encode.py`, -14 LUFS; `qa.py` checks it |
| 4 | J and L cuts | `"nat"`, `"j"`, `"l"` on a b-roll entry |
| 5 | Foley layering | the kit's lid, rattle, fizz, drop, tap, shutter (`sfx.py`), on the action they belong to |
| 6 | Risers and impacts | `riser`, `reverse`, `impact`, `boom`, `thud` |
| 7 | Ducking music | `score.py`, `tempo.py` |
| 8 | Cutting music to the phrase | `score.py --cuts` |
| 9 | Silence as a beat | the hush before a hit (`tempo.py`) |
| 10 | Panning | set per sound inside `sfx.py`; the voice stays in the middle |

## Pacing
| # | Skill | Ours |
|---|---|---|
| 1 | Cutting on motion | place the join on a gesture; `takes.py` picks the joins |
| 2 | Letting a shot breathe | the slow parts are chosen, not left over: hold the main point |
| 3 | Rhythm over beat | cut on the spoken word first, the music second |
| 4 | The first 2 seconds | the hook checks in `timeline.py direct` |
| 5 | Varying shot length | **New** check in `timeline.py direct` |
| 6 | Speed ramps with a reason | **New** `ramp.py`: b-roll without speech only, once or twice a reel |
| 7 | Building to a peak | direction.md §2, the payoff at 60-75 % |
| 8 | Match cuts | `effect-names.md` |
| 9 | Cutting the boring 10% | **New** check: `direct` names the slowest seconds to watch first |
| 10 | Ending on a loop | direction.md §5 |

## Motion text
| # | Skill | Ours |
|---|---|---|
| 1 | Easing curves | `motion.md` |
| 2 | Kerning and tracking | Inter Display with close letters (`inter-tight`) |
| 3 | Hierarchy | big word, lead at half size, bare small text (decision 17) |
| 4 | Safe zones | the reel check (`timeline.py verify`) |
| 5 | Timing to speech | word times from `transcribe.py` |
| 6 | Motion tracking | `motion_track.py`, `person_track.py` |
| 7 | Masking behind objects | the words behind the head |
| 8 | Font pairing | one family in reels (decision 37); pairs on covers |
| 9 | Motion blur on type | `render.cjs --blur 4` |
| 10 | Knowing when to cut text | captions stop when a big word says it (decision 6) |

## Story
| # | Skill | Ours |
|---|---|---|
| 1 | Opening on the payoff | show the result in the first 2 s, then explain: an option for the three hooks in the brief |
| 2 | Shot order | the shot list in the Director's brief |
| 3 | Open loops | direction.md §1 |
| 4 | Picking the hero shot | one shot carries the reel: name it in the brief, and give it the most room |
| 5 | Reveals | Card Turn, reverse swell, words behind the head |
| 6 | Contrast | loud beside quiet, full screen beside plain face, wrong beside right |
| 7 | Emotional arc | problem, worry, answer, relief: one word for each beat in the brief |
| 8 | Cutting the shot you love | if a shot doesn't serve the takeaway it goes, however good it looks |
| 9 | An ending that lands | the call to action on a finished sentence |
| 10 | Story before style | the takeaway is written before any effect is picked |

## The reel's own style: the Typed List

**Measured:** one static talking head and one block of bare white text beside the head for the whole 10.8 s. The title never
moves; the list under it changes on each spoken group word (1.6, 3.0, 4.2, 5.6 and 7.0 s). A line starts about every 0.06 s and
wipes in from the left in about 0.13 s with a soft edge, ten lines in under 0.7 s; the old list goes in one frame. Nobody can read ten
lines in 1.4 s: that is the trick, people pause or save the reel, and the last line says so ("Save this for your next edit").

**Made ours:** `templates/type-list.html`, in Inter Display, dark words on a pale wall, the group in the role colour, 5
lines at most at 50 px so it can really be read. **Left out:** the ten-line wall of small text and its glow.
