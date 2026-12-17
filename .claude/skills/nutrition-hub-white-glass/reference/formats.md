*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (section numbers kept). The owner's standing decisions in SKILL.md win over this file.*

## 7. Formats and safe zones *(derived)*

- **9:16 reels, Shorts and TikTok:** 1080×1920 at 30 fps.
  - Keep text and logo inside x 72–1008, y 250–1500.
  - Nothing important in the bottom 420 px or the top 250 px.
- **16:9 product films and education:** 1920×1080. Use 96 px margins and `.nh-landscape`.
- **4:5 feed:** 1080×1350 with 72 px margins.
- **High-quality, full-HD output** *(owner, 2026-11-26, every future edit)*: deliver 1080×1920 (or the format's full
  HD size) as a clean master the platforms re-encode from. `scripts/encode.py` holds every setting:
  - **between steps:** x264 CRF 4, preset fast, so eight passes still end above the old delivery quality;
  - **levels and colour stay true through every step** *(2026-12-12, after the protein-label master check)*: a step
    passes every pixel it doesn't draw on through as the original Y'CbCr bytes (`glass.py`, `fx.Writer` with
    `fx.frames(raw=True)` for `slide.py` and `fx.py`, `bottom_blur.py`), and converts the pixels it does draw with
    rounding (`encode.yuv420`, BT.601 limited, the matrix the untagged steps use). Before, each step went YUV → RGB →
    YUV in 8 bits with ffmpeg's round-down: about one level darker per pass, so the 15 passes of a 12-card reel came
    out about 17 levels (13 %) darker, and the old bottom blur stepped dark gradients into rings. `encode.deliver`
    then converts the BT.601 picture to BT.709 (`colorspace` filter) so the bt709 tag is true: before, phones showed
    Logo Red as (235, 36, 10) instead of (222, 16, 13) and skin warmer. Check a master with the levels against
    `timeline_work/01_graded.mp4` outside the cards. *(2026-12-13)* Each step follows its input's matrix: a
    bt709-tagged input is drawn in BT.709 and stays tagged bt709 (`encode.ycbcr`, `encode.yuv420(rgb, matrix)`,
    `encode.color_tags`), an untagged one in BT.601 and stays untagged, so a 709 clip never gets 601 card pixels.
    `broll.py` converts every b-roll, photo, Stripe Wipe and Light Leak into the A-roll's matrix (`to_matrix`, the
    `colorspace` filter, primaries kept): before, an ungraded phone clip (BT.709) pasted into an untagged take showed
    Logo Red 211 as 193, and on a bt709 take every photo and graded clip came out shifted;
  - **delivery** *(one compact file, owner 2026-12-17: CRF 14 picked from a whole-reel test, "DONOT MAKE CRF 2"; it
    replaced the CRF 2 master + CRF 12 copy below; measured: 78 MB for 48.7 s, PSNR 49.7 dB to the CRF 2 master,
    no visible difference)*: H.264 High 5.1, 8-bit yuv420p, **CRF 14, preset slow**, BT.709 tags, AAC 320 kb/s.
  - *(before 2026-12-17)* maximum size, owner 2026-11-27: H.264 High 5.1, 8-bit yuv420p, CRF 2, preset slower, BT.709
    tags, capped at 100 Mbit/s, AAC **320 kb/s** at 48 kHz, `+faststart`; loudness −14 LUFS, true peak ≤ −1.5 dBTP.
    Measured on 8 s samples: a talking head about 27 Mbit/s (about 200 MB a minute; was 9.9 Mbit/s at CRF 14), a
    graphics reel about 9 Mbit/s; PSNR 58.7 dB against the source (was 50.9). Not CRF 0: true lossless switches to a
    profile phones, Instagram and WhatsApp can't play. `qa.py` reads the CRF x264 wrote into the file.
    `timeline.py render` ends with it; for any other output run `python3 scripts/encode.py deliver in.mp4 out.mp4`;
  - **enlarging:** Lanczos plus a light unsharp, never the default bicubic;
  - **source:** `qa.py --source take.mp4` (automatic in `timeline.py render`) warns when the take is below full HD.
    WhatsApp shrinks video to about 576×1024 at 1.3 Mbit/s, so ask for the **original camera file** (attached in
    WhatsApp as a Document, or by Google Drive) before editing: no encoder setting can put back detail the source
    never had;
  - **size caps** (WhatsApp 16 MB): make a copy with the `halfsize` skill from the delivered file; the master stays.
