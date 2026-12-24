# Bundled accent fonts

The owner approved two accent faces on 2026-11-25. They are bundled here so renders
never fall back to another font. Inter stays the main typeface; see SKILL.md §3.

| File | Family | Use | Licence | Source |
|---|---|---|---|---|
| `InstrumentSerif-Italic.ttf` | Instrument Serif Italic | One orange accent word per line | SIL OFL 1.1 (`OFL-InstrumentSerif.txt`) | Google Fonts (fonts.gstatic.com, v5); licence text from npm `@fontsource/instrument-serif@5.3.0` |
| `BebasNeue-Regular.ttf` | Bebas Neue | One-word condensed slams | SIL OFL 1.1 (`OFL-BebasNeue.txt`) | Google Fonts (fonts.gstatic.com, v16); licence text from npm `@fontsource/bebas-neue@5.3.0` |
| `Anton-Regular.ttf` | Anton | The cover's slam title, the loud half of the owner's sans + sans pairing (2026-12-03) | SIL OFL 1.1 (`OFL-Anton.txt`) | github.com/google/fonts `ofl/anton` (main, 2026-12-03) |
| `Montserrat-Variable.ttf` | Montserrat (variable, weights 100-900) | The cover's quiet line: tracked capitals (2026-12-03) | SIL OFL 1.1 (`OFL-Montserrat.txt`) | github.com/google/fonts `ofl/montserrat/Montserrat[wght].ttf` (main, 2026-12-03) |
| `InstrumentSerif-Regular.ttf` | Instrument Serif (upright) | The upright condensed serif of R28's "Viral" and R29's "BRANDING": Side Panel's big line, and the big word behind the head on `--font serif` (an option per video, 2026-12-10) | SIL OFL 1.1 (`OFL-InstrumentSerif.txt`, the same family and version as the italic) | github.com/google/fonts `ofl/instrumentserif` (main, 2026-12-10) |
| `Poppins-{Regular,Medium,SemiBold,Bold,ExtraBold}.ttf` | Poppins 4.004 | A face per video for cards and captions (decision 26, 2026-12-11) | SIL OFL 1.1 (`OFL-Poppins.txt`) | github.com/google/fonts `ofl/poppins` (main, 2026-12-11) |
| `PermanentMarker-Regular.ttf` | Permanent Marker 1.0 (capitals only) | The keyword of the Comment CTA in `blend-kit.html` (R32, 2026-12-18), the reference's marker word; never for units or numbers with units | Apache License 2.0 (`LICENSE-PermanentMarker-Apache2.txt`), free for business use | npm `@fontsource/permanent-marker@5.3.1` (WOFF2 unpacked to TTF with fontTools, 2026-12-18) |
| `Outfit-Variable.ttf`, `Outfit-{SemiBold,Bold}.ttf` | Outfit 1.100 | A face per video (decision 26) | SIL OFL 1.1 (`OFL-Outfit.txt`) | github.com/google/fonts `ofl/outfit/Outfit[wght].ttf` (main, 2026-12-11) |
| `PlusJakartaSans-Variable.ttf`, `PlusJakartaSans-{SemiBold,Bold}.ttf` | Plus Jakarta Sans 2.071 | A face per video (decision 26) | SIL OFL 1.1 (`OFL-PlusJakartaSans.txt`) | github.com/google/fonts `ofl/plusjakartasans/PlusJakartaSans[wght].ttf` (main, 2026-12-11) |
| `Montserrat-{SemiBold,Bold}.ttf` | Montserrat 9.000 | Captions in Montserrat (decision 26) | SIL OFL 1.1 (`OFL-Montserrat.txt`) | made here from `Montserrat-Variable.ttf` |
| `BigShouldersDisplay-Black.ttf` | Big Shoulders Display Black | R31 tall stacked lines behind the head (`fx_pro.py stack`, themes glass-ui, ink, sky; 2026-12-17) | SIL OFL 1.1 (`OFL-BigShoulders.txt`) | Google Fonts CSS API (fonts.gstatic.com, 2026-12-17) |
| `LeagueGothic-Regular.ttf` | League Gothic | R31 light first line of a stack (`fx_pro.py stack --light`; 2026-12-17) | SIL OFL 1.1 (`OFL-LeagueGothic.txt`) | Google Fonts CSS API (fonts.gstatic.com, 2026-12-17) |
| `BarlowCondensed-BlackItalic.ttf` | Barlow Condensed Black Italic | R31 sports-poster titles (the closest free match to the reference images' italic titles; 2026-12-17) | SIL OFL 1.1 (`OFL-Barlow.txt`) | Google Fonts CSS API (fonts.gstatic.com, 2026-12-17) |
| `Archivo-Variable.ttf` | Archivo (variable: weight 100-900, width 62-125 %) | R31 exact UI type: the Selection Tags (width 100, weight 800) and the rolling Price Tag (width 88, weight 900), measured against the reference's letters (2026-12-17) | SIL OFL 1.1 (`OFL-Archivo.txt`) | Google Fonts CSS API (fonts.gstatic.com, Latin subset woff2, unpacked to TTF with fontTools; 2026-12-17) |
| `Geist-Variable.ttf`, `Geist-{SemiBold,Bold}.ttf` | Geist (variable, weights 100-900) | R31 match: the kickers above the stacks and the Emoji Chips' labels (2026-12-17) | SIL OFL 1.1 (`OFL-Geist.txt`) | github.com/google/fonts `ofl/geist/Geist[wght].ttf` (main, 2026-12-17); the SemiBold and Bold files cut here with fontTools `instancer` |
| `SairaExtraCondensed-{Bold,ExtraBold}.ttf` | Saira ExtraCondensed | R31 match: the condensed capital captions and Neon Echo Pass's first beat (2026-12-17) | SIL OFL 1.1 (`OFL-Saira.txt`; Reserved Font Name "Saira", used unmodified) | github.com/google/fonts `ofl/sairaextracondensed` (main, 2026-12-17) |
| `RedHatDisplay-Variable.ttf`, `RedHatDisplay-Italic-Variable.ttf` | Red Hat Display (variable, weights 300-900, upright and italic) | R31 match: the Swiss posters' headline (Black, -0.05em) and its highlighted italic words (`templates/poster.html`, 2026-12-17) | SIL OFL 1.1 (`OFL-RedHatDisplay.txt`) | github.com/google/fonts `ofl/redhatdisplay` (main, 2026-12-17) |
| `PTSerif-BoldItalic.ttf` | PT Serif Bold Italic | R31 match: Neon Echo Pass's serif echo (2026-12-17) | SIL OFL 1.1 (`OFL-PTSerif.txt`; Reserved Font Names "PT Sans", "PT Serif", "ParaType", used unmodified) | github.com/google/fonts `ofl/ptserif/PT_Serif-Web-BoldItalic.ttf` (main, 2026-12-17) |

**Static instances** *(2026-12-11)*. libass, which draws the captions, does not use the weight axis of a variable font
loaded from `fontsdir`, so captions need one static file per weight. The `-SemiBold` and `-Bold` files of Outfit, Plus
Jakarta Sans and Montserrat were cut from their variable files with fontTools `instancer` (weight 600 and 700). The
Bold files are named "<Family>" Bold; the SemiBold files are named "<Family> SemiBold" (typographic family "<Family>",
subfamily "SemiBold"). The Montserrat instances keep only Latin and ₹, about 216 KB each. The OFL allows modified
versions under the same licence. None of these fonts declares a Reserved Font Name, so the names are kept.

Every face a video can use, and how each is measured and named, is listed in `fonts.json` (`scripts/fonts.py`).
Inter and Inter Display are not bundled: they come with the system (`/usr/share/fonts/opentype/inter`).

The OFL allows bundling and redistribution with the licence, but not selling the fonts on their own.

- **HTML templates:** load these fonts through `assets/brand.css`. This needs `scripts/render.cjs`, which allows file access.
- **ffmpeg/libass:** pass `fontsdir=<skill>/assets/fonts`.

- **Lilita One** Regular (`LilitaOne-Regular.woff2`) and **Fredoka** SemiBold (`Fredoka-SemiBold.woff2`): SIL OFL 1.1, from the npm packages @fontsource/lilita-one and @fontsource/fredoka 5.3.1 (2026-12-24), for the `tilt` and `rings` product posts only. Licences: `OFL-LilitaOne.txt`, `OFL-Fredoka.txt`.
