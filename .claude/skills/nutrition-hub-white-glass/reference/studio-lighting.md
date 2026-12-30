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
