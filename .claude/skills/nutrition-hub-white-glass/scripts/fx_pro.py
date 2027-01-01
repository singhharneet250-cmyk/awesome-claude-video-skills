#!/usr/bin/env python3
"""
R31 pro editor pack (2026-12-17): the effects measured frame by frame on the owner's four R31 reference reels, rebuilt
in the house look and made theme-flexible (owner: "Also make them flexible to use with any theme style"). Colours and
fonts come from assets/themes.js: --theme reference (default: the R31 reels exactly, decision 30) | white | house |
glass-ui | red | ink | sky, --accent "#hex" for any
other key colour, --font for the big type. Every one is an OPTION per video: offered with a still or sample and used
only on the owner's OK (decision 29). Each run writes <out>.sfx.json (sounds from the sfx.py kit) for sfx.py --cues.

AROUND THE SPEAKER (need --matte FILE, a matte or cut-out video of the take)
  stack     Tall Stack: 1-3 tall lines behind the head, each stretched to the same width (R31: 76-87 % of the frame),
            a small kicker above; lines rise in one by one, leave on a ghost zoom
              fx_pro.py stack take.mp4 out.mp4 --at 2-5 --matte m.mp4 --lines "PICK ONE|NICHE" --kicker "EVERYONE SAYS"
              --light (first line in League Gothic, R31's light-over-heavy), --key 2 (line 2 in the key colour),
              --outline 2 (line 2 as an outline echo), --dim 0.3 (darken the room behind the type; default auto)
  bgsplit   Split Background: the room behind the speaker becomes two plates split by a slanted white line, a big
            label on each (R31 YES | NO)        --labels "YES|NO" --left room|FILE --right room|FILE --slant 10
  topicscene, bwscene  Topic Scene and 3D Black and White Scene: the depth covers, moving (depth_scene.py has the options)
  burn      Burn Change: the next shot burns in over the last frame, from one point (burn.py)  --at T [--dur 1]
  iconpeek, iconword  Glass Icons with no card: big ones from behind the head, or one icon and its word (glass_icons.py)
  rise      Rise from the White Page (R42): a white page, the speaker rises into it, the room paints in behind  --dur 0.8
  bgcard    Card Behind: the room blurs and dims, a b-roll plays in a rounded card behind the head    --clip FILE
OVER THE SPEAKER
  inset     Viewfinder Inset: corner brackets open and a b-roll inset focuses in while the speaker keeps talking;
            --place auto|top|chest (top as R31, above the head; chest = the house rule, below the chest),
            --split FILE --labels "BEFORE|AFTER" (before/after halves), --tag "TEXT" (a key-colour tag on its edge)
  cardstage Speaker Card (R38): the picture shrinks to a card on a clean wall, --text stands up behind its top edge, --fan
            pictures slide out at the sides; --wall light|room|ink, --d the card's width, --color the word's role
  circle    Shrink to Circle: the frame closes to a pill, then a circle on the theme canvas; --tags "A|B|C" orbit chips
  neon      Neon Echo Pass: the phrase lands in white condensed caps on a whip (2 frames), then echoes as a big neon
            outline in the serif (2 frames), before the caption
            lands (R31 v4 "WHICH REMOVES OBJECTS"); --glow 1 adds the reference's glow (off by default: house rule 3,
            no glow beside words)                                         --text "WHICH REMOVES" --y 0.62
  headline  Decode Headline: on a full-frame cutaway, the spoken line types in at the top through scrambled letters
            (R31); --key WORD in the key colour; --small = sentence case low (R31's scenic b-roll caption)
ON A CUT (T = the cut's time in the video, e.g. a b-roll join from broll.py)
  sweep     Pixel Sweep: a band of pixel blocks in the theme's two sweep colours crosses the frame in 0.55 s and
            carries the next shot in (R31 v4: coral left to right, ice right to left)   --at T --dir lr|rl|tb
  xray      X-ray Flash: 1 frame pixelated, 3 frames inverted high-key tinted in the theme's x-ray colour, 1 white
            frame, then the cut (R31 v3 "replaceable")                                    --at T

R33 COLOUR TYPE (2026-12-20; the owner's two real-estate reels; the r33 theme is the default since that day: "Use same
blue and red colour scheme for future reels", "Also the orange colour too", "Typography style with same style")
  colorstack  Colour Stack: lines of mixed size in one geometric face (Outfit), tucked into each other, behind the head,
            in Blend Behind on the real wall (owner: "Use blend behind with them"; --blend normal = solid). A line is
            'text:colour:size:entry[:front][:l|r]': colour red (a problem) | blue (the answer, a place, a gain) |
            orange (the topic, the question) | yellow (money) | white (connectors) | key | #hex; size key | mid | lead |
            thin; entry smear | rise | drop | flicker | pop | fade; front = in front of the speaker under the chin
              fx_pro.py colorstack take.mp4 out.mp4 --at 0-1.25 --matte m.mp4 --lines "Ik changa|pre-workout:blue"
              --lines "?:yellow:pop" --x 0.70 --top 0.13 --keyh 0.45 = a giant mark behind the head, one side clear (2026-12-29)
              --times 0,0.53 (when each line lands)  --anchor above (default: just above the head, its foot tucked
              behind it) | eyes (R33 exactly) | top   --drain 0.8 (Colour Drain: the frame goes black and white, the
              words keep their colour)   --colors "red=#D30204" (any role recoloured)   --font inter-display ...
            It warns when a word's colour matches the room or clothes round it (an orange word by an orange turban).
  statcard  Stat Card: a dark card glitches in (RGB split), its number counts up in 0.75 s   --value 200 --unit " mg"
            --label caffeine --source "EFSA 2015" (required by rule 9) --row "a|b"; --place auto (above the head when
            it fits, else below the chest) | chest | top
  doodle    Line Doodle: one red stroke draws on in 0.47 s: --shape heart (round the head, from the left edge, R33) |
            circle | underline --span 0.2-0.8 --y 0.62 | arrow --from-pt 0.2,0.62 --to x,y; --behind (needs --matte)
  pointer   Pointer Arrow: a red arrow at the chest edge pops in and bobs toward the speaker; --side left|right|auto
  zoomcut   Zoom Blur Cut: 3 frames rush into a radial zoom blur, the next shot settles in 4 (an option only, §5)  --at T
  streak    Streak Whip: a sideways whip with a blue light band across the chest, 4 frames each side      --at T

Timing as measured on R31: entries 0.3-0.45 s ease-out, exits 0.3 s, cuts within 0-3 frames before a phrase onset.
R33: a smear lands in 3 frames, a rise in 4-5, a flicker is on-off-on, one frame each; lines 0.16-0.7 s apart.
Needs numpy, OpenCV, Pillow and ffmpeg. Audio is copied unchanged.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

try:
    import cv2
except ImportError:
    sys.exit("fx_pro.py needs OpenCV: pip install opencv-python-headless==4.10.0.84")
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import fx  # noqa: E402  (video io, easing)
from blend import blend_px, lab, AUTO_MODES  # noqa: E402  (Blend Behind's modes and its auto pick)

FONTS = SKILL / "assets" / "fonts"
INTER = Path("/usr/share/fonts/opentype/inter")
FONT_FILES = {
    # one font everywhere (owner, 2026-12-24): Inter Display with its letters close, the default in every theme
    "house": FONTS / "NHDisplay-Bold.otf", "house-medium": FONTS / "NHDisplay-Medium.otf",
    "anton": FONTS / "Anton-Regular.ttf", "bigshoulders": FONTS / "BigShouldersDisplay-Black.ttf",
    "league-gothic": FONTS / "LeagueGothic-Regular.ttf", "bebas": FONTS / "BebasNeue-Regular.ttf",
    "montserrat": (FONTS / "Montserrat-Variable.ttf", 800), "montserrat-semibold": (FONTS / "Montserrat-Variable.ttf", 600),
    "serif-italic": FONTS / "InstrumentSerif-Italic.ttf", "serif": FONTS / "InstrumentSerif-Regular.ttf",
    "barlow-italic": FONTS / "BarlowCondensed-BlackItalic.ttf",
    "inter-display": INTER / "InterDisplay-Black.otf", "inter-display-bold": INTER / "InterDisplay-Bold.otf",
    # matched to the R31 reels' own letters (2026-12-17, owner: "use the similar fonts they used in the reference video")
    "geist-bold": FONTS / "Geist-Bold.ttf", "geist-semibold": FONTS / "Geist-SemiBold.ttf",
    "saira-xcond": FONTS / "SairaExtraCondensed-ExtraBold.ttf", "saira-xcond-bold": FONTS / "SairaExtraCondensed-Bold.ttf",
    "pt-serif-bold-italic": FONTS / "PTSerif-BoldItalic.ttf",
}
WHITE = np.ones(3, np.float32)
IN_S, OUT_S = 0.42, 0.30


# ---------------------------------------------------------------- theme tokens
def themes():
    txt = (SKILL / "assets" / "themes.js").read_text()
    body = txt[txt.index("window.NH_THEMES"):]
    return json.loads(body[body.index("{"): body.rindex("}") + 1])


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


INK_RAMP = [(0.0, hex_rgb("#46668C")), (0.62, hex_rgb("#202B38")), (1.0, hex_rgb("#121922"))]   # brand ink, top to bottom


def rgb_hex(c):
    return "#" + "".join(f"{int(round(float(x) * 255)):02X}" for x in np.clip(c, 0, 1))


def theme(name, accent=None):
    """The theme's tokens with ramps as [(pos, rgb)]; --accent "#hex" replaces the key ramp, the glow, the x-ray tint
    and the first sweep colour with a ramp built round that colour (light top, the colour, a deeper foot)."""
    all_ = themes()
    if name not in all_:
        sys.exit(f"--theme {name!r}: one of {', '.join(all_)}")
    T = json.loads(json.dumps(all_[name]))
    if accent:
        c = hex_rgb(accent)
        T["key"] = [[0, rgb_hex(c + (1 - c) * 0.35)], [0.5, rgb_hex(c)], [1, rgb_hex(c * 0.72)]]
        T["glow"] = T["xray"] = T["cardKey"] = rgb_hex(c)
        if T.get("chipFill"):                      # the filled pills follow the key colour too (auto colour, 2026-12-17)
            T["chipFill"] = rgb_hex(c)
        T["sweep"] = [rgb_hex(c), T["sweep"][1]]
    for k in ("word", "key"):
        T[k] = [(float(p), hex_rgb(h)) for p, h in T[k]]
    if isinstance(T["canvas"], list):
        T["canvas"] = [(float(p), hex_rgb(h)) for p, h in T["canvas"]]
    return T


def ramp(h, w, stops):
    """A top-to-bottom gradient (h, w, 3) from [(pos, rgb)]."""
    y = np.linspace(0, 1, max(h, 1), dtype=np.float32)
    col = np.stack([np.interp(y, [p for p, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    return np.repeat(col[:, None, :], w, 1).astype(np.float32)


def canvas(T, f, W, H):
    """The theme's canvas: its ramp, or (glass-ui) the speaker's own room, blurred and dimmed."""
    if T["canvas"] == "room":
        return cv2.GaussianBlur(f, (0, 0), 0.03 * W) * 0.62
    return ramp(H, W, T["canvas"])


# ---------------------------------------------------------------- type
def font(key, size):
    v = FONT_FILES.get(key)
    if v is None:
        sys.exit(f"font {key!r}: one of {', '.join(FONT_FILES)}")
    wght = None
    if isinstance(v, tuple):
        v, wght = v
    f = ImageFont.truetype(str(v), max(4, int(size)))
    if wght:
        f.set_variation_by_axes([wght])
    return f


def text_mask(text, fkey, size, track=0.0):
    """Tight alpha mask (float 0-1) of a line of text; track = letter spacing in em (per-letter drawing)."""
    f = font(fkey, size)
    pad = int(size)
    w = int(f.getlength(text) + abs(track) * size * len(text) + 2 * pad)
    im = Image.new("L", (w, int(size * 1.8) + pad), 0)
    d = ImageDraw.Draw(im)
    if not track:
        d.text((pad, pad // 2), text, font=f, fill=255)
    else:
        x, prev = pad, None
        for ch in text:
            if track < 0 and ch != " ":                      # close letters, never fused (2026-12-25, "galtiyan" read as one blot):
                g = Image.new("L", (int(size * 2), im.height), 0)          # each keeps 0.022 em to its neighbour, row by row
                ImageDraw.Draw(g).text((size // 2, pad // 2), ch, font=f, fill=255)
                g = cv2.dilate((np.asarray(g) > 110).astype(np.uint8), np.ones((max(1, int(size * 0.03)), 1), np.uint8)) > 0
                row = g.any(1)
                left = np.where(row, g.argmax(1) - size // 2, 1e6)
                if prev is not None:
                    gap = float((x + left - prev[0]).min())                # now, and what the font itself would give
                    x += max(0.0, min(0.022 * size, gap - track * size) - gap) if gap < 1e5 else 0.0
                prev = (np.where(row, x + g.shape[1] - 1 - g[:, ::-1].argmax(1) - size // 2, -1e6),)
            elif ch == " ":
                prev = None
            d.text((x, pad // 2), ch, font=f, fill=255)
            x += f.getlength(ch) + (track if ch != " " else track * 0.2) * size      # a word gap keeps its width (2026-12-25)
    bb = im.getbbox()
    return np.asarray(im.crop(bb), np.float32) / 255 if bb else np.zeros((1, 1), np.float32)


def outline(mask, px):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return np.clip(mask - cv2.erode(mask, k), 0, 1)


def paste(dst, col, alpha, x, y):
    """Composite col (rgb (3,) or an image the size of alpha) with alpha at (x, y), clipped to dst."""
    h, w = alpha.shape
    H, W = dst.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    a = alpha[y0 - y:y1 - y, x0 - x:x1 - x, None]
    c = col if np.ndim(col) == 1 else col[y0 - y:y1 - y, x0 - x:x1 - x]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + c * a


def over(rgb, al, col, mask, x, y):
    """Composite into a layer (rgb, alpha) at (x, y), clipped."""
    h, w = mask.shape
    H, W = al.shape
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x]
    c = col if np.ndim(col) == 1 else col[y0 - y:y1 - y, x0 - x:x1 - x]
    rgb[y0:y1, x0:x1] = rgb[y0:y1, x0:x1] * (1 - m[..., None]) + c * m[..., None]
    al[y0:y1, x0:x1] = al[y0:y1, x0:x1] + m * (1 - al[y0:y1, x0:x1])


def rrect(H, W, x0, y0, x1, y1, r, soft=1.2):
    """A rounded rectangle drawn straight into an H x W mask (corners may sit off the frame)."""
    m = np.zeros((H, W), np.float32)
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    r = int(max(1, min(r, (x1 - x0) // 2, (y1 - y0) // 2)))
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1.0, -1)
    cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1.0, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (cx, cy), r, 1.0, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft) if soft else m


def rounded(w, h, r, soft=1.5):
    m = np.zeros((h, w), np.float32)
    r = int(max(1, min(r, w // 2, h // 2)))
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 1.0, -1)
    cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 1.0, -1)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
        cv2.circle(m, (cx, cy), r, 1.0, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft) if soft else m


def cover(img, w, h):
    """Scale and centre-crop an RGB float image to w x h."""
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    r = cv2.resize(img, (max(w, int(round(iw * s))), max(h, int(round(ih * s)))), interpolation=cv2.INTER_AREA)
    y0, x0 = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y0:y0 + h, x0:x0 + w]


def luma(f):
    return f @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def backout(x, k=1.7):
    """Ease out with a small overshoot (a pop): 0 -> 1, peaking about 10 % over."""
    x = min(max(x, 0.0), 1.0)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def clip01(x):
    return min(max(x, 0.0), 1.0)


# ---------------------------------------------------------------- media in
class Clip:
    """A b-roll clip or still, read in order at the take's frame rate and size (w, h), as float RGB."""
    def __init__(self, path, w, h, fps, start=0.0):
        self.w, self.h, self.still = w, h, None
        if not Path(path).is_file():
            sys.exit(f"File not found: {path}")
        if Path(path).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            im = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
            self.still = cover(im, w, h)
            return
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{start:.3f}", "-i", str(path), "-vf",
                                   f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=rgb24",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.last = None

    def next(self):
        if self.still is not None:
            return self.still
        buf = self.p.stdout.read(self.w * self.h * 3)
        if len(buf) == self.w * self.h * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3).astype(np.float32) / 255
        if self.last is None:
            sys.exit("The b-roll clip gave no frames.")
        return self.last


def grab(video, info, k):
    """Frame k of the take as float RGB."""
    for _, _, fr in fx.frames(video, info, s=k / info["fps"], e=(k + 1) / info["fps"]):
        return fr.astype(np.float32) / 255
    sys.exit(f"Could not read frame {k} of {video}")


def steady_face(video, s, e):
    import person_matte as pm
    faces = pm.FaceSeries(video)
    tt = np.asarray(faces.t, float)
    sel = (tt >= s - 0.5) & (tt <= e + 0.5)
    if not sel.any():
        sel = np.ones(len(tt), bool)
    return {k: float(np.median(v[sel])) for k, v in faces.v.items()}


def env(t, s, e, i=IN_S, o=OUT_S):
    """0 -> 1 over i after s, 1 -> 0 over o before e."""
    if t < s or t > e:
        return 0.0
    return min(fx.ease_out((t - s) / i), 1 - fx.ease_in(1 - (e - t) / o) if e - t < o else 1.0)


# ---------------------------------------------------------------- effects
class Stack:
    """Tall Stack (R31 v2/v3/v4): measured 2-3 lines each forced to one width (820-935 px of 1080), line height
    250-540 px, gaps 15-25 px, block from y 185-270 to the chest (y 860-1115), the head over the lower lines; a wide
    bold kicker (cap 43-82 px) about 15 px above. The R31 face is a condensed face stretched tall into a fixed box;
    here each line's ink is fitted to its box (width x height) the same way."""
    def __init__(self, a, T, W, H, face, f0):
        self.a, self.T, self.W, self.H = a, T, W, H
        lines = [x.strip() for x in a.lines.split("|") if x.strip()]
        if not 1 <= len(lines) <= 3:
            sys.exit("--lines: 1 to 3 lines, split with |, e.g. \"PICK ONE|NICHE\"")
        fkey = a.font or T["fonts"]["stack"]
        bw = int(a.width * W)
        top = int(a.top * H)
        bottom = int(a.bottom * H) if a.bottom else int(min(0.6 * H, (face["chin"] + 0.55 * face["fh"]) * H))
        gap = int(0.011 * H)
        wide = fkey.startswith(("house", "inter"))
        if wide and not a.bottom:                               # a wide face can't show round the face as the tall one did:
            head_top = (face["chin"] - 1.55 * face["fh"]) * H     # the block sits above the head, its foot tucked behind it
            if not getattr(a, "top_given", False):
                top = int(0.09 * H)
            bottom = int(max(top + 0.13 * H + gap * (len(lines) - 1), head_top + (0.02 + 0.006 * (len(lines) - 1)) * H))
        ws = [0.72 if (a.light and i == 0 and len(lines) > 1) else 1.0 for i in range(len(lines))]
        # --front N (2026-12-19, owner: "Behind the head just above the head", "check tall stack positions too"): line N
        # comes in front of the speaker under the chin (--front-top, default just under the beard) and the other lines
        # stay behind, above the head, their foot tucked behind it (--bottom). For a take with little headroom, where a
        # whole tall stack behind the head would lose its middle letters to the head.
        fi = int(a.front or 0)
        nb = len(lines) - (1 if 0 < fi <= len(lines) else 0)
        avail = bottom - top - gap * (nb - 1)
        if avail < (0.07 if fi else 0.12) * H:
            sys.exit("--top/--bottom: leave at least 12 % of the frame for the lines (7 % with --front).")
        cx = int(np.clip(face["cx"] * W, bw / 2 + 0.04 * W, W - bw / 2 - 0.04 * W)) if a.follow else W // 2
        self.x0 = cx - bw // 2
        self.items, y, naturals = [], top, None
        wb = sum(w for j, w in enumerate(ws) if j + 1 != fi) or 1.0
        hb = int(avail * ws[0 if fi != 1 else min(1, len(ws) - 1)] / wb)
        self.front_y = None
        for i, txt in enumerate(lines):
            k = (T["fonts"]["light"] if (a.light and i == 0 and len(lines) > 1) else fkey)
            raw = text_mask(txt.upper(), k, 320, -0.01)
            if wide and i + 1 != fi:                        # its own shape, never pulled tall or wide: all the lines keep
                naturals = naturals if i and naturals else [text_mask(x.upper(), (T["fonts"]["light"] if (a.light and j == 0 and len(lines) > 1) else fkey), 320, -0.01).shape
                                                            for j, x in enumerate(lines) if j + 1 != fi]     # one width, shrunk together to fit
                fit = min(1.0, avail / sum(bw * n[0] / n[1] for n in naturals))
                h, yy = max(8, int(bw * fit * raw.shape[0] / raw.shape[1])), y
                y += h + gap
                w_ = max(8, int(bw * fit)); m = np.zeros((h, bw), np.float32); x_ = (bw - w_) // 2
                m[:, x_:x_ + w_] = cv2.resize(raw, (w_, h), interpolation=cv2.INTER_AREA)
                if a.outline == i + 1:
                    m = outline(m, max(3, int(0.012 * h)))
                self.items.append((m, ramp(h, bw, T["key"] if a.key == i + 1 else T["word"]), yy, h, False))
                continue
            if i + 1 == fi:
                fy = int((a.front_top if a.front_top is not None else face["chin"] + 0.035) * H)
                nat = int(bw * raw.shape[0] / raw.shape[1] * 1.15)          # a touch taller than natural, as the stack
                h = max(24, min(int(a.front_h * H) if a.front_h else max(nat, int(0.6 * hb)), int(0.78 * H) - fy))
                yy, self.front_y = fy, fy
            else:
                h, yy = int(avail * ws[i] / wb), y
                y += h + gap
            m = cv2.resize(raw, (bw, h), interpolation=cv2.INTER_AREA)
            if a.outline == i + 1:
                m = outline(m, max(3, int(0.012 * h)))
            col = ramp(h, bw, T["key"] if a.key == i + 1 else T["word"])
            self.items.append((m, col, yy, h, i + 1 == fi))
        slack = bottom - (y - gap)                              # shorter lines: the stack still ends at the head (--bottom)
        if slack > 0 and nb:
            self.items = [(m, c, yy if fr else yy + slack, h, fr) for m, c, yy, h, fr in self.items]
            top += slack
        self.kicker = None
        if a.kicker:
            km = text_mask(a.kicker.upper(), T["fonts"]["kicker"], 0.036 * H, -0.02)
            if km.shape[1] > bw:
                km = cv2.resize(km, (bw, int(km.shape[0] * bw / km.shape[1])), interpolation=cv2.INTER_AREA)
            self.kicker = (km, top - int(0.008 * H) - km.shape[0])
        self.bottom = bottom
        op = a.opacity if a.opacity is not None else T["opacity"]
        self.op = op
        # the entry: "hot" (R31 v2 17.17, v4 26.62, v3 0.60): every line lands whole, ice-cyan with a wide halo, and
        # cools to white by about 0.45 a frame (#4EE2F4 > #ADF3FB > #CCF7FE > #E5FBFE > white by frame 6); "rise": each
        # line rises out of its own box, 0.08 s apart (the house entry). --pull adds the 2-frame focus pull before it.
        self.enter = a.enter or T.get("stackEnter", "rise")
        self.hot = hex_rgb(T.get("hot") or T["glow"])
        self.halo = hex_rgb(T.get("hotHalo") or T.get("hot") or T["glow"])
        self.pull = bool(a.pull)
        self.t_in = a.s + (2 / 30 if self.pull else 0)          # the pull blurs 2 frames, then the type lands
        room = f0[top:bottom]
        # the room behind the type is brought down to about 0.26 luma, where the R31 rooms sit (0.10-0.25), so white
        # type keeps at least 3:1 contrast on a light wall (2026-12-17: the old steps left grey-on-beige at 1.6:1)
        lum = float(np.median(luma(room)))
        self.dim = a.dim if a.dim is not None else float(np.clip(1 - 0.26 / max(lum, 1e-3), 0, 0.62))
        # --blend (2026-12-19, owner: "Use talk stack behind the word also in blend"): the lines behind the head take the
        # Blend Behind scheme, a blend mode on the real wall (auto: the mode that lifts them most, measured on the first
        # frame with the person left out); the room is not dimmed, as with every Blend Behind word
        self.mode = (a.blend or "").lower() or None
        if self.mode in ("none", "normal"):
            self.mode = None
        if self.mode and a.dim is None:
            self.dim = 0.0

    def layer(self, t, front=False):
        """The type as a full-width layer over rows 0..bottom (front=True: the --front line, over the whole frame)."""
        a, W = self.a, self.W
        hh = self.H if front else self.bottom + int(0.02 * self.H)
        rgb = np.zeros((hh, W, 3), np.float32)
        al = np.zeros((hh, W), np.float32)
        hot = self.enter == "hot"
        hk = 0.45 ** max(0.0, (t - self.t_in) * 30) if hot else 0.0     # 1 on the landing frame, 0.45 a frame after
        for i, (m, col, y, h, fr) in enumerate(self.items):
            if fr != front:
                continue
            if hot:
                if t < self.t_in:
                    continue
                over(rgb, al, col * (1 - hk) + self.hot * hk, m * self.op, self.x0, y)
                continue
            p = fx.ease_out(clip01((t - a.s - 0.06 - 0.08 * i) / IN_S))
            show = int(round(h * p))                     # rises out of its own line box: the top of the letters first,
            if show <= 0:                                # clipped at the box's foot
                continue
            over(rgb, al, col[:show], m[:show] * self.op, self.x0, y + h - show)
        if self.kicker is not None and not front:
            km, ky = self.kicker
            n = (1.0 if t >= self.t_in else 0.0) if hot else clip01((t - a.s - 0.02) / 0.3)
            cut = int(km.shape[1] * n)
            if cut > 0:
                kx = (2 * self.x0 + self.items[0][0].shape[1]) // 2 - km.shape[1] // 2
                over(rgb, al, hex_rgb(self.T["kicker"]) * (1 - hk) + self.hot * hk, km[:, :cut] * self.op, kx, ky)
        return rgb, al

    def pick_mode(self, f, m):
        """Blend Behind's auto: every mode on this frame, scored as the mean colour difference (CIE Lab ΔE) of the
        letters against the wall, the pixels behind the person left out; ties go to the earlier mode."""
        rgb, al = self.layer(self.a.e - OUT_S - 0.01)       # the lines in full, before the ghost zoom out
        hh = rgb.shape[0]
        sel = (al > 0.5) & (m[:hh] < 0.5)
        if sel.sum() < 50:
            sel = al > 0.5
        room = f[:hh]
        base = lab(room[sel])
        score = {md: float(np.linalg.norm(lab(blend_px(room, rgb, al, md)[sel]) - base, axis=-1).mean()) for md in AUTO_MODES}
        best = max(AUTO_MODES, key=lambda md: (round(score[md], 1), -AUTO_MODES.index(md)))
        print("stack blend auto: " + ", ".join(f"{md} ΔE {v:.0f}" for md, v in sorted(score.items(), key=lambda kv: -kv[1]))
              + f" -> {best}")
        return best

    def __call__(self, f, t, k, m):
        a = self.a
        if self.pull:                                    # focus pull: out over 2 frames, back over 6 (v2 17.10-17.37)
            j = (t - self.t_in) * 30
            sig = 0.012 * self.W if j < -1.5 else (0.02 * self.W if j < -0.5 else 0.02 * self.W * 0.65 ** (j + 1))
            if sig > 0.6:
                f = cv2.GaussianBlur(f, (0, 0), sig)
        rgb, al = self.layer(t)
        q = fx.ease_in(clip01((t - (a.e - OUT_S)) / OUT_S))   # the ghost zoom out
        bg = f.copy()
        hh = rgb.shape[0]
        if self.dim:                                     # the room darkens behind the type, fading out under it
            d = self.dim * env(t, a.s, a.e, 0.3, OUT_S)
            y = np.linspace(0, 1, f.shape[0], dtype=np.float32)
            band = np.clip(1 - (y - hh / f.shape[0]) / 0.15, 0, 1)[:, None, None]
            bg *= 1 - d * band
        if q > 0:
            cy, cx = hh / 2, f.shape[1] / 2
            out_rgb, out_a = np.zeros_like(rgb), np.zeros_like(al)
            for s_, w_ in ((1 + 0.16 * q, 0.35), (1 + 0.08 * q, 1.0)):
                M = cv2.getRotationMatrix2D((cx, cy), 0, s_)
                r_ = cv2.warpAffine(rgb, M, (f.shape[1], hh))
                a_ = cv2.warpAffine(al, M, (f.shape[1], hh)) * w_ * (1 - q)
                out_rgb = out_rgb * (1 - a_[..., None]) + r_ * a_[..., None]
                out_a = out_a + a_ * (1 - out_a)
            rgb, al = out_rgb, out_a
        if self.enter == "hot" and t >= self.t_in:      # the halo, screened under the type while it is hot
            hk = 0.45 ** max(0.0, (t - self.t_in) * 30)
            if hk > 0.03:
                g = np.clip(cv2.GaussianBlur(al, (0, 0), 0.02 * self.H) * 1.6 * hk, 0, 1)[..., None] * self.halo
                bg[:hh] = 1 - (1 - bg[:hh]) * (1 - g)
        if self.mode == "auto":                          # measured once, on the first frame, with the lines in full
            self.mode = self.pick_mode(f, m)
        if self.mode:
            bg[:hh] = blend_px(bg[:hh], rgb, al, self.mode)
        else:
            bg[:hh] = bg[:hh] * (1 - al[..., None]) + rgb * al[..., None]
        mm = m[..., None]
        out = bg * (1 - mm) + f * mm
        if self.front_y is not None:                     # the --front line, over the speaker, with the same ghost zoom out
            rf, af = self.layer(t, front=True)
            if q > 0:
                fh = next(h for (_, _, _, h, fr) in self.items if fr)
                M = cv2.getRotationMatrix2D((f.shape[1] / 2, self.front_y + fh / 2), 0, 1 + 0.08 * q)
                rf = cv2.warpAffine(rf, M, (f.shape[1], f.shape[0])); af = cv2.warpAffine(af, M, (f.shape[1], f.shape[0])) * (1 - q)
            out = out * (1 - af[..., None]) + rf * af[..., None]
        return out


class Neon:
    """Neon Echo Pass (R31 v4 5.30-5.40 and 27.13-27.23): two beats of 2 frames each. First the phrase in white
    condensed caps lands on a whip (a smeared frame, then sharp); then it echoes as a big neon outline in the serif,
    wider than the frame, and is gone. The reference's neon is cyan (#3699AE sampled, a light core) with a glow; house
    themes draw the outline in their glow colour without the glow (rule 3) unless --glow 1."""
    def __init__(self, a, T, W, H, fps):
        self.a, self.T, self.W, self.H = a, T, W, H
        n = max(2, int(a.frames))
        self.n1, self.n2 = max(1, n // 2), n - max(1, n // 2)
        cap = text_mask(a.text.upper(), T["fonts"].get("caps") or T["fonts"].get("light", "house"), 0.08 * H)
        s = min(0.047 * H / cap.shape[0], 0.86 * W / cap.shape[1])        # caps about 90 px tall on 1920
        self.cap = cv2.resize(cap, (max(1, int(cap.shape[1] * s)), max(1, int(cap.shape[0] * s))), interpolation=cv2.INTER_AREA)
        neo = text_mask(a.text, T["fonts"]["serif"], 0.12 * H)
        s = min(0.095 * H / neo.shape[0], 1.6 * W / neo.shape[1])         # the echo: bigger, it runs off both edges
        neo = cv2.resize(neo, (max(1, int(neo.shape[1] * s)), max(1, int(neo.shape[0] * s))), interpolation=cv2.INTER_AREA)
        self.line = outline(neo, max(2, int(round(0.0024 * H))))
        self.col = hex_rgb(T.get("neon") or T["glow"])
        self.core = self.col * 0.45 + WHITE * 0.55
        self.glow = (a.glow > 0) if a.glow is not None and a.glow >= 0 else bool(T.get("neon"))
        if self.glow:
            p = int(0.03 * H)
            g = np.pad(self.line, p)
            self.halo = np.clip(cv2.GaussianBlur(g, (0, 0), 0.005 * H) * 2.4 + cv2.GaussianBlur(g, (0, 0), 0.018 * H) * 1.1, 0, 1)
            self.hp = p
        self.k0 = int(round(a.s * fps))

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        j = k - self.k0
        if not 0 <= j < self.n1 + self.n2:
            return f
        sgn = -1 if a.dir == "rl" else 1
        out = f.copy()
        cy = a.y * H
        if j < self.n1:                                       # beat 1: the caps land on a whip
            ch, cw = self.cap.shape
            last = j == self.n1 - 1
            mk = self.cap if last else cv2.blur(np.pad(self.cap, ((0, 0), (int(0.06 * W),) * 2)), (int(0.1 * W) | 1, 1))
            dx = 0 if last else -sgn * 0.05 * W * (self.n1 - 1 - j) / max(1, self.n1 - 1)
            paste(out, WHITE, mk, W / 2 - mk.shape[1] / 2 + dx, cy - ch / 2)
            return out
        q = 1.0 if j == self.n1 else 0.85                     # beat 2: the neon echo
        lh, lw = self.line.shape
        x, y = W / 2 - lw / 2, cy - lh / 2
        if self.glow:
            gl = np.zeros_like(out)
            paste(gl, self.col, self.halo * q, x - self.hp, y - self.hp)
            out = 1 - (1 - out) * (1 - gl)                    # screen
        paste(out, self.core, self.line * q, x, y)
        return out


class Sweep:
    """Pixel Sweep (R31 v4 8.37, 23.93, 21.9): a band of pixel blocks crosses the frame in 0.5-0.6 s; behind it the
    next shot, ahead the last one; the blocks re-roll every frame (the digital chatter)."""
    def __init__(self, a, T, W, H, info):
        self.a, self.W, self.H = a, W, H
        fps = info["fps"]
        self.kT = int(round(a.s * fps))
        self.A = grab(a.video, info, self.kT - 1)
        self.B = grab(a.video, info, self.kT)
        self.c1, self.c2 = hex_rgb(T["sweep"][0]), hex_rgb(T["sweep"][1])
        self.b = max(8, int(a.block * W))
        self.d = a.dur
        self.t0 = a.s - 0.48 * a.dur

    def __call__(self, f, t, k, m):
        a, W, H, b = self.a, self.W, self.H, self.b
        p = clip01((t - self.t0) / self.d)
        if p <= 0 or p >= 1:
            return f
        A = f if k < self.kT else self.A
        B = f if k >= self.kT else self.B
        L = H if a.dir == "tb" else W
        bw = 0.24 * L
        c = -bw + (L + 2 * bw) * (3 * p * p - 2 * p * p * p)     # smoothstep across
        pos = (np.arange(H)[:, None] if a.dir == "tb" else np.arange(W)[None, :]).astype(np.float32)
        if a.dir == "rl":
            pos = W - pos
        u = (pos - (c - bw / 2)) / bw                            # <0 passed (B), >1 ahead (A)
        base = np.where(u < 0.5, 1.0, 0.0).astype(np.float32)[..., None]   # hidden under the band's solid middle
        out = B * base + A * (1 - base)
        gw, gh = W // b + 1, H // b + 1
        rng = np.random.default_rng(k * 7919 + 13)
        r = rng.random((gh, gw)).astype(np.float32)
        r2 = rng.random((gh, gw)).astype(np.float32)
        gy, gx = (np.arange(gh) * b + b / 2), (np.arange(gw) * b + b / 2)
        gp = (gy[:, None] * np.ones((1, gw))) if a.dir == "tb" else (np.ones((gh, 1)) * gx[None, :])
        if a.dir == "rl":
            gp = W - gp
        gu = ((gp - (c - bw / 2)) / bw).astype(np.float32)
        inb = (gu > -0.25) & (gu < 1.25)
        spark = (gu >= 1.25) & (gu < 2.2) & (r < 0.07)
        smallA = cv2.resize(A, (gw, gh), interpolation=cv2.INTER_AREA)
        smallB = cv2.resize(B, (gw, gh), interpolation=cv2.INTER_AREA)
        mid = 1 - np.abs(np.clip(gu, 0, 1) * 2 - 1)
        pick = np.where(r < 0.10 + 0.22 * mid, 1, np.where(r < 0.16 + 0.34 * mid, 2, np.where(r2 > np.clip(gu, 0, 1), 3, 4)))
        cols = np.zeros((gh, gw, 3), np.float32)
        cols[pick == 1] = self.c1
        cols[pick == 2] = self.c2
        cols[pick == 3] = smallB[pick == 3]
        cols[pick == 4] = smallA[pick == 4]
        alpha = (inb * (1 - np.clip(np.abs(gu - 0.5) - 0.5, 0, 0.75) / 0.75)).astype(np.float32)
        cols[spark] = self.c2
        alpha[spark] = 0.85
        big_c = cv2.resize(cols, (gw * b, gh * b), interpolation=cv2.INTER_NEAREST)[:H, :W]
        big_a = cv2.resize(alpha, (gw * b, gh * b), interpolation=cv2.INTER_NEAREST)[:H, :W, None]
        return out * (1 - big_a) + big_c * big_a


class XRay:
    """X-ray Flash (R31 v3 12.17 red, 42.83 and v4 24.73 blue): 1 frame pixelated, 3 frames inverted high-key tinted,
    1 white frame, then the cut. --after 2 lets the next shot open from white over 2 frames."""
    def __init__(self, a, T, W, H, info):
        self.a, self.W, self.H = a, W, H
        self.kT = int(round(a.s * info["fps"]))
        self.tint = hex_rgb(T["xray"])
        self.b = max(8, int(0.035 * W))

    def __call__(self, f, t, k, m):
        j = k - self.kT
        W, H, b = self.W, self.H, self.b
        if j == -5:
            sm = cv2.resize(f, (W // b, H // b), interpolation=cv2.INTER_AREA)
            return cv2.resize(sm, (W, H), interpolation=cv2.INTER_NEAREST)
        if -4 <= j <= -2:
            y = 1 - luma(f)
            y = 0.30 + 0.70 * np.power(np.clip(y, 0, 1), 0.55)
            e = cv2.Laplacian(cv2.GaussianBlur(luma(f), (0, 0), 1.5), cv2.CV_32F, ksize=3)
            y = np.clip(y - np.abs(e) * 2.2, 0, 1)
            boost = 0.06 * (j + 4)                       # each frame a little brighter
            out = y[..., None] * WHITE + (1 - y[..., None]) * self.tint
            return np.clip(out + boost, 0, 1)
        if j == -1:
            return np.full_like(f, 0.97)
        if 0 <= j < self.a.after:
            w = 0.7 * (1 - (j + 1) / (self.a.after + 1))
            return f * (1 - w) + w
        return f


class Inset:
    """Viewfinder Inset (R31 v4 5.3, 16.4, 25.17): corner brackets open outward from the middle (0.3 s), the b-roll
    focuses in inside a rounded 16:9 inset, the speaker keeps talking; brackets close and it blurs out at the end."""
    def __init__(self, a, T, W, H, face, f0, m0, fps):
        self.a, self.T, self.W, self.H = a, T, W, H
        ratio = 9 / 16
        head_top = None
        if m0 is not None:
            rows = np.where((m0 > 0.5).sum(1) > 0.02 * W)[0]
            head_top = int(rows.min()) if len(rows) else None
        if head_top is None:
            head_top = int((face["top"] - 0.5 * face["fh"]) * H)
        place = a.place
        top_room = head_top - int(0.06 * H)
        if place == "auto":
            place = "top" if top_room >= 0.16 * H else "chest"
        if place == "top":
            w = int(min(a.w * W, top_room * 16 / 9))
            h = int(w * ratio)
            y0 = int(0.035 * H)
        else:
            # just under the beard (chin + 0.35 face heights; it was 0.9 and the inset came out tiny, 2026-12-17), ending by
            # the safe floor y 1500; when that leaves less than 0.16 H it may reach into the blur slot (y 1600, decision 14)
            chest = int((face["chin"] + 0.35 * face["fh"]) * H)
            floor = int(1500 / 1920 * H)
            if floor - chest < 0.16 * H:
                floor = int(1600 / 1920 * H)
            h = int(min(a.w * W * ratio, floor - chest))
            w = int(h / ratio)
            y0 = chest
        self.place = place
        self.x0, self.y0, self.w, self.h = (W - w) // 2, y0, w, h
        self.mask = rounded(w, h, 0.035 * w)
        self.rim = outline(rounded(w, h, 0.035 * w, 0), 2) * 0.5
        self.clip = Clip(a.clip, w, h, fps, a.clip_in)
        self.clip2 = Clip(a.split, w, h, fps, a.clip_in) if a.split else None
        self.col = hex_rgb(T["bracket"])
        self.labels = [x.strip() for x in (a.labels or "BEFORE|AFTER").split("|")] if a.split else []
        self.lab = [text_mask(x.upper(), "inter-display-bold", 0.018 * H, 0.02) for x in self.labels]
        self.tag = text_mask(a.tag, "inter-display-bold", 0.016 * H) if a.tag else None

    def brackets(self, out, s, al):
        W = self.W
        cx, cy = self.x0 + self.w / 2, self.y0 + self.h / 2
        hw, hh = self.w / 2 * 1.035 * s, self.h / 2 * 1.06 * s
        arm, th = int(0.075 * self.w * max(s, 0.4)), max(5, int(0.0055 * W))
        lay = np.zeros(out.shape[:2], np.float32)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = int(cx + sx * hw), int(cy + sy * hh)
                cv2.line(lay, (x, y), (x - sx * arm, y), 1.0, th, cv2.LINE_AA)
                cv2.line(lay, (x, y), (x, y - sy * arm), 1.0, th, cv2.LINE_AA)
        a_ = lay * al
        out[:] = out * (1 - a_[..., None]) + self.col * a_[..., None]

    def __call__(self, f, t, k, m):
        a = self.a
        img = self.clip.next()
        if self.clip2 is not None:
            img2 = self.clip2.next()
            half = self.w // 2
            img = np.concatenate([img[:, :half], img2[:, half:]], 1)
        out = f.copy()
        pin = clip01((t - a.s) / 0.3)
        pout = clip01((t - (a.e - OUT_S)) / OUT_S)
        bs = 0.35 + 0.65 * fx.ease_out(pin) + 0.05 * fx.ease_in(pout)
        bal = min(1.0, pin * 3) * (1 - fx.ease_in(pout))
        pi = fx.ease_out(clip01((t - a.s - 0.18) / 0.32))
        vis = pi * (1 - fx.ease_in(pout))
        if vis > 0:
            sig = 16 * (1 - pi) + 14 * fx.ease_in(pout)
            if sig > 0.5:
                img = cv2.GaussianBlur(img, (0, 0), sig)
            sc = 1.06 - 0.06 * pi
            if sc != 1:
                M = cv2.getRotationMatrix2D((self.w / 2, self.h / 2), 0, sc)
                img = cv2.warpAffine(img, M, (self.w, self.h), borderMode=cv2.BORDER_REFLECT)
            if self.clip2 is not None:
                x = self.w // 2
                img[:, x - 2:x + 2] = 1.0
                for i, lm in enumerate(self.lab):
                    lx = int(0.04 * self.w) if i == 0 else self.w - int(0.04 * self.w) - lm.shape[1]
                    ly = self.h - int(0.06 * self.h) - lm.shape[0]
                    paste(img, np.zeros(3, np.float32), cv2.GaussianBlur(np.pad(lm, 6), (0, 0), 3) * 0.55, lx - 6, ly - 4)
                    paste(img, WHITE, lm, lx, ly)
            al = self.mask * vis
            paste(out, img, al, self.x0, self.y0)
            paste(out, WHITE, self.rim * vis, self.x0, self.y0)
            if a.behind and m is not None:             # the speaker stays in front of the inset (R31 v4 6.0)
                out[:] = out * (1 - m[..., None]) + f * m[..., None]
            if self.tag is not None:
                tm = self.tag
                pw, ph = tm.shape[1] + int(0.03 * self.W), tm.shape[0] + int(0.014 * self.H)
                px, py = self.x0 + int(0.03 * self.w), self.y0 - ph // 2
                paste(out, ramp(ph, pw, self.T["key"]), rounded(pw, ph, ph / 2) * vis, px, py)
                paste(out, WHITE, tm * vis, px + (pw - tm.shape[1]) // 2, py + (ph - tm.shape[0]) // 2)
        if bal > 0:
            self.brackets(out, bs, bal)
        return out


class Circle:
    """Shrink to Circle (R31 v2 1.07): the frame becomes a pill, then a circle, in about 0.4 s with soft edges, on the
    theme canvas; --tags pop round it one by one."""
    def __init__(self, a, T, W, H, face):
        self.a, self.T, self.W, self.H = a, T, W, H
        self.D = int(a.d * W)
        self.fc = (face["cx"] * W, (face["top"] + face["chin"]) / 2 * H)
        self.sc = float(np.clip(0.5 * self.D / (face["fh"] * H), 0.3, 1.0))
        self.target = (W / 2, 0.40 * H)
        self.tags = [x.strip() for x in (a.tags or "").split("|") if x.strip()][:6]
        self.chips = []
        dark = T["card"] in ("clear", "ink", "red")
        for i, txt in enumerate(self.tags):
            tm = text_mask(txt, "inter-display-bold", 0.024 * H)       # was 0.019 H: too small on a phone (2026-12-17)
            pw, ph = tm.shape[1] + int(0.085 * W), tm.shape[0] + int(0.03 * H)
            body = rounded(pw, ph, ph / 2)
            self.chips.append((tm, pw, ph, body, dark))

    def geom(self, p):
        W, H, D = self.W, self.H, self.D
        p1, p2 = fx.ease_out(clip01(p / 0.6)), fx.ease_out(clip01((p - 0.45) / 0.55))
        hw = W / 2 + (D / 2 - W / 2) * p1
        hh = H / 2 + (0.8 * D - H / 2) * p1 + (D / 2 - 0.8 * D) * p2
        r = (D / 2) * p1
        s = 1 + (self.sc - 1) * fx.ease_out(clip01(p))
        cx = W / 2 + (self.target[0] - W / 2) * fx.ease_out(p)
        cy = H / 2 + (self.target[1] - H / 2) * fx.ease_out(p)
        return hw, hh, r, s, cx, cy

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        p = env(t, a.s, a.e, 0.45, 0.4)
        if p <= 0:
            return f
        hw, hh, r, s, cx, cy = self.geom(p)
        fcx, fcy = self.fc
        e = fx.ease_out(p)                           # the anchor slides from the frame's centre to the face, and
        ax, ay = W / 2 + (fcx - W / 2) * e, H / 2 + (fcy - H / 2) * e   # lands on the circle's centre
        M = np.float32([[s, 0, cx - ax * s], [0, s, cy - ay * s]])
        inner = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        mask = rrect(H, W, cx - hw, cy - hh, cx + hw, cy + hh, r)
        bg = canvas(self.T, f, W, H)
        out = bg * (1 - mask[..., None]) + inner * mask[..., None]
        if p > 0.5:
            ring = outline(cv2.GaussianBlur(mask, (0, 0), 0.6), max(3, int(0.004 * W))) * 0.75 * clip01((p - 0.5) * 4)
            out = out * (1 - ring[..., None]) + ring[..., None]
        n = len(self.chips)
        for i, (tm, pw, ph, body, dark) in enumerate(self.chips):
            q = fx.ease_out(clip01((t - a.s - 0.42 - 0.09 * i) / 0.3)) * (1 - fx.ease_in(clip01((t - (a.e - 0.4)) / 0.25)))
            if q <= 0:
                continue
            ang = np.radians(-150 + 300 * (i + 0.5) / n) if n > 1 else np.radians(-90)
            R = self.D / 2 + 0.11 * W
            px, py = cx + R * np.sin(ang) * 1.05, cy - R * np.cos(ang) * 0.95
            sc = 0.6 + 0.4 * q
            bw_, bh_ = max(2, int(pw * sc)), max(2, int(ph * sc))
            b_ = cv2.resize(body, (bw_, bh_))
            px = float(np.clip(px, bw_ / 2 + 0.03 * W, W - bw_ / 2 - 0.03 * W))
            fill = self.T.get("chipFill")
            if fill:                                  # R31 orbit labels: a filled blue pill, white words, no dot
                c0 = hex_rgb(fill)
                paste(out, ramp(bh_, bw_, [(0.0, np.minimum(1, c0 * 1.1 + 0.06)), (1.0, c0 * 0.92)]), b_ * q,
                      px - bw_ / 2, py - bh_ / 2)
                tmr = cv2.resize(tm, (max(1, int(tm.shape[1] * sc)), max(1, int(tm.shape[0] * sc))))
                lk = float(np.dot(c0 ** 2.2, [0.2126, 0.7152, 0.0722]))       # a light pill (cyan, lime) takes ink words
                paste(out, WHITE if lk < 0.38 else hex_rgb("#0B1A22"), tmr * q, px - tmr.shape[1] / 2, py - tmr.shape[0] / 2)
                continue
            if dark:
                paste(out, WHITE, b_ * 0.20 * q, px - bw_ / 2, py - bh_ / 2)
                paste(out, WHITE, outline(b_, 2) * 0.6 * q, px - bw_ / 2, py - bh_ / 2)
                tc = WHITE
            else:
                paste(out, WHITE, b_ * 0.94 * q, px - bw_ / 2, py - bh_ / 2)
                paste(out, hex_rgb("#202B38"), outline(b_, 2) * 0.10 * q, px - bw_ / 2, py - bh_ / 2)
                tc = hex_rgb(self.T["cardText"]) if self.T["cardText"] != "#FFFFFF" else hex_rgb("#202B38")
            tmr = cv2.resize(tm, (max(1, int(tm.shape[1] * sc)), max(1, int(tm.shape[0] * sc))))
            dot = int(0.012 * W * sc)
            paste(out, ramp(dot, dot, self.T["key"]), rounded(dot, dot, dot / 2, 0.8) * q, px - bw_ / 2 + 0.03 * W * sc, py - dot / 2)
            paste(out, tc, tmr * q, px - tmr.shape[1] / 2 + 0.012 * W * sc, py - tmr.shape[0] / 2)
        return out


class CardStage:
    """Speaker Card (R38, 2026-12-22, from the owner's "10% better" pin): the whole picture shrinks to a rounded card on a
    clean wall in 0.45 s, a big word or number stands up behind its top edge, and --fan pictures slide out at the sides
    from behind it. The speaker keeps talking in the card; at the end it grows back to the full frame."""
    def __init__(self, a, T, W, H):
        self.a, self.W, self.H = a, W, H
        self.cw, self.top = int((a.d if a.d_given else 0.62) * W), int((a.top if a.top_given else 0.265) * H)
        light, base, deep = role_colours(T, a, a.color or "red")
        self.m = None
        if a.text:
            m = text_mask(a.text, a.font or "inter-display", 0.30 * W, -0.05)
            k = min(0.80 * W / m.shape[1], 0.16 * H / m.shape[0])
            self.m = cv2.resize(m, (max(1, int(m.shape[1] * k)), max(1, int(m.shape[0] * k))), interpolation=cv2.INTER_AREA)
            self.col = flat_glass_fill(self.m, (light, base, deep))[0]
        self.fan = []
        for q in [x for x in (a.fan or "").split("|") if x][:6]:
            im = cv2.imread(q, cv2.IMREAD_UNCHANGED)
            if im is None:
                sys.exit(f"--fan: can't read {q}")
            im = im.astype(np.float32) / 255
            al = im[..., 3] if im.shape[2] == 4 else rounded(im.shape[1], im.shape[0], 0.05 * im.shape[1])
            k = 0.30 * W / im.shape[1]
            sz = (int(im.shape[1] * k), int(im.shape[0] * k))
            self.fan.append((cv2.resize(im[..., 2::-1], sz, interpolation=cv2.INTER_AREA), cv2.resize(al, sz, interpolation=cv2.INTER_AREA)))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = np.clip(1.06 - 0.11 * yy / H - 0.10 * np.hypot((xx - W / 2) / W, (yy - 0.4 * H) / H), 0, 1)[..., None]
        self.light = hex_rgb("#F1F3F4") * g

    def wall(self, f):
        if self.a.wall == "light":
            return self.light
        b = cv2.GaussianBlur(cv2.resize(f, (self.W // 8, self.H // 8), interpolation=cv2.INTER_AREA), (0, 0), 0.03 * self.W / 8)
        b = cv2.resize(b, (self.W, self.H), interpolation=cv2.INTER_CUBIC)
        return b * 0.62 if self.a.wall == "room" else b * 0.10 + hex_rgb("#050607") * 0.9

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        p = env(t, a.s, a.e, 0.45, 0.38)
        if p <= 0:
            return f
        z = 1 + (self.cw / W - 1) * p                          # the whole picture, never cropped: the card is a small reel
        cw, ch = max(2, int(round(W * z))), max(2, int(round(H * z)))
        x, y = (W - cw) / 2, self.top * p + (0 if p < 1 else 0)
        out = self.wall(f).copy()
        q = fx.ease_out(clip01((t - a.s - 0.20) / 0.42)) * (1 - fx.ease_in(clip01((t - (a.e - 0.38)) / 0.2)))
        if self.m is not None and q > 0:                       # the word: its foot sits 20 % behind the card's top edge
            h, w = self.m.shape
            paste(out, self.col, self.m * clip01(q * 1.6), (W - w) / 2, self.top - 0.80 * h * q + 0.35 * h * (1 - q))
        for i, (im, al) in enumerate(self.fan):
            q = fx.ease_out(clip01((t - a.s - 0.55 - 0.07 * i) / 0.40)) * (1 - fx.ease_in(clip01((t - (a.e - 0.40)) / 0.2)))
            if q <= 0:
                continue
            sd, row = (-1 if i % 2 == 0 else 1), i // 2
            rot, h, w = sd * (7 - 5 * row) * q, *al.shape
            R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1.0)
            c, n = abs(R[0, 0]), abs(R[0, 1])
            bw, bh = int(h * n + w * c) + 2, int(h * c + w * n) + 2
            R[:, 2] += ((bw - w) / 2, (bh - h) / 2)
            im2, al2 = cv2.warpAffine(im, R, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(al, R, (bw, bh))
            cx = W / 2 + sd * q * (self.cw / 2 + 0.055 * W)
            paste(out, im2, al2, cx - bw / 2, self.top + 0.17 * H + row * 0.125 * H - bh / 2)
        rad = 0.045 * W * clip01(p * 3)
        body = rounded(cw, ch, max(1, rad), 0.8) if rad >= 1 else np.ones((ch, cw), np.float32)
        if a.wall == "light":                                  # a photo card's soft contact shade on the wall (not glass)
            sh = np.zeros((H // 4, W // 4), np.float32)
            paste3 = cv2.resize(body, (max(1, cw // 4), max(1, ch // 4)))
            sy, sx = int((y + 0.012 * H) / 4), int(x / 4)
            hh, ww = min(paste3.shape[0], sh.shape[0] - sy), min(paste3.shape[1], sh.shape[1] - sx)
            sh[sy:sy + hh, sx:sx + ww] = paste3[:hh, :ww]
            sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 0.02 * W / 4), (W, H)) * 0.26 * p
            out *= 1 - sh[..., None]
        paste(out, cv2.resize(f, (cw, ch), interpolation=cv2.INTER_AREA), body, x, y)
        return out


class BgSplit:
    """Split Background (R31 v3 9.13): the room behind the speaker splits into two plates along a slanted white line,
    a big label on each; the speaker stays in front."""
    def __init__(self, a, T, W, H, face, fps):
        self.a, self.T, self.W, self.H = a, T, W, H
        self.cx = face["cx"] * W
        self.tan = np.tan(np.radians(a.slant))
        self.left = Clip(a.left, W, H, fps) if a.left and a.left != "room" else None
        self.right = Clip(a.right, W, H, fps) if a.right and a.right != "room" else None
        labs = [x.strip() for x in (a.labels or "YES|NO").split("|")][:2]
        # --label-at "0.12,2.6": when each label lands, seconds after the start (default 0.12, 0.20); its icon follows
        # 0.16 s later. Land the second label on its spoken word for a second moment (2026-12-19, pre-workout label reel)
        la = [float(x) for x in (getattr(a, "label_at", None) or "").split(",") if x.strip()]
        self.la = (la + [0.12, 0.20][len(la):])[:2] if len(la) < 2 else la[:2]
        # --label-y: the labels' top, a share of the height. R31 puts them at 0.07 (y 134 on 1920), inside the top 250 px
        # that Instagram's top bar covers; a house reel sets them just above the head (2026-12-19, owner: "Double Check
        # position"): 0.13 or lower keeps them clear of the bar
        self.ly = a.label_y if getattr(a, "label_y", None) is not None else 0.07
        fk = a.font or T["fonts"]["stack"]
        self.labs = []
        for i, txt in enumerate(labs):
            mk = text_mask(txt.upper(), fk, 0.15 * H)
            self.labs.append(mk)
        s = min([0.36 * W / mk.shape[1] for mk in self.labs] + [1.0])      # both labels at one size (2026-12-24)
        self.labs = [cv2.resize(mk, (int(mk.shape[1] * s), int(mk.shape[0] * s)), interpolation=cv2.INTER_AREA) for mk in self.labs]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xl = self.cx + (yy - H / 2) * self.tan
        self.d = xx - self.xl
        ly_ = int(self.ly * H)                                    # and kept off the frame's edge and the split line
        xm = self.cx + (ly_ + self.labs[0].shape[0] / 2 - H / 2) * self.tan
        room = min([xm - 0.09 * W] + [W - xm - 0.09 * W] * (len(self.labs) > 1))
        s = min(1.0, max(0.12 * W, room) / max(mk.shape[1] for mk in self.labs))
        self.labs = [cv2.resize(mk, (int(mk.shape[1] * s), int(mk.shape[0] * s)), interpolation=cv2.INTER_AREA) for mk in self.labs]
        # --icons "samosa|cup-straw": a 3D icon under each label (owner, 2026-12-17), an emoji name or a picture file
        self.icons = []
        self.face = face
        for name in [x.strip() for x in (a.icons or "").split("|")][:2]:
            if not name:
                self.icons.append(None); continue
            pth = Path(name) if Path(name).is_file() else SKILL / "assets" / "emoji" / f"{name}.webp"
            im = cv2.imread(str(pth), cv2.IMREAD_UNCHANGED)
            if im is None or im.shape[2] != 4:
                sys.exit(f"--icons: {name!r} is not an emoji name (assets/emoji) or a picture with transparency")
            sz = int(0.17 * W)
            im = cv2.resize(im, (sz, sz), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            self.icons.append((im[..., 2::-1].copy(), im[..., 3].copy()))

    def plates(self, f):
        T = self.T
        y = luma(cv2.GaussianBlur(f, (0, 0), 6))[..., None]
        k = T["key"]
        lo, hi = k[-1][1] * 0.55, k[0][1]
        L = self.left.next() if self.left else lo + (hi - lo) * y
        ink_lo, ink_hi = hex_rgb("#121922"), hex_rgb("#46668C")
        R = self.right.next() if self.right else ink_lo + (ink_hi - ink_lo) * y
        return L, R

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        p = env(t, a.s, a.e, 0.3, OUT_S)
        if p <= 0:
            return f
        L, R = self.plates(f)
        side = np.clip(self.d / 1.5 + 0.5, 0, 1)[..., None]       # 0 left, 1 right
        bg = L * (1 - side) + R * side
        draw = fx.ease_out(clip01((t - a.s) / 0.25))
        yy = np.arange(H, dtype=np.float32)[:, None]
        line = np.clip(4.5 - np.abs(self.d), 0, 1) * (yy < draw * H)
        bg = bg * (1 - line[..., None]) + line[..., None]
        for i, mk in enumerate(self.labs):
            q = fx.ease_out(clip01((t - a.s - self.la[i]) / 0.28))
            if q <= 0:
                continue
            s = 1.25 - 0.25 * q
            mr = cv2.resize(mk, (int(mk.shape[1] * s), int(mk.shape[0] * s)))
            ly = int(self.ly * H)
            xl = self.cx + (ly + mr.shape[0] / 2 - H / 2) * self.tan
            lx = (xl - 0.04 * W - mr.shape[1]) if i == 0 else (xl + 0.04 * W)
            lx = float(np.clip(lx, 0.03 * W, W - 0.03 * W - mr.shape[1]))
            paste(bg, ramp(mr.shape[0], mr.shape[1], self.T["word"]), mr * q, lx, ly)
            ic = self.icons[i] if i < len(self.icons) else None
            if ic is not None:                     # the icon pops in under its label, kept clear of the face
                qi = clip01((t - a.s - self.la[i] - 0.16) / 0.32)
                if qi > 0:
                    sc = max(0.05, backout(qi))
                    rgb, al = ic
                    sz = max(2, int(rgb.shape[0] * sc))
                    rgb_, al_ = cv2.resize(rgb, (sz, sz)), cv2.resize(al, (sz, sz))
                    ly0 = int(self.ly * H + mk.shape[0] + 0.025 * H)          # under the label at its rest size
                    cxl = lx + mr.shape[1] / 2
                    fx0, fx1 = (self.face["cx"] - 0.9 * self.face["fw"]) * W, (self.face["cx"] + 0.9 * self.face["fw"]) * W   # the turban
                    half = rgb.shape[0] / 2 + 0.02 * W
                    head_top = (self.face["top"] - 0.6 * self.face["fh"]) * H          # the turban's top, roughly
                    if ly0 + rgb.shape[0] > head_top:                                   # only beside the head: dodge it
                        cxl = min(cxl, fx0 - half) if i == 0 else max(cxl, fx1 + half)
                    cxl = float(np.clip(cxl, 0.03 * W + half, W - 0.03 * W - half))
                    paste(bg, rgb_, al_ * min(1.0, qi * 3), cxl - sz / 2, ly0 + (rgb.shape[0] - sz) / 2)
        bg = f * (1 - p) + bg * p
        mm = m[..., None]
        return bg * (1 - mm) + f * mm


class BgCard:
    """Card Behind (R31 v4 27.20-28.5, measured): the room dims and softens, and a b-roll plays in a tall rounded card
    behind the head: about 795 x 1060 on 1080x1920 (x 135-930, top 93, 3:4), radius about 53, a translucent glass
    frame about 9 px; it lands on the cut and settles from 1.03x to 1x over 0.5 s."""
    def __init__(self, a, T, W, H, fps):
        self.a, self.T, self.W, self.H = a, T, W, H
        w = int(a.w * W)
        h = int(min(0.62 * H, w / a.card_aspect))
        self.x0, self.y0, self.cw, self.ch = (W - w) // 2, int(a.card_y * H), w, h
        r = 0.066 * w
        self.mask = rounded(w, h, r)
        self.rim = outline(rounded(w, h, r, 0), max(3, int(round(0.011 * w)))) * 0.42
        self.clip = Clip(a.clip, w, h, fps, a.clip_in)

    def __call__(self, f, t, k, m):
        a, W = self.a, self.W
        img = self.clip.next()
        p = env(t, a.s, a.e, 0.12, OUT_S)
        if p <= 0:
            return f
        bg = cv2.GaussianBlur(f, (0, 0), 0.02 * W * p + 0.1) * (1 - 0.32 * p)
        sig = 8 * (1 - p)
        if sig > 0.5:
            img = cv2.GaussianBlur(img, (0, 0), sig)
        sc = (1 + 0.03 * (1 - fx.ease_out(clip01((t - a.s) / 0.5)))) * (0.97 + 0.03 * p)
        M = cv2.getRotationMatrix2D((self.cw / 2, self.ch / 2), 0, sc)
        msk = cv2.warpAffine(self.mask, M, (self.cw, self.ch)) * p
        img = cv2.warpAffine(img, M, (self.cw, self.ch), borderMode=cv2.BORDER_REFLECT)
        paste(bg, img, msk, self.x0, self.y0)
        paste(bg, WHITE, cv2.warpAffine(self.rim, M, (self.cw, self.ch)) * p, self.x0, self.y0)
        mm = m[..., None]
        return bg * (1 - mm) + f * mm


class Rise:
    """Rise from the White Page (R42, 2026-12-24): a clean white page, the speaker rises up into it in 0.5 s, and the room
    paints in behind them from the floor up in thin uneven strips. After --dur (0.8 s) the picture is the take again, so
    big words behind the head (Colour Stack) can land from start + 0.8 s. Starting on the reel's first frame, the speaker is
    already part of the way up, so the first frame is never blank."""
    def __init__(self, a, W, H):
        self.a, self.W, self.H = a, W, H
        self.dur = a.dur if a.dur_given else 0.8
        self.lift = 0.2 if a.s < 0.1 else 0.0
        n = int(np.ceil(W / max(4, round(W / 90))))
        self.jit = np.repeat(np.random.default_rng(7).random(n), int(np.ceil(W / n)))[:W]
        self.yy = np.arange(H, dtype=np.float32)[:, None]

    def __call__(self, f, t, k, m):
        u = clip01((t - self.a.s) / self.dur)
        if u >= 1:
            return f
        H = self.H
        r = fx.ease_out(clip01(self.lift + (1 - self.lift) * u / 0.62))
        w = clip01((u - 0.34) / 0.66)
        w = w * w * (3 - 2 * w)
        top = H * (1 - w * 1.25) + self.jit * 0.22 * H * (1 - w) if w > 0 else np.full(self.W, H + 2.0)
        room = np.clip(self.yy - top[None, :], 0, 1).astype(np.float32)[..., None]
        bg = np.full_like(f, 0.98) * (1 - room) + f * room
        M = np.float32([[1, 0, 0], [0, 1, (1 - r) * 0.86 * H]])
        sub = cv2.warpAffine(f, M, (self.W, H), borderMode=cv2.BORDER_REPLICATE)
        mm = cv2.warpAffine(m, M, (self.W, H))[..., None]
        return bg * (1 - mm) + sub * mm


SCRAMBLE = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#%&"


class Headline:
    """Decode Headline (R31 v3/v4 cutaways): the spoken line at the top in a condensed white face, each letter
    decoding through 3 scrambled frames, left to right (about 28 ms a letter); --small = sentence case low."""
    def __init__(self, a, T, W, H, fps):
        self.a, self.T, self.W, self.H, self.fps = a, T, W, H, fps
        small = a.small
        text = a.text if small else a.text.upper()
        self.fk = "inter-display-bold" if small else (a.font or T["fonts"]["stack"])
        size = 0.034 * H if small else (0.058 if self.fk.startswith(("house", "inter")) else 0.085) * H
        f = font(self.fk, size)
        words, lines, cur = text.split(), [], ""
        for w_ in words:
            trial = (cur + " " + w_).strip()
            if f.getlength(trial) > 0.88 * W and cur:
                lines.append(cur)
                cur = w_
            else:
                cur = trial
        lines.append(cur)
        lines = lines[:3]
        widest = max(f.getlength(x) for x in lines)
        if widest > 0.88 * W:
            size *= 0.88 * W / widest
            f = font(self.fk, size)
        self.font, self.size, self.lines = f, size, lines
        key = (a.key or "").upper() if not small else (a.key or "")
        self.slots = []                                            # (char, x, y, index, is_key)
        lh = size * (1.25 if small else 1.02)
        y0 = (0.80 * H) if small else (a.y * H)
        i = 0
        for li, ln in enumerate(lines):
            x = (W - f.getlength(ln)) / 2
            for wi, word in enumerate(ln.split(" ")):
                if wi:
                    x += f.getlength(" ")
                is_key = bool(key) and word.strip(".,!?:;").upper() == key.upper()
                for ch in word:
                    self.slots.append((ch, x, y0 + li * lh, i, is_key))
                    x += f.getlength(ch)
                    i += 1
        self.h_total = lh * len(lines)
        self.y0 = y0
        self.ink = None             # light shot behind the line -> brand ink type (decided per frame, see __call__)

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        p = env(t, a.s, a.e, 0.2, 0.25)
        if p <= 0:
            return f
        out = f.copy()
        # a light shot behind the line (median luma over 0.6) takes brand ink type and no darkening; decided per frame,
        # with a margin (0.55 / 0.65) so it only flips on a cut, never flickers inside one shot (2026-12-17: a cutaway
        # that opens on a white product shot and cuts to a dark room kept ink type on the dark room)
        top_, bot_ = int(max(0, self.y0 - 0.02 * H)), int(min(H, self.y0 + self.h_total + 0.04 * H))
        lum = float(np.median(luma(f[top_:bot_])))
        self.ink = lum > 0.6 if self.ink is None else (lum > 0.55 if self.ink else lum > 0.65)
        self.col = INK_RAMP if self.ink else self.T["word"]
        self.keyc = self.T["key"][-1][1] if self.ink else self.T["key"][len(self.T["key"]) // 2][1]
        if not a.small and not self.ink:
            g = np.clip(1 - np.arange(H, dtype=np.float32) / (self.y0 + self.h_total + 0.12 * H), 0, 1) ** 1.6
            out *= 1 - 0.45 * p * g[:, None, None]
        im = Image.new("L", (W, H), 0)
        km = Image.new("L", (W, H), 0)
        d, dk = ImageDraw.Draw(im), ImageDraw.Draw(km)
        rng = np.random.default_rng(k)
        per = 0.018 if a.small else 0.028
        for ch, x, y, i, is_key in self.slots:
            ti = a.s + 0.04 + i * per
            if t < ti or ch == " ":
                continue
            show = ch if (t - ti) * self.fps >= 3 else SCRAMBLE[rng.integers(len(SCRAMBLE))]
            (dk if is_key else d).text((x, y), show, font=self.font, fill=255)
        mask = np.asarray(im, np.float32) / 255 * p
        kmask = np.asarray(km, np.float32) / 255 * p
        if a.small:
            sh = cv2.GaussianBlur(np.maximum(mask, kmask), (0, 0), 0.004 * H) * 0.6
            out *= 1 - sh[..., None]
        top = int(max(0, self.y0 - 0.02 * H))
        bot = int(min(H, self.y0 + self.h_total + 0.04 * H))
        col = np.zeros((H, W, 3), np.float32)
        col[top:bot] = ramp(bot - top, W, self.col)
        out = out * (1 - mask[..., None]) + col * mask[..., None]
        out = out * (1 - kmask[..., None]) + self.keyc * kmask[..., None]
        return out


# ---------------------------------------------------------------- R33 kinetic type (2026-12-20)
# Measured on the owner's two R33 reels (West Palm Beach vs Delray; "hiring the wrong agent"). The owner: "Check
# typography, colour combinations in typography and motion graphics", "Use same blue and red colour scheme for future
# reels", "Also the orange colour too", "Typography style with same style", "Make them flexible to use according to our
# editing style". Every piece reads the theme (default r33), --font (any family below), --colors and the matte, so it
# works in every house style.
R33_ROLES = {   # (light, base, deep), sampled on the reels' letters (medians of the fill pixels, 720x1280 frames)
    "red": ("#FF5A3C", "#F91C00", "#C81600"),        # wrong / need / a lot of / the heart: #F91C00-#FB1E00, flat
    "blue": ("#01EEFE", "#01D0FE", "#0190FF"),       # Real Estate #01EEFE, cost #01D0FE, Delray #00CDFF, America to #018FFF
    "orange": ("#FE8F0C", "#FE6301", "#E05200"),     # obvious #FE6301, Palm #FB7306 (top #FE8702)
    "yellow": ("#FFE14A", "#FDCD01", "#E3AE00"),     # GO #FDCD01, $30M #FEC902, billion$ #FED601 (not in the house set)
    "white": ("#FFFFFF", "#FFFFFF", "#E6EBF0"),
}
TEXTURE = {"red": 0.16, "blue": 0.62, "orange": 0.5, "yellow": 0.5, "white": 0.0}   # the soft cloud inside the fill
FAMILIES = {    # weight -> file or (variable file, wght); 900 key, 800 mid, 700 lead and captions, 300 thin tail
    "outfit": {w: (FONTS / "Outfit-Variable.ttf", w) for w in (300, 600, 700, 800, 900)},     # R33's match (free, OFL)
    "inter-display": {900: INTER / "InterDisplay-Black.otf", 800: INTER / "InterDisplay-ExtraBold.otf",
                      700: INTER / "InterDisplay-Bold.otf", 600: INTER / "InterDisplay-SemiBold.otf",
                      300: INTER / "InterDisplay-Light.otf"},
    "poppins": {900: FONTS / "Poppins-ExtraBold.ttf", 800: FONTS / "Poppins-ExtraBold.ttf", 700: FONTS / "Poppins-Bold.ttf",
                600: FONTS / "Poppins-SemiBold.ttf", 300: FONTS / "Poppins-Regular.ttf"},
    "montserrat": {w: (FONTS / "Montserrat-Variable.ttf", w) for w in (300, 600, 700, 800, 900)},
    "red-hat": {w: (FONTS / "RedHatDisplay-Variable.ttf", w) for w in (300, 600, 700, 800, 900)},
    "geist": {w: (FONTS / "Geist-Variable.ttf", w) for w in (300, 600, 700, 800, 900)},
    "plus-jakarta": {w: (FONTS / "PlusJakartaSans-Variable.ttf", min(w, 800)) for w in (300, 600, 700, 800, 900)},
    # Moodboard pair (owner, 2026-12-22, picked "C"): a small light lead over a big Bold key word, letters nearly touching
    "inter-tight": {900: INTER / "InterDisplay-Bold.otf", 800: INTER / "InterDisplay-Bold.otf",
                    700: INTER / "InterDisplay-SemiBold.otf", 600: INTER / "InterDisplay-Medium.otf",
                    300: INTER / "InterDisplay-Light.otf"},
}
FAMILY_TRACK = {"inter-tight": {"key": -0.075, "mid": -0.075, "lead": -0.07, "thin": -0.06}}   # em, over SIZES' own
FAMILY_SIZE = {"inter-tight": {"lead": 0.58}}           # the small line a little bigger than SIZES' 0.5: read on a phone
for _fam, _ws in FAMILIES.items():
    for _w, _v in _ws.items():
        FONT_FILES[f"{_fam}@{_w}"] = _v
SIZES = {"key": (1.0, 900, -0.02), "mid": (0.62, 800, -0.01), "lead": (0.5, 700, 0.0), "thin": (0.5, 300, 0.0)}   # R33:
# "then you" / "could" / "best" / "in" stand 0.5-0.6 of the key word under them, "answer?" 0.85, "a lot of" 0.5
ENTRIES = ("smear", "rise", "drop", "flicker", "pop", "fade", "none")


PALE_ROLES = {"white": "#1E2530", "red": "#DC2211", "blue": "#0072B0", "orange": "#C94A00", "yellow": "#9A6B00"}   # on a pale wall


def role_colours(T, a, col):
    """(light, base, deep) rgb for a colour role: red | blue | orange | yellow | white | key (the theme's key ramp) |
    word | #hex; --colors "red=#hex,blue=#hex" and the theme's own red/blue/orange/yellow ramps come first."""
    over_ = dict(kv.split("=") for kv in (a.colors or "").replace(" ", "").split(",") if "=" in kv)
    if col in over_:
        col = over_[col]
    if col.startswith("#"):
        c = hex_rgb(col)
        return c + (1 - c) * 0.35, c, c * 0.78
    if col in ("key", "word"):
        st = T[col]
        return st[0][1], st[len(st) // 2][1], st[-1][1]
    if T.get(col):
        st = T[col]
        return hex_rgb(st[0][1]), hex_rgb(st[len(st) // 2][1]), hex_rgb(st[-1][1])
    return tuple(hex_rgb(h) for h in R33_ROLES[col])


def gloss_fill(m, cols):
    """Shiny coloured glass for a word (owner, 2026-12-22: "give colours glass like shinny coloures"): the letters as
    rounded glass lit from the top left. m: the word's coverage; cols: (light, base, deep). Returns (rgb, shine): the
    colour field and a 0-1 map of the highlights, which stay solid while the fill lets the picture through."""
    h, w = m.shape
    d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    R = max(3.0, 0.75 * float(d.max()))                      # the bevel: three quarters of the stroke's half width
    q = np.clip(d / R, 0, 1)
    z = cv2.GaussianBlur(np.sqrt(1 - (1 - q) ** 2) * R, (0, 0), max(1.0, 0.09 * R))
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=1 / 8)
    n = np.dstack([-gx, -gy, np.ones_like(z)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    def lit(v, pw):
        v = np.array(v, np.float32); v /= np.linalg.norm(v)
        return np.clip(n @ v, 0, 1) ** pw
    light, base, deep = cols
    ys = np.nonzero(m.max(1) > 0.5)[0]
    y0, y1 = (ys[0], ys[-1] + 1) if len(ys) else (0, h)
    v = np.clip((np.arange(h, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    mid = np.clip((v - 0.30) / 0.12, 0, 1)                   # a glossy face: light over the horizon, full colour under
    col = (base * 0.62 + light * 0.38) * (1 - mid[..., None]) + base * mid[..., None]
    glow = np.clip((v - 0.5) / 0.5, 0, 1) ** 1.5 * 0.45      # light pooling at the foot, as in thick coloured glass
    col = col * (1 - glow[..., None]) + light * glow[..., None]
    edge = np.clip(1 - q / 0.42, 0, 1) * (1 - lit((-0.45, -0.75, 0.5), 1)) * 0.55        # the thin deep far edge
    col = col * (1 - edge[..., None]) + deep * 0.8 * edge[..., None]
    band = (1 - mid) * np.clip((q - 0.42) / 0.12, 0, 1) * (0.42 - 0.22 * v)              # the crisp window reflection
    spec = np.clip(lit((-0.42, -0.72, 0.62), 60) * 1.15, 0, 1)                           # the bright top-left edge
    back = lit((0.5, 0.8, 0.42), 22) * 0.55                  # light leaving through the far edge
    sh = np.clip(spec + band + back, 0, 1)
    col = col * (1 - sh[..., None]) + sh[..., None]
    return np.clip(col, 0, 1).astype(np.float32), np.clip(spec + 0.6 * back + 0.5 * band, 0, 1).astype(np.float32)


def flat_glass_fill(m, cols):
    """2D glass for a word (owner, 2026-12-22: "give glass tyography 2d appearence in glass"): no bevel and no depth. A
    clean top-to-bottom tint and one straight reflection with a crisp slanted edge running through the whole word. Clear:
    the picture shows sharp through it, no outline (owner, same day: "remove thin outline and use clear glass"). Returns
    (rgb, shine)."""
    h, w = m.shape
    light, base, _ = cols
    ys = np.nonzero(m.max(1) > 0.5)[0]
    y0, y1 = (ys[0], ys[-1] + 1) if len(ys) else (0, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
    k = (0.45 * (1 - v))[..., None]
    col = base * (1 - k) + light * k
    edge = 0.60 - 0.22 * xx / max(1, w)                      # the reflection's foot: a straight line, high on the right
    sheen = np.clip((edge - v) * (y1 - y0) / 1.5 + 0.5, 0, 1) * 0.20
    col = col * (1 - sheen[..., None]) + sheen[..., None]
    return np.clip(col, 0, 1).astype(np.float32), (sheen * 0.5).astype(np.float32)


def cloud(h, w, seed=7, scale=None):
    """A soft cloud field in -1..1 (three octaves of smoothed noise): the R33 fill texture."""
    rng = np.random.default_rng(seed)
    scale = scale or max(h, w) / 9
    n = np.zeros((h, w), np.float32)
    for oc, amp in ((scale, 1.0), (scale / 2.2, 0.45), (scale / 5, 0.18)):
        g = rng.standard_normal((max(2, int(h / oc) + 2), max(2, int(w / oc) + 2))).astype(np.float32)
        n += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
    n = (n - n.mean()) / (n.std() + 1e-6)
    return np.clip(n / 2.2, -1, 1)


def textured(h, w, cols, amt, field):
    """The fill for a word box: the base colour, toward the light tone where the cloud is up and the deep tone where it
    is down, by amt."""
    light, base, deep = cols
    n = field[:h, :w, None] * amt
    return np.clip(base + np.where(n > 0, (light - base) * n, (base - deep) * n), 0, 1).astype(np.float32)


def mblur(pm, al, L, axis):
    """Motion blur along x (axis 1) or y (axis 0) over L px on a premultiplied layer; returns (pm, al, pad)."""
    L = int(L)
    if L < 2:
        return pm, al, 0
    p = L
    pads = ((0, 0), (p, p)) if axis == 1 else ((p, p), (0, 0))
    al2 = np.pad(al, pads)
    pm2 = np.pad(pm, pads + ((0, 0),))
    k = np.ones((1, L), np.float32) / L if axis == 1 else np.ones((L, 1), np.float32) / L
    return cv2.filter2D(pm2, -1, k), cv2.filter2D(al2, -1, k), p


def put(rgb, al, pm, a, x, y):
    """Premultiplied over into a layer, clipped."""
    h, w = a.shape
    H, W = al.shape
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    aa = a[y0 - y:y1 - y, x0 - x:x1 - x]
    rgb[y0:y1, x0:x1] = rgb[y0:y1, x0:x1] * (1 - aa[..., None]) + pm[y0 - y:y1 - y, x0 - x:x1 - x]
    al[y0:y1, x0:x1] = al[y0:y1, x0:x1] + aa * (1 - al[y0:y1, x0:x1])


def parse_kline(part):
    """'text:colour:size:entry[:front][:l|r]' -> dict; the text may hold ':' (trailing words are read as options)."""
    bits = part.split(":")
    o = {"col": None, "size": None, "entry": None, "front": False, "dir": None}
    while len(bits) > 1:
        b = bits[-1].strip().lower()
        if b in R33_ROLES or b in ("key", "word") or (b.startswith("#") and len(b) in (4, 7)):
            if o["col"] == "key" and b != "key" and not o["size"]:      # "paise:yellow:key": key is the size here
                o["col"], o["size"] = b, "key"
            o["col"] = o["col"] or b
        elif b in SIZES:
            o["size"] = o["size"] or b
        elif b in ENTRIES:
            o["entry"] = o["entry"] or b
        elif b == "front":
            o["front"] = True
        elif b in ("l", "r", "left", "right"):
            o["dir"] = -1 if b[0] == "l" else 1
        else:
            break
        bits.pop()
    o["text"] = ":".join(bits).strip()
    if o["text"][:1] in "*^" and len(o["text"]) > 1:              # the Flow Kit's marks work here too: *red, ^blue
        o["col"] = o["col"] or ("red" if o["text"][0] == "*" else "blue")
        o["text"] = o["text"][1:].strip()
    o["col"] = o["col"] or "white"
    o["size"] = o["size"] or ("lead" if o["col"] in ("white", "word") else "key")
    o["entry"] = o["entry"] or {"key": "smear", "mid": "flicker", "lead": "rise", "thin": "rise"}[o["size"]]
    return o


def head_top(m0, face, W, H):
    """The top of the speaker's head (a turban included) in px: the matte's first row with person across the face's
    width; without a matte, about half a face above the face box."""
    if m0 is not None:
        x0, x1 = int(max(0, (face["cx"] - 0.5 * face["fw"]) * W)), int(min(W, (face["cx"] + 0.5 * face["fw"]) * W))
        rows = np.where((m0[:, x0:x1] > 0.5).mean(1) > 0.25)[0]
        if len(rows):
            return float(rows.min())
    return float((face["top"] - 0.5 * face["fh"]) * H)


def clash(items, f0, T, a):
    """Lines whose colour nearly matches what sits round them in the frame (a turban, a wall, clothes): a share of the
    pixels in the line's box, and half a line under it, within 20 Lab units of the word's colour. Returns warnings with
    the role that stands off best (auto colour, 2026-12-17: the take's own colours decide)."""
    out = []
    H, W = f0.shape[:2]
    for o in items:
        if o["col"] in ("white", "word"):
            continue
        h, w = o["m"].shape
        y0, y1 = int(max(0, o["y"])), int(min(H, o["y"] + 1.5 * h))
        x0, x1 = int(max(0, o["x"])), int(min(W, o["x"] + w))
        if y1 <= y0 or x1 <= x0:
            continue
        reg = lab(f0[y0:y1:4, x0:x1:4].reshape(-1, 3))
        def near(c):
            return float((np.linalg.norm(reg - lab(np.asarray(c, np.float32)[None])[0], axis=1) < 20).mean())
        share = near(o["cols"][1])
        if share > 0.06:
            alt = min((r for r in ("red", "blue", "orange", "yellow") if r != o["col"]),
                      key=lambda r: near(role_colours(T, a, r)[1]))
            out.append(f"{o['text']!r} in {o['col']}: {share:.0%} of the frame round it is the same colour; try "
                       f":{alt} (or --colors {o['col']}=#hex)")
    return out


class ColourStack:
    """Colour Stack (R33): lines of mixed size and weight, one geometric face (Outfit, matched to the reels' letters),
    stacked tight and overlapping (each line tucks 35 % of the smaller one into the one above), behind the head. Key
    words in Black fill about 84 % of the width; mid lines 0.62 of that size, leads and thin tails 0.5; a key word is
    red (a problem),
    blue (the answer, a place, a gain) or orange (the topic or the question), connectors white. Coloured words carry a
    soft cloud texture; white words a faint shadow. Entries measured frame by frame: smear (the word slams in sideways in
    3 frames with a heavy motion blur, a hair of overshoot), rise (4-5 frames up out of a vertical blur), drop (from
    above), flicker (on, off, on: 1 frame each), pop. The block drifts larger by 2 %/s while it holds."""
    def __init__(self, a, T, W, H, face, fps, m0=None, f0=None):
        self.a, self.T, self.W, self.H, self.fps = a, T, W, H, fps
        parts = [p for p in a.lines.split("|") if p.strip()]
        if not 1 <= len(parts) <= 6:
            sys.exit("--lines: 1 to 6 lines split with |, e.g. \"hiring the|wrong:red|Real Estate:blue:mid|Agent\"")
        L = [parse_kline(p) for p in parts]
        fam = (a.font or T.get("fonts", {}).get("kinetic") or "inter-tight").lower()
        if fam not in FAMILIES:
            sys.exit(f"--font {fam!r} for colorstack: one of {', '.join(FAMILIES)}")
        times = [float(x) for x in (a.times or "").split(",") if x.strip()]
        while len(times) < len(L):
            times.append((times[-1] + 0.16) if times else 0.0)
        # sizes: every key line one size, the longest fitted to --width (R33 84-90 %), capped at --keyh of the height
        ref = 200
        def nat(o, px):
            sc, wg, tr = SIZES[o["size"]]
            tr = FAMILY_TRACK.get(fam, {}).get(o["size"], tr)
            return text_mask(o["text"], f"{fam}@{wg}", px, tr)
        keys = [o for o in L if o["size"] == "key"] or L[:1]
        widest = max(nat(o, ref).shape[1] * SIZES[o["size"]][0] for o in keys)
        tallest = max(nat(o, ref).shape[0] * SIZES[o["size"]][0] for o in keys)
        kpx = min(ref * a.width * W / widest, ref * (a.keyh or 0.15) * H / tallest)
        kmin = ref * 0.045 * H / tallest                   # the key words never under 4.5 % of the height (86 px)
        flip = [-1]
        for o in L:                                        # smears alternate sides, as the reels
            if o["entry"] == "smear" and o["dir"] is None:
                o["dir"] = flip[0]
                flip[0] = -flip[0]
        def build(kpx):
            items = []
            for o, t0 in zip(L, times):
                o = dict(o)
                px = kpx * FAMILY_SIZE.get(fam, {}).get(o["size"], SIZES[o["size"]][0])
                m = nat(o, px)
                if m.shape[1] > a.width * W * 1.04:           # a long mid or lead line is fitted to the width
                    m = nat(o, px * a.width * W * 1.04 / m.shape[1])
                cols = role_colours(T, a, o["col"])
                o.update(m=m, t0=a.s + t0, cols=cols, amt=TEXTURE.get(o["col"], 0.35) * a.texture,
                         neutral=float(np.ptp(np.asarray(cols[1], np.float32))) < 0.08)   # white or grey: never blended
                if a.finish != "flat" and not o["neutral"]:
                    o["gloss"] = gloss_fill(m, cols) if a.finish == "glass" else flat_glass_fill(m, cols)
                items.append(o)
            return items
        def stack(group):                                  # each line tucks --overlap of the smaller one into the one above
            ys, y = [], 0.0
            for i, o in enumerate(group):
                if i:
                    y -= a.overlap * min(group[i - 1]["m"].shape[0], o["m"].shape[0])
                ys.append(y)
                y += o["m"].shape[0]
            return ys, y
        # where (--anchor): above (default; the owner's "just above the head, bottom just landed behind the head",
        # 2026-12-19) = the behind lines' foot tucked --tuck of a line behind the head's top, sized down to fit under
        # Instagram's top bar; eyes = R33 exactly (the first key line across the eyes: for a small speaker in a wide shot);
        # top = from --top. Lines marked :front come in front of the speaker from just under the chin (R33 "a lot of money").
        anchor = "top" if a.top_given else (a.anchor or "above")
        ht = head_top(m0, face, W, H)
        self.head_top = ht
        items = build(kpx)
        if anchor == "above":
            for _ in range(2):
                back = [o for o in items if not o["front"]]
                if not back:
                    break
                ys, bh = stack(back)
                lh = back[-1]["m"].shape[0]
                need = bh - a.tuck * lh * (0.6 if back[-1]["m"].shape[1] < 2.6 * face["fw"] * W else 1.0)
                room = ht - 0.13 * H
                if need <= room or kpx <= kmin:
                    break
                kpx = max(kmin, kpx * room / need)
                items = build(kpx)
        self.kpx = kpx
        self.items = items
        cx = a.x * W if a.x_given else face["cx"] * W if a.follow else W / 2   # --x: a giant mark beside and behind the head (2026-12-29)
        back = [o for o in items if not o["front"]] if anchor == "above" else items
        front = [o for o in items if o["front"]] if anchor == "above" else []
        ys, bh = stack(back)
        tuck = a.tuck
        if anchor == "above" and back and back[-1]["m"].shape[1] < 2.6 * face["fw"] * W:
            tuck *= 0.6                                    # a short word ("mix?") keeps more of itself over the head
        if anchor == "above" and back:
            top = ht + tuck * back[-1]["m"].shape[0] - bh
        elif anchor == "top":
            top = a.top * H
        else:
            kk = next((i for i, o in enumerate(back) if o["size"] == "key"), 0)
            eye = (face["top"] + 0.42 * (face["chin"] - face["top"])) * H
            top = eye - (ys[kk] + back[kk]["m"].shape[0] / 2) if back else 0.13 * H
        top = float(np.clip(top, 0.13 * H, max(0.13 * H, 0.80 * H - bh)))   # under Instagram's top bar, over the caption floor
        for o, yy in zip(back, ys):
            o["y"], o["x"] = top + yy, cx - o["m"].shape[1] / 2
        self.cx, self.top, self.block_h = cx, top, bh
        if front:
            fys, fh_ = stack(front)
            ftop = (a.front_top if a.front_top is not None else face["chin"] + 0.04) * H   # clear of a beard (2026-12-20)
            ftop = float(np.clip(ftop, 0.13 * H, max(0.13 * H, 0.80 * H - fh_)))
            for o, yy in zip(front, fys):
                o["y"], o["x"] = ftop + yy, cx - o["m"].shape[1] / 2
            if not back:
                self.top, self.block_h = ftop, fh_
        for i, o in enumerate(items):                      # a thin tail sits right-aligned under the key above it
            if o["size"] == "thin" and i:
                ab = next((p for p in reversed(items[:i]) if p["size"] in ("key", "mid") and p["front"] == o["front"]), None)
                if ab is not None:
                    o["x"] = ab["x"] + ab["m"].shape[1] - o["m"].shape[1]
        # white lines on a pale wall turn ink, or they vanish (2026-12-24; the owner's v3 reel used this ink); a white given
        # by hand (--colors "white=#FFFFFF" or a ":#hex" line) is kept
        # 2026-12-24 (owner: "Also double check the colour combinations too"): the bright role colours do the same. On that
        # wall blue measured 1.5:1, orange 2.5 and yellow 1.3; their deeper tones (PALE_ROLES) stand at about 4:1
        if f0 is not None:
            given = {kv.split("=")[0] for kv in (a.colors or "").replace(" ", "").split(",") if "=" in kv}
            for o in items:
                if o["col"] not in PALE_ROLES or o["col"] in given or o["front"]:
                    continue
                y0, y1 = int(max(0, o["y"])), int(min(H, o["y"] + o["m"].shape[0]))
                x0, x1 = int(max(0, o["x"])), int(min(W, o["x"] + o["m"].shape[1]))
                px = f0[y0:y1:4, x0:x1:4].reshape(-1, 3)
                if m0 is not None and len(px):
                    room = px[m0[y0:y1:4, x0:x1:4].reshape(-1) < 0.5]
                    px = room if len(room) > 50 else px
                if len(px) and float(np.median(px @ np.array([0.2126, 0.7152, 0.0722], np.float32))) > fx.ROOM_PALE:
                    o["cols"] = role_colours(T, a, PALE_ROLES[o["col"]])
                    print(f"colorstack: {o['text']!r} {o['col']} -> {PALE_ROLES[o['col']]}, it is too faint on this pale wall")
        self.field = cloud(H + 64, W + 64, seed=11)
        self.order = [o for o in items if o["size"] in ("key", "mid")] + [o for o in items if o["size"] in ("lead", "thin")]
        self.warnings = clash(items, f0, T, a) if f0 is not None else []
        # Blend Behind (owner, 2026-12-20: "Use blend behind with them"; the default for the lines behind the head): the
        # behind lines take a blend mode on the real wall, no shadow; auto = the mode that lifts them most off the wall
        # while every coloured word keeps its hue (red stays red, blue stays blue); --blend normal = the solid R33 look
        mode = (a.blend or "auto").lower()
        self.mode = None if mode in ("none", "normal", "off") else mode
        # White lines stay solid white (2026-12-20: on the pre-workout take Overlay turned "te dry fruit" the wall's
        # orange, which reads as the orange role): only the coloured words blend.
        back = [o for o in items if not o["front"] and not o["neutral"]]
        if self.mode == "auto":                            # measured once, on the first frame with every line in place
            if back and f0 is not None:
                t_full = min(a.e - 0.01, max(o["t0"] for o in back) + 0.25)
                self.mode = self.pick_mode(f0, m0, *self.layer(t_full, False, "blend"))
            else:
                self.mode = "overlay"
        self.drain_t = None if a.drain is None else a.s + a.drain

    def pick_mode(self, f, m, rgb, al):
        """Blend Behind's auto for colour words: every mode scored by how far the letters stand off the wall (mean CIE
        Lab ΔE, the person left out); a mode that turns a coloured word more than 35 degrees off its hue is left out."""
        sel = (al > 0.5) & ((m < 0.5) if m is not None else True)
        if sel.sum() < 50:
            sel = al > 0.5
        col = rgb / np.maximum(al, 1e-4)[..., None]
        base, want = lab(f[sel]), lab(col[sel])
        coloured = np.hypot(want[:, 1], want[:, 2]) > 25
        score = {}
        for md in ("overlay", "softlight", "screen", "multiply", "difference", "exclusion"):
            got = lab(blend_px(f, col, al, md)[sel])
            de = float(np.linalg.norm(got - base, axis=-1).mean())
            if coloured.any():
                h1 = np.degrees(np.arctan2(got[coloured, 2], got[coloured, 1]))
                h0 = np.degrees(np.arctan2(want[coloured, 2], want[coloured, 1]))
                dh = float(np.median(np.abs((h1 - h0 + 180) % 360 - 180)))
                if dh > 35:
                    score[md] = (de, dh, False)
                    continue
            else:
                dh = 0.0
            score[md] = (de, dh, True)
        ok = [md for md, v in score.items() if v[2]] or ["overlay"]
        best = max(ok, key=lambda md: score[md][0])
        print("colorstack blend auto: " + ", ".join(f"{md} ΔE {v[0]:.0f} hue {v[1]:.0f}°{'' if v[2] else ' (off hue)'}"
                                                    for md, v in sorted(score.items(), key=lambda kv: -kv[1][0])) + f" -> {best}")
        return best

    def state(self, o, t):
        """(dx, dy, scale, alpha, blur_px, axis) of a line at t."""
        fps, W, H = self.fps, self.W, self.H
        d = t - o["t0"]
        if d < -1e-6:
            return None
        e = o["entry"]
        if e == "smear":
            def xo(dd):
                p = clip01(dd / 0.11)
                return o["dir"] * (1 - backout(p, 1.2)) * 0.62 * W
            dx = xo(d)
            return dx, 0.0, 1.0, 1.0, abs(dx - xo(d - 1 / fps)) * 0.9, 1
        if e in ("rise", "drop"):
            sgn = 1 if e == "rise" else -1
            dur = 0.15 if e == "rise" else 0.13
            def yo(dd):
                p = clip01(dd / dur)
                return sgn * (1 - (fx.ease_out(p) if e == "rise" else backout(p, 1.4))) * (0.05 if e == "rise" else 0.08) * H
            dy = yo(d)
            al = clip01(d / (0.1 if e == "rise" else 0.04))
            return 0.0, dy, 1.0, al, abs(dy - yo(d - 1 / fps)) * 1.2, 0
        if e == "flicker":
            j = int(d * fps + 1e-6)
            return 0.0, 0.0, 1.03 if j == 0 else 1.0, 0.0 if j == 1 else 1.0, 0, 1
        if e == "pop":
            p = clip01(d / 0.2)
            return 0.0, 0.0, 0.6 + 0.4 * backout(p, 1.8), clip01(d / 0.07), 0, 1
        if e == "fade":
            return 0.0, 0.0, 1.0, fx.ease_out(clip01(d / 0.2)), 0, 1
        return 0.0, 0.0, 1.0, 1.0, 0, 1

    def layer(self, t, front, kind=None):
        """The type layer at t: the front or the behind lines; kind "blend" = only the coloured ones, "solid" = only
        the white ones (Blend Behind keeps white words solid)."""
        W, H, a = self.W, self.H, self.a
        rgb = np.zeros((H, W, 3), np.float32)
        al = np.zeros((H, W), np.float32)
        sh = a.shadow
        ox, oy = int(t * 9) % 32, int(t * 5) % 32          # the cloud drifts slowly through the letters
        for pass_ in ("shadow", "type"):
            for o in self.order:
                if o["front"] != front or (kind == "blend" and o["neutral"]) or (kind == "solid" and not o["neutral"]):
                    continue
                st = self.state(o, t)
                if st is None:
                    continue
                dx, dy, sc, alpha, bl, axis = st
                if alpha <= 0:
                    continue
                m = o["m"]
                if sc != 1.0:
                    m = cv2.resize(m, (max(1, int(m.shape[1] * sc)), max(1, int(m.shape[0] * sc))), interpolation=cv2.INTER_LINEAR)
                h, w = m.shape
                x = o["x"] + dx - (w - o["m"].shape[1]) / 2
                y = o["y"] + dy - (h - o["m"].shape[0]) / 2
                if pass_ == "shadow":
                    if sh <= 0 or (self.mode and not front and not o["neutral"]):   # a blended word has no shadow
                        continue
                    k = 0.35 if o["col"] in ("white", "word") else 0.2
                    pad = int(0.012 * H)
                    mm = cv2.GaussianBlur(np.pad(m, pad), (0, 0), 0.006 * H) * sh * k * alpha
                    put(rgb, al, np.zeros(mm.shape + (3,), np.float32), mm, x - pad, y - pad + 0.004 * H)
                    continue
                yy, xx = int(np.clip(o["y"] + oy, 0, H)), int(np.clip(o["x"] + ox, 0, W))
                fld = self.field[yy:yy + h, xx:xx + w]
                if fld.shape != (h, w):
                    fld = cv2.resize(self.field[:max(h, 2), :max(w, 2)], (w, h))
                light, base, deep = o["cols"]
                n = fld[..., None] * o["amt"]
                col = np.clip(base + np.where(n > 0, (light - base) * n, (base - deep) * n), 0, 1)
                aa = m * alpha * (a.white_opacity if o["neutral"] and a.white_opacity is not None else a.opacity)
                if o.get("gloss"):                           # shiny coloured glass, one glint across after it lands
                    gc, gs = o["gloss"]
                    if gs.shape != (h, w):
                        gc, gs = (cv2.resize(v, (w, h), interpolation=cv2.INTER_LINEAR) for v in (gc, gs))
                    p_ = (t - o["t0"] - 0.22) / 0.55
                    if 0 < p_ < 1:
                        gy_, gx_ = np.mgrid[0:h, 0:w].astype(np.float32)
                        gl = np.exp(-(((gx_ + 0.5 * gy_) / (w + 0.5 * h) - (1.3 * p_ - 0.15)) / 0.045) ** 2) * 0.6
                        gc, gs = gc * (1 - gl[..., None]) + gl[..., None], np.maximum(gs, gl)
                    col, aa = gc, m * alpha * (a.opacity + (1 - a.opacity) * gs)
                pm = col * aa[..., None]
                pm, aa, p = mblur(pm, aa, bl, axis)
                put(rgb, al, pm, aa, x - (p if axis == 1 else 0), y - (p if axis == 0 else 0))
        q = (t - a.s) * a.drift                              # the slow grow while it holds
        if q > 0:
            M = cv2.getRotationMatrix2D((self.cx, self.top + self.block_h / 2), 0, 1 + q)
            rgb = cv2.warpAffine(rgb, M, (W, H))
            al = cv2.warpAffine(al, M, (W, H))
        if a.exit == "fade" and t > a.e - 0.12:
            k = clip01((a.e - t) / 0.12)
            rgb, al = rgb * k, al * k
        return rgb, al

    def __call__(self, f, t, k, m):
        if self.drain_t is not None and t >= self.drain_t:   # Colour Drain: the frame goes grey, the type keeps colour
            d = fx.ease_out(clip01((t - self.drain_t) / 0.4))
            g = luma(f)[..., None]
            f = f * (1 - d) + np.repeat(g, 3, -1) * d
        if self.mode:                                      # Blend Behind on the real wall; white lines solid on top
            rgb, al = self.layer(t, False, "blend")
            out = blend_px(f, rgb / np.maximum(al, 1e-4)[..., None], al, self.mode) if al.any() else f
            if self.mode == "multiply" and al.any():       # Blend hold (2026-12-25): over a dark shelf or plant on a pale wall
                g = cv2.GaussianBlur(luma(f), (0, 0), 0.004 * self.H)      # multiply sank the red to brown: the word keeps its
                w = 1 - np.clip((g - 0.34) / 0.36, 0, 1)                          # own colour there and stays blended on the wall
                w = (w * w * (3 - 2 * w))[..., None]
                full = np.clip(al * 1.2, 0, 1)[..., None]                   # nearly solid, so black wood does not show through
                out = out * (1 - w) + (f * (1 - full) + rgb / np.maximum(al, 1e-4)[..., None] * full) * w
            rs, as_ = self.layer(t, False, "solid")
            out = out * (1 - as_[..., None]) + rs
        else:
            rgb, al = self.layer(t, False)
            out = f * (1 - al[..., None]) + rgb
        if m is not None:
            mm = m[..., None]
            out = out * (1 - mm) + f * mm
        if any(o["front"] for o in self.items):
            rf, af = self.layer(t, True)
            out = out * (1 - af[..., None]) + rf
        return out


class StatCard:
    """Stat Card (R33 b 6.5-9.5 s): a dark rounded card glitches in (2-3 frames of RGB split, sliding 5 % in) and a big
    number counts up with an ease-out over 0.75 s (R33: 90K > 189K in 22 frames), a label beside it, a thin rule and a
    small row of items under it. --place auto = above the head with the head in front of its lower quarter (R33) when
    the take has the headroom, else below the chest; chest = below the chest, in front (the house card rule, decision
    18); top = at the top safe line."""
    def __init__(self, a, T, W, H, face, fps, m0=None):
        self.a, self.W, self.H, self.fps = a, W, H, fps
        fam = (a.font or T.get("fonts", {}).get("kinetic") or "inter-tight").lower()
        fam = fam if fam in FAMILIES else "outfit"
        self.fam = fam
        self.value = float(a.value)
        self.v0 = float(a.from_) if a.from_ is not None else self.value * 0.45
        k = a.scale or 1.0                                # --scale: the whole card bigger (2026-12-29)
        cw = int(a.w * k * W)
        pad = int(0.034 * k * W)
        self.npx = int(0.058 * k * H)
        self.num_h = text_mask("0123456789", f"{fam}@800", self.npx).shape[0]
        lab = text_mask(a.label, f"{fam}@600", int(0.42 * self.npx)) if a.label else None
        row = [text_mask(x.strip(), f"{fam}@600", int(0.017 * k * H)) for x in (a.row or "").split("|") if x.strip()]
        rh, gap, lines = max((r.shape[0] for r in row), default=0), int(0.05 * W), []
        for r in row:                                      # items that don't fit go on a new line: the source is never dropped (rule 9)
            if r.shape[1] > cw - 2 * pad:
                r = cv2.resize(r, (cw - 2 * pad, max(1, round(r.shape[0] * (cw - 2 * pad) / r.shape[1]))), interpolation=cv2.INTER_AREA)
            if not lines or sum(q.shape[1] + gap for q in lines[-1]) + r.shape[1] > cw - 2 * pad:
                lines.append([])
            lines[-1].append(r)
        rh = rh * len(lines) + int(0.45 * rh) * max(0, len(lines) - 1)
        ch = pad + self.num_h + (int(0.6 * pad) + 2 + int(0.6 * pad) + rh if row else 0) + pad
        self.cw, self.ch, self.pad = cw, ch, pad
        base = np.zeros((ch, cw, 4), np.float32)
        card = rounded(cw, ch, int(0.03 * W), 1.2)
        base[..., :3] = hex_rgb(a.card_colour or "#0C0E12")
        base[..., 3] = card * 0.9
        rim = np.clip(card - cv2.erode(card, np.ones((3, 3), np.uint8)), 0, 1) * 0.12
        base[..., :3] = base[..., :3] * (1 - rim[..., None]) + rim[..., None]
        self.lab = lab
        if row:
            ry = pad + self.num_h + int(0.6 * pad)
            base[ry:ry + 2, pad:cw - pad, :3] = base[ry:ry + 2, pad:cw - pad, :3] * 0.8 + 0.2
            step = int(1.45 * max(r.shape[0] for r in row))
            for i, ln in enumerate(lines):
                x, yy = pad, ry + 2 + int(0.6 * pad) + i * step
                for r in ln:
                    hh, ww = r.shape
                    sub = base[yy:yy + hh, x:x + ww]
                    sub[..., :3] = sub[..., :3] * (1 - r[..., None] * 0.92) + hex_rgb("#DDE2E8") * r[..., None] * 0.92
                    x += ww + gap
        self.base = base
        cx = face["cx"] * W
        ht = head_top(m0, face, W, H)
        place = a.place
        if place == "auto":                                # behind the head only when all its words clear it
            place = "above" if ht - 0.13 * H >= ch - 0.8 * pad else "chest"
        self.place = place
        if place == "chest":
            y0 = (face["chin"] + 0.6 * face["fh"]) * H
        elif place == "top":
            y0 = 0.13 * H
        else:
            y0 = ht + 0.8 * pad - ch                       # the head covers only the card's bottom margin
        self.x0 = int(np.clip((a.x * W - cw / 2) if a.x is not None else cx - cw / 2, 0.04 * W, W - cw - 0.04 * W))
        self.y0 = int(np.clip((a.y * H) if a.y_given else y0, 0.13 * H, (0.81 if a.y_given else 0.78) * H - ch))
        self.key = role_colours(T, a, a.color or "white")[1]

    def number(self, v):
        a = self.a
        txt = f"{v:,.{a.decimals}f}" if a.decimals else f"{int(round(v)):,}"
        return text_mask(txt + (a.unit or ""), f"{self.fam}@800", self.npx, -0.01)

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        d = t - a.s
        p_in = clip01(d / 0.12)
        p_out = clip01((a.e - t) / 0.15)
        vis = min(p_in, p_out)
        if vis <= 0:
            return f
        card = self.base.copy()
        v = self.v0 + (self.value - self.v0) * fx.ease_out(clip01((d - 0.04) / 0.75))
        nm = self.number(v)
        y = self.pad
        x = self.pad
        hh, ww = nm.shape
        ww = min(ww, self.cw - 2 * x)
        sub = card[y:y + hh, x:x + ww]
        sub[..., :3] = sub[..., :3] * (1 - nm[:, :ww, None]) + self.key * nm[:, :ww, None]
        if self.lab is not None:
            lh, lw = self.lab.shape
            lx, ly = x + ww + int(0.02 * W), y + hh - lh - int(0.06 * hh)
            if lx + lw < self.cw - 4:
                s2 = card[ly:ly + lh, lx:lx + lw]
                s2[..., :3] = s2[..., :3] * (1 - self.lab[..., None] * 0.85) + hex_rgb("#C9CED6") * self.lab[..., None] * 0.85
        split = (1 - min(p_in, 1.0)) * 0.016 * W + (1 - p_out) * 0.012 * W
        slide = (1 - fx.ease_out(p_in)) * -0.05 * W
        rgb = card[..., :3]
        al = card[..., 3] * vis
        x0, y0 = self.x0 + slide, self.y0
        bg = f.copy()
        lay = np.zeros_like(f)
        la = np.zeros(f.shape[:2], np.float32)
        if split > 0.5:                                     # RGB split while it glitches in or out
            for ch_, off in ((0, split), (1, 0), (2, -split)):
                tmp_rgb = np.zeros_like(f); tmp_a = np.zeros_like(la)
                put(tmp_rgb, tmp_a, rgb * al[..., None], al, x0 + off, y0)
                lay[..., ch_] = tmp_rgb[..., ch_]
                la = np.maximum(la, tmp_a)
        else:
            put(lay, la, rgb * al[..., None], al, x0, y0)
        out = bg * (1 - la[..., None]) + lay
        if m is not None and self.place != "chest":
            mm = m[..., None]
            out = out * (1 - mm) + f * mm
        return out


def stroke_mask(pts, W, H, width, ss=2):
    """An anti-aliased round-capped polyline mask (H, W), drawn supersampled."""
    m = np.zeros((H * ss, W * ss), np.uint8)
    if len(pts) < 2:
        return np.zeros((H, W), np.float32)
    P = (np.asarray(pts) * ss).astype(np.int32)
    th = max(1, int(width * ss))
    cv2.polylines(m, [P], False, 255, th, cv2.LINE_AA)
    for q in (P[0], P[-1]):
        cv2.circle(m, tuple(int(v) for v in q), th // 2, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


class Doodle:
    """Line Doodle (R33 a 31.2-31.7 s): one hand-drawn stroke draws on in about 0.47 s (R33: 14 frames) and holds:
    heart (a line comes in from the left edge and loops a heart round the head), circle (a loop round the head, a
    little past closed), underline (a swoosh under --y), arrow (a curve from --from to --to with a head). Clean line, no
    boil (the boiling doodle stays out, §5); red by default, any role or #hex with --color; --behind puts the speaker in
    front of it."""
    def __init__(self, a, T, W, H, face, fps):
        self.a, self.W, self.H = a, W, H
        cx, top, chin, fw, fh = face["cx"] * W, face["top"] * H, face["chin"] * H, face["fw"] * W, face["fh"] * H
        hy = (top + chin) / 2
        rng = np.random.default_rng(3)
        sh = a.shape or "heart"
        sc = a.scale or {"heart": 2.1, "circle": 1.45}.get(sh, 1.0)
        if sh == "heart":
            u = np.linspace(np.pi, -np.pi - 0.28, 260)
            hx = 16 * np.sin(u) ** 3
            hyv = -(13 * np.cos(u) - 5 * np.cos(2 * u) - 2 * np.cos(3 * u) - np.cos(4 * u))
            s = sc * fw / 32
            pts = np.stack([cx + hx * s, hy - 0.18 * fh + hyv * s], -1)
            if a.lead_in:
                tip = pts[0]
                lx = np.linspace(-0.02 * W, tip[0], 60)
                ly = tip[1] + 0.05 * H * (1 - ((lx - lx[0]) / (tip[0] - lx[0] + 1e-6))) ** 2 * 0.6
                pts = np.concatenate([np.stack([lx, ly], -1), pts[1:]])
        elif sh == "circle":
            u = np.linspace(np.radians(200), np.radians(200 + 395), 240)
            r = 1 - 0.05 * (u - u[0]) / (u[-1] - u[0])
            pts = np.stack([cx + np.cos(u) * 0.62 * fw * sc * r, hy + np.sin(u) * 0.62 * fh * sc * r], -1)
        elif sh == "underline":
            x0, x1 = (float(v) for v in (a.span or "0.2-0.8").split("-"))
            yy = (a.y if a.y_given else 0.62) * H
            xs = np.linspace(x0 * W, x1 * W, 120)
            pts = np.stack([xs, yy + 0.012 * H * np.sin((xs - xs[0]) / (xs[-1] - xs[0]) * np.pi * 1.1)], -1)
        elif sh == "arrow":
            p0 = np.array([float(v) for v in (a.from_pt or "0.2,0.62").split(",")]) * [W, H]
            p1 = np.array([float(v) for v in (a.to or f"{face['cx'] - 0.08:.3f},{face['chin'] + 0.02:.3f}").split(",")]) * [W, H]
            c = (p0 + p1) / 2 + np.array([0, -0.08 * H])
            tt = np.linspace(0, 1, 120)[:, None]
            pts = (1 - tt) ** 2 * p0 + 2 * (1 - tt) * tt * c + tt ** 2 * p1
            self.head = p1, p1 - pts[-8]
        else:
            sys.exit("--shape: heart, circle, underline or arrow")
        n = len(pts)
        wob = cv2.GaussianBlur(rng.standard_normal((n, 2)).astype(np.float32), (0, 0), 12)[:, :] if n > 4 else 0
        pts = pts + np.asarray(wob) * 0.004 * W * 4
        self.pts, self.shape = pts, sh
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        self.cum = seg / seg[-1]
        self.col = role_colours(T, a, a.color or "red")[1]
        self.w = a.stroke * W
        self.dur = a.dur

    def __call__(self, f, t, k, m):
        a = self.a
        p = fx.ease_out(clip01((t - a.s) / self.dur))
        if p <= 0:
            return f
        n = max(2, int(np.searchsorted(self.cum, p)))
        mk = stroke_mask(self.pts[:n], self.W, self.H, self.w)
        if self.shape == "arrow" and p > 0.92:
            tip, d = self.head
            d = d / (np.linalg.norm(d) + 1e-6)
            nrm = np.array([-d[1], d[0]])
            L = 0.035 * self.W
            for s_ in (1, -1):
                mk = np.maximum(mk, stroke_mask([tip, tip - d * L + nrm * L * 0.6 * s_], self.W, self.H, self.w))
        mk *= clip01((a.e - t) / 0.12)
        out = f * (1 - mk[..., None]) + self.col * mk[..., None]
        if m is not None and a.behind:
            mm = m[..., None]
            out = out * (1 - mm) + f * mm
        return out


class Pointer:
    """Pointer Arrow (R33 a 34.4 s on): a small red arrow beside the speaker at the chest, pointing in, pops in (0.16 s)
    and bobs gently toward them; a lighter top face and a deeper underside, as the reel's (#D70814 / #B80006)."""
    def __init__(self, a, T, W, H, face, fps, m0):
        self.a, self.W, self.H = a, W, H
        y = (a.y if a.y_given else face["chin"] + 0.45 * face["fh"]) * H
        side = a.side or "left"
        if side == "auto":
            side = "left" if face["cx"] > 0.5 else "right"
        row = None if m0 is None else np.nonzero(m0[int(np.clip(y, 0, H - 1))] > 0.5)[0]
        if row is not None and len(row):
            edge = row[0] if side == "left" else row[-1]
        else:
            edge = face["cx"] * W + (-0.3 if side == "left" else 0.3) * W
        self.sgn = 1 if side == "left" else -1                 # +1 points right (sits left of the speaker)
        self.tip = np.array([edge - self.sgn * 0.025 * W, y])
        L = 0.12 * W * (a.scale or 1.0)                     # R33's arrow is about an eighth of the width
        s = self.sgn
        self.poly = np.array([[0, 0], [-s * 0.45 * L, -0.32 * L], [-s * 0.45 * L, -0.12 * L], [-s * L, -0.12 * L],
                              [-s * L, 0.12 * L], [-s * 0.45 * L, 0.12 * L], [-s * 0.45 * L, 0.32 * L]], np.float32)
        lt, base, dp = role_colours(T, a, a.color or "red")
        self.top_c, self.bot_c = base * 0.92 + lt * 0.08, dp * 0.92

    def __call__(self, f, t, k, m):
        a, W, H = self.a, self.W, self.H
        d = t - a.s
        if d < 0:
            return f
        sc = 0.3 + 0.7 * backout(clip01(d / 0.16), 2.0)
        bob = np.sin(2 * np.pi * 1.6 * d) * 0.006 * W * self.sgn
        P = self.poly * sc + self.tip + [bob, 0]
        mk = np.zeros((H * 2, W * 2), np.uint8)
        cv2.fillPoly(mk, [(P * 2).astype(np.int32)], 255, cv2.LINE_AA)
        mk = cv2.resize(mk, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        mk *= clip01((a.e - t) / 0.1)
        ys = np.clip((np.arange(H, dtype=np.float32) - self.tip[1]) / (0.02 * W) + 0.5, 0, 1)[:, None, None]
        col = self.top_c * (1 - ys) + self.bot_c * ys
        shadow = cv2.GaussianBlur(mk, (0, 0), 0.004 * W)
        shadow = np.roll(shadow, int(0.003 * H), 0) * 0.3
        out = f * (1 - shadow[..., None])
        return out * (1 - mk[..., None]) + col * mk[..., None]


def radial(f, s, k, n=8, c=None):
    """A radial zoom blur: the frame scaled by s, averaged over n steps out to s*(1+k)."""
    H, W = f.shape[:2]
    c = c or (W / 2, H / 2)
    acc = np.zeros_like(f)
    for i in range(n):
        M = cv2.getRotationMatrix2D(c, 0, s * (1 + k * i / max(n - 1, 1)))
        acc += cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n


class ZoomCut:
    """Zoom Blur Cut (R33 a 34.2 s, b 11.8 s): the last 3 frames before the cut rush forward in a radial zoom blur, the
    next shot opens zoomed in and blurred and settles in 4 frames. A camera-zoom move: an option only on the owner's
    pick (§5 keeps zoom punches out of the defaults)."""
    def __init__(self, a, T, W, H, fps):
        self.a, self.fps = a, fps

    def __call__(self, f, t, k, m):
        T0, fps = self.a.s, self.fps
        if t < T0:
            q = clip01(1 - (T0 - t) * fps / 3)
            return radial(f, 1 + 0.25 * q * q, 0.16 * q) if q > 0 else f
        q = clip01(1 - (t - T0) * fps / 4)
        return radial(f, 1 + 0.16 * q * q, 0.12 * q) if q > 0 else f


class Streak:
    """Streak Whip (R33 b 11.75 s, a 9.2 s): the shot whips sideways with a horizontal motion blur while a band of
    coloured light (blue by default, any role or #hex) streaks across, and the next shot lands from the other side in 4
    frames."""
    def __init__(self, a, T, W, H, fps):
        self.a, self.W, self.H, self.fps = a, W, H, fps
        self.col = role_colours(T, a, a.color or "blue")[1]
        self.y = (a.y if a.y_given else 0.64) * H          # below the face: the light never crosses it

    def __call__(self, f, t, k, m):
        a, W, H, fps = self.a, self.W, self.H, self.fps
        T0 = a.s
        j = (t - T0) * fps                                 # frames from the cut (-4..4)
        q = clip01(1 - abs(j + (0.5 if j < 0 else -0.5)) / 4.5)
        if q <= 0:
            return f
        dx = (1 if j < 0 else -1) * 0.3 * W * q * q
        M = np.float32([[1, 0, dx], [0, 1, 0]])
        g = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        L = int(0.25 * W * q)
        if L > 2:
            g = cv2.filter2D(g, -1, np.ones((1, L), np.float32) / L)
        yy = np.arange(H, dtype=np.float32)[:, None]
        band = np.exp(-((yy - self.y) / (0.035 * H)) ** 2) * q
        xs = np.arange(W, dtype=np.float32)[None, :]
        head = (0.5 + 0.6 * (j / 4.5)) * W
        band = band * np.clip(1 - np.abs(xs - head) / (0.9 * W), 0, 1)
        g = 1 - (1 - g) * (1 - band[..., None] * self.col)
        return np.clip(g, 0, 1)


# ---------------------------------------------------------------- main
SOUNDS = {   # effect -> [(offset from start, sfx, gain dB)]; the new R31 sounds are in sfx.py's kit
    "stack": [(0.04, "sub", 0), (0.06, "air", -4)], "neon": [(0.0, "air", -2)],
    "sweep": [(-0.26, "pixel", -2), (0.0, "sub", -3)], "xray": [(-0.17, "xray", 0), (0.0, "sub", -2)],
    "inset": [(0.0, "dclick", -2), (0.18, "air", -6)], "circle": [(0.0, "air", -3), (0.45, "uiblip", -6)],
    "cardstage": [(0.0, "air", -3), (0.24, "sub", -5)], "rise": [(0.02, "whoosh", -2), (0.34, "air", -5)],
    "bgsplit": [(0.0, "crack", -2)], "bgcard": [(0.0, "air", -4)], "headline": [(0.04, "decode", -3)],
    # R33 (2026-12-20): colorstack also gets one cue per line from its entry (LINE_SOUNDS)
    "colorstack": [(0.0, "sub", -3)], "statcard": [(0.0, "glitch", -6), (0.79, "count", -3)],
    "doodle": [(0.0, "swish", -9)], "pointer": [(0.0, "pop", -6)],
    "topicscene": [], "bwscene": [], "iconpeek": [], "iconword": [], "burn": [],                   # depth_scene.py gives its own, one per word
    "zoomcut": [(-0.1, "whoosh", -3), (0.0, "sub", -4)], "streak": [(-0.13, "whoosh", -2), (0.0, "sub", -5)],
}
LINE_SOUNDS = {"smear": ("swish", -4), "rise": ("air", -8), "drop": ("thud", -5), "flicker": ("tick", -8),
               "pop": ("pop", -6)}
NEEDS_MATTE = ("stack", "bgsplit", "bgcard", "colorstack", "rise", "topicscene", "bwscene", "iconpeek")


# ---------------------------------------------------------------- auto colour (owner, 2026-12-17: "Auto adjust the
# colour scheme too", "To give fresh looks"): the key colour is picked from the take's own colours, so every video can
# look fresh and the key never sinks into the room, the clothes or the skin.
PALETTE = [("Logo Red", "#D30204"), ("Coral", "#F95A5F"), ("Ice Cyan", "#4EE2F4"), ("Electric Blue", "#2E8BFF"),
           ("Lime", "#B6F03C"), ("Highlighter", "#FEEC03"), ("Mint", "#3DDC97"), ("Tangerine", "#FF8A1F"),
           ("Violet", "#8B5CF6")]


def palette_history(path=None):
    """The keys used on recent reels, newest last (the private reels repo keeps the file)."""
    p = Path(path or os.environ.get("NH_PALETTE_HISTORY", "/home/user/nutrition-hub-reels/palette-history.json"))
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return []


def auto_palette(video, avoid=(), n=10):
    """Scores each key colour against the take: hue clash with the colourful pixels (room, clothes, turban), skin
    tones, contrast (WCAG) with the room as the stack dims it (white words, the key on top), and the colours of recent reels
    (avoid). Returns {"name", "accent", "table"}; the table is the reasoning, best first."""
    cap = cv2.VideoCapture(str(video)); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    hist = np.zeros(36, np.float64); lums = []
    for i in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((i + 0.5) * N / n)); ok, f = cap.read()
        if not ok:
            continue
        f = cv2.resize(f, (90, 160), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float64)
        w = (hsv[:, 1] / 255) ** 1.5 * (hsv[:, 2] > 40)            # colourful pixels count, grey and black do not
        np.add.at(hist, (hsv[:, 0] * 2 / 10).astype(int) % 36, w)
        lums.append(float(np.median(luma(f[:80].astype(np.float32) / 255))))
    cap.release()
    hist /= max(hist.sum(), 1e-6)
    room = float(np.median(lums)) if lums else 0.5
    dimmed = min(room, 0.26) ** 2.2                                   # the stack dims the room to luma 0.26 (linear for WCAG)
    avoid = {a.upper() for a in avoid}
    rows = []
    for name, hx in PALETTE:
        r, g, b = hex_rgb(hx)
        h = cv2.cvtColor(np.uint8([[[b * 255, g * 255, r * 255]]]), cv2.COLOR_BGR2HSV)[0, 0, 0] * 2.0
        d = np.abs(((np.arange(36) * 10 + 5) - h + 180) % 360 - 180)
        clash = float((hist * np.clip(1 - d / 60, 0, 1)).sum())       # share of the colour near this hue
        skin = 0.18 if 12 <= h <= 48 else 0.0                         # orange-yellow reads as skin over a face
        lk = 0.2126 * r ** 2.2 + 0.7152 * g ** 2.2 + 0.0722 * b ** 2.2
        con = (lk + 0.05) / (dimmed + 0.05)
        weak = 0.25 if con < 3 else 0.0
        old = 0.6 if hx.upper() in avoid else 0.0
        score = 1 - 1.6 * clash - skin - weak - old + 0.06 * min(con, 7) / 7
        rows.append((round(float(score), 3), name, hx, round(float(clash), 3), round(float(con), 1), bool(old)))
    rows.sort(key=lambda r: -r[0])
    best = rows[0]
    return {"name": best[1], "accent": best[2], "room_luma": round(room, 2),
            "table": [{"score": r[0], "name": r[1], "hex": r[2], "clash": r[3], "contrast": r[4], "recent": r[5]} for r in rows]}


def auto_roles(video, roles=("red", "blue", "orange"), n=12):
    """Auto colours (owner, 2026-12-22: "according to the coloure used in the video auto adust the coloure scheme"): the
    R33 roles keep their names and meaning, but each one's shade moves a little (hue, lightness) to stand clear of the
    video's own colours (walls, clothes, turban, skin). Read once per video, so a role has one colour all through.
    Returns {"colors": {role: hex}, "scene": [(hex, share)], "table": {role: (gap before, gap after)}}."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-skip_frame", "nokey", "-i", str(video), "-an", "-fps_mode", "passthrough",
                        "-vf", "scale=54:96:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    fr = np.frombuffer(r.stdout, np.uint8)                         # the keyframes only: a second or two, not a full decode
    fr = fr[:len(fr) // 15552 * 15552].reshape(-1, 5184, 3)
    if not len(fr):
        raise SystemExit(f"auto colours: could not read {video}")
    px = [fr[int((i + 0.5) * len(fr) / min(n, len(fr)))] for i in range(min(n, len(fr)))]
    lab = cv2.cvtColor(np.float32(np.concatenate(px))[None] / 255, cv2.COLOR_BGR2Lab)[0]
    cv2.setRNGSeed(7)                                              # the same video always gives the same colours
    _, l, C = cv2.kmeans(lab, 8, None, (3, 40, 0.1), 3, cv2.KMEANS_PP_CENTERS)
    share = np.bincount(l.ravel(), minlength=len(C)) / len(l)
    keep = share >= 0.01
    C, share = C[keep], share[keep]
    W_ = np.sqrt(share)                                            # a small loud area (a turban) still counts
    to_lab = lambda c: cv2.cvtColor(np.float32([[c]]), cv2.COLOR_RGB2Lab)[0, 0]
    def gap(q):                                                    # soft minimum of the distance to the scene's colours
        d = np.linalg.norm(C - q, axis=1) / (0.35 + W_ / W_.max())
        return float(d.min())
    LIMITS = {"red": (-9, 4), "blue": (-22, 16), "orange": (-8, 14), "yellow": (-6, 8)}    # hue degrees: red stays red
    chroma = np.hypot(C[:, 1], C[:, 2]) * W_
    loud = C[int(np.argmax(chroma))]                               # the scene's loudest colour (here: the turban)
    opp = np.degrees(np.arctan2(loud[2], loud[1])) + 180           # its opposite: the blue leans toward it
    turn = lambda d: (d + 180) % 360 - 180
    out, table = {}, {}
    for role in roles:
        b = to_lab(hex_rgb(R33_ROLES[role][1])); h0, c0 = np.degrees(np.arctan2(b[2], b[1])), np.hypot(b[1], b[2])
        lo, hi = LIMITS[role]; L0 = b[0]
        Q = np.float32([[L, k * c0 * np.cos(np.radians(h0 + dh)), k * c0 * np.sin(np.radians(h0 + dh))]
                        for dh in range(lo, hi + 1) for L in np.arange(max(50, b[0] - 12), min(80, b[0] + 12) + 1, 2)
                        for k in (1.0, 0.94, 0.88, 0.82, 0.76)])
        rgb = np.clip(cv2.cvtColor(Q[None], cv2.COLOR_Lab2RGB)[0], 0, 1)
        got = cv2.cvtColor(rgb[None], cv2.COLOR_RGB2Lab)[0]        # out of gamut: judge the colour really shown
        h = np.degrees(np.arctan2(got[:, 2], got[:, 1])); dev = turn(h - h0)
        g = np.array([gap(q) for q in got])
        sc = g - 0.45 * np.abs(dev) - 1.2 * np.abs(got[:, 0] - L0) + 0.12 * np.hypot(got[:, 1], got[:, 2])
        if role == "blue" and chroma.max() > 5:
            sc -= 0.9 * np.abs(turn(h - opp))
        sc[(dev < lo - 1) | (dev > hi + 1)] = -1e9                 # the role keeps its name: a red stays a red
        i = int(np.argmax(sc))
        c = rgb[i] + (1 - rgb[i]) * (0.14 if role in ("red", "blue") else 0)     # a little lighter (owner, 2026-12-22)
        out[role] = "#" + "".join(f"{int(round(v * 255)):02X}" for v in c)
        table[role] = (round(gap(b)), round(gap(to_lab(c))))
    hx = lambda q: "#" + "".join(f"{int(round(v * 255)):02X}" for v in np.clip(cv2.cvtColor(np.float32([[q]]), cv2.COLOR_Lab2RGB)[0, 0], 0, 1))
    return {"colors": out, "scene": [(hx(C[i]), round(float(share[i]), 2)) for i in np.argsort(-share)], "table": table}


def palette_cli(argv):
    ap = argparse.ArgumentParser(prog="fx_pro.py palette", description="pick the key colour from a take (auto colour)")
    ap.add_argument("video"); ap.add_argument("--avoid", default="", help="hex colours used lately, comma separated")
    ap.add_argument("--history", help="the history file (default: the reels repo's palette-history.json)")
    ap.add_argument("--swatch", help="write a swatch PNG of the ranking here")
    a = ap.parse_args(argv)
    recent = [x["accent"] for x in palette_history(a.history)[-2:]]
    res = auto_palette(a.video, [x for x in a.avoid.split(",") if x] + recent)
    res["roles"] = auto_roles(a.video)
    print(json.dumps(res, indent=1))
    if a.swatch:
        rows = res["table"]; im = Image.new("RGB", (900, 70 * len(rows) + 20), "white"); d = ImageDraw.Draw(im)
        fnt = font("inter-display-bold", 26)
        for i, r in enumerate(rows):
            y = 10 + i * 70
            d.rounded_rectangle((10, y, 150, y + 56), 12, fill=r["hex"])
            d.text((170, y + 12), f"{r['name']}  {r['hex']}   score {r['score']:+.2f}   clash {r['clash']:.2f}   contrast {r['contrast']}:1"
                   + ("   (recent)" if r["recent"] else "") + ("   PICKED" if i == 0 else ""), fill=(17, 17, 17), font=fnt)
        im.save(a.swatch)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("effect", choices=list(SOUNDS))
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--at", required=True, help="START-END in seconds; sweep and xray: the cut's time T")
    ap.add_argument("--theme", default="r33",
                    help="r33 (the R33 colour type, default since 2026-12-20) | reference (R31 exact) | white | house | "
                         "glass-ui | red | ink | sky (assets/themes.js)")
    ap.add_argument("--accent", help="any key colour, e.g. \"#2E8BFF\": replaces the theme's key, glow and x-ray colours")
    ap.add_argument("--font", help="the big type's face: anton, bigshoulders, bebas, league-gothic, barlow-italic, ...")
    ap.add_argument("--matte", help="a matte or cut-out video of the take (stack, bgsplit, bgcard; inset reads the head top)")
    ap.add_argument("--lines", help="stack: 1-3 lines split with |")
    ap.add_argument("--kicker", help="stack: the small line above")
    ap.add_argument("--light", action="store_true", help="stack: the first line in League Gothic (light over heavy)")
    ap.add_argument("--key", help="stack: the line number in the key colour; headline: the key word")
    ap.add_argument("--outline", type=int, default=0, help="stack: this line as an outline (an echo)")
    ap.add_argument("--width", type=float, default=0.84, help="stack: the lines' width, a share of the frame (R31 0.76-0.87)")
    ap.add_argument("--top", type=float, default=0.12, help="stack: the block's top, a share of the height")
    ap.add_argument("--bottom", type=float, default=None, help="stack: the block's bottom (default: just under the chin)")
    ap.add_argument("--follow", action="store_true", help="stack: centre the block on the face, not the frame")
    ap.add_argument("--opacity", type=float, default=None, help="stack: the type's opacity (default: the theme's)")
    ap.add_argument("--finish", choices=["flat", "glass", "glass2d"], default="flat", help="colorstack: the coloured words flat; glass: shiny coloured glass with a bevel; glass2d: flat 2D clear glass, one straight reflection, no outline (owner, 2026-12-22)")
    ap.add_argument("--white-opacity", type=float, default=None, help="colorstack: the white lines' own opacity (default: --opacity); 1 keeps them solid while the coloured words let the picture through (2026-12-22)")
    ap.add_argument("--dim", type=float, default=None, help="stack: darken the room behind the type 0-0.6 (auto)")
    ap.add_argument("--enter", choices=["hot", "rise"], help="stack: hot = lands whole, ice-cyan cooling to white (R31; the "
                    "reference theme's default); rise = each line rises out of its box (house themes' default)")
    ap.add_argument("--blend", default=None, help="stack, colorstack: the lines behind the head in a blend mode, as Blend Behind: auto (the mode that lifts them most off the wall; colorstack keeps each word's hue), overlay, difference, exclusion, softlight, screen, multiply; normal = solid. Off by default on stack, auto by default on colorstack (owner, 2026-12-20: \"Use blend behind with them\")")
    ap.add_argument("--front", type=int, default=0, help="stack: this line (1-3) comes in front of the speaker under the chin; the others stay behind, above the head")
    ap.add_argument("--front-top", type=float, default=None, help="stack: the front line's top, a share of the height (default: just under the chin)")
    ap.add_argument("--front-h", type=float, default=None, help="stack: the front line's height, a share of the height (default: about its natural size)")
    ap.add_argument("--pull", type=int, default=0, help="stack: 1 = a focus pull on the frame just before the type lands (R31 v2 17.1)")
    ap.add_argument("--text", help="neon, headline: the words")
    ap.add_argument("--y", type=float, default=None, help="neon: centre height (0.67); headline: top (0.07)")
    ap.add_argument("--frames", type=int, default=4, help="neon: frames on screen, half caps and half neon (R31: 4)")
    ap.add_argument("--glow", type=int, default=-1, help="neon: 1 = glow, 0 = none; default: on in the reference theme, off in house themes (rule 3)")
    ap.add_argument("--dir", default="lr", choices=["lr", "rl", "tb"], help="neon, sweep: direction")
    ap.add_argument("--dur", type=float, default=0.55, help="sweep: seconds (R31 0.5-0.6); rise: seconds until the room is whole (0.8)")
    ap.add_argument("--block", type=float, default=0.045, help="sweep: block size, a share of the width")
    ap.add_argument("--after", type=int, default=0, help="xray: frames the next shot opens from white")
    ap.add_argument("--clip", help="inset, bgcard: the b-roll (video or still)")
    ap.add_argument("--clip-in", type=float, default=0.0, help="where to start inside the b-roll")
    ap.add_argument("--split", help="inset: a second clip for the right half (before/after)")
    ap.add_argument("--labels", help="inset: \"BEFORE|AFTER\"; bgsplit: \"YES|NO\"")
    ap.add_argument("--tag", help="inset: a short tag on its top edge")
    ap.add_argument("--place", default="auto", choices=["auto", "top", "chest"], help="inset: where it sits")
    ap.add_argument("--behind", action="store_true", help="inset: the speaker stays in front of it (needs --matte)")
    ap.add_argument("--w", type=float, default=None, help="inset, bgcard: width share (inset 0.86, bgcard 0.74)")
    ap.add_argument("--card-y", type=float, default=0.05, help="bgcard: the card's top")
    ap.add_argument("--card-aspect", type=float, default=0.75, help="bgcard: width / height (R31: 3:4 = 0.75; 16/9 for a wide card)")
    ap.add_argument("--tags", help="circle: orbit chips \"Whey|Creatine|Omega-3\"")
    ap.add_argument("--d", type=float, default=0.62, help="circle: the circle's diameter, a share of the width")
    ap.add_argument("--fan", help="cardstage: up to 6 pictures that slide out from behind the card, \"a.png|b.png\"")
    ap.add_argument("--wall", choices=["light", "room", "ink"], default="light", help="cardstage: the wall behind the card: light, "
                    "the speaker's own room blurred, or ink")
    ap.add_argument("--icons", help="bgsplit: an icon under each label, \"samosa|cup-straw\" (assets/emoji names or picture files)")
    ap.add_argument("--left", default="room", help="bgsplit: room (the room in the key colour) or a file")
    ap.add_argument("--right", default="room", help="bgsplit: room (the room in ink) or a file")
    ap.add_argument("--slant", type=float, default=10.0, help="bgsplit: the divider's slant in degrees")
    ap.add_argument("--label-y", type=float, default=None, help="bgsplit: the labels' top, a share of the height (R31 0.07; 0.13+ clears Instagram's top bar)")
    ap.add_argument("--label-at", help="bgsplit: when each label lands, seconds after the start, \"0.12,2.6\" (default 0.12,0.20)")
    ap.add_argument("--small", action="store_true", help="headline: sentence case, low (scenic b-roll)")
    # R33 (2026-12-20): colorstack, statcard, doodle, pointer, zoomcut, streak
    ap.add_argument("--times", help="colorstack: when each line lands, seconds after the start, \"0,0.2,0.5\" (default 0.16 apart)")
    ap.add_argument("--anchor", choices=["above", "eyes", "top"], default=None, help="colorstack: above = the block just above "
                    "the head, its foot tucked behind it (default, the owner's 2026-12-19 rule); eyes = R33 exactly, the first "
                    "key word across the eyes (a small speaker in a wide shot); top = from --top")
    ap.add_argument("--tuck", type=float, default=0.3, help="colorstack above: how much of the lowest line goes behind the head")
    ap.add_argument("--overlap", type=float, default=0.35, help="colorstack: how far each line tucks into the one above (R33 0.3-0.6)")
    ap.add_argument("--keyh", type=float, default=0.15, help="colorstack: the key words' cap on height, a share of the frame (R33 0.14)")
    ap.add_argument("--texture", type=float, default=1.0, help="colorstack: the cloud inside coloured letters, 0 = flat, 1 = R33")
    ap.add_argument("--shadow", type=float, default=0.3, help="colorstack: the soft shadow under the words, 0-1")
    ap.add_argument("--drift", type=float, default=0.02, help="colorstack: the slow grow while it holds, per second (0 = still)")
    ap.add_argument("--exit", default="cut", choices=["cut", "fade"], help="colorstack: leave on the cut (R33) or a 0.12 s fade")
    ap.add_argument("--drain", type=float, default=None, help="colorstack: Colour Drain this many seconds after the start: the frame "
                    "goes black and white in 0.4 s while the words keep their colour (R33 \"billion$\")")
    ap.add_argument("--colors", help="colorstack, statcard, doodle, pointer, streak: recolour the roles, \"red=#D30204,blue=#2E8BFF\", or auto: shades that stand clear of the video's own colours (owner, 2026-12-22)")
    ap.add_argument("--value", type=float, help="statcard: the number it counts up to")
    ap.add_argument("--from", dest="from_", type=float, default=None, help="statcard: where the count starts (default 45 %% of it)")
    ap.add_argument("--unit", default="", help="statcard: after the number, e.g. \"K\", \" g\", \"%%\"")
    ap.add_argument("--label", help="statcard: the word beside the number, e.g. \"views\"")
    ap.add_argument("--row", help="statcard: small items under the rule, \"7.7K likes|21K followers\"")
    ap.add_argument("--source", help="statcard: where the number comes from, added to the row as \"Source: ...\" (rule 9: every number has a unit and a source)")
    ap.add_argument("--decimals", type=int, default=0, help="statcard: decimals on the number")
    ap.add_argument("--card-colour", default=None, help="statcard: the card's fill (R33 #0C0E12)")
    ap.add_argument("--color", help="statcard: the number's colour role; doodle, pointer: the stroke (red); streak: the light (blue)")
    ap.add_argument("--shape", choices=["heart", "circle", "underline", "arrow"], help="doodle: the stroke (heart, as R33)")
    ap.add_argument("--stroke", type=float, default=0.012, help="doodle: the line width, a share of the width")
    ap.add_argument("--scale", type=float, default=None, help="doodle: the size round the head; pointer: the arrow's size (1); statcard: the whole card (1)")
    ap.add_argument("--side", choices=["left", "right", "auto"], help="pointer: which side of the speaker it sits (left)")
    ap.add_argument("--lead-in", action=argparse.BooleanOptionalAction, default=True,
                    help="doodle heart: the line comes in from the left edge first (R33); --no-lead-in for the heart alone")
    ap.add_argument("--span", help="doodle underline: from-to across the width, \"0.2-0.8\"")
    ap.add_argument("--from-pt", help="doodle arrow: start point, \"x,y\" shares of the frame")
    ap.add_argument("--to", help="doodle arrow: end point, \"x,y\" (default: beside the chin)")
    ap.add_argument("--x", type=float, default=None, help="statcard: centre x, a share of the width (default: the face)")
    # depth_scene.py (2027-01-01): topicscene, bwscene
    ap.add_argument("--lead", help="topicscene, bwscene: the small line first")
    ap.add_argument("--chip", help="bwscene: the strip under the sticker word")
    ap.add_argument("--objects", help="topicscene, bwscene: capsule|scoop|dumbbell or see-through PNGs, only ones that fit the topic")
    ap.add_argument("--bar", help="topicscene, bwscene: blue, red, orange, green or a hex")
    a = ap.parse_args()
    given = {x.split("=")[0] for x in sys.argv[1:] if x.startswith("--")}
    a.x_given = "--x" in given
    a.top_given, a.y_given, a.d_given, a.dur_given = "--top" in given, "--y" in given, "--d" in given, "--dur" in given
    if a.effect == "doodle" and "--dur" not in given:
        a.dur = 0.47                                   # R33: the heart draws on in 14 frames
    info = fx.probe(a.video)
    W, H, fps = info["w"], info["h"], info["fps"]
    T = theme(a.theme, a.accent)
    if a.effect == "burn" and not a.dur_given:
        a.dur = 1.0
    if a.effect in ("sweep", "xray", "zoomcut", "streak", "burn"):
        a.s = float(a.at.split("-")[0])
        lo = a.s - {"sweep": 0.48 * a.dur, "xray": 6 / fps, "zoomcut": 3.5 / fps, "streak": 5 / fps, "burn": 0}[a.effect]
        hi = a.s + {"sweep": 0.55 * a.dur, "xray": (a.after + 1) / fps, "zoomcut": 4.5 / fps, "streak": 5 / fps, "burn": a.dur}[a.effect]
        lo, hi = max(0.0, lo), min(info["dur"], hi)
        a.e = hi
        win = (lo, hi)
    else:
        try:
            a.s, a.e = (float(x) for x in a.at.split("-"))
        except ValueError:
            sys.exit(f"--at {a.at!r}: START-END in seconds")
        if a.effect == "neon":
            a.e = a.s + (a.frames + 0.5) / fps
        win = (a.s, a.e)
    if not 0 <= win[0] < win[1] <= info["dur"] + 0.05:
        sys.exit(f"--at {a.at}: must sit inside the video (0-{info['dur']:.2f} s)")
    if a.effect in NEEDS_MATTE and not a.matte:
        sys.exit(f"{a.effect} needs --matte FILE (a matte or cut-out video of the take)")
    if a.colors == "auto":
        a.colors = ",".join(f"{k}={v}" for k, v in auto_roles(a.video)["colors"].items())
        print("auto colours:", a.colors)
    if a.effect in ("stack", "colorstack") and not a.lines:
        sys.exit(f"{a.effect} needs --lines")
    if a.effect == "statcard" and a.value is None:
        sys.exit("statcard needs --value")
    if a.effect == "statcard":
        if a.source:
            a.row = (a.row + "|" if a.row else "") + "Source: " + a.source
        elif "source" not in (a.row or "").lower():
            print("WARN statcard: no --source; every number on screen needs a unit and a source (rule 9)")
    if a.effect in ("neon", "headline") and not a.text:
        sys.exit(f"{a.effect} needs --text")
    if a.effect in ("inset", "bgcard") and not a.clip:
        sys.exit(f"{a.effect} needs --clip")
    a.key = (int(a.key) if a.effect == "stack" and a.key else a.key)
    if a.y is None:
        a.y = 0.67 if a.effect == "neon" else 0.07
    if a.w is None:
        a.w = {"bgcard": 0.74, "statcard": 0.62}.get(a.effect, 0.86)
    if a.effect == "colorstack" and a.opacity is None:
        a.opacity = float(T.get("opacity", 1.0))        # r33 1.0 (solid, as the reels); house themes keep their own
    a.video = str(a.video)

    import person_matte as pm
    fm = pm.FileMatte(a.matte, W, H, info["frames"]) if a.matte else None
    k0 = int(round(win[0] * fps))
    face = (steady_face(a.video, *win) if a.effect in ("stack", "inset", "circle", "bgsplit", "colorstack", "statcard",
                                                       "doodle", "pointer", "topicscene", "bwscene", "iconpeek", "iconword") else None)
    f0 = grab(a.video, info, k0) if a.effect in ("stack", "inset", "colorstack") else None
    m0 = fm(k0) if (fm is not None and a.effect in ("inset", "pointer", "colorstack", "statcard", "iconpeek")) else None
    if a.effect == "doodle" and a.behind and fm is None:
        sys.exit("doodle --behind needs --matte FILE")
    if a.effect == "inset" and a.behind and fm is None:
        sys.exit("inset --behind needs --matte FILE")
    eff = {"stack": lambda: Stack(a, T, W, H, face, f0), "neon": lambda: Neon(a, T, W, H, fps),
           "sweep": lambda: Sweep(a, T, W, H, info), "xray": lambda: XRay(a, T, W, H, info),
           "inset": lambda: Inset(a, T, W, H, face, f0, m0, fps), "circle": lambda: Circle(a, T, W, H, face),
           "cardstage": lambda: CardStage(a, T, W, H),
           "bgsplit": lambda: BgSplit(a, T, W, H, face, fps), "bgcard": lambda: BgCard(a, T, W, H, fps), "rise": lambda: Rise(a, W, H),
           "headline": lambda: Headline(a, T, W, H, fps),
           "colorstack": lambda: ColourStack(a, T, W, H, face, fps, m0, f0), "statcard": lambda: StatCard(a, T, W, H, face, fps, m0),
           "doodle": lambda: Doodle(a, T, W, H, face, fps), "pointer": lambda: Pointer(a, T, W, H, face, fps, m0),
           **{n: lambda: __import__("depth_scene").DepthScene(a, W, H, face, m0) for n in ("topicscene", "bwscene")},
           **{n: lambda: __import__("glass_icons").GlassIconScene(a, W, H, face, m0) for n in ("iconpeek", "iconword")},
           "burn": lambda: __import__("burn").Burn(a, W, H, fps, grab(a.video, info, max(0, int(round(a.s * fps)) - 1)), role_colours(T, a, a.color)[1] if a.color else None),
           "zoomcut": lambda: ZoomCut(a, T, W, H, fps), "streak": lambda: Streak(a, T, W, H, fps)}[a.effect]()
    for w_ in getattr(eff, "warnings", []):
        print("WARN colour:", w_)
    if a.effect == "colorstack":
        kh = max((o["m"].shape[0] for o in eff.items if o["size"] == "key"), default=0)
        print(f"colorstack: key words {kh} px tall, block top y {eff.top:.0f}, head top y {eff.head_top:.0f}")
    with fx.Writer(a.out, info, a.video) as wr:
        for k, t, fr in fx.frames(a.video, info, raw=True):
            if not win[0] - 1e-6 <= t < win[1]:
                wr.write(fr)
                continue
            m = fm(k) if fm is not None else None
            res = eff(fr.astype(np.float32) / 255, t, k, m)
            wr.write(np.clip(res * 255 + 0.5, 0, 255).astype(np.uint8))
    cues = [{"t": round(max(0.0, a.s + dt), 3), "sfx": s, "gain": g, "what": f"{a.effect}"} for dt, s, g in (eff.cues() if hasattr(eff, "cues") else SOUNDS[a.effect])]
    if a.effect == "colorstack":                       # one sound per line, from its entry
        cues += [{"t": round(o["t0"], 3), "sfx": LINE_SOUNDS[o["entry"]][0], "gain": LINE_SOUNDS[o["entry"]][1],
                  "what": f"colorstack: {o['text']}"} for o in eff.items if o["entry"] in LINE_SOUNDS]
        cues.sort(key=lambda c: c["t"])
    Path(str(Path(a.out).with_suffix("")) + ".sfx.json").write_text(json.dumps(cues, indent=2))
    if a.effect == "colorstack":                       # where each line sits, for the captions (timeline.py hands over to
        pad = 0.01 * H                                 # these words and keeps captions off these boxes)
        boxes = [{"t0": round(o["t0"], 3), "t1": round(a.e, 3), "text": o["text"], "front": o["front"],
                  "box": [int(max(0, o["x"] - pad)), int(max(0, o["y"] - pad)),
                          int(min(W, o["x"] + o["m"].shape[1] + pad)), int(min(H, o["y"] + o["m"].shape[0] + pad))]}
                 for o in eff.items]
        Path(str(Path(a.out).with_suffix("")) + ".boxes.json").write_text(json.dumps(boxes, indent=2))
    if a.effect in ("topicscene", "bwscene", "iconpeek", "iconword"):          # the words' place, so the captions stay off it
        Path(str(Path(a.out).with_suffix("")) + ".boxes.json").write_text(json.dumps([{"t0": round(a.s + eff.tm[0], 3), "t1": round(a.e, 3), "text": a.text or "", "front": True, "box": eff.box}]))
    extra = f", placed {eff.place}" if a.effect in ("inset", "statcard") else ""
    print(f"wrote {a.out} ({a.effect}, theme {a.theme}{extra}); SFX cues -> {Path(a.out).with_suffix('')}.sfx.json")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "palette":
        palette_cli(sys.argv[2:]); sys.exit(0)
    main()
