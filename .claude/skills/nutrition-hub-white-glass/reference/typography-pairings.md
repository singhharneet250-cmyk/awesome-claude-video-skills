# Typography pairings and font styles (owner's references, 2026-12-03)

The owner sent 10 screenshots: a font-pairing chart (three copies, one with an extra row), a sheet of ten pairings, an
"Old Money" sheet and five Pinterest specimen pages. The owner asked: "Add these typography and fonts style in your
memory". This file is that memory. The screenshots are not in the repo, because they are other people's specimen
artwork and the repo is public.

**The house faces are the default** (SKILL.md §3; CLAUDE.md decision 5): Inter for everything; Instrument Serif Italic for one
accent word; Bebas Neue for the slam word; captions in Inter Bold with no serif words.

What follows is a library of upgrades (SKILL.md decision 15, owner 2026-12-03: "Make my rules flexible for upgrades").
Offer a pairing from it on a cover, title card, thumbnail or end-card line as **Upgrade** next to **Current**, on the same
preview still. Once the owner picks it, use it: one pairing per video, and only fonts that are free for business use
(owner, 2026-12-03: "Only add if they are free to use").

Examples rendered on 2026-12-03 used 14 free OFL fonts from npm `@fontsource/*` 5.3.0:

- Sheets: Bodoni Moda + Outfit, Playfair Display + Pinyon Script, Anton + Montserrat, Anton + Mrs Saint Delafield, Outfit
  + Libre Baskerville, Bodoni Moda + Great Vibes, Josefin Sans + Parisienne, Leckerli One + Didact Gothic.
- On the protein cover: A Bodoni Moda + Outfit, B Anton + Parisienne, C Playfair Display + Great Vibes.

## 1. The pairing rules (the owner's chart)

| Pairing | Verdict | Chart's example | In our system |
|---|---|---|---|
| Serif + Sans-serif | ✓ | MIRADOR (didone caps) over OUTFIT (small, tracked sans caps) | Instrument Serif accent word in an Inter headline |
| Serif + Script | ✓ | Times New Roman (bold, tight) over Citadel Script | — (needs the owner's pick of a script) |
| Sans-serif + Sans-serif | ✓ | HELVETICA (heavy caps) over SF Pro (small, light grey) | Bebas Neue slam + Inter (the AUKHA cover: slam + caption line) |
| Sans-serif + Script | ✓ | EXTENDA (condensed heavy caps) crossed by Arinttika Signature | Bebas Neue crossed by a script (owner's pick) |
| Sans-serif + Serif | ✓ | Bauhaus (geometric) over Baskerville (small) | Inter headline + Instrument Serif Italic |
| Script + Script | ✗ | Restaglick + Bromolck | never |
| Serif + Serif | ✗ | Sinethar + England Hand | never |

The two ✗ examples on the chart don't show their own labels: Restaglick and Bromolck are display serifs, and Sinethar
and England Hand are both scripts. Keep the rules and ignore those two examples.

### What the good pairings share (read from all ten screenshots)

- **One loud face, one quiet face.** The hero word carries the character (a didone, a swash serif, a script or a
  condensed heavy sans). The partner is plain: small, often capitals, tracked out (MIRADOR / OUTFIT, Amoresa /
  HARMATTAN, The Seasons / BEAUTIFULLY DELICIOUS, Bodoni FLF / DIDACT GOTHIC). Ours: the partner line is our kicker
  style (Inter 600–700, capitals, +0.14–0.20em).
- **Contrast in at least two ways**: classification (serif vs sans vs script), weight (heavy vs light), width
  (condensed vs wide), case (capitals vs lower case) or tone (ink vs grey or red). Two faces that differ only a
  little look like a mistake.
- **Size ratio**: the partner is about 15–35% of the hero's cap height.
- **Overlap lockups**: a script crosses the lower third of a heavy word (EXTENDA + Breathing, Old Money, Black Mango +
  New Icon Script, Perandory + Burgues Script). The script is lighter, in a second tone, and its swash runs past the
  hero word's edges. On video: script at least 90 px tall at 1080 wide, never over the face, never over busy footage
  without a calm ground (the bottom blur band, the glass or the porcelain stage).
- **Swash and ligature serifs** (Healing, Black Mogan, Brightglow, Brilliantly, Calora): use the alternates on one or
  two letters only (the first capital, one descender or ascender), never on every letter. They read as luxury,
  beauty and fashion, so on a fitness or nutrition reel they suit a soft, premium beat at most.
- **At most two families in a frame.** With Inter captions on screen, the title pairing is Inter + one display face.
- **Never** a script or swash face for numbers, units, captions, body copy or source lines (§3 already keeps numbers
  in Inter so they read instantly).

## 2. The fonts in the screenshots, by look

| Look | Fonts (as named in the screenshots) |
|---|---|
| High-contrast didone, "old money", fashion | Mirador, Times New Roman, Bodoni FLF, Playfair Display SC, The Seasons, Perandory, Brasika, Kelin Eator, TAN New York |
| Swash and ligature display serif | Healing (Canva font), Black Mogan (Flawless & Co), Brightglow (Sweetest Goods), Brilliantly (Letterhend Studio), Calora (Say Studio), Restaglick, Black Mango |
| Thin, wide display (serif or sans) | Blosta, Arcadian, Safira March |
| Condensed heavy sans | Extenda |
| Geometric display sans | Bauhaus, Adigiana |
| Formal copperplate script | Citadel Script, Symphony, Sloop Script, New Icon Script, Amoresa, Burgues Script |
| Signature and brush script | Arinttika Signature, Breathing, Gistesy, Lemon Tuesday |
| Casual retro script | Leckerli One, Dreaming Outloud Script, Handsome, Sinethar, England Hand |
| Quiet partner sans | Outfit, SF Pro, Helvetica, TT Chocolates, Trend Sans One, Harmattan, Didact Gothic, Montserrat, Source Sans Pro, Josefin Sans |
| Partner serif | Baskerville, Libre Baskerville, Times New Roman MT, Sanchez (slab), Bromolck |
| Partner shown in tracked capitals | Beautifully Delicious (under The Seasons) |

### Licences

- **Free for business use** (SIL Open Font License, on Google Fonts): Outfit, Leckerli One, Harmattan, Didact Gothic,
  Montserrat, Playfair Display SC, Libre Baskerville, Source Sans Pro (now Source Sans 3), Sanchez, Josefin Sans.
- **Everything else is commercial or not confirmed.** These come from marketplaces (Creative Market and similar),
  Canva Pro, Monotype (Times New Roman, Helvetica, Baskerville, Bauhaus, Citadel Script, England Hand) or Apple (SF Pro
  is licensed for Apple-platform interfaces only). Many specimen pages offer a free "personal use" demo, which does not
  cover a shop's reels. Don't use any of them until the owner buys a licence or a free business licence is confirmed
  on the font's own page.

## 3. Free look-alikes for when the owner asks for a look

All SIL OFL, on Google Fonts. Anton and Montserrat are installed (`assets/fonts/`, 2026-12-03): the owner picked sans +
sans for covers, and `cover-9x16.html?pair=sans` uses them. The others aren't installed yet. When one is first used,
put it in `assets/fonts/` with its `OFL-*.txt`, as was done for Bebas Neue and Instrument Serif.

| Look in the screenshots | Free face |
|---|---|
| Didone / old money (Mirador, Bodoni, The Seasons) | Playfair Display (and SC), Bodoni Moda |
| Swash display serif (Healing, Black Mogan, Brilliantly) | No close free match. Instrument Serif Italic (installed) is the nearest calm option |
| Condensed heavy sans (Extenda) | Bebas Neue (installed), Anton, Oswald |
| Geometric (Bauhaus, Adigiana) | Outfit, Josefin Sans |
| Formal script (Citadel, Symphony, Amoresa) | Pinyon Script, Great Vibes, Parisienne |
| Signature script (Arinttika, Breathing, Gistesy) | Mrs Saint Delafield, Ms Madi |
| Quiet partner sans (Outfit, SF Pro, Trend Sans One) | Inter (house), Outfit, Montserrat, Josefin Sans |
| Partner serif (Baskerville) | Libre Baskerville |

Read the licence file in the download before using any face, even from Google Fonts.
