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
| `Outfit-Variable.ttf`, `Outfit-{SemiBold,Bold}.ttf` | Outfit 1.100 | A face per video (decision 26) | SIL OFL 1.1 (`OFL-Outfit.txt`) | github.com/google/fonts `ofl/outfit/Outfit[wght].ttf` (main, 2026-12-11) |
| `PlusJakartaSans-Variable.ttf`, `PlusJakartaSans-{SemiBold,Bold}.ttf` | Plus Jakarta Sans 2.071 | A face per video (decision 26) | SIL OFL 1.1 (`OFL-PlusJakartaSans.txt`) | github.com/google/fonts `ofl/plusjakartasans/PlusJakartaSans[wght].ttf` (main, 2026-12-11) |
| `Montserrat-{SemiBold,Bold}.ttf` | Montserrat 9.000 | Captions in Montserrat (decision 26) | SIL OFL 1.1 (`OFL-Montserrat.txt`) | made here from `Montserrat-Variable.ttf` |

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
