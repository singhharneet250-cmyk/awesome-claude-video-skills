# Studio lighting: read the light, then edit with it

*(owner, 2026-12-29: "Blue purple is the side light", "Also add skill to understanding studio lighting setup")*

A coloured light on the speaker is a choice, not a fault. Read it first, keep it, and let the room, the words and the grade agree with it.

```
python3 scripts/light_read.py take.mov --at 1,3,5 --sheet light.png --json light.json
```

It prints the side light (side, colour, strength), the key (side, ratio, pattern), the face's brightness and the `--bg glass:` room
that agrees. "Left" and "right" are the picture's. Look at the sheet too: an open jacket or a print can fool the numbers.

## What each light does

| Light | Where it stands | What it does | How to see it in a take |
|---|---|---|---|
| Key | 30-45° to one side, a little above the eyes | shapes the face; the main light | the brighter cheek; the catchlight in the eyes at 10 or 2 o'clock |
| Fill | the other side, softer or further away | opens the shadows | the darker cheek still shows detail |
| Side or kicker (often coloured) | 90-120° to the side, just out of frame | a coloured edge on the cheek, collar and sleeve: depth and mood | one sleeve and the collar carry a colour the middle of the garment doesn't |
| Hair or rim | behind and above | lifts the turban and shoulders off the wall | a thin bright line on the outline |
| Background | on the wall | separates the speaker, sets the mood | the wall is brighter or coloured in one place |

| Pattern (key : shadow) | Ratio | Feels like | Good for |
|---|---|---|---|
| Flat or beauty | under 1.25 | clean, friendly | how-to, product talk |
| Loop or 45-degree | 1.25-2.2 | natural | most talks |
| Rembrandt | 2.2-4 | serious | warnings, myths |
| Split or rim | over 4 | dramatic | a short hook only |

## How the edit follows the light

1. **The room.** With a coloured side light, a dark glass room takes that colour and that side:
   `--bg "glass:wave:#4E47FF:left"`. A teal room behind a violet edge looks cut out, because the light on the sleeve has no source.
   Without one, the room is free and its light is picked against the turban (`contrast`).
2. **The grade.** Never neutralise a coloured side light with white balance: balance on the key-lit cheek, not on the collar. Lift a
   dark face with `--correct "curves=all='0/0 .45/.52 1/1'"` (the speaker only).
3. **The words.** Words over the lit side need the most contrast: white, orange and yellow read on blue and violet; blue words go to
   the dark side or solid. Red on violet is weak: use orange for the topic and keep red for one warning.
4. **Glass cards** pick up the room by themselves. Keep their icon tiles.
5. **Across takes.** The side light must sit on the same side in every take; a mirrored or missing one shows on the cut.

## Setups to film with (phone, small shop)

| Setup | Lights | Settings |
|---|---|---|
| **Violet edge** (the owner's, 2026-12-29) | soft white key in front, 45° up; blue-violet tube or RGB light at 90-110° on the picture's left, 1 m away | the edge about as bright as the key on the sleeve, not on the nose |
| **Teal edge** | the same, tube on teal | best against a maroon turban |
| **Clean shop** | one big soft white light or a window in front, shelves behind | everything one colour temperature |
| **Serious** | key at 60-70°, no fill, a weak edge behind | for warnings and myths |

Before every shoot:
- Lock exposure and white balance on the face (long press on the iPhone, AE/AF lock); a coloured light makes auto white balance drift.
- Set the key to 5000-5600 K and the camera to the same. Switch off orange ceiling lamps, or they fight the side light.
- Keep the coloured light off the nose and the far cheek, or the skin turns muddy. Move it further behind.
- Stand 1.5-2 m from the wall, so the wall can go darker than the face.
- Watch the collar: a white collar shows the true colour of every light, and clips first.

## The 14 named lights (R46, 2027-01-02, owner's reel link)

One subject, one room, one camera; only the light changes. Say the name and you get that light:
`scripts/light_rig.py cut.png OUT --lights "red,blinds"` ray traces it on a real product (the label stays the product's own photo).
For a person, film it: the last column is the setup for a phone. Never repaint a light on a face in software.

| # | Light | Feels | Use it for | How to film it with a phone |
|---|---|---|---|---|
| 01 | High key | bright, clean | offers, new stock, how-to | two big soft lights or a window in front, a white wall lit too |
| 02 | Low key | serious, strong | warnings, myths | one small light from the side, everything else off, a dark wall |
| 03 | Top light | quiet, important | the big question | one lamp straight above and slightly in front; lift the chin or the eyes go black |
| 04 | Rim light | premium edge | product reveal | two lamps behind, left and right, out of frame; a white card in front |
| 05 | Neon | night gym | pre-workout, energy | a pink tube on one side, a cyan one on the other, room dark |
| 06 | Under light | strange, tense | fake products, scams | a phone torch below the product through a tissue; on a face only as a joke |
| 07 | Silhouette | mystery | "guess what it is" | one strong light on the wall behind, nothing in front |
| 08 | Golden hour | warm, hopeful | morning, diet, success | film in the last hour before sunset, sun from the side |
| 09 | Blinds | detective | "asli ya nakli?" | sun or a bare lamp through a window blind or a cut cardboard sheet |
| 10 | Candlelight | close, warm | Diwali, home remedies | two or three small warm lamps low in front; candles away from cloth and hair |
| 11 | Moonlight | calm, night | sleep, casein | one blue-white lamp high at the side, room dark |
| 12 | Passing light | moving, restless | a hook, fast cuts | walk a torch across in front, left to right, in 1 second |
| 13 | Red | danger, heat | side effects, mistakes | one red tube or gel; keep a weak white light on the label |
| 14 | Volumetric | beams in the air | hero shot, launch | one hard lamp behind and above, a little incense smoke away from the smoke alarm |

- One light for one feeling; 2-3 in a reel, never all 14 unless the lights are the topic.
- In 04, 05, 06, 07, 11 and 13 the label loses its own colours or its words: show the pack once in 01 or 08 too.
- `light_rig.py` grades by itself: haze lifts the blacks, so each picture is put back to true black; the hue is not touched.
