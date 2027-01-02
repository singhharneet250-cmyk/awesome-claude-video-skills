*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (decision 21 in full). The owner's standing decisions in SKILL.md win over this file.*

21. **Product images: the frame-escape post** *(2026-12-04: "Save this for in future products image", after the MYO-PRO
    Muscle Pro post)*. Every product image starts from this look, a 4:5 post at 2160x2700, made with
    `scripts/product_frame.py make` (or its `cut`, `frame` and `render` steps):
    - **Stage and card:** a light ice stage with a soft glow top left. A white-rimmed card (rim 16, radius 44 at 1080
      wide, lit rose top left to cool ice) holds a deep ink studio with a cool spotlight behind the product. The
      studio's **faint vertical stripes are wanted** (owner: "Add the faint vertical stripes"), so it is written
      without dither.
    - **Product:** the real photo, cut out and only scaled, never altered (§4 D). It is centred, and its lid breaks
      out over the card's top edge (frame escape), with the big red word behind the lid.
    - **Centre blur** (owner: "blur creatine hcl + citrulline section (in the centre portion)"): the product's base
      melts into a soft, mostly vertical blur across the centre of the card, behind the slam-lead line. It starts below
      the label's last line, so the label stays sharp. Then the base fades to ink for the slam.
    - **Words** (`cover-9x16.html`, Anton + Montserrat), all from the label:
      - lead: the brand, small and tracked ("MYO-PRO")
      - punch: the product name, huge and red ("MUSCLE PRO")
      - slam_lead: the key ingredients, tracked ("CREATINE HCL + CITRULLINE")
      - slam: one label feature, big and white ("CAFFEINE-FREE")
    - **Claims:** no claims the label doesn't make, and no numbers without a unit and a source.
    - **Bottom plate** (owner, 2026-12-04: "add nutrition hub logo and contact information in the bottom section"):
      near-opaque white glass with the ORIGINAL logo (440 px, checked by sha256), the phone (from the private settings: brand-private.json in the
      private reels repo) with a phone icon, and the handle with an "@" icon. No other brands' logos. The varied-diet line sits
      under it (decision 11).
    - **Do not reapply:** the owner looked at a "cleaner" pass (dithered studio, bevelled rim, rim shadow, orbs,
      deeper fade, bigger logo) and chose this first style instead (2026-12-04). Offer such changes only as an
      **Upgrade** beside **Current** (decision 15).
    - **Check every new product at full size:**
      - the lid over the big word
      - the label sharp above the blur: if the label has a line lower than 0.655 of the height, move `--blur` down or
        `--bottom` up
      - the slam lines clear
      - a white lid's top edge: use `--lid-arc 0.09` on a tub
    - **Photos:** a product on near-white, or a transparent PNG. Ask for a bigger photo when the script says it
      upscales.

## Instagram product posts: eight styles that adapt to the product *(2026-12-24)*

From the owner's five reference posts ("Reference images for Instagram posts"), then "make them flexible accordingly the
product", "Use only English for the instagram post", "Double check typography size for better visibility", "Also use glass
cards". `scripts/product_post.py` + `templates/product-post.html`, 4:5 at 2160x2700:

    python3 scripts/product_post.py new photo.jpg --work work     # cuts the product out, reads its colours
    # fill work/product.json with the label's own words, then
    python3 scripts/product_post.py make work/product.json        # every style the facts allow + a labelled sheet

| Style | The look |
|---|---|
| `pill` | the product breaking out of a wide pill, a thin two-line title, three glass fact cards |
| `room` | a room in the label's colour, the big word behind the lid, glass cards beside the product, a reflection |
| `side` | a tall panel with the word sideways, the list and the callout in glass cards |
| `question` | a stacked question, three glass circles, one or two products, a dark glass contact plate |
| `number` | the number sideways, its unit, a ring of light, two glass cards |

| `spot` | one product in a pool of light, a bold line and a light one, one fact in glass on each side, slanted contact bars |
| `tilt` | the pack leaning on dotted paper with its long shadow, "What’s INSIDE the tub", tags pinned to its edge |
| `rings` | paper above, rings below, three stepping words ("Scoop Shake Repeat"), the pack leaning, its label close up in a round window |

- **The nine references, measured** (eight different posts; the earbuds pill came twice) (owner, 2026-12-24: "Careful examination every reference image i sent"). What they
  share, and what our styles now do:
  - **Light moves the hue, never adds grey.** Blues run from cyan (hue 196-203) in the light to deep blue (206-210) in the
    shade, saturation .7-1 outside the white pools; mixing with white had turned ours violet-grey. `tone()` in the template does this.
  - **The pack is the hero**: mostly 38-57 % of the height, and leaning in five of the eight (4-17 degrees in ours), over a real
    contact shadow or a long one. Two stand straight (mixer, shaker).
  - **The headline touches the pack**: behind its top edge, or right above it.
  - **One quiet line at the foot**, not four: the contact line, then "Not a substitute for a varied diet. Source: product
    label" (one line, 30 px; off the image by default since 2026-12-25, below).
  - **Two colours and one accent**, all from the pack. One idea a post, much empty space.
  - **Tags ride over the pack's edge** by about 20 px and never cover a word of the label.
  - `closing` on `tilt` is the line under the pack in two colours ("One tub. 100 servings."), from the first fact by default.
  - Not copied: benefit lines ("boosts energy"), other brands' logos, stock athletes. Our tags carry label facts.
- **White backgrounds with a hue** (owner, 2026-12-24: "Use white colour hues in background"): the default for all eight
  styles. White, with a soft wash of the pack's own colour at the edges or the foot; the big word and the numbers take the
  pack's colour, the small text ink; the glass shows by a coloured edge. It replaced the strong one-colour rooms, which
  stay one switch away (`"bg": "colour"` in product.json).
- **Blend Behind typography** (owner, 2026-12-24: "Use bind effects for image generation too", "For typography"): the default
  for the big words of all eight styles. The word is multiplied into the picture behind it, so the light, the blurred copies and
  the rings show through the letters; a pale echo in the pack's hue sits behind it and the two darken where they cross; the
  word's foot goes behind the lid (not on Side: read sideways, the lid would hide its first letter; there the echo alone does it). The product stays in front and is never tinted. Thin type (Pill) gets no echo: it reads as
  a blur. The small text never blends. `"blend": "normal"` in product.json = solid words.
- **Automatic colour grading** (owner, 2026-12-24: "Auto adjust the colour grading too of every image"): on by default for
  every product. `grade()` measures each photo and corrects only what is off: a cast on the light neutrals, black and white
  points, crushed shadows on a dark pack, dull colour, soft detail, a ragged cut edge; then a little of the room's light on the
  rim. The label's hues stay. The tool prints what it changed; `"grade": "none"` turns it off.
- **The maker's logo** (owner, 2026-12-24: "Also use the company logo in the image"): in the Colour room it replaces the typed
  brand line. Give `"maker_box": [x0, y0, x1, y1]` (shares of the cut-out around the logo, whole letters, light on dark); the
  tool lifts the real letters off the pack, never retyped, and prints them black on a light room, white on a dark one.
- **One small accent** on a black or white pack (a badge, a stripe) is now read as the key colour (Warrior RAGE's blue).
- **Colour room** is the owner's pick for RAGE (2026-12-24: "Colour room style"); short words now fill the width.
- **A slogan per product** (owner, 2026-12-24: "Use different slogans according to the products"): `"slogan": [light half, bold
  half]`, one line above the contact in the Colour room. It fits the product type and promises nothing (no result, dose or
  health effect). The same product keeps its slogan. Starting list:
  pre-workout "Read the label. Then lift."; creatine "Keep it simple. Keep it creatine."; creatine HCl (raw) "Raw taste. Real
  routine."; whey "Know what's in your scoop."; mass gainer "Big tub. Clear label."; EAA/BCAA "Shake it. Sip it. Train.";
  vitamins and omega-3 "Food first. Then the label."; accessories "Your gym bag. Sorted."; store posts "Ask first. Buy smart."
- **The shop's line** (owner, 2026-12-24: "Also add for buying genuine supplements and health tips contact nutrition hub in the
  bottom section"): "For genuine supplements & health tips, contact Nutrition Hub Khanna", between the slogan and the contact, on
  every Colour room post by default (`"cta"`), and in the Instagram description too.
- **A contact line per product** (owner, 2026-12-24: "Also choose contact information accordingly the product too"): `"cta"` is the
  question a buyer of that product asks, answered by the shop's name (bold); no result, dose or health promise. Starting list:
  pre-workout "New to pre-workout? Ask Nutrition Hub Khanna first."; creatine "Questions about creatine? Ask ..."; creatine HCl
  "HCl or monohydrate? Ask ..."; whey "Isolate or concentrate? Ask ..."; mass gainer "Gainer or whey? Ask ..."; EAA/BCAA "EAA
  or BCAA? Ask ..."; vitamins and omega-3 "Not sure which one? Ask ..."; accessories "Need the right size? Message ...". Store
  posts, and any product not listed, keep the shop's line above; every description keeps it too.
- **Tablet style** (owner, 2026-12-25, Anabolic Veinz-SR: "Make image with pill theme"): the ninth style, for tablets and
  capsules. One big glossy tablet in the real tablet's colour (`"tablet": "#E23A1C"`) lies behind the pack, three small ones
  float out of focus, clear of the letters; `"lead"` is the small word over the big one, so the full product name reads.
  Three or four glass facts (`"veg"` = the green mark, only when the pack has it). The
  maker's own claims go on the cards when the owner asks (2026-12-25: "Double check the keywords and used them in image"):
  spelled as printed, without the stars ("Remove star"), with `"note": "Claims as stated on the product label."` on the image; never a claim
  that is only in the maker's advert. Slogan and contact as in the Colour room. A dark or coloured maker's logo on a light label keeps its
  own colours. Nitric oxide tablets: "Know the tablet. Then train." / "New to nitric oxide? Ask Nutrition Hub Khanna first."
  A tilted photo is turned upright and the old room's colour taken off the white plastic before `make`.
- **Colour combinations** (owner, 2026-12-25: "Also use colour combinations", "For more attention grabbing", "Use colour combinations according to the product"), every style on
  white, automatic for each product (`"combo": "auto"`; "none" = one hue). The pair comes from the pack: a second vivid colour
  on the label (ALLMAX blue + red), else its own dark (RAGE ice blue + black, CON-CRĒT yellow + charcoal), else the strongest
  contrast (Veinz-SR red + blue). Set by hand:
  `"combo"` adds a second and third colour to the big word, the icon tiles, the room's glows, the slogan and the shop's name.
  Tested: red + blue `{"second": "#0A6CFF"}` (recommended), red + orange + yellow `{"second": "#FE8A01", "third": "#FDCD01",
  "word": "fade", "text": "#C24300"}`, red + black `{"second": "#17191C"}`. The pack, the tablet and both logos keep their real colours.
- **Sticker style** (owner, 2027-01-01, Exalt The Priority: "Make image while using these images with stickers words"): 3:4,
  `templates/product-stickers.html?data=<json>` (keys in its header), rendered with `render.cjs --still 0 --size 2160x2880`. Every keyword is
  a die-cut sticker (word, burst, circle, pill, tag; white edge, hair line, no shadow; one with a folded corner) round the real pack, on
  a light room in the flavour's tint with a bright disc; a scoop or tablet cut-out stands in front. Stickers touch only blank parts of the
  pack. **Colours** ("Also use different colours combination", 2027-01-01): `"scheme"`: `orange-yellow`, `blue-yellow`, `red-yellow`, `pink-yellow`, `green-lime`, `purple-orange`;
  with backgrounds from the protein reel and the owner's reference images ("Check colour combinations from the recent video and also
  background"): `reel-glass` (hot pink, cyan, yellow on the reel's ribbed glass), `ice-blue` (white to #2463EB, green), `night-blue` (black, a
  blue light behind the pack, green), `sky-orange`. `reel-glass` needs `"bg"`: `bg_glass.py wave --colour "#1E78FF" --colour "#FF2E7E" --still`,
  cropped to 3:4, blurred along the ribs only (sigma 12, removes the grain), lifted with 1-(1-x)^1.8. White bottom words need 4.5:1;
  show them on one named sheet with a recommendation. Two lines of a label that disagree (EAAs, net weight) stay off the image. "CHECK" lines = a sticker too near the edge.
- **The small varied-diet and source line is off every product image** (owner, 2026-12-24: "remove this from the image";
  2026-12-25: yes to all future ones). It stays in the Instagram description, always. `"note"` and `"source"` put it back; a
  number that isn't on the product's own label still needs its source on the image.
- **A description with every post** (owner, 2026-12-24: "Also send post discription for Instagram also with the image
  generated"): send the Instagram text together with the image, in English: a hook line, the label's facts as a short list, one
  easy question, how to reach the shop (handle and phone from `brand-private.json`, never in this repo), the source and
  varied-diet line, about five hashtags. A maker's claim reads "as stated on the label"; no benefit or stock claims.
  **Emojis** (owner, 2026-12-28: "also add emojis in distribution materials", "For more attention"): one at the start of most
  lines, two or three in the hook, matched to the product's colours or the line's meaning (🛒 shop, 📞 phone, 👇 question, ⚠️ the
  varied-diet line). None that hints at a cure or a promised result (💊, 🔥 fat loss, 💪 growth), and none on the image.
- **The round window** (`focus`, `zoom`) shows a whole word or picture and never the maker's benefit claims.
- Capitals keep units and names as written: 75 g, HCl, CreaSyn.
- **English only** on Instagram posts (the reels' captions stay Roman Punjabi).
- **Words from the label only**; the maker's comparison claims carry "(label)"; benefit claims stay on the tub. A price
  only when the owner gives it. The varied-diet line and the source are always in the description (off the image since 2026-12-25).
- **Sizes** (1080 px wide): contact 37 to 40, facts 34 and up, the two small lines 30, nothing under 28; the tool says so.
- **It adapts by itself:** size and place from the cut-out's shape, colours from the label (a pack with no colour gets
  Logo Red), ink or white words by contrast, each line shrunk to its place.
- **It checks itself:** words off the margins, over the product, on the logo, too small or too long are printed as
  CHECK (exit 1): shorten the words, never the size. Still look at each post at full size.
- The type is each reference's own (Inter Display, Montserrat, League Gothic, Red Hat Display, Outfit, Lilita One, Fredoka; all free, OFL); covers and posts
  keep their type.
- **Keywords first** (owner, 2026-12-25: "Also first check the confirmation of the keywords use in the image"): before making a
  product image, zoom into the label and send the owner a short table: each keyword for the image, the label's exact words, and
  what is left out and why (a claim, unreadable print, words only in the maker's advert). Offer the recommended set, let the
  owner add or drop words, and render after the OK. A new colour or layout with the same confirmed words needs no new check.
- **Falling Tubs** (owner, 2027-01-02, from a Redcon1 Total War ad: "Use the same theme style", "adopt that idea for future use", "blend
  it professional way"): packs fall at their own angles through one strong colour with a soft light in the middle, some cut by the
  frame; three short thick white lines on the left (label words only); a white foot with the original Nutrition Hub logo, the slogan, the
  product's contact line, the phone and the handle. `scripts/falling_post.py make post.json --out post.png` (3:4, 2160x2880 + JPG).
  - Best blend: a photo of the packs already falling (`"scene"`): it keeps its own light and shadows; only an ad's words are taken off the
    plain background (`"erase"` boxes: cover the letters and their shadow, never a pack).
  - Or our cut-outs (`"packs"`): 3 or more flavours, one photo each; far ones first and slightly blurred; the room in the pack's bright colour.
  - Cut-outs get a soft rim in the room's colour so they sit in the room (`"rim"`, on by default). A prop glued in front of a pack (candy)
    is left out with `"keep"`, its cut side behind the foot or another pack (Total War, two flavours, 2027-01-02).
  - AI sharpening (Real-ESRGAN) was tested and turned "SERVINGS" into "SORVINGS": labels are enlarged plainly. Ask for a bigger photo.
  - Check at 100 %: nothing left of the old words, no white corners at the foot, no word on a pack.
- **Floating Glass** (owner, 2027-01-02: "Use the similar floating style with glass background with colour room style theme", "blend it in
  professional"): Falling Tubs in a colour room behind real ribbed glass (`"glass"`, `"base"` in `falling_post.py`; the plate is `bg_glass.py`'s ray-traced
  wave, from the private reels repo). One or two packs float behind the pane (`"behind": true`), soft and bent by the ribs; two stand in front, sharp.
  - Pairs tested: red + orange (`#FF2A30`, `#FFB020`; base `#A80D16`, `#E0222A`) and blue + pink (`#1E78FF`, `#FF2E7E`; base `#0B46C8`, `#B4259A`).
  - Graded by itself, every pack measured and matched (Total War: blacks 12 to 4, both tubs to one level), each edge lit by the glass's colour on its side.
  - The foot is frosted white glass: the logo's KHANNA is black and sinks on a dark panel.
  - Keep one side free of back packs so the light shows, no broken label words beside the headline, and the flavour name above the foot.
