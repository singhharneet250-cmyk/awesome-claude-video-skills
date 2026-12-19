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
  bgcard    Card Behind: the room blurs and dims, a b-roll plays in a rounded card behind the head    --clip FILE
OVER THE SPEAKER
  inset     Viewfinder Inset: corner brackets open and a b-roll inset focuses in while the speaker keeps talking;
            --place auto|top|chest (top as R31, above the head; chest = the house rule, below the chest),
            --split FILE --labels "BEFORE|AFTER" (before/after halves), --tag "TEXT" (a key-colour tag on its edge)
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

Timing as measured on R31: entries 0.3-0.45 s ease-out, exits 0.3 s, cuts within 0-3 frames before a phrase onset.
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
        x = pad
        for ch in text:
            d.text((x, pad // 2), ch, font=f, fill=255)
            x += f.getlength(ch) + track * size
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
        self.items, y = [], top
        wb = sum(w for j, w in enumerate(ws) if j + 1 != fi) or 1.0
        hb = int(avail * ws[0 if fi != 1 else min(1, len(ws) - 1)] / wb)
        self.front_y = None
        for i, txt in enumerate(lines):
            k = (T["fonts"]["light"] if (a.light and i == 0 and len(lines) > 1) else fkey)
            raw = text_mask(txt.upper(), k, 320, -0.01)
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
        cap = text_mask(a.text.upper(), T["fonts"].get("caps") or T["fonts"].get("light", "league-gothic"), 0.08 * H)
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
            s = min(0.36 * W / mk.shape[1], 1.0)
            mk = cv2.resize(mk, (int(mk.shape[1] * s), int(mk.shape[0] * s)), interpolation=cv2.INTER_AREA)
            self.labs.append(mk)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xl = self.cx + (yy - H / 2) * self.tan
        self.d = xx - self.xl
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


SCRAMBLE = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#%&"


class Headline:
    """Decode Headline (R31 v3/v4 cutaways): the spoken line at the top in a condensed white face, each letter
    decoding through 3 scrambled frames, left to right (about 28 ms a letter); --small = sentence case low."""
    def __init__(self, a, T, W, H, fps):
        self.a, self.T, self.W, self.H, self.fps = a, T, W, H, fps
        small = a.small
        text = a.text if small else a.text.upper()
        self.fk = "inter-display-bold" if small else (a.font or T["fonts"]["stack"])
        size = 0.034 * H if small else 0.085 * H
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


# ---------------------------------------------------------------- main
SOUNDS = {   # effect -> [(offset from start, sfx, gain dB)]; the new R31 sounds are in sfx.py's kit
    "stack": [(0.04, "sub", 0), (0.06, "air", -4)], "neon": [(0.0, "air", -2)],
    "sweep": [(-0.26, "pixel", -2), (0.0, "sub", -3)], "xray": [(-0.17, "xray", 0), (0.0, "sub", -2)],
    "inset": [(0.0, "dclick", -2), (0.18, "air", -6)], "circle": [(0.0, "air", -3), (0.45, "uiblip", -6)],
    "bgsplit": [(0.0, "crack", -2)], "bgcard": [(0.0, "air", -4)], "headline": [(0.04, "decode", -3)],
}
NEEDS_MATTE = ("stack", "bgsplit", "bgcard")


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


def palette_cli(argv):
    ap = argparse.ArgumentParser(prog="fx_pro.py palette", description="pick the key colour from a take (auto colour)")
    ap.add_argument("video"); ap.add_argument("--avoid", default="", help="hex colours used lately, comma separated")
    ap.add_argument("--history", help="the history file (default: the reels repo's palette-history.json)")
    ap.add_argument("--swatch", help="write a swatch PNG of the ranking here")
    a = ap.parse_args(argv)
    recent = [x["accent"] for x in palette_history(a.history)[-2:]]
    res = auto_palette(a.video, [x for x in a.avoid.split(",") if x] + recent)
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
    ap.add_argument("--theme", default="reference",
                    help="reference (R31 exact, default) | white | house | glass-ui | red | ink | sky (assets/themes.js)")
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
    ap.add_argument("--dim", type=float, default=None, help="stack: darken the room behind the type 0-0.6 (auto)")
    ap.add_argument("--enter", choices=["hot", "rise"], help="stack: hot = lands whole, ice-cyan cooling to white (R31; the "
                    "reference theme's default); rise = each line rises out of its box (house themes' default)")
    ap.add_argument("--blend", default=None, help="stack: the lines behind the head in a blend mode, as Blend Behind: auto (the mode that lifts them most off the wall), overlay, difference, exclusion, softlight, screen; the room is not dimmed")
    ap.add_argument("--front", type=int, default=0, help="stack: this line (1-3) comes in front of the speaker under the chin; the others stay behind, above the head")
    ap.add_argument("--front-top", type=float, default=None, help="stack: the front line's top, a share of the height (default: just under the chin)")
    ap.add_argument("--front-h", type=float, default=None, help="stack: the front line's height, a share of the height (default: about its natural size)")
    ap.add_argument("--pull", type=int, default=0, help="stack: 1 = a focus pull on the frame just before the type lands (R31 v2 17.1)")
    ap.add_argument("--text", help="neon, headline: the words")
    ap.add_argument("--y", type=float, default=None, help="neon: centre height (0.67); headline: top (0.07)")
    ap.add_argument("--frames", type=int, default=4, help="neon: frames on screen, half caps and half neon (R31: 4)")
    ap.add_argument("--glow", type=int, default=-1, help="neon: 1 = glow, 0 = none; default: on in the reference theme, off in house themes (rule 3)")
    ap.add_argument("--dir", default="lr", choices=["lr", "rl", "tb"], help="neon, sweep: direction")
    ap.add_argument("--dur", type=float, default=0.55, help="sweep: seconds (R31 0.5-0.6)")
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
    ap.add_argument("--icons", help="bgsplit: an icon under each label, \"samosa|cup-straw\" (assets/emoji names or picture files)")
    ap.add_argument("--left", default="room", help="bgsplit: room (the room in the key colour) or a file")
    ap.add_argument("--right", default="room", help="bgsplit: room (the room in ink) or a file")
    ap.add_argument("--slant", type=float, default=10.0, help="bgsplit: the divider's slant in degrees")
    ap.add_argument("--label-y", type=float, default=None, help="bgsplit: the labels' top, a share of the height (R31 0.07; 0.13+ clears Instagram's top bar)")
    ap.add_argument("--label-at", help="bgsplit: when each label lands, seconds after the start, \"0.12,2.6\" (default 0.12,0.20)")
    ap.add_argument("--small", action="store_true", help="headline: sentence case, low (scenic b-roll)")
    a = ap.parse_args()
    info = fx.probe(a.video)
    W, H, fps = info["w"], info["h"], info["fps"]
    T = theme(a.theme, a.accent)
    if a.effect in ("sweep", "xray"):
        a.s = float(a.at.split("-")[0])
        lo = a.s - (0.48 * a.dur if a.effect == "sweep" else 6 / fps)
        hi = a.s + (0.55 * a.dur if a.effect == "sweep" else (a.after + 1) / fps)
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
    if a.effect == "stack" and not a.lines:
        sys.exit("stack needs --lines")
    if a.effect in ("neon", "headline") and not a.text:
        sys.exit(f"{a.effect} needs --text")
    if a.effect in ("inset", "bgcard") and not a.clip:
        sys.exit(f"{a.effect} needs --clip")
    a.key = (int(a.key) if a.effect == "stack" and a.key else a.key)
    if a.y is None:
        a.y = 0.67 if a.effect == "neon" else 0.07
    if a.w is None:
        a.w = 0.74 if a.effect == "bgcard" else 0.86
    a.video = str(a.video)

    import person_matte as pm
    fm = pm.FileMatte(a.matte, W, H, info["frames"]) if a.matte else None
    k0 = int(round(win[0] * fps))
    face = steady_face(a.video, *win) if a.effect in ("stack", "inset", "circle", "bgsplit") else None
    f0 = grab(a.video, info, k0) if a.effect in ("stack", "inset") else None
    m0 = fm(k0) if (fm is not None and a.effect == "inset") else None
    if a.effect == "inset" and a.behind and fm is None:
        sys.exit("inset --behind needs --matte FILE")
    eff = {"stack": lambda: Stack(a, T, W, H, face, f0), "neon": lambda: Neon(a, T, W, H, fps),
           "sweep": lambda: Sweep(a, T, W, H, info), "xray": lambda: XRay(a, T, W, H, info),
           "inset": lambda: Inset(a, T, W, H, face, f0, m0, fps), "circle": lambda: Circle(a, T, W, H, face),
           "bgsplit": lambda: BgSplit(a, T, W, H, face, fps), "bgcard": lambda: BgCard(a, T, W, H, fps),
           "headline": lambda: Headline(a, T, W, H, fps)}[a.effect]()
    with fx.Writer(a.out, info, a.video) as wr:
        for k, t, fr in fx.frames(a.video, info, raw=True):
            if not win[0] - 1e-6 <= t < win[1]:
                wr.write(fr)
                continue
            m = fm(k) if fm is not None else None
            res = eff(fr.astype(np.float32) / 255, t, k, m)
            wr.write(np.clip(res * 255 + 0.5, 0, 255).astype(np.uint8))
    cues = [{"t": round(max(0.0, a.s + dt), 3), "sfx": s, "gain": g, "what": f"{a.effect}"} for dt, s, g in SOUNDS[a.effect]]
    Path(str(Path(a.out).with_suffix("")) + ".sfx.json").write_text(json.dumps(cues, indent=2))
    extra = f", inset placed {eff.place}" if a.effect == "inset" else ""
    print(f"wrote {a.out} ({a.effect}, theme {a.theme}{extra}); SFX cues -> {Path(a.out).with_suffix('')}.sfx.json")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "palette":
        palette_cli(sys.argv[2:]); sys.exit(0)
    main()
