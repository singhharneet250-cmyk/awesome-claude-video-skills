#!/usr/bin/env python3
"""
The R7 effect pack for fx.py (SKILL.md §4 K): five more person-aware footage effects in the White Glass
look. Run them through fx.py, which follows the head (motion_track.py) and supplies the person matte:

  sticky     a porcelain sticker (optional red number badge) that sticks to the speaker's chest,
             head or hand and follows them      fx.py sticky in.mp4 out.mp4 --at 3-5 --text "3-5 g a day" --anchor chest
  wipe       before + after: a white light bar sweeps across; "Before" stays on the left until the bar
             passes, "After" is revealed         fx.py wipe graded.mp4 out.mp4 --at 2-4.5 --before raw.mp4
  pullback   the picture pulls back into a White Glass editor (checklist, timeline with the real audio
             waveform), then pushes back in        fx.py pullback in.mp4 out.mp4 --at 6-9
  scatter    depth scatter: one big word behind the speaker's head, one in front; the letters fly in from
             scattered depths and fly apart at the end   fx.py scatter in.mp4 out.mp4 --at 5-7.5 --words "Label,first"
  bgswap     green screen without a green screen: the room behind the speaker becomes a clip, an image,
             the ice-mist stage, the ink studio (--bg ink) or a soft blur     fx.py bgswap in.mp4 out.mp4 --at 2-5 --matte wall --bg broll/shelf.mp4

Rules (SKILL.md §4 K): before + after only for edits, grades or product comparisons, never body or
health results; scatter words are two short words or phrases (16 letters at most); green screen backgrounds are your own,
licensed or the stage, never memes or other people's footage.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import cv2

HERE = Path(__file__).resolve().parent
SK = HERE.parent
import fx  # noqa: E402  (shared io, easing, colours, sprites)

BEBAS = SK / "assets" / "fonts" / "BebasNeue-Regular.ttf"


# ---------------------------------------------------------------- sprites
def text_sprite(text, px, color, font_path=None, shadow=0.35, pad=None):
    """RGBA float sprite of text with a soft shadow (for words straight on footage)."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    font = ImageFont.truetype(str(font_path or fx.find_font()), int(px))
    l, t, r, b = font.getbbox(text)
    pad = pad or int(px * 0.25)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + px * 0.04), text, font=font, fill=(20, 27, 36, int(255 * shadow)))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(px * 0.06)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=font, fill=tuple(int(c * 255) for c in color) + (255,))
    return np.asarray(im).astype(np.float32) / 255


def sticker(text, height, badge=None):
    """A porcelain sticker with ink text and an optional red badge, no shadow, RGBA float."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    ss = 2
    hp = int(height * ss)
    font = ImageFont.truetype(fx.find_font(), int(hp * 0.44))
    bfont = ImageFont.truetype(fx.find_font(), int(hp * 0.34))
    tw = int(font.getlength(text))
    bw = max(int(hp * 0.62), int(bfont.getlength(str(badge)) + hp * 0.36)) if badge else 0   # fits "1000 IU" too
    w = tw + int(hp * 0.7) + (bw + int(hp * 0.18) if badge else 0)
    pad = int(hp * 0.45)
    im = Image.new("RGBA", (w + 2 * pad, hp + 2 * pad), (0, 0, 0, 0))
    # no drop shadow beside the words (owner, 2026-11-26)
    d = ImageDraw.Draw(im)
    im = fx.grad_shape(im, "rounded_rectangle", (pad, pad, pad + w, pad + hp), (255, 255, 255), 250, radius=int(hp * 0.28))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + hp), int(hp * 0.28), outline=(32, 43, 56, 22), width=ss)
    x = pad + int(hp * 0.32)
    if badge:
        im = fx.grad_shape(im, "rounded_rectangle", (x, pad + hp * 0.2, x + bw, pad + hp * 0.8), (211, 2, 4), radius=int(hp * 0.16))
        d = ImageDraw.Draw(im)
        d.text((x + bw / 2, pad + hp / 2), str(badge), font=bfont, fill=(255, 255, 255, 255), anchor="mm")
        x += bw + int(hp * 0.18)
    im = fx.text_grad(im, (x, pad + hp / 2), text, font, "lm")
    im = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255


def rotate(rgba, deg, scale=1.0):
    h, w = rgba.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), deg, scale)
    cos, sin = abs(m[0, 0]), abs(m[0, 1])
    nw, nh = int(h * sin + w * cos) + 2, int(h * cos + w * sin) + 2
    m[0, 2] += nw / 2 - w / 2
    m[1, 2] += nh / 2 - h / 2
    pm = rgba.copy(); pm[..., :3] *= pm[..., 3:4]                      # rotate premultiplied, so edges stay clean
    out = cv2.warpAffine(pm, m, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 1e-4, out[..., :3] / np.maximum(a, 1e-4), 0)
    return out


def blur(rgba, sigma):
    if sigma < 0.3:
        return rgba
    pm = rgba.copy(); pm[..., :3] *= pm[..., 3:4]
    k = int(sigma * 3) * 2 + 1
    pad = k
    pm = cv2.copyMakeBorder(pm, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    pm = cv2.GaussianBlur(pm, (k, k), sigma)
    a = pm[..., 3:4]
    pm[..., :3] = np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0)
    return pm


# ---------------------------------------------------------------- effects
class Sticky:
    def __init__(self, a, W, H, fh_px):
        if not a.text:
            sys.exit("sticky needs --text, e.g. --text \"3-5 g a day\" (and optionally --badge 12).")
        self.spr = sticker(a.text, max(0.7 * fh_px, 0.045 * H), a.badge)     # readable in wide shots too
        self.pos = None
        self.a, self.W, self.H = a, W, H

    def __call__(self, f, matte, face, t, hands, **_):
        a, W, H = self.a, self.W, self.H
        k = fx.envelope(t, a.s, a.e)
        if k <= 0:
            return f
        fw, fh = face["fw"] * W, face["fh"] * H
        cx, chin = face["cx"] * W, face["chin"] * H
        side = -1 if cx > W / 2 else 1                                   # lean into the free side
        if a.anchor == "hand" and hands:
            hnd = min(hands, key=lambda h: abs(h["cx"] * W - (cx + side * fw)))
            target = (hnd["cx"] * W, hnd["cy"] * H - 0.9 * fh)
        elif a.anchor == "head":
            target = (cx + side * 1.6 * fw, face["top"] * H + 0.2 * fh)
        else:
            target = (cx + side * 0.9 * fw, chin + 1.25 * fh)
        p = np.array(target, np.float32)
        self.pos = p if self.pos is None else self.pos + 0.35 * (p - self.pos)   # sticks, with a little lag
        spr = rotate(self.spr, -5 - 5 * (1 - k), 0.9 + 0.1 * k)
        spr = spr.copy(); spr[..., 3:] *= k
        x = np.clip(self.pos[0], spr.shape[1] / 2 + 72 * W / 1080, W - spr.shape[1] / 2 - 72 * W / 1080)
        y = np.clip(self.pos[1], 250 * H / 1920, 1500 * H / 1920)
        fx.over(f, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2)
        return f


class Wipe:
    SWEEP = 0.9

    def __init__(self, a, W, H, fh_px, info):
        if not a.before:
            sys.exit("wipe needs --before FILE: the same take before the edit (e.g. the ungraded reframe).")
        bi = fx.probe(a.before)
        self.reader = fx.frames(a.before, {**info, "dur": bi["dur"]}, a.s, a.e + 0.1)
        labels = [x.strip() for x in (getattr(a, "words", None) or "Before,After").split(",")][:2] + ["After"]
        self.chip_b = fx.chip(labels[0], 0.42 * fh_px)
        self.chip_a = fx.chip(labels[1], 0.42 * fh_px)
        self.a, self.W, self.H = a, W, H
        # "line" (the attention style of the owner's liquid-glass reference, R18): the divider keeps moving, a glass
        # handle rides it, the labels sit at the top under an optional headline pill ("Same reel. Watch the line.")
        self.line = getattr(a, "mode", "sweep") == "line"
        if self.line:
            self.handle = self._handle(int(78 * W / 1080))
            self.head = fx.chip(a.text, 0.5 * fh_px) if getattr(a, "text", None) else None
        xs = np.arange(W, dtype=np.float32)
        self.xs = xs
        self.tint = fx.warm_cool(W, H)

    @staticmethod
    def _handle(d):
        """A clear Liquid Glass knob with two ink chevrons, no shadow: RGBA plus the knob's shape (fx.over puts glass
        under it)."""
        from PIL import Image, ImageDraw
        ss, pad = 3, d // 3
        D, P = d * ss, pad * ss
        im = Image.new("RGBA", (D + 2 * P, D + 2 * P), (0, 0, 0, 0))   # no drop shadow (owner, 2026-11-26)
        knob = Image.new("L", im.size, 0)
        ImageDraw.Draw(knob).ellipse((P, P, P + D, P + D), fill=255)
        g = ImageDraw.Draw(im)
        c, r, w = P + D / 2, D * 0.13, int(ss * 2.6)
        for sgn in (-1, 1):
            x = c + sgn * D * 0.13
            g.line([(x + sgn * -r * 0.0, c - r), (x + sgn * r * 0.8, c), (x, c + r)], fill=(32, 43, 56, 255), width=w, joint="curve")
        size = (im.width // ss, im.height // ss)
        im = im.resize(size, Image.LANCZOS)
        return np.dstack([np.asarray(im).astype(np.float32) / 255, np.asarray(knob.resize(size, Image.LANCZOS)).astype(np.float32) / 255])

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        try:
            _, _, bf = next(self.reader)
            before = bf.astype(np.float32) / 255
        except StopIteration:
            before = f
        k = fx.envelope(t, a.s, a.e)
        if k <= 0:
            return f
        if self.line:
            P = max(2.4, min(4.0, a.e - a.s))                            # one slow swing right, left and back
            bar = W * (0.5 + 0.3 * np.sin(2 * np.pi * (t - a.s) / P) * k)
            m = np.clip((self.xs - bar) / 2 + 0.5, 0, 1)[None, :, None]
            out = before * (1 - m) + f * m
            d = np.abs(self.xs - bar)
            glow = (np.exp(-(d / 2.2) ** 2) * 0.95 + np.exp(-(d / 40) ** 2) * 0.16)[None, :, None] * k
            out = out * (1 - glow) + self.tint * glow                   # the divider in the glass tint ramp
            hd = self.handle.copy(); hd[..., 3:] *= k
            fx.over(out, hd, bar - hd.shape[1] / 2, 0.52 * H - hd.shape[0] / 2)           # chest height: clear of the face and the lower overlays
            cb, ca = self.chip_b.copy(), self.chip_a.copy()
            cb[..., 3:] *= k; ca[..., 3:] *= k
            u = W / 1080
            fx.over(out, cb, 72 * u, 0.2 * H)
            fx.over(out, ca, W - 72 * u - ca.shape[1], 0.2 * H)
            if self.head is not None:
                hh = self.head.copy(); hh[..., 3:] *= k
                fx.over(out, hh, (W - hh.shape[1]) / 2, 0.135 * H - hh.shape[0] / 2)
            return out
        start = a.s + 0.35
        p = fx.ease_out(min(1, max(0, (t - start) / self.SWEEP))) if t >= start else 0.0
        bar = W * (1.04 - 1.08 * p)                                       # sweeps right → left
        m = np.clip((self.xs - bar) / 3 + 0.5, 0, 1)[None, :, None]       # 1 = after (right of the bar)
        out = before * (1 - m) + f * m
        if 0 < p < 1:
            d = np.abs(self.xs - bar)
            glow = (np.exp(-(d / 5) ** 2) * 0.9 + np.exp(-(d / 60) ** 2) * 0.35)[None, :, None]
            out = out * (1 - glow) + self.tint * glow
        y = 0.58 * H
        cb, ca = self.chip_b.copy(), self.chip_a.copy()
        cb[..., 3:] *= k * (1 - p)
        ca[..., 3:] *= k * min(1, p * 3)
        fx.over(out, cb, 72 * W / 1080, y)
        fx.over(out, ca, W - 72 * W / 1080 - ca.shape[1], y)
        return out


class Pullback:
    def __init__(self, a, W, H, fh_px, info):
        self.a, self.W, self.H = a, W, H
        # the picture inside the editor: the whole frame at one scale (52%), so it keeps its 9:16 shape all through the
        # zoom out and back in (owner, 2026-11-27: the old box was wider than 9:16 and stretched the speaker 25%)
        S = 0.52
        self.rect = (0.07 * W, 0.195 * H, 0.07 * W + S * W, 0.195 * H + S * H)
        self.chrome = self._chrome(a.video, info)

    def _chrome(self, video, info):
        from PIL import Image, ImageDraw, ImageFont
        W, H = self.W, self.H
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        base = (fx.WHITE * (1 - g) + fx.ICE * g)
        im = Image.fromarray((np.repeat(base, W, 1) * 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(im)
        f = lambda s, b=False: ImageFont.truetype(fx.find_font(), int(s * W / 1080))
        u = W / 1080
        TB = 0.135 * H                                                  # the title bar sits inside the Reels safe area (not under the app's header)
        d.rounded_rectangle((40 * u, TB, W - 40 * u, TB + 90 * u), int(26 * u), fill=(255, 255, 255, 235), outline=(32, 43, 56, 20))
        for i, c in enumerate(((211, 2, 4), (201, 213, 226), (201, 213, 226))):
            im = fx.grad_shape(im, "ellipse", (72 * u + i * 30 * u, TB + 36 * u, 90 * u + i * 30 * u, TB + 54 * u), c)
            d = ImageDraw.Draw(im)
        title = getattr(self.a, "text", None) or "Nutrition Hub · reel edit"   # --text: the line the step back is for
        d.text((W / 2, TB + 45 * u), title, font=f(44 if getattr(self.a, "text", None) else 30), fill=(32, 43, 56, 255), anchor="mm")
        x0, y0, x1, y1 = self.rect
        px0 = x1 + 34 * u
        d.rounded_rectangle((px0, y0, W - 40 * u, y0 + 520 * u), int(26 * u), fill=(255, 255, 255, 240), outline=(32, 43, 56, 20))
        items = [x.strip() for x in (getattr(self.a, "items", None) or "").split(",") if x.strip()]
        numbered = bool(items)                    # --items: the video's own list (e.g. its chapters), numbered 01, 02...
        if not numbered:
            items = ["Grade", "Captions", "B-roll", "Sound", "Export"]
        head = getattr(self.a, "list_title", None) or "CHECKLIST"
        d.text((px0 + 28 * u, y0 + 30 * u), head.upper(), font=f(22), fill=(196, 2, 5, 255))
        for i, item in enumerate(items[:6]):
            yy = y0 + (92 + i * 80) * u
            done = numbered or i < len(items) - 1
            im = fx.grad_shape(im, "ellipse", (px0 + 28 * u, yy, px0 + 62 * u, yy + 34 * u), (211, 2, 4) if done else (234, 240, 246))
            d = ImageDraw.Draw(im)
            if numbered:                          # a number, not a tick: a list, not a verdict
                d.text((px0 + 45 * u, yy + 17 * u), str(i + 1), font=f(19), fill=(255, 255, 255, 255), anchor="mm")
            elif done:
                d.line((px0 + 37 * u, yy + 17 * u, px0 + 44 * u, yy + 25 * u, px0 + 55 * u, yy + 10 * u), fill=(255, 255, 255, 255), width=int(4 * u))
            fs = 28
            while fs > 18 and d.textlength(item, font=f(fs)) > (W - 40 * u) - (px0 + 80 * u) - 20 * u:
                fs -= 1                           # a long name still fits the card
            d.text((px0 + 80 * u, yy + 17 * u), item, font=f(fs), fill=(32, 43, 56, 255) if done else (89, 104, 121, 255), anchor="lm")
        ty0, ty1 = y1 + 0.02 * H, 0.93 * H      # the timeline sits under the picture
        d.rounded_rectangle((40 * u, ty0, W - 40 * u, ty1), int(26 * u), fill=(255, 255, 255, 240), outline=(32, 43, 56, 20))
        lanes = [(ty0 + 40 * u, [(0.0, 0.22, (234, 240, 246)), (0.24, 0.52, (201, 213, 226)), (0.54, 0.80, (234, 240, 246)), (0.82, 1.0, (201, 213, 226))]),
                 (ty0 + 110 * u, [(0.10, 0.30, (211, 2, 4)), (0.58, 0.74, (211, 2, 4))])]
        lx0, lx1 = 72 * u, W - 72 * u
        for y, clips in lanes:
            for a_, b_, c in clips:
                im = fx.grad_shape(im, "rounded_rectangle", (lx0 + (lx1 - lx0) * a_, y, lx0 + (lx1 - lx0) * b_ - 6 * u, y + 52 * u), c, radius=int(10 * u))
                d = ImageDraw.Draw(im)
        # the real audio waveform of the take
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
        aud = np.frombuffer(raw, np.float32)
        wy = ty0 + 210 * u
        if len(aud):
            n = int((lx1 - lx0) / (6 * u))
            chunks = np.array_split(np.abs(aud), n)
            lev = np.array([c.max() if len(c) else 0 for c in chunks])
            lev = lev / max(lev.max(), 1e-6)
            for i, v in enumerate(lev):
                x = lx0 + i * 6 * u
                hh = max(2 * u, v * 44 * u)
                d.rounded_rectangle((x, wy - hh, x + 3.5 * u, wy + hh), int(2 * u), fill=(89, 104, 121, 200))
        self.lane_x = (lx0, lx1, ty0 + 20 * u, ty1 - 20 * u)
        return np.asarray(im).astype(np.float32) / 255

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        k = fx.envelope(t, a.s, a.e)
        if k <= 0:
            return f
        tx0, ty0, tx1, ty1 = self.rect
        x0, y0 = tx0 * k, ty0 * k
        x1, y1 = W + (tx1 - W) * k, H + (ty1 - H) * k
        ch = self.chrome
        out = f * (1 - k) + ch[..., :3] * k if k < 1 else ch[..., :3].copy()
        lx0, lx1, ly0, ly1 = self.lane_x                                 # red playhead moving along the timeline
        ph = lx0 + (lx1 - lx0) * min(1, max(0, (t - a.s) / max(a.e - a.s, 0.1)))
        out[int(ly0):int(ly1), int(ph):int(ph + 3 * W / 1080)] = out[int(ly0):int(ly1), int(ph):int(ph + 3 * W / 1080)] * (1 - k) + fx.ORANGE * k
        w, h = int(x1 - x0), int(y1 - y0)
        if w > 4 and h > 4:
            small = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
            rad = 28 * W / 1080 * k
            m = fx.rounded_mask(w, h, 0, 0, w - 1, h - 1, rad)[..., None]
            plate = fx.rounded_mask(W, H, x0 - 6 * k, y0 - 6 * k, x1 + 6 * k, y1 + 6 * k, rad + 6 * k)[..., None]
            out = out * (1 - plate) + fx.WHITE * plate
            region = out[int(y0):int(y0) + h, int(x0):int(x0) + w]
            hh, ww = region.shape[:2]
            out[int(y0):int(y0) + hh, int(x0):int(x0) + ww] = region * (1 - m[:hh, :ww]) + small[:hh, :ww] * m[:hh, :ww]
        return out


class Scatter:
    def __init__(self, a, W, H, fh_px):
        words = [w.strip() for w in (a.words or "").split(",") if w.strip()]
        if len(words) != 2 or any(len(w) > 16 for w in words):        # a word or a short phrase each (owner, 2026-12-03: "protein intake, ghatt howa..")
            sys.exit("scatter needs --words with two short words or phrases (16 letters at most): the first goes behind the head, the second in front, e.g. --words \"Label,first\"")
        rng = np.random.default_rng(7)
        self.a, self.W, self.H = a, W, H
        self.layers = []
        for li, (word, px, color) in enumerate(((words[0], 1.45 * fh_px, fx.WHITE), (words[1], 1.2 * fh_px, fx.ORANGE))):
            from PIL import ImageFont
            font = ImageFont.truetype(str(BEBAS), int(px))
            while px > 40 and sum(font.getlength(ch) * 1.04 for ch in word.upper()) > 0.9 * W:   # a close shot: never wider than the frame
                px *= 0.94; font = ImageFont.truetype(str(BEBAS), int(px))
            letters = [text_sprite(ch, px, color, BEBAS, shadow=0.3) for ch in word.upper()]
            widths = [font.getlength(ch) * 1.04 for ch in word.upper()]      # the font's own advance, slightly open
            self.layers.append({"letters": letters, "widths": widths, "px": px,
                                "scatter": [(rng.uniform(-0.5, 0.5) * W, rng.uniform(-0.25, 0.25) * H, rng.uniform(0.4, 1.9), rng.uniform(-35, 35))
                                            for _ in letters], "behind": li == 0})

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        OUT = 0.3
        pout = fx.ease_in((t - (a.e - OUT)) / OUT) if t > a.e - OUT else 0.0
        # the first word lands 0.6 s in (start the effect 0.6 s before it is said); the second on --word-at if given
        lands = [a.s + 0.6, a.word_at if getattr(a, "word_at", None) is not None else a.s + 0.6]
        fh = face["fh"] * H
        cx = face["cx"] * W
        # first word BEHIND the top of the head (the head hides only the foot of the middle letters, so it still
        # reads), second word in front on the upper chest; both inside the Reels safe area (13.5%-77% of the height)
        cap = [0.72 * L["px"] for L in self.layers]
        y0 = max(face["top"] * H - 0.68 * fh, 0.135 * H + cap[0] / 2)
        y1 = min(face["chin"] * H + 0.75 * fh, 0.77 * H - cap[1] / 2)
        centres = [(cx, y0), (cx, y1)]
        back = f.copy()
        out_front = []
        for layer, (lx, ly), land in zip(self.layers, centres, lands):
            dur_in = 0.6 if land == lands[0] else 0.45
            pin = fx.ease_out((t - (land - dur_in)) / dur_in) if t > land - dur_in else 0.0
            spread = (1 - pin) + pout
            total = sum(layer["widths"])
            lx = min(max(lx, total / 2 + 0.05 * W), W - total / 2 - 0.05 * W)     # never off the side of the frame
            x = lx - total / 2
            for spr, w, (dx, dy, depth, rot) in zip(layer["letters"], layer["widths"], layer["scatter"]):
                sc = 1 + (depth - 1) * spread
                s = rotate(spr, rot * spread, max(0.2, sc))
                s = blur(s, 10 * abs(depth - 1) * spread)
                s = s.copy(); s[..., 3:] *= min(1.0, pin * 1.5) * (1 - pout)
                px, py = x + w / 2 + dx * spread, ly + dy * spread
                x = x + w
                tgt = back if layer["behind"] else None
                if tgt is not None:
                    fx.over(back, s, px - s.shape[1] / 2, py - s.shape[0] / 2)
                else:
                    out_front.append((s, px, py))
        m = matte[..., None]
        out = f * m + back * (1 - m)                                      # the first word sits behind the speaker
        for s, px, py in out_front:
            fx.over(out, s, px - s.shape[1] / 2, py - s.shape[0] / 2)
        return out


class BgSwap:
    def __init__(self, a, W, H, fh_px, info):
        self.a, self.W, self.H = a, W, H
        self.kind = "stage" if a.bg in (None, "stage") else a.bg if a.bg in ("blur", "ink") else "file"
        self.img = self.reader = None
        if self.kind == "file":
            p = Path(a.bg)
            if not p.is_file():
                sys.exit(f"Background not found: {a.bg}")
            if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                im = cv2.cvtColor(cv2.imread(str(p), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
                self.img = self._cover(im.astype(np.float32) / 255)
            else:
                bi = fx.probe(p)
                self.reader = fx.frames(p, {**bi, "w": W, "h": H, "rate": info["rate"], "fps": info["fps"]}, 0, bi["dur"])
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        self.stage = np.repeat(fx.WHITE * (1 - g) + fx.ICE * g, W, 1)
        if self.kind == "ink":                    # the ink studio (owner's pick, 2026-12-10), as person_cutout.py --bg ink
            import person_cutout
            self.stage = person_cutout.ink_studio(W, H) / 255

    def _cover(self, im):
        h, w = im.shape[:2]
        s = max(self.W / w, self.H / h)
        im = cv2.resize(im, (int(w * s + 1), int(h * s + 1)), interpolation=cv2.INTER_AREA)
        y, x = (im.shape[0] - self.H) // 2, (im.shape[1] - self.W) // 2
        return im[y:y + self.H, x:x + self.W]

    def __call__(self, f, matte, face, t, **_):
        a = self.a
        k = fx.envelope(t, a.s, a.e)
        if k <= 0:
            return f
        if self.kind in ("stage", "ink"):
            bg = self.stage
        elif self.kind == "blur":
            small = cv2.resize(f, (self.W // 8, self.H // 8), interpolation=cv2.INTER_AREA)
            bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 5), (self.W, self.H)) * 0.55 + 0.45 * fx.ICE
        elif self.img is not None:
            bg = self.img
        else:
            try:
                _, _, b = next(self.reader)
                self.last = b.astype(np.float32) / 255
            except StopIteration:
                pass
            bg = getattr(self, "last", self.stage)
        m = matte[..., None]
        swapped = f * m + bg * (1 - m)
        return f * (1 - k) + swapped * k


class Radio:
    """Radio Hook (owner, 2026-12-06: "ALSO USE EFFECTS FOR HOOK TO MATCH THE VOICE EFFECT"): the picture's match for
    voicefx.py --radio. While the hook's set-up line plays through a small speaker, the picture is narrowed and muted
    too: ink bars top and bottom (--bars, 9% of the height each), 25% colour, softer contrast with lifted blacks, a
    vignette and a fine moving grain. On the punch (--word-at, the time the voice opens) the bars slide away and the
    colour and contrast come back over 0.24 s, with the drum and the score's punch. No flash, no zoom, no glitch (§5):
    the frame only opens. Captions are drawn after the effects, so they stay full colour over it."""
    OPEN = 0.24
    INK = np.array([11, 17, 24], np.float32) / 255           # the bottom band's tone (§4 E)

    def __init__(self, a, W, H, fh_px):
        self.a, self.W, self.H = a, W, H
        self.open_at = a.word_at if a.word_at is not None else a.e - 0.5
        self.bar = H * float(getattr(a, "bars", None) or 0.09)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - 0.42 * H) / (0.55 * H)) ** 2)
        self.vig = (1 - 0.38 * np.clip(r - 0.45, 0, None) ** 1.4)[..., None]
        self.rng = np.random.default_rng(5)

    def __call__(self, f, matte, face, t, **_):
        u = min(max((t - self.open_at) / self.OPEN, 0.0), 1.0)
        k = 1 - (1 - (1 - u) ** 3)                           # 1 = the small-speaker look, 0 = open (ease out)
        if k <= 0:
            return f
        g = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
        look = g + (f - g) * 0.25
        look = (0.5 + (look - 0.5) * 0.86) * 0.93 + 0.045
        look = look * self.vig
        n = self.rng.standard_normal((self.H // 3 + 1, self.W // 3 + 1)).astype(np.float32)
        look = look + np.repeat(np.repeat(n, 3, 0), 3, 1)[:self.H, :self.W, None] * 0.022
        out = f * (1 - k) + look * k
        b = int(round(self.bar * k))
        if b > 0:
            out[:b] = self.INK; out[self.H - b:] = self.INK
        return out


class PhotoFrames:
    """Photo Frames (R25's opening and R26's film strip, deep research 2026-12-10): real photos framed behind the speaker.
    --layout grid (R25 0.0-1.5 s): up to 6 photos in white frames around and above the head; each pops as a white card,
    then its photo shows two frames later, 0.07 s apart; the head stays in front through the matte.
    --layout strip (R26 11.0-12.7 s): an ink film strip with sprocket holes at shoulder height, the photos in black and
    white, sliding in from the left in 0.2 s and drifting slowly; the speaker stays in front.
    --images a.jpg,b.jpg,... (the owner's own photos: the store, products, events; never other people's work)."""
    def __init__(self, a, W, H, fh_px):
        from PIL import Image, ImageOps
        paths = [x.strip() for x in (a.images or "").split(",") if x.strip()]
        if not paths:
            sys.exit("frames needs --images a.jpg,b.jpg,... (2-6 of the owner's own photos)")
        self.a, self.W, self.H, self.fh = a, W, H, fh_px
        self.layout = getattr(a, "layout", None) or "grid"
        self.cards = []
        if self.layout == "grid":
            fw = int(0.23 * W); fhh = int(fw * 4 / 3); bd = max(4, int(0.012 * W))
            for pth in paths[:6]:
                im = ImageOps.fit(Image.open(pth).convert("RGB"), (fw - 2 * bd, fhh - 2 * bd), Image.LANCZOS)
                card = np.ones((fhh, fw, 4), np.float32)
                card[bd:fhh - bd, bd:fw - bd, :3] = np.asarray(im, np.float32) / 255
                self.cards.append(card)
        else:
            sh = int(0.15 * H); cw = int(sh * 0.82 * 4 / 3); hole = max(4, int(sh * 0.07))
            tiles = []
            for pth in paths:
                im = ImageOps.fit(ImageOps.grayscale(Image.open(pth)).convert("RGB"), (cw - 2 * hole, int(sh * 0.68)), Image.LANCZOS)
                tiles.append(np.asarray(im, np.float32) / 255)
            reps = int(np.ceil(2.4 * W / cw / len(tiles))) + 1
            strip = np.zeros((sh, cw * len(tiles) * reps, 4), np.float32)
            strip[..., :3] = np.array([0.043, 0.067, 0.094], np.float32)   # brand ink
            strip[..., 3] = 1
            for j in range(len(tiles) * reps):
                y0 = (sh - tiles[0].shape[0]) // 2; x0 = j * cw + hole
                strip[y0:y0 + tiles[0].shape[0], x0:x0 + tiles[0].shape[1], :3] = tiles[j % len(tiles)]
            for x in range(hole, strip.shape[1], int(hole * 2.6)):       # sprocket holes, porcelain
                for y in (int(hole * 0.6), sh - int(hole * 1.6)):
                    strip[y:y + hole, x:x + int(hole * 1.3), :3] = 0.98
            self.strip = strip

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        out_k = 1 - fx.ease_in(min(1.0, max(0.0, (t - (a.e - 0.25)) / 0.25)))
        canvas = np.zeros((H, W, 4), np.float32)
        if self.layout == "grid":
            fhh, fw = self.cards[0].shape[:2]
            slots = [(0.20, 0.205), (0.50, 0.175), (0.80, 0.205), (0.18, 0.44), (0.82, 0.44), (0.50, 0.40)]
            for i, card in enumerate(self.cards):
                t0 = a.s + 0.07 * i
                q = fx.ease_out(min(1.0, max(0.0, (t - t0) / 0.18)))
                if q <= 0:
                    continue
                c = card.copy()
                ph = min(1.0, max(0.0, (t - t0 - 0.06) / 0.08))           # R25: a white card first, the photo two frames later
                c[..., :3] = c[..., :3] * ph + (1 - ph)
                sc = 0.86 + 0.14 * q
                c = cv2.resize(c, (max(1, int(fw * sc)), max(1, int(fhh * sc))), interpolation=cv2.INTER_AREA)
                cx, cy = slots[i][0] * W, max(0.10 * H + fhh / 2, slots[i][1] * H)
                x0, y0 = int(cx - c.shape[1] / 2), int(cy - c.shape[0] / 2)
                xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + c.shape[1]), min(H, y0 + c.shape[0])
                if xb > xa and yb > ya:
                    reg = c[ya - y0:yb - y0, xa - x0:xb - x0].copy(); reg[..., 3] *= q
                    al = reg[..., 3:4]
                    canvas[ya:yb, xa:xb, :3] = canvas[ya:yb, xa:xb, :3] * (1 - al) + reg[..., :3] * al
                    canvas[ya:yb, xa:xb, 3:4] = np.maximum(canvas[ya:yb, xa:xb, 3:4], al)
        else:
            sh = self.strip.shape[0]
            q = fx.ease_out(min(1.0, max(0.0, (t - a.s) / 0.2)))
            off = int((1 - q) * W + 0.04 * W * (t - a.s))              # slides in from the left, then drifts
            # R26 12.0 s: the strip runs at chin level, the head in front and the strip showing either side of the neck
            y0 = int(max(0.12 * H, min(0.72 * H - sh, face["chin"] * H - 0.15 * self.fh - sh / 2)))
            seg = self.strip[:, off % (self.strip.shape[1] - W): off % (self.strip.shape[1] - W) + W] if q >= 1 else None
            if seg is None:
                lead = int(q * W)
                seg = np.zeros((sh, W, 4), np.float32)
                seg[:, W - lead:] = self.strip[:, :lead] if lead > 0 else seg[:, W - lead:]
            canvas[y0:y0 + sh] = seg
        al = canvas[..., 3:4] * out_k
        out = f * (1 - al) + canvas[..., :3] * al
        m = matte[..., None]
        return out * (1 - m) + f * m                                    # the speaker in front of the frames


EFFECTS = {"sticky": Sticky, "wipe": Wipe, "pullback": Pullback, "scatter": Scatter, "bgswap": BgSwap}
EFFECTS["radio"] = Radio
EFFECTS["frames"] = PhotoFrames
NEEDS_INFO = {"wipe", "pullback", "bgswap"}
