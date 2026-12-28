*Part of the `nutrition-hub-white-glass` skill: moved here word for word from its SKILL.md on 2026-12-05 to keep the core short (decision 16 in full). The owner's standing decisions in SKILL.md win over this file.*

16. **Publishing pack after every reel** *(2026-12-03: "After completion of reel rendering, also create content for
    YouTube as well as Instagram post and reel cover image")*. When a reel's final render is done, deliver these to the
    reels repo, in a `<Reel>-Publishing/` folder:
    - **What a pack holds** *(owner, 2026-12-13)*: the reel cover and `Publishing-Text.md` (Reel caption, Shorts
      titles, description, tags, pinned comments). **No Instagram carousel** ("Don't make it in future") and **no
      YouTube thumbnail** (only "when I told you to make") unless the owner asks for that reel: then
      `pack.py build --carousel` and/or `--thumbnail` (or `"carousel": true`, `"thumbnail": true` in pack.json), made as
      described below. It replaced the carousel and thumbnail in every pack (2026-12-03).
    - **Every image at full resolution** *(owner, 2026-12-03: "in higher quality", "images for final output, also for
      cover images")*: the final files are 2x, never the 1080 copies: cover 2160x3840 PNG, carousel 2160x2700 PNG,
      thumbnail 3840x2160 JPG under 2 MB. The platforms scale them down themselves, and a 2x file comes out sharper.
    - **Reel cover**, 9:16 at 4K (2160x3840): `cover-9x16.html?pair=sans --size 2160x3840`, checked for the 3:4 grid
      crop, the safe line and the face. `scripts/cover_frame.py` does it in three steps:
      - `cover_frame.py frame --edit edit.json --at <s> --pieces piece_starts.json --src-dir src --out cover` finds
        the camera-original frame behind that moment of the take (the piece map, then a picture match within ±8
        frames; `--source clip.mov` searches one clip, nothing searches every clip in `--src-dir`) and rebuilds it at
        4K with the reel's look: the grade and the edit's correction, Background Drama, the frame escape
        (`--escape -0.6`, or `--no-escape`) and the bottom band. Writes `frame4k.png`, `front4k.png` (the head in
        front of the words) and `frame.json` (the match and the face box). A close piece, a crop of the camera
        frame (`"crop"` in the piece map, or `--crop crop=w:h:x:y`), is cropped the same way before the match and the
        4K build, so the matte and the face box line up (2026-12-12; the protein-label cover matched to 0.74 of 255).
        Pick a moment with the hands out of the shot: a blurred hand crosses the card.
      - `cover_frame.py render cover.json --frame-dir cover --out <Reel>-Cover-4K.png`: cover.json holds the
        template's query (lead, punch, punch_style, slam, slam_tone, pair ...); it writes the 4K PNG and its 1080 copy.
        A long quiet line (a lead or `slam_lead`) shrinks to fit 75 px inside each side (2026-12-12). On the dark
        bottom band the slam takes `slam_tone: red` (the bright Logo Red ramp reads better there than red-deep).
      - `cover_frame.py crop <Reel>-Cover-4K.png --frame-dir cover --out Instagram-Carousel-1.png`: the 4:5 slide 1
        with the words and the head 100 px inside; when they don't fit it fails and says by how many pixels, so the
        cover is re-set tighter for the slide (punch y lower, slam_y higher, a smaller slam_px) and cropped again.
      - Tested 2026-12-03 on the creatine cover: it found IMG_0523 frame 4 and matched the delivered files to 1-2
        levels of 255.
    - **Instagram post** (only when the owner asks, 2026-12-13): a 4:5 carousel, 2160x2700 (1080x1350 drawn at 2x), 4-6 slides.
      - Slide 1 is the cover cropped to 4:5 (re-set the words a little tighter if they don't fit with 100 px to spare).
      - The other slides each carry one point of the reel, in the reel's order, on the porcelain stage. Each has a slate
        kicker, an Anton headline with one red line, Montserrat body, and ink-tick cards, pills or tiles.
      - The last slide carries the follow CTA (ink chip with a red dot) and the varied-diet line if supplements are
        named.
      - Footer: the owner's handle in capitals (private settings), page numbers, no logo unless asked.
      - `scripts/pack.py draft edit.json --out pack.json` writes a first pack.json from the reel's cards in time
        order (a Big Scroll or a lockup → a headline slide, a number card → a number slide with its source, panels →
        tiles, joined by an Echo Stack with the same source, the CTA → the last slide with the follow line and the
        varied-diet line). It takes only the reel's own words; read and fix every line.
      - `scripts/pack.py build pack.json --out pack` writes the text draft; with `--carousel` / `--thumbnail` it draws slides 2+ at 2160x2700 and the thumbnail at 3840x2160
        (JPG stepped down from quality 95 until under 2 MB), their 1080 copies in `small/`, `Carousel-Overview.png`,
        and a first `Publishing-Text.md` (the file table, sources, alt text per slide; the captions are written by
        hand). A number under a title sits 36 px below it (2026-12-12); use the unit line for a word ("protein",
        "a day"), since it is set in capitals (write a worked example such as "24 g ÷ 30 g" in the body). Title lines
        wrap between words; a slide that overflows or would need titles under 72 px or body
        under 30 px fails. A number with no source line warns (unless an earlier slide sources it), and so does a
        supplement pack whose last slide has no varied-diet line. Tested 2026-12-03: it redraws the delivered
        creatine slides 2-5 pixel for pixel.
    - **YouTube thumbnail** (only when the owner asks, 2026-12-13), 16:9, 3840x2160 JPG, under 2 MB (quality 95 lands near 1 MB).
      - The speaker's crop from the cover frame sits on the right, its left edge feathered.
      - The backdrop is the frame's own stage with no person (never a blurred copy of the speaker), darkened toward
        the left in the bottom band's tone (11, 17, 24).
      - On the left go a small Montserrat line, the Anton slam word in red, and a Montserrat line.
      - `pack.py build` makes it from the cover frame (`"thumb": {"frame_dir": "cover", "lead", "punch", "tail"}`):
        the room above the head blurred, the head-to-chest crop from the face box on the right half.
    - **Text** (`Publishing-Text.md`):
      - Which file to upload where: the one delivery file (CRF 14) everywhere, the file linked to the owner (decision 8,
        2026-12-17; no CRF 2 and no CRF 12 copy any more).
      - The Instagram Reel caption and a pinned comment (the carousel caption and alt text per slide only with a carousel).
      - Three YouTube Shorts titles, the description (Roman Punjabi, one English paragraph, `#Shorts` plus two
        hashtags), tags, settings (language, category, made for kids, altered content) and a pinned comment.
      - Copy only what the reel says. Add no new numbers. If a number is used, it needs its unit and source. No cure
        claims. Add the varied-diet line when supplements are named, and "General jaankari, medical salah nahi".
      - Five focused hashtags on Instagram.
      - Emojis in every distribution text *(owner, 2026-12-28: "also add emojis in distribution materials", "For more attention")*:
        captions, descriptions and pinned comments get one at the start of most lines; a YouTube title takes one at most. None
        that hints at a cure or a promised result, and none in tags or hashtags.
      - Keywords *(2026-12-21)*: with vidIQ connected (`reference/companions.md`), quote the credits, and on the owner's OK check the three Shorts titles and
        the tags with its keyword research (search volume and competition), put the strongest title first and say why
        in one line. The words still come from the reel.
    - First example: `Protein-Muscle-Reel-Publishing/` in the reels repo (2026-12-03).
