#!/usr/bin/env python3
"""
Footage moves on joins. From R3, built after the owner's OK (2026-12-03: "USE SLIDE ASIDE AND BACK SKILL, WHIP SLIDE"),
and from R30 (owner, 2026-12-11: "That style exactly i want"):

  whip   Whip Slide on a cut: the outgoing shot pushes off sideways and the next shot pushes in behind it, with
         real motion blur, in 6 frames (0.2 s). It turns a jump cut between two takes into one fast move.
  glitch Glitch Cut (R30): 8 frames of slipping slices, split colour channels and flickering blocks, peaking on
         the cut, with a digital stutter (sfx "glitch").
  flash  Light Wipe (R30): a white plane sweeps in diagonally, holds white for 2 frames over the cut, then clears onto
         the next shot (5 frames), with a swish.
  aside  Slide Aside and Back: the speaker's picture slides sideways (0.4 s, motion blur) and the background frosts
         toward the open side, where one big word (two lines at most) rises in on its spoken word. It can switch
         to more words while the picture is aside, then the picture slides back and the word leaves with it.

    python3 slide.py in.mp4 out.mp4 --spec moves.json
    python3 slide.py in.mp4 out.mp4 --whip 6.236 --dir left
    python3 slide.py in.mp4 out.mp4 --glitch 10.6 --flash 50.7
    python3 slide.py in.mp4 out.mp4 --aside 25.25-28.65 --words "Weight|training@25.4;Calorie|deficit@27.3"

moves.json (what timeline.py writes from edit.json "moves"):
  [{"move": "whip", "at": 6.236, "dir": "left", "frames": 6},
   {"move": "aside", "start": 25.25, "end": 28.65, "side": "left", "shift": 0.32,
    "words": [{"text": "Weight|training", "at": 25.4}, {"text": "Calorie|deficit", "at": 27.3}]}]

whip:  "at" is the cut (the frame where the next take starts is found within 4 frames of it); "dir" left or right
       is where the picture travels; "frames" 4-8.
aside: "side" is where the speaker goes (the word takes the other side); "shift" is how far, as a share of the
       width (0.25-0.45); "dur" seconds each way (0.3-0.6); "y" the word block's centre (share of the height).
       The open side is the room's own colours carried on from the picture's edge, then frosted, so no second person
       appears there and the real background stays (owner rule 2:
       the real background stays). Words: "|" breaks the line; Inter ExtraBold capitals in the white-to-ice caption
       gradient with the caption shadow (SKILL.md §6), rising through a mask (no overshoot, §5).
Each run writes <out>.sfx.json for sfx.py --cues: a swish on every whip, a whoosh out and a softer one back on every
slide, a tick on each word change. Run it after the b-roll and effects and before the bottom blur, the glass cards
and the captions, which stay still over the moving picture.
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fx  # noqa: E402  (video io, the caption gradient)

FONT = next((p for p in (str(Path(__file__).resolve().parent.parent / "assets" / "fonts" / "NHDisplay-Bold.otf"),
                         "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf",
                         "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf") if Path(p).is_file()), None)


def ease_io(x):
    """Cubic ease-in-out: the whip speeds up into the cut and lands without overshoot."""
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def box_shift(strip, x0, x1, W):
    """The mean of strip[:, x : x + W] for every whole x from x0 to x1: a horizontal move inside one shutter."""
    x0, x1 = int(np.floor(x0)), int(np.ceil(x1))
    x0 = max(0, min(x0, strip.shape[1] - W))
    x1 = max(x0 + 1, min(x1, strip.shape[1] - W + 1))
    if x1 - x0 == 1:
        return strip[:, x0:x0 + W].astype(np.float32)
    cs = np.zeros((strip.shape[0], strip.shape[1] + 1, 3), np.float32)
    np.cumsum(strip, axis=1, dtype=np.float32, out=cs[:, 1:])
    return (cs[:, x1:x1 + W] - cs[:, x0:x0 + W]) / (x1 - x0)


# ---------------------------------------------------------------- whip slide
PAD = 4                                   # the cut is looked for within 4 frames of "at"


def find_cut(got, est):
    """The first frame of the next take: the biggest picture jump among the frames got {k: frame} around est."""
    ks = sorted(got)
    small = [cv2.resize(cv2.cvtColor(got[k], cv2.COLOR_RGB2GRAY), (108, 192), interpolation=cv2.INTER_AREA).astype(np.float32) for k in ks]
    diffs = [float(np.mean(np.abs(b - a))) for a, b in zip(small, small[1:])]
    if not diffs:
        return est, False
    j = int(np.argmax(diffs))
    sharp = diffs[j] > 2.5 * (np.median(diffs) + 0.5)
    return (ks[j + 1] if sharp else est), sharp


class Whip:
    """The cut is found in the main pass itself (a short look-ahead), so its frame numbers are the ones written; a
    seek would number frames by their timestamps, which drift by a frame on joined takes."""
    def __init__(self, m, info):
        self.W, self.fps = info["w"], info["fps"]
        self.n = int(m.get("frames", 6))
        self.dir = m.get("dir", "left")
        self.est = int(round(float(m["at"]) * self.fps))
        self.kc = None
        self.k0 = self.k1 = -1

    def need(self):
        """The frames it must see before the first one it changes."""
        return range(max(0, self.est - PAD - 1), self.est + PAD + 1)

    def resolve(self, got):
        self.kc, self.sharp = find_cut({k: got[k] for k in self.need() if k in got}, self.est)
        self.a_last, self.b_first = got.get(self.kc - 1), got.get(self.kc)
        if self.a_last is None or self.b_first is None:
            sys.exit(f"whip at {self.est / self.fps:.2f} s: too close to the start or end of the video")
        self.a_last, self.b_first = self.a_last.copy(), self.b_first.copy()
        self.k0, self.k1 = self.kc - self.n // 2, self.kc - self.n // 2 + self.n     # frames [k0, k1) move
        self.at = self.kc / self.fps

    def active(self, k):
        return self.k0 <= k < self.k1

    def __call__(self, k, f):
        a = f if k < self.kc else self.a_last
        b = self.b_first if k < self.kc else f
        u0, u1 = (k - self.k0) / self.n, (k - self.k0 + 1) / self.n                   # 360° shutter: the whole frame time
        p0, p1 = ease_io(u0), ease_io(u1)
        W = self.W
        if self.dir == "left":                                                        # the picture travels left: next take enters from the right
            out = box_shift(np.concatenate([a, b], 1), p0 * W, p1 * W, W)
        else:
            out = box_shift(np.concatenate([b, a], 1), (1 - p1) * W, (1 - p0) * W, W)
        return np.clip(out + 0.5, 0, 255).astype(np.uint8)

    def cues(self):
        return [{"t": round(max(0.0, self.at - 0.1), 3), "sfx": "swish", "gain": -2, "what": "whip slide"}]


# ---------------------------------------------------------------- glitch cut and light wipe (R30, 2026-12-11)
class Glitch(Whip):
    """Glitch Cut (R30): about 5 frames on the outgoing shot and 3 on the incoming one break into horizontal slices
    that slip sideways, the colour channels split, and a few coloured blocks flicker; the peak sits on the cut.
    Measured on the reference: 8 frames at 30 fps. Seeded by the frame number, so every render is the same."""
    def __init__(self, m, info):
        super().__init__(m, info)
        self.n = int(m.get("frames", 8))
        self.S = info["w"] / 1080

    def resolve(self, got):
        super().resolve(got)
        pre = max(2, round(self.n * 5 / 8))
        self.k0, self.k1 = self.kc - pre, self.kc - pre + self.n

    def __call__(self, k, f):
        pre = self.kc - self.k0
        i = (k - self.k0 + 1) / pre if k < self.kc else 1 - (k - self.kc) / max(1, self.k1 - self.kc)
        i = 0.35 + 0.65 * min(max(i, 0.0), 1.0)
        rng = np.random.default_rng(1000 + k)
        S, (h, w) = self.S, f.shape[:2]
        out = f.copy()
        for _ in range(int(5 + 12 * i)):                         # slices that slip sideways
            y = int(rng.integers(0, h)); bh = int(rng.integers(6, 72) * S)
            dx = int(rng.choice([-1, 1]) * rng.uniform(20, 130) * S * i)
            out[y:y + bh] = np.roll(out[y:y + bh], dx, axis=1)
        d = max(1, int(round(14 * S * i)))                        # the colour channels split
        out[..., 0] = np.roll(out[..., 0], d, axis=1)
        out[..., 2] = np.roll(out[..., 2], -d, axis=1)
        cols = np.array([[255, 40, 200], [40, 255, 120], [60, 200, 255], [235, 235, 235]], np.uint8)
        for _ in range(int(18 * i)):                              # coloured blocks and specks
            y = int(rng.integers(0, h)); x = int(rng.integers(0, w))
            bh, bw = int(rng.integers(3, 16) * S), int(rng.integers(8, 140) * S)
            c = cols[int(rng.integers(0, len(cols)))]
            out[y:y + bh, x:x + bw] = (out[y:y + bh, x:x + bw] * 0.35 + c * 0.65).astype(np.uint8)
        if k == self.kc:                                          # a flick of light on the cut
            out = np.clip(out.astype(np.int16) + 22, 0, 255).astype(np.uint8)
        return out

    def cues(self):
        return [{"t": round(self.at, 3), "sfx": "glitch", "gain": 0, "what": "glitch cut"}]


class Flash(Whip):
    """Light Wipe (R30): a white plane sweeps in from the top right over the outgoing shot (2 frames), holds white
    with the next shot showing through (2 frames), then clears onto the next shot. 5 frames, the white peak on the cut."""
    def __init__(self, m, info):
        super().__init__(m, info)
        self.n = 5
        self.flip = m.get("dir", "left") == "right"               # right: the sweep starts top left
        h, w = info["h"], info["w"]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = (((xx / w) if self.flip else (1 - xx / w)) + yy / h) / 2            # 0 at the start corner, 1 at the far one
        self.u = u[..., None]

    def resolve(self, got):
        super().resolve(got)
        self.k0, self.k1 = self.kc - 3, self.kc + 2

    def __call__(self, k, f):
        j = k - self.kc                                           # -3 -2 -1 0 1
        g = f.astype(np.float32)
        if j < -1:
            p = {-3: 0.3, -2: 0.62}[j]
            a = np.clip((p - self.u) / 0.05 + 0.5, 0, 1) * 0.96   # the white plane's edge, a little soft
        else:
            a = {-1: 0.96, 0: 0.86, 1: 0.45}[j]
        return np.clip(g * (1 - a) + 255 * a, 0, 255).astype(np.uint8)

    def cues(self):
        return [{"t": round(max(0.0, self.at - 0.12), 3), "sfx": "swish", "gain": -2, "what": "light wipe"}]


# ---------------------------------------------------------------- slide aside and back
def word_sprite(text, maxw, maxsize, color=None):
    """One word block: capitals, each line in the white-to-ice gradient, with the soft caption shadow. color="sky" (Sky
    Type, 2026-12-14): Bebas Neue in the sky grade, like the words behind the head. color="ink" (2026-12-25, for a pale
    wall): the reels' own type, as written, close letters, ink without a shadow; a line ending in ":red" (or :blue,
    :orange) takes that R33 role colour."""
    if color == "ink":
        return ink_sprite(text, maxw, maxsize)
    lines = [ln.strip().upper() for ln in str(text).split("|") if ln.strip()]
    face = str(fx.word_face("house")[0]) if color == "sky" else FONT
    grad = fx.SKY_GRAD if color == "sky" else fx.WHITE_GRAD
    probe = ImageFont.truetype(face, 100)
    widest = max(probe.getlength(ln) for ln in lines)
    size = int(min(maxsize, 100 * maxw / max(1.0, widest)))
    font = ImageFont.truetype(face, size)
    lh = int(size * (0.92 if color == "sky" else 1.0))
    sprites = []
    for ln in lines:
        w = int(font.getlength(ln)) + 2 * int(size * 0.2)
        h = int(size * 1.3)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh = Image.new("L", (w, h), 0)
        ImageDraw.Draw(sh).text((w / 2, h / 2 + size * 0.04), ln, font=font, fill=255, anchor="mm")
        sh = sh.filter(ImageFilter.GaussianBlur(size * 0.09))
        shadow = Image.new("RGBA", (w, h), (8, 10, 16, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.42)))
        im = Image.alpha_composite(im, shadow)
        im = fx.text_grad(im, (w / 2, h / 2), ln, font, "mm", grad)
        sprites.append(np.asarray(im).astype(np.float32) / 255)
    return sprites, lh, size


INK_ROLES = {"red": (220, 34, 17), "blue": (0, 96, 204), "orange": (196, 74, 0), "ink": (30, 37, 48)}


def ink_sprite(text, maxw, maxsize, track=-0.04):
    rows = []
    for ln in [x.strip() for x in str(text).split("|") if x.strip()]:
        body, _, role = ln.rpartition(":")
        rows.append((body, role) if body and role in INK_ROLES else (ln, "ink"))
    def width(f, t):
        return sum(f.getlength(c) for c in t) + track * f.size * (len(t) - 1)
    p = ImageFont.truetype(FONT, 100)
    size = int(min(maxsize, 100 * maxw / max(width(p, t) for t, _ in rows)))
    f, sprites = ImageFont.truetype(FONT, size), []
    for t, role in rows:
        pad = int(size * 0.2); w, h = int(width(f, t)) + 2 * pad, int(size * 1.35)
        a = Image.new("L", (w, h), 0); d = ImageDraw.Draw(a); x = float(pad)
        for c in t:
            d.text((x, h * 0.72), c, font=f, fill=255, anchor="ls"); x += f.getlength(c) + track * size
        sp = np.zeros((h, w, 4), np.float32); sp[..., :3] = np.float32(INK_ROLES[role]) / 255; sp[..., 3] = np.asarray(a) / 255
        sprites.append(sp)
    return sprites, int(size * 1.02), size


class Aside:
    def __init__(self, m, info):
        self.W, self.H, self.fps = info["w"], info["h"], info["fps"]
        self.s, self.e = float(m["start"]), float(m["end"])
        self.side = m.get("side", "left")
        self.D = float(m.get("shift", 0.32)) * self.W
        self.mv = float(m.get("dur", 0.4))
        self.y = float(m.get("y", 0.30)) * self.H
        self.margin = 56
        maxw = (1 - float(m.get("shift", 0.32)) - 0.08) * self.W - self.margin   # clear of the head, which moves with the picture
        maxw = min(maxw, 0.62 * self.W)
        self.dark = 0.0 if m.get("color") == "ink" else 0.22       # ink words want the light room, white ones a darker one
        self.words = []
        for i, wd in enumerate(sorted(m.get("words", []), key=lambda w: float(w["at"]))):
            sp, lh, size = word_sprite(wd["text"], maxw, float(m.get("size", 150)), m.get("color"))
            self.words.append({"at": float(wd["at"]), "sp": sp, "lh": lh, "text": wd["text"]})
        for a, b in zip(self.words, self.words[1:]):
            a["out"] = b["at"] - 0.22                                               # gone before the next one rises in
        if self.words:
            self.words[-1]["out"] = None
        self.cx = (self.W - self.margin - maxw / 2) if self.side == "left" else (self.margin + maxw / 2)

    def active(self, k):
        t = k / self.fps
        return self.s - 0.5 / self.fps <= t <= self.e + 0.5 / self.fps

    def d(self, t):
        if t <= self.s or t >= self.e:
            return 0.0
        if t < self.s + self.mv:
            return self.D * ease_io((t - self.s) / self.mv)
        if t > self.e - self.mv:
            return self.D * (1 - ease_io((t - (self.e - self.mv)) / self.mv))
        return self.D

    def __call__(self, k, f):
        W, H, t = self.W, self.H, k / self.fps
        h = 0.25 / self.fps                                                           # 180° shutter
        d0, d1 = sorted((self.d(t - h), self.d(t + h)))
        ext = int(np.ceil(self.D)) + 4
        if self.side == "left":                                                       # the picture moves left; the room carries on past its right edge
            strip = np.concatenate([f, edge_fill(f[:, -48:], ext)], 1)
            pic = box_shift(strip, d0, d1, W)
        else:
            strip = np.concatenate([edge_fill(f[:, :48], ext), f], 1)
            pic = box_shift(strip, ext - d1, ext - d0, W)
        dm = (d0 + d1) / 2
        k_open = dm / self.D if self.D else 0.0
        if k_open > 0.002:                                                            # frost toward the open side
            small = cv2.resize(pic, (W // 10, H // 10), interpolation=cv2.INTER_AREA)
            frost = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.2), (W, H), interpolation=cv2.INTER_CUBIC)
            x = np.arange(W, dtype=np.float32)
            seam = W - dm if self.side == "left" else dm
            a0, a1 = 0.10 * W, 0.10 * W
            r = (x - (seam - a0)) / (a0 + a1) if self.side == "left" else ((seam + a0) - x) / (a0 + a1)
            r = np.clip(r, 0, 1); r = r * r * (3 - 2 * r) * min(1.0, k_open * 1.4)
            r = r[None, :, None]
            pic = pic * (1 - r) + frost * r * (1 - self.dark * r)                       # a little darker, so white words read
        out = pic
        for i, wd in enumerate(self.words):
            out = self.word(out, wd, t, dm)
        return np.clip(out + 0.5, 0, 255).astype(np.uint8)

    def word(self, out, wd, t, dm):
        if t < wd["at"] - 0.01:
            return out
        k_open = dm / self.D if self.D else 0.0
        leave = 0.0 if wd["out"] is None else fx.ease_in((t - wd["out"]) / 0.2)
        if leave >= 1 or k_open <= 0.01:
            return out
        dx = (self.D - dm) * (1 if self.side == "left" else -1)                       # it rides out with the picture coming back
        n = len(wd["sp"])
        top = self.y - n * wd["lh"] / 2
        for i, sp in enumerate(wd["sp"]):
            p = fx.ease_out((t - wd["at"] - i * 0.06) / 0.45)
            if p <= 0:
                continue
            sh, sw = sp.shape[:2]
            box_top = int(round(top + i * wd["lh"] - (sh - wd["lh"]) / 2))           # the line's mask box
            y = box_top + int(round((1 - p) * sh * 1.08 - leave * sh * 1.08))    # in from below, out through the top of its mask
            x = int(round(self.cx + dx - sw / 2))
            alpha = min(1.0, k_open * 1.6) * (1 - leave)
            out = paste(out, sp, x, y, alpha, box_top, box_top + sh)
        return out

    def cues(self):
        c = [{"t": round(self.s, 3), "sfx": "whoosh", "gain": -1, "what": "slide aside"},
             {"t": round(self.e - self.mv, 3), "sfx": "whoosh", "gain": -5, "what": "slide back"}]
        c += [{"t": round(w["at"], 3), "sfx": "tick", "what": f"word {w['text']}"} for w in self.words[1:]]
        return c


def edge_fill(edge, n):
    """The room past the picture's edge: each row's colour at the edge, smoothed up and down, n columns wide."""
    col = edge.astype(np.float32).mean(axis=1, keepdims=True)                     # H x 1 x 3
    col = cv2.GaussianBlur(col, (1, 0), sigmaX=0.1, sigmaY=30)[:, :1].reshape(-1, 1, 3) if col.shape[0] > 1 else col
    return np.repeat(col, n, axis=1)


def paste(dst, rgba, x, y, alpha, clip0, clip1):
    """Alpha-blend a float RGBA sprite (0-1) onto a float RGB frame (0-255), clipped to rows clip0..clip1 (the mask)."""
    H, W = dst.shape[:2]
    sh, sw = rgba.shape[:2]
    y0, y1 = max(y, clip0, 0), min(y + sh, clip1, H)
    x0, x1 = max(x, 0), min(x + sw, W)
    if y0 >= y1 or x0 >= x1:
        return dst
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4] * alpha
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * 255 * a
    return dst


# ---------------------------------------------------------------- run
def parse_words(spec):
    out = []
    for part in [p for p in spec.split(";") if p.strip()]:
        text, _, at = part.rpartition("@")
        out.append({"text": text.strip(), "at": float(at)})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--spec", help="moves.json: a list of whip and aside moves")
    ap.add_argument("--whip", type=float, action="append", help="a whip slide on the cut at this time (repeatable)")
    ap.add_argument("--glitch", type=float, action="append", help="a Glitch Cut on the cut at this time (repeatable)")
    ap.add_argument("--flash", type=float, action="append", help="a Light Wipe on the cut at this time (repeatable)")
    ap.add_argument("--dir", default="left", choices=["left", "right"])
    ap.add_argument("--aside", help="start-end of a slide aside and back, e.g. 25.25-28.65")
    ap.add_argument("--side", default="left", choices=["left", "right"])
    ap.add_argument("--words", default="", help='"Weight|training@25.4;Calorie|deficit@27.3"')
    ap.add_argument("--shift", type=float, default=0.32)
    a = ap.parse_args()
    if not FONT:
        sys.exit("slide.py needs Inter ExtraBold (SKILL.md §3)")
    moves = json.loads(Path(a.spec).read_text()) if a.spec else []
    moves += [{"move": "whip", "at": t, "dir": a.dir} for t in (a.whip or [])]
    moves += [{"move": "glitch", "at": t} for t in (a.glitch or [])] + [{"move": "flash", "at": t, "dir": a.dir} for t in (a.flash or [])]
    if a.aside:
        s, e = (float(x) for x in a.aside.split("-"))
        moves.append({"move": "aside", "start": s, "end": e, "side": a.side, "shift": a.shift, "words": parse_words(a.words)})
    if not moves:
        sys.exit("nothing to do: give --spec, --whip, --glitch, --flash or --aside")
    info = fx.probe(a.inp)
    ops = []
    for m in moves:
        if m.get("move") == "whip":
            ops.append(Whip(m, info))
        elif m.get("move") == "glitch":
            ops.append(Glitch(m, info))
        elif m.get("move") == "flash":
            ops.append(Flash(m, info))
        elif m.get("move") == "aside":
            if not m.get("words"):
                sys.exit(f"slide aside {m['start']}-{m['end']}: needs words")
            ops.append(Aside(m, info))
        else:
            sys.exit(f"unknown move {m.get('move')!r}: whip, glitch, flash or aside")
    whips = [op for op in ops if isinstance(op, Whip)]
    LA = PAD + 12                                                                     # look-ahead, in frames
    src, buf, done = fx.frames(a.inp, info, raw=True), [], False
    with fx.Writer(a.out, info, a.inp) as w:
        while True:
            while not done and len(buf) <= LA:
                nxt = next(src, None)
                if nxt is None:
                    done = True
                else:
                    buf.append((nxt[0], nxt[2]))
            if not buf:
                break
            got = dict(buf)
            for op in whips:
                if op.kc is None and (done or buf[-1][0] >= op.need()[-1]):
                    op.resolve(got)
                    if not op.sharp:
                        print(f"note: no clear cut near {op.est / info['fps']:.2f} s; the whip runs on that frame anyway")
            k, f = buf.pop(0)
            for op in ops:
                if op.active(k):
                    f = op(k, f)
            w.write(f)
    cues = [c for op in ops for c in op.cues()]
    Path(str(Path(a.out).with_suffix("")) + ".sfx.json").write_text(json.dumps(sorted(cues, key=lambda c: c["t"]), indent=2))
    print(f"wrote {a.out}: " + ", ".join(f"{type(op).__name__.lower()} {op.at:.2f} s" if isinstance(op, Whip) else f"slide aside {op.s:.2f}-{op.e:.2f} s" for op in ops))


if __name__ == "__main__":
    main()
