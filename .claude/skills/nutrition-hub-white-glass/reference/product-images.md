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
