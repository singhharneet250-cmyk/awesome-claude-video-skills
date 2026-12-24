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
import subprocess
import sys
from pathlib import Path

import numpy as np
import cv2

HERE = Path(__file__).resolve().parent
SK = HERE.parent
import fx  # noqa: E402  (shared io, easing, colours, sprites)

BEBAS = SK / "assets" / "fonts" / "NHDisplay-Bold.otf"      # the house face (owner, 2026-12-24: one font everywhere)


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
    from PIL import Image, ImageDraw, ImageFont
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
        # Logo Red sinks into dark clothes (3:1 on a black hoodie): the front word takes the light red there (2026-12-24)
        chest = fx.room_lum(a.video, a.s, a.e, (0.6, 0.8, 0.3, 0.7))
        front_red = np.array([0xFC, 0x47, 0x2D], np.float32) / 255 if chest is not None and chest < 0.3 else fx.ORANGE
        for li, (word, px, color) in enumerate(((words[0], 1.45 * fh_px, fx.INK if getattr(a, "pale", False) else fx.WHITE), (words[1], 1.2 * fh_px, front_red))):
            from PIL import ImageFont
            font = ImageFont.truetype(str(BEBAS), int(px))
            while px > 40 and sum(font.getlength(ch) * 1.0 for ch in word.upper()) > 0.9 * W:   # a close shot: never wider than the frame
                px *= 0.94; font = ImageFont.truetype(str(BEBAS), int(px))
            letters = [text_sprite(ch, px, color, BEBAS, shadow=0.3) for ch in word.upper()]
            widths = [font.getlength(ch) * 1.0 for ch in word.upper()]      # the font's own advance, slightly open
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



class Outline:
    """Sticker Outline (R27 "Sticker Outline", 2026-12-10): a thick porcelain outline round the speaker, like a die-cut
    sticker, on the real background. It springs out from the body in 0.22 s (a pop), holds, and pulls back in at the end.
    No shadow and no glow (decision 3). --color white (default) or red (Logo Red) or sky."""
    COLORS = {"white": (1.0, 1.0, 1.0), "red": (211 / 255, 2 / 255, 4 / 255), "sky": (90 / 255, 180 / 255, 231 / 255)}

    def __init__(self, a, W, H, fh_px):
        self.a, self.W, self.H = a, W, H
        self.r = max(4, int(0.013 * W))                         # R27: about 1.3 % of the frame width
        self.col = np.array(self.COLORS.get(getattr(a, "color", "white"), (1.0, 1.0, 1.0)), np.float32)

    def __call__(self, f, matte, face, t, **_):
        a = self.a
        if not a.s <= t <= a.e:
            return f
        x = t - a.s
        grow = 1 - (1 + 14 * x) * np.exp(-14 * x)               # a spring: out past full, then settles
        grow *= 1 - fx.ease_in(min(1.0, max(0.0, (t - (a.e - 0.2)) / 0.2)))
        r = int(round(self.r * min(1.12, grow * 1.06)))
        if r < 1:
            return f
        m = (matte > 0.5).astype(np.uint8)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        d = cv2.GaussianBlur(cv2.dilate(m, k).astype(np.float32), (3, 3), 0)
        ring = np.clip(d - matte, 0, 1)[..., None]
        return f * (1 - ring) + self.col * ring


class TextBody:
    """Text Inside Body (R27 "Text Inside Body", 2026-12-10): for a beat the speaker's outline fills with the spoken words,
    rows of Anton capitals and Instrument Serif italics on brand ink, the key word (--word) in Logo Red, the rows drifting
    left and right; the real background stays. --text "the line, a few words" (the words that are said then; captions stay
    off while it runs). Keep it to 1-2 s on a hook or a key line: the face is hidden while it runs."""
    def __init__(self, a, W, H, fh_px):
        from PIL import Image, ImageDraw, ImageFont
        if not a.text:
            sys.exit('textbody needs --text "the spoken words" (and optionally --word KEY for the red word).')
        self.a, self.W, self.H = a, W, H
        fonts = Path(__file__).resolve().parent.parent / "assets" / "fonts"
        words = [w for w in a.text.replace(",", " ").split() if w]
        key = (a.word or "").strip().upper()
        rh = int(0.046 * H)
        self.rows = []
        for i in range(int(H / rh) + 2):
            serif = i % 2 == 1
            fnt = ImageFont.truetype(str(fonts / ("NHDisplay-Medium.otf" if serif else "NHDisplay-Bold.otf")), int(rh * (0.86 if serif else 0.86)))
            seq = (words[i % len(words):] + words[:i % len(words)]) * 12
            img = Image.new("RGBA", (3 * W, rh), (0, 0, 0, 0)); d = ImageDraw.Draw(img); x = 0
            for w in seq:
                txt = (w.lower() if serif else w.upper())
                red = key and w.upper().strip(".,!?") == key
                col = (252, 43, 22, 255) if red else ((214, 227, 242, 255) if serif else (255, 255, 255, 255))
                d.text((x, -int(rh * (0.02 if serif else 0.06))), txt, font=fnt, fill=col)
                x += int(d.textlength(txt + "  ·  ", font=fnt))
                if x > 3 * W:
                    break
            self.rows.append(np.asarray(img, np.float32) / 255)
        self.rh = rh
        self.ink = np.array([17, 22, 30], np.float32) / 255

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        k = fx.envelope(t, a.s, a.e)
        if k <= 0:
            return f
        tex = np.zeros((H, W, 4), np.float32)
        for i, row in enumerate(self.rows):
            y0 = i * self.rh - self.rh // 3
            if y0 >= H:
                break
            v = (0.05 if i % 2 == 0 else -0.05) * W                   # rows drift, alternate directions
            off = int((W + v * (t - a.s)) % W)
            seg = row[:, off:off + W]
            ya, yb = max(0, y0), min(H, y0 + self.rh)
            tex[ya:yb] = seg[ya - y0:yb - y0]
        al = tex[..., 3:4]
        inside = self.ink * (1 - al) + tex[..., :3] * al
        m = np.clip(matte, 0, 1)[..., None] * k
        return f * (1 - m) + inside * m

EFFECTS = {"sticky": Sticky, "wipe": Wipe, "pullback": Pullback, "scatter": Scatter, "bgswap": BgSwap}
EFFECTS["radio"] = Radio
EFFECTS["frames"] = PhotoFrames
EFFECTS["outline"] = Outline
EFFECTS["textbody"] = TextBody
NEEDS_INFO = {"wipe", "pullback", "bgswap"}


# ---------------------------------------------------------------- R28 + R29 style, made ours (2026-12-10)
# Two agency reels (R28 "We Shoot Vision", R29) measured at 10 fps and rebuilt in the house look: Logo Red ramps in place
# of their electric blue, Anton / Montserrat / Inter, bare small text, no drop shadows, no other brands' logos or UI.
# Options per video only (decision 24): offer one or two in a plan as Upgrade (recommended), use one on the owner's pick.
LR = ((0.0, (252, 43, 22)), (0.55, (211, 2, 4)), (1.0, (148, 1, 2)))         # Logo Red ramp, top to bottom (decision 4)
INK_RED = ((0.0, (24, 31, 41)), (0.55, (52, 22, 28)), (1.0, (148, 1, 2)))      # ink to deep red: R29's navy-to-blue "5", ours
PORCELAIN = np.array([251, 251, 250], np.float32) / 255
FONTS = SK / "assets" / "fonts"


def _ramp(t, t0, dur):
    return min(1.0, max(0.0, (t - t0) / dur)) if dur > 0 else float(t >= t0)


def _vgrad(H, W, stops, y0=0, y1=None):
    """H x W x 3 float image of a vertical gradient (brand stops), y0..y1 mapped to 0..1."""
    y1 = H if y1 is None else y1
    ys = np.clip((np.arange(H, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)
    pos = np.array([p for p, _ in stops], np.float32)
    col = np.stack([np.interp(ys, pos, [c[k] / 255 for _, c in stops]) for k in range(3)], -1).astype(np.float32)
    return np.broadcast_to(col[:, None, :], (H, W, 3))


def _mont(px, weight=900):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONTS / "NHDisplay-Bold.otf"), int(px))      # the house face (2026-12-24)


def _word_sprite(text, px, font, stops, shadow=0.0):
    """RGBA float sprite of a word in a vertical brand gradient, with an optional soft ink shadow (caption legibility,
    §6; none on graphics, decision 3)."""
    from PIL import Image, ImageDraw, ImageFilter
    l, t, r, b = font.getbbox(text)
    pad = int(px * 0.3)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + px * 0.03), text, font=font, fill=(20, 27, 36, int(255 * shadow)))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(px * 0.05)))
    im = fx.text_grad(im, (pad - l, pad - t), text, font, anchor="la", stops=stops)
    return np.asarray(im).astype(np.float32) / 255


SMALL_LIGHT = 0.6       # median luminance above which small text (a unit, a source) goes ink, as captions do (§6)


def _fill(a):
    """The big type's opacity: 1 under glass (the glass has its own), else fx.type_opacity (0.7 by default)."""
    return 1.0 if getattr(a, "glass", None) else fx.type_opacity(a)


def _paste(canvas, spr, cx, cy, scale=1.0, alpha=1.0, blur=0.0, glass=None):
    """Composite an RGBA sprite centred at (cx, cy) onto a float RGB frame, scaled and blurred. glass "clear" or "red":
    the sprite's shape is made of Liquid Glass instead (Glass Type, fx.glass_layer)."""
    if alpha <= 0 or scale <= 0.01:
        return canvas
    h, w = spr.shape[:2]
    s = spr if abs(scale - 1) < 1e-3 else cv2.resize(spr, (max(1, int(w * scale)), max(1, int(h * scale))), interpolation=cv2.INTER_LINEAR)
    if blur > 0.6:
        s = cv2.GaussianBlur(s, (0, 0), blur)
    if glass:
        fx.glass_layer(canvas, s[..., 3] * alpha, glass, cx - s.shape[1] / 2, cy - s.shape[0] / 2)
        return canvas
    if alpha < 1:
        s = s.copy(); s[..., 3] *= alpha
    fx.over(canvas, s, cx - s.shape[1] / 2, cy - s.shape[0] / 2)
    return canvas


class ColorPop:
    """Colour Pop (R28 "SIP" and "congratulations" beats, 2026-12-10): the room turns black and white while the speaker
    stays in full colour, in 0.15 s on a cut-like snap, and back in 0.2 s at the end. Pairs with a word behind the head
    (run behind after it). --tone bw (default) | highkey (R28's washed-out light room, for icons or words over it).
    Needs a matte."""
    def __init__(self, a, W, H, fh_px):
        self.a = a
        self.tone = getattr(a, "tone", None) or "bw"
        self.lum = np.array([0.2126, 0.7152, 0.0722], np.float32)

    def __call__(self, f, matte, face, t, **_):
        a = self.a
        k = fx.ease_out(_ramp(t, a.s, 0.15)) * (1 - fx.ease_in(_ramp(t, a.e - 0.2, 0.2)))
        if k <= 0:
            return f
        g = (f @ self.lum)[..., None]
        if self.tone == "highkey":
            room = 1 - (1 - (0.6 * g + 0.4 * f)) * 0.32            # lifted and pale: R28's faded room
        else:
            room = np.repeat(np.clip((g - 0.5) * 1.12 + 0.5, 0, 1), 3, -1)
        room = f * (1 - k) + room * k
        m = np.clip((matte - 0.25) / 0.6, 0, 1)[..., None]   # a tighter edge: the old wall's colour stays out of the rim
        return room * (1 - m) + f * m


class Spotlight:
    """Spotlight Beam (R29 "Choose US", 2026-12-10): the room dims toward ink and a beam drops from the top behind the
    speaker in 0.33 s at an even speed; --word lands huge behind the head inside it, 0.35 s in. Colours from --scheme
    (default: a white beam and word at 70 %; house: a Logo Red beam). Use once, on a choice
    or a call to pick something ("Choose real food"). Needs a matte."""
    def __init__(self, a, W, H, fh_px):
        self.a, self.W, self.H = a, W, H
        self.grad = np.ascontiguousarray(_vgrad(H, W, fx.type_grad(a, "beam")))
        self.cx = None
        self.cache = {}

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        k = fx.ease_out(_ramp(t, a.s, 0.25)) * (1 - fx.ease_in(_ramp(t, a.e - 0.3, 0.3)))
        if k <= 0:
            return f
        cx = face["cx"] * W
        self.cx = cx if self.cx is None else self.cx + 0.12 * (cx - self.cx)
        room = f * (1 - 0.72 * k) + fx.INK * (0.22 * k)
        drop = _ramp(t, a.s + 0.05, 0.33)                       # R29: an even drop over 0.33 s (frame by frame, 2026-12-10)
        if drop > 0:
            yb = -0.02 * H + drop * 1.04 * H
            tw, bw = 0.17 * W, 0.98 * W
            wb = tw + (bw - tw) * min(1.0, (yb + 0.02 * H) / H)
            pts = np.array([[self.cx - tw / 2, -0.02 * H], [self.cx + tw / 2, -0.02 * H],
                            [self.cx + wb / 2, yb], [self.cx - wb / 2, yb]], np.int32)
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [pts], 255, lineType=cv2.LINE_AA)
            beam = cv2.GaussianBlur(m, (0, 0), 1.2 * W / 1080).astype(np.float32)[..., None] / 255 * k
            if getattr(a, "glass", None):                    # a beam of glass (owner, 2026-12-10)
                fx.glass_layer(room, beam[..., 0], a.glass, tint=_vgrad(H, W, LR))   # red glass stays Logo Red
            else:                                            # the brand ramp, a little see-through (was 0.9)
                beam = beam * fx.type_opacity(a)
                room = room * (1 - beam) + self.grad * beam
        if a.word:
            if "w" not in self.cache:
                layer, alpha = fx.escape_word(a.word, face, W, H, 0.62 * H, fx.type_grad(a, "word"), 0.92, getattr(a, "font", None),
                                               over=getattr(a, "frame", None) == "down")   # Frame Down: over the head
                ys, xs = np.nonzero(alpha > 0.002)
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                self.cache["w"] = (np.dstack([layer[y0:y1, x0:x1], alpha[y0:y1, x0:x1]]).astype(np.float32), (x0 + x1) / 2, (y0 + y1) / 2)
            spr, wx, wy = self.cache["w"]
            p = fx.ease_out(_ramp(t, a.s + 0.35, 0.28))
            if p > 0:
                _paste(room, spr, wx, wy, 1.3 - 0.3 * p, min(1.0, p * 2) * k * _fill(a), 12 * (1 - p) * W / 1080,
                       getattr(a, "glass", None))
        mm = matte[..., None]
        return room * (1 - mm) + f * mm


class Ribbon:
    """Ribbon Behind (R29's brand ribbon, R28's diagonal band; 2026-12-10): a thick ribbon (a light red from the logo's H by default, --red) grows along a curve
    behind the speaker in 0.35 s, holds, and its tail leaves in the last 0.3 s. --shape ribbon (an S curve, with the
    porcelain Sticker Outline round the speaker, as R29) | band (one straight diagonal band from the top right, as R28,
    no outline). The logo is never put on it (decision 1). Needs a matte."""
    PATHS = {"ribbon": [(-0.15, 0.52), (0.30, 0.02), (0.62, 0.62), (1.18, 0.06)],      # behind the head: seen on both sides
             "band": [(1.22, -0.06), (0.47, 0.42), (0.47, 0.42), (-0.28, 0.90)]}

    def __init__(self, a, W, H, fh_px):
        self.a, self.W, self.H = a, W, H
        self.shape = getattr(a, "shape", None) or "ribbon"
        p = np.array(self.PATHS[self.shape], np.float32) * [W, H]
        u = np.linspace(0, 1, 240, dtype=np.float32)[:, None]
        self.pts = ((1 - u) ** 3 * p[0] + 3 * (1 - u) ** 2 * u * p[1] + 3 * (1 - u) * u ** 2 * p[2] + u ** 3 * p[3]).astype(np.int32)
        self.th = int((0.15 if self.shape == "ribbon" else 0.24) * W)
        self.grad = np.ascontiguousarray(_vgrad(H, W, fx.type_grad(a, "ribbon")))
        self.outline = Outline(a, W, H, fh_px) if self.shape == "ribbon" else None

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        n = len(self.pts)
        head = fx.ease_out(_ramp(t, a.s + 0.08, 0.35))
        tail = fx.ease_in(_ramp(t, a.e - 0.3, 0.3))
        i0, i1 = int(tail * (n - 1)), max(2, int(head * n))
        out = f
        if i1 - i0 >= 2:
            m = np.zeros((H, W), np.uint8)
            cv2.polylines(m, [self.pts[i0:i1]], False, 255, thickness=self.th, lineType=cv2.LINE_AA)
            al = m.astype(np.float32)[..., None] / 255
            if getattr(a, "glass", None):                    # a ribbon of glass (owner, 2026-12-10)
                out = f.copy()
                fx.glass_layer(out, al[..., 0], a.glass, tint=_vgrad(H, W, LR))     # red glass stays Logo Red
            else:                                            # the brand ramp, a little see-through (was 0.96)
                al = al * fx.type_opacity(a)
                out = f * (1 - al) + self.grad * al
            mm = matte[..., None]
            out = out * (1 - mm) + f * mm
        return self.outline(out, matte, face, t) if self.outline else out


class Silhouette:
    """Silhouette Flash (R29, 24.7 s, 2026-12-10): the speaker's outline fills solid porcelain for one frame, half for
    the next (R29: one white frame, one blended, 0.08 s), then the edit cuts on. It sits at the end of --at (or at --word-at), so put the end on a cut. A flash, so an option only on the
    owner's pick and once a reel at most (decision 14 keeps flashes off by default). Needs a matte."""
    def __init__(self, a, W, H, fh_px):
        self.a = a
        self.t0 = a.word_at if a.word_at is not None else a.e - 0.07

    def __call__(self, f, matte, face, t, **_):
        if not self.t0 - 1e-3 <= t < self.t0 + 0.066:           # two frames at 30 fps
            return f
        k = 1.0 if t < self.t0 + 0.03 else 0.5
        m = matte[..., None] * k
        return f * (1 - m) + PORCELAIN * m


class Dust:
    """Dust Out (R29 "YOUR BRAND", 2026-12-10): a word above the speaker's head (Anton, in the --scheme word ramp, the caption shadow)
    pops in, holds, then crumbles left to right into Logo Red dust that drifts up and right and fades (about 1.4 s).
    --word "JUNK FOOD" (two words at most); --word-at when it starts to crumble (default: 40 % into --at). For a word
    being let go of: a myth, a habit, an excuse."""
    def __init__(self, a, W, H, fh_px):
        from PIL import ImageFont
        if not a.word:
            sys.exit('dust needs --word "WORD" (one or two short words).')
        self.a, self.W, self.H = a, W, H
        px = 0.098 * H                                          # cap about 0.085H: R29 "WE SOLVE!" 0.105H, "DON'T" 0.096H
        font = ImageFont.truetype(str(FONTS / "NHDisplay-Bold.otf"), int(px))
        spr = _word_sprite(a.word.upper(), px, font, fx.type_grad(a, "word"), shadow=0.38)
        if spr.shape[1] > 0.88 * W:
            sc = 0.88 * W / spr.shape[1]
            spr = cv2.resize(spr, (int(spr.shape[1] * sc), int(spr.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        self.spr = spr
        self.td = a.word_at if a.word_at is not None else a.s + max(0.6, 0.4 * (a.e - a.s))
        rng = np.random.default_rng(7)
        h, w = spr.shape[:2]
        noise = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 3) * 0.16
        self.rel = self.td + 0.75 * (np.arange(w, dtype=np.float32)[None, :] / w) + noise          # when each pixel goes
        ys, xs = np.nonzero(spr[::2, ::2, 3] > 0.45)
        ys, xs = ys * 2, xs * 2
        self.p = {"x": xs.astype(np.float32), "y": ys.astype(np.float32), "r": self.rel[ys, xs],
                  "vx": (0.10 + 0.20 * rng.random(len(xs))).astype(np.float32) * W,
                  "vy": -(0.04 + 0.16 * rng.random(len(xs))).astype(np.float32) * H,
                  "ph": (rng.random(len(xs)) * 6.28).astype(np.float32)}
        self.pos, self.behind = None, False

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        h, w = self.spr.shape[:2]
        if self.pos is None:                                   # above the head (turban or hair from the matte), held still
            cx = min(max(face["cx"] * W, 0.06 * W + w / 2), 0.94 * W - w / 2)
            top = face["top"] * H - 0.6 * face["fh"] * H
            if matte is not None:
                col = matte[: int(face["chin"] * H), int(max(0, cx - 0.25 * face["fw"] * W)):int(min(W, cx + 0.25 * face["fw"] * W))]
                rows = np.nonzero(col.max(axis=1) > 0.5)[0]
                if len(rows):
                    top = min(top, float(rows.min()))
            room = top - 0.02 * H - 0.075 * H
            self.behind = room < 0.75 * h                       # too little room: the head covers its foot (behind the matte)
            if room < h:                                        # shrink to fit the space above the head (not under 75 %)
                sc = max(0.75, room / h)
                self.spr = cv2.resize(self.spr, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
                self.rel = cv2.resize(self.rel, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_NEAREST)
                for kk in ("x", "y"):
                    self.p[kk] = self.p[kk] * sc
                h, w = self.spr.shape[:2]
            if self.behind:
                print("note: little room above the head; Dust Out passes behind it. Add --frame down for room.")
            self.pos = (cx - w / 2, max(0.075 * H, top - 0.02 * H - h))
        x0, y0 = self.pos
        pin = fx.ease_out(_ramp(t, a.s, 0.2)) * (1 - fx.ease_in(_ramp(t, a.e - 0.25, 0.25)))
        out = f.copy()
        keep = self.spr.copy()
        keep[..., 3] *= (self.rel > t) * pin
        if getattr(a, "glass", None):
            fx.glass_layer(out, keep[..., 3] * (self.spr[..., 3] > 0.45), a.glass, x0, y0)   # the letters, not their shadow
        else:
            keep[..., 3] *= fx.type_opacity(a)                # a little see-through (owner, 2026-12-10)
            fx.over(out, keep, x0, y0)
        if self.behind and matte is not None:                  # the speaker in front of the word (the dust flies over)
            mm = matte[..., None]
            out = out * (1 - mm) + f * mm
        p = self.p
        dt = t - p["r"]
        live = (dt > 0) & (dt < 0.8)
        if live.any():
            d = dt[live]
            px = x0 + p["x"][live] + p["vx"][live] * d + 0.12 * W * d * d + 6 * np.sin(p["ph"][live] + 9 * d) * W / 1080
            py = y0 + p["y"][live] + p["vy"][live] * d
            ok = (px >= 0) & (px < W - 2) & (py >= 0) & (py < H - 2)
            px, py, d = px[ok].astype(np.int32), py[ok].astype(np.int32), d[ok]
            u = np.clip(d / 0.8, 0, 1)[:, None]
            c0, c1, c2 = np.array([1.0, 1.0, 1.0]), np.array([252, 43, 22]) / 255, np.array([211, 2, 4]) / 255
            col = np.where(u < 0.35, c0 + (c1 - c0) * (u / 0.35), c1 + (c2 - c1) * ((u - 0.35) / 0.65)).astype(np.float32)
            al = ((1 - u[:, 0]) ** 1.1 * pin).astype(np.float32)
            layer = np.zeros((H, W, 3), np.float32); amap = np.zeros((H, W), np.float32)
            for dy in (0, 1):
                for dx in (0, 1):
                    layer[py + dy, px + dx] = col; amap[py + dy, px + dx] = al
            out = out * (1 - amap[..., None]) + layer * amap[..., None]
        return out


class BigNum:
    """Big Number Behind (R29 "3 months", "5"; 2026-12-10): one huge number behind the speaker's head in the --scheme
    number ramp (default: the logo H's red; Montserrat Black), landing in 0.28 s from 1.35x with blur clearing; its unit types on beside the head (--text, white
    Montserrat capitals) and the source line sits bare at the floor (--source, decision 17; rule 9: every number has a
    unit and a source). --word "3" --text "G A DAY" --source "Source: ISSN position stand, 2017". --color white for
    white to ice; --color ink for ink to deep red (a light room only). --font serif (or serif-italic) sets it in
    Instrument Serif, filled: R29's real "5" is a filled high-contrast serif in navy to blue (frame check, 2026-12-10).
    Needs a matte."""
    def __init__(self, a, W, H, fh_px):
        if not a.word or not a.text:
            sys.exit('bignum needs --word "25" (the number) and --text "G PROTEIN" (its unit): every number has a unit.')
        self.a, self.W, self.H, self.fh = a, W, H, fh_px
        if not getattr(a, "source", None):
            print("note: bignum has no --source; showing \"Source: [SOURCE NEEDED]\" (every number needs a source)")
        self.src = getattr(a, "source", None) or "Source: [SOURCE NEEDED]"
        stops = {"white": fx.WHITE_GRAD, "sky": fx.SKY_GRAD, "ink": INK_RED}.get(a.color) or fx.type_grad(a, "num")
        px = 0.62 * H                                            # a digit about 0.38H tall: R28 "SIP" 0.40H, R29 "3" 0.48H
        serif = getattr(a, "font", None) in ("serif", "serif-italic")
        if serif:                                                # Instrument Serif digits stand taller for the size
            from PIL import ImageFont
            px = 0.56 * H
            nfont = ImageFont.truetype(str(fx.word_face(a.font)[0]), int(px))
        if getattr(a, "stroke", False):                           # Outline Number: a stroke, no fill (our own variant)
            num = _outline_sprite(a.word, px, nfont if serif else _mont(px, 800), stops, max(6, int(0.014 * H)))
        else:
            num = _word_sprite(a.word, px, nfont if serif else _mont(px, 900), stops)
        self.ink = a.color == "ink"
        ys, xs = np.nonzero(num[..., 3] > 0.01)
        num = num[ys.min():ys.max() + 1, xs.min():xs.max() + 1]      # trim the padding first, then fit the width
        if num.shape[1] > 0.92 * W:                                  # (fitting it padded shrank "3–5" to 747 px, 2026-12-10)
            sc = 0.92 * W / num.shape[1]
            num = cv2.resize(num, (int(num.shape[1] * sc), int(num.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        self.num = num
        upx = min(max(0.085 * num.shape[0], 50 * W / 1080), 76 * W / 1080)   # the unit about 1/12 of the number (R29 "months")
        self.unit = a.text.strip()                               # as written: units keep their case (g, mg, kcal)
        self.ufont = _mont(upx, 700)
        self.upx = upx
        self.srcspr = text_sprite(self.src, 30 * W / 1080, (1.0, 1.0, 1.0), font_path=fx.find_font(), shadow=0.45)
        self.ugrad, self.ushadow = fx.WHITE_GRAD, 0.42           # the unit: white to ice, or ink on a light wall
        self.pos = None

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        kout = 1 - fx.ease_in(_ramp(t, a.e - 0.3, 0.3))
        nh, nw = self.num.shape[:2]
        if self.pos is None:                                     # over the head (room above) or beside it
            fx_, chin = face["cx"] * W, face["chin"] * H
            head_top, half = face["top"] * H - 0.6 * face["fh"] * H, 0.8 * face["fw"] * W
            band = matte[: int(chin), int(max(0, fx_ - 0.25 * face["fw"] * W)):int(min(W, fx_ + 0.25 * face["fw"] * W))]
            rows = np.nonzero(band.max(axis=1) > 0.5)[0]
            if len(rows):
                head_top = float(rows.min())
                xs = np.nonzero((matte[int(head_top):int(chin)] > 0.5).any(axis=0))[0]
                if len(xs):                                      # the widest part of the head: a turban is wider than the
                    half = max(fx_ - xs.min(), xs.max() - fx_)   # face (stress test on the white room, 2026-12-10)
            r_room, l_room = 0.97 * W - (fx_ + half), (fx_ - half) - 0.03 * W
            side = 1 if r_room >= l_room else -1                     # the roomier side
            full_w = self.ufont.getlength(self.unit) + self.upx * 0.6
            cover = 0.35 if nw >= 1.6 * 2 * half else 0.2           # the head may hide its lower 35 % when the number is
            nh_fit = (head_top - 0.07 * H) / (1 - cover)              # wider than the head on both sides (R29 "3": about 40 %)
            if nh_fit >= 0.42 * nh:                                   # room above (a wide shot, or Frame Down)
                sc = min(1.0, nh_fit / nh, 0.92 * W / nw)
                if sc < 1:
                    self.num = cv2.resize(self.num, (int(nw * sc), int(nh * sc)), interpolation=cv2.INTER_AREA)
                    nh, nw = self.num.shape[:2]
                cx = min(max(fx_, 0.03 * W + nw / 2), 0.97 * W - nw / 2)
                top = head_top + cover * nh - nh
                ux = fx_ + half + 0.03 * W if side > 0 else fx_ - half - 0.03 * W - full_w
                self.upos = (min(max(ux, 0.04 * W), 0.96 * W - full_w), head_top + 0.5 * cover * nh + 0.03 * H)
                where = "over"
            else:
                room = max(r_room, l_room)
                if room < 0.78 * nw:                                 # shrink to show about 78 % of it (not under 62 %)
                    sc = max(0.62, room / (0.78 * nw))
                    self.num = cv2.resize(self.num, (int(nw * sc), int(nh * sc)), interpolation=cv2.INTER_AREA)
                    nh, nw = self.num.shape[:2]
                    if room < 0.6 * nw:
                        print("note: little room beside the head; the number overlaps it a lot. Add --frame down for room.")
                cx = fx_ + side * (half + 0.28 * nw)
                cx = min(max(cx, 0.03 * W + nw / 2), 0.97 * W - nw / 2)
                top = max(0.085 * H, head_top - 0.02 * H)
                ux = cx - full_w / 2                                 # under the number, kept off the head
                ux = min(ux, fx_ - half - 0.02 * W - full_w) if side < 0 else max(ux, fx_ + half + 0.02 * W)
                self.upos = (min(max(ux, 0.05 * W), 0.95 * W - full_w), top + nh + 0.03 * H)
                where = "right of" if side > 0 else "left of"
            self.pos = (cx, top + nh / 2, top)
            print(f"bignum: head x {fx_:.0f} (half width {half:.0f}, top {head_top:.0f}); number {nw}x{nh} px at x {cx:.0f}, {where} the head")
            lw = np.array([0.2126, 0.7152, 0.0722], np.float32)       # the small text reads as the captions do (§6):
            ux, uy = self.upos                                         # white to ice on the footage, the ink ramp on a
            ub = f[int(max(0, uy - self.upx / 2)):int(uy + self.upx / 2), int(max(0, ux)):int(ux + full_w)]
            if ub.size and float(np.median(ub @ lw)) > SMALL_LIGHT:     # light wall (2026-12-10: "g a day" was faint)
                self.ugrad, self.ushadow = fx.INK_GRAD, 0.0
                print("bignum: the unit sits on a light wall, so it is set in ink")
            sh_, sw_ = self.srcspr.shape[:2]
            sy = 1462 / 1920 * H + 14 * W / 1080
            sb = f[int(sy - sh_ / 2):int(sy + sh_ / 2), int(max(0, W / 2 - sw_ / 2)):int(W / 2 + sw_ / 2)]
            if sb.size and float(np.median(sb @ lw)) > SMALL_LIGHT:
                self.srcspr = text_sprite(self.src, 30 * W / 1080, (32 / 255, 43 / 255, 56 / 255), font_path=fx.find_font(), shadow=0.0)
                print("bignum: the source line sits on a light wall, so it is set in ink")
            y0_, x0_ = int(max(0, top)), int(max(0, cx - nw / 2))
            behind = f[y0_:int(top + nh), x0_:int(cx + nw / 2)]
            lum = float(np.median(behind @ np.array([0.2126, 0.7152, 0.0722], np.float32)))
            if self.ink:                                          # an ink number needs a light room (R29's cream wall)
                if lum < 0.45:
                    print(f"note: the room behind the number is dark (luminance {lum:.2f}); an ink number won't read. "
                          "Use the default red or --color white.")
            elif a.color is None and fx.type_grad(a, "num") in (fx.RED_SHADES["blush"], fx.RED_SHADES["light"]) and lum > 0.55:
                print(f"note: the room behind the number is light (luminance {lum:.2f}); a light red reads faintly here. "
                      "--red deep or wine reads better (shades sheet, 2026-12-10).")
            elif a.color is None and fx.type_grad(a, "num") in [fx.RED_SHADES[k] for k in ("bright", "deep", "wine")]:
                r_, g_, _ = np.median(behind.reshape(-1, 3), 0)
                if r_ > 0.18 and r_ > 1.8 * g_:
                    print("note: the room behind the number is red; a deep red sinks into it. --red light or blush reads "
                          "better (shades sheet, 2026-12-10).")
        cx, cy, top = self.pos
        p = 1 - (1 - _ramp(t, a.s, 0.28)) ** 5
        room = _paste(f.copy(), self.num, cx, cy, 1.35 - 0.35 * p, min(1.0, _ramp(t, a.s, 0.15)) * kout * _fill(a), 16 * (1 - p) * W / 1080,
                      getattr(a, "glass", None))
        mm = matte[..., None]
        out = room * (1 - mm) + f * mm                           # the speaker in front of the number
        n = int(max(0.0, t - (a.s + 0.35)) / 0.045)
        if n > 0:
            txt = self.unit[:n]
            spr = _word_sprite(txt, self.upx, self.ufont, self.ugrad, shadow=self.ushadow)
            ux, uy = self.upos                                       # typed on, where the layout put it
            sa = spr.copy(); sa[..., 3] *= kout
            fx.over(out, sa, ux - self.upx * 0.3, uy - spr.shape[0] / 2)
        sa = _ramp(t, a.s + 0.35, 0.2) * kout
        if sa > 0:
            s = self.srcspr.copy(); s[..., 3] *= sa
            fx.over(out, s, W / 2 - s.shape[1] / 2, 1462 / 1920 * H + 14 * W / 1080 - s.shape[0] / 2)
        return out


def _icon(name, D):
    """A Logo Red disc (ramp top to bottom, thin porcelain rim) with a white glyph: our own simple icons, never another
    brand's. Names: check, heart, drop, moon, bolt, dumbbell, leaf, clock."""
    from PIL import Image, ImageDraw
    S = 4 * D
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    disc = Image.new("L", (S, S), 0); ImageDraw.Draw(disc).ellipse((0, 0, S - 1, S - 1), fill=255)
    g = (np.asarray(_vgrad(S, S, LR)) * 255).astype(np.uint8)
    im.paste(Image.fromarray(g, "RGB"), (0, 0), disc)
    d = ImageDraw.Draw(im)
    d.ellipse((S * 0.02, S * 0.02, S * 0.98, S * 0.98), outline=(251, 251, 250, 255), width=int(S * 0.035))
    c, u, wht = S / 2, S / 100, (255, 255, 255, 255)
    lw = int(7 * u)
    if name == "heart":
        tt = np.linspace(0, 2 * np.pi, 120)
        pts = [(c + 1.55 * u * 16 * np.sin(x) ** 3, c + 2 * u - 1.55 * u * (13 * np.cos(x) - 5 * np.cos(2 * x) - 2 * np.cos(3 * x) - np.cos(4 * x))) for x in tt]
        d.polygon(pts, fill=wht)
    elif name == "drop":
        d.ellipse((c - 20 * u, c - 4 * u, c + 20 * u, c + 36 * u), fill=wht)
        d.polygon([(c, c - 36 * u), (c - 18.5 * u, c + 8 * u), (c + 18.5 * u, c + 8 * u)], fill=wht)
    elif name == "moon":
        m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m)
        md.ellipse((c - 28 * u, c - 28 * u, c + 28 * u, c + 28 * u), fill=255)
        md.ellipse((c - 14 * u, c - 38 * u, c + 38 * u, c + 14 * u), fill=0)
        im.paste(Image.new("RGBA", (S, S), wht), (0, 0), m)
    elif name == "bolt":
        d.polygon([(c + 6 * u, c - 38 * u), (c - 22 * u, c + 6 * u), (c - 2 * u, c + 6 * u), (c - 8 * u, c + 38 * u),
                   (c + 22 * u, c - 8 * u), (c + 2 * u, c - 8 * u)], fill=wht)
    elif name == "dumbbell":
        d.rectangle((c - 26 * u, c - 4 * u, c + 26 * u, c + 4 * u), fill=wht)
        for sgn in (-1, 1):
            d.rounded_rectangle((c + sgn * 26 * u - 6 * u, c - 22 * u, c + sgn * 26 * u + 6 * u, c + 22 * u), radius=3 * u, fill=wht)
            d.rounded_rectangle((c + sgn * 38 * u - 4 * u, c - 14 * u, c + sgn * 38 * u + 4 * u, c + 14 * u), radius=2 * u, fill=wht)
    elif name == "leaf":
        lf = Image.new("L", (S, S), 0); ld = ImageDraw.Draw(lf)
        ld.ellipse((c - 18 * u, c - 34 * u, c + 18 * u, c + 34 * u), fill=255)
        lf = lf.rotate(-40, resample=Image.BICUBIC, center=(c, c))
        im.paste(Image.new("RGBA", (S, S), wht), (0, 0), lf)
        d.line([(c - 24 * u, c + 28 * u), (c + 16 * u, c - 20 * u)], fill=(211, 2, 4, 255), width=int(4 * u))
    elif name == "clock":
        d.ellipse((c - 30 * u, c - 30 * u, c + 30 * u, c + 30 * u), outline=wht, width=lw)
        d.line([(c, c), (c, c - 19 * u)], fill=wht, width=lw); d.line([(c, c), (c + 14 * u, c + 8 * u)], fill=wht, width=lw)
    else:                                                        # check
        d.line([(c - 24 * u, c + 2 * u), (c - 7 * u, c + 19 * u), (c + 26 * u, c - 18 * u)], fill=wht, width=int(9 * u), joint="curve")
    return np.asarray(im.resize((D, D), Image.LANCZOS)).astype(np.float32) / 255


class IconPop:
    """Icon Pop (R28 "memorable / searchable / shareable", 2026-12-10): 2-4 Logo Red icon discs pop out of the speaker's
    head one by one along dotted white arrows (the arrow draws in 0.28 s, the disc springs in 0.25 s, its word fades in
    above it), spaced to fill the window: 0.4 s apart at least, 0.75 s at most (R28's own spacing, timed frame by
    frame on 2026-12-10); all fold back in the last 0.3 s. --words "Sleep,Water,Protein" (one word each)
    --icons "moon,drop,dumbbell" (check, heart, drop, moon, bolt, dumbbell, leaf, clock). With --matte FILE the arc
    clears the turban or hair; with the default head shape it sits a little lower."""
    GUESS = {"sleep": "moon", "rest": "moon", "water": "drop", "hydration": "drop", "protein": "dumbbell", "gym": "dumbbell",
             "workout": "dumbbell", "training": "dumbbell", "heart": "heart", "energy": "bolt", "fibre": "leaf",
             "fiber": "leaf", "veg": "leaf", "greens": "leaf", "time": "clock", "timing": "clock"}

    def __init__(self, a, W, H, fh_px):
        words = [w.strip() for w in (a.words or "").split(",") if w.strip()]
        if not 2 <= len(words) <= 4:
            sys.exit('iconpop needs --words with 2 to 4 short words, e.g. "Sleep,Water,Protein".')
        icons = [x.strip() for x in (getattr(a, "icons", None) or "").split(",") if x.strip()]
        icons = (icons + [self.GUESS.get(w.lower(), "check") for w in words[len(icons):]])[:len(words)]
        self.a, self.W, self.H = a, W, H
        self.D = int({2: 210, 3: 184, 4: 156}[len(words)] * W / 1080)   # R28's discs are 216 px (0.20W) for two; was
        pale = getattr(a, "pale", False)                                   # on a near-white wall white words vanish: ink
        self.icons = [_icon(n, self.D) for n in icons]                    # 104-150 px, too small (type check, 2026-12-10)
        self.labels = [text_sprite(w, 34 * W / 1080, tuple(fx.INK) if pale else (1.0, 1.0, 1.0), font_path=fx.find_font(), shadow=0.0 if pale else 0.45) for w in words]
        self.geo = None
        self.st = min(0.75, max(0.4, (a.e - a.s - 1.0) / len(words)))   # R28: 0.75 s apart; never under 0.4 s

    def _layout(self, matte, face):
        W, H, D = self.W, self.H, self.D
        cx, chin = face["cx"] * W, face["chin"] * H
        col = matte[: int(chin), int(max(0, cx - 0.2 * face["fw"] * W)):int(min(W, cx + 0.2 * face["fw"] * W))]
        rows = np.nonzero(col.max(axis=1) > 0.5)[0]
        top = float(rows.min()) if len(rows) else face["top"] * H - 0.3 * face["fh"] * H
        mid = (top + chin) / 2
        row = matte[int(mid)]
        xs = np.nonzero(row > 0.5)[0]
        half = (xs.max() - xs.min()) / 2 if len(xs) else 0.75 * face["fw"] * W
        hy = (chin - top) / 2
        n = len(self.icons)
        angs = {2: (-140, -40), 3: (-155, -90, -25), 4: (-165, -118, -62, -15)}[n]
        pos = []
        for ang in angs:
            th = np.radians(ang)
            dx, dy = np.cos(th), np.sin(th)
            ex, ey = cx + dx * (half + 10), mid + dy * (hy + 10)                        # on the head's edge
            px = cx + dx * (half + 0.95 * D + 20 * W / 1080)
            py = mid + dy * (hy + 0.85 * D + 36 * W / 1080)
            px = min(max(px, D / 2 + 0.05 * W), W - D / 2 - 0.05 * W)
            py = max(py, 0.085 * H + D / 2 + 46 * W / 1080)
            pos.append(((ex, ey), (px, py)))
        return pos

    def __call__(self, f, matte, face, t, **_):
        a, W, D = self.a, self.W, self.D
        if not a.s <= t <= a.e:
            return f
        if self.geo is None:
            self.geo = self._layout(matte, face)
        kout = 1 - fx.ease_in(_ramp(t, a.e - 0.3, 0.3))
        out = f.copy()
        r = 3.4 * W / 1080
        for i, ((ex, ey), (px, py)) in enumerate(self.geo):
            ti = a.s + 0.15 + self.st * i
            ar = fx.ease_out(_ramp(t, ti, 0.28)) * kout
            if ar <= 0:
                continue
            vx, vy = px - ex, py - ey
            L = float(np.hypot(vx, vy)); ux, uy = vx / L, vy / L
            Lend = max(0.0, L - D / 2 - 12 * W / 1080)
            n = int(Lend * ar / (13 * W / 1080))
            for j in range(1, n + 1):
                q = j * 13 * W / 1080
                cv2.circle(out, (int(ex + ux * q), int(ey + uy * q)), int(round(r)), (1.0, 1.0, 1.0), -1, cv2.LINE_AA)
            if ar > 0.98:                                       # a small arrowhead at the disc
                tip = np.array([ex + ux * Lend, ey + uy * Lend]); nx, ny = -uy, ux; s = 9 * W / 1080
                tri = np.array([tip + [ux * s, uy * s], tip - [ux * s, uy * s] + [nx * s, ny * s], tip - [ux * s, uy * s] - [nx * s, ny * s]], np.int32)
                cv2.fillPoly(out, [tri], (1.0, 1.0, 1.0), cv2.LINE_AA)
            x = _ramp(t, ti + 0.22, 0.25)
            if x > 0:
                c1 = 1.70158; sc = (1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2) * kout
                _paste(out, self.icons[i], px, py, max(0.01, sc), min(1.0, x * 3))
            la = _ramp(t, ti + 0.35, 0.15) * kout
            if la > 0:
                lb = self.labels[i]
                _paste(out, lb, px, py - D / 2 - lb.shape[0] / 2 + 6 * W / 1080, 1.0, la)
        return out


EFFECTS.update({"colorpop": ColorPop, "spotlight": Spotlight, "ribbon": Ribbon, "silhouette": Silhouette,
                "dust": Dust, "bignum": BigNum, "iconpop": IconPop})


# ---------------------------------------------------------------- R28 + R29 double check (2026-12-10)
# The second pass over both reels ("double check everything of the suggested videos and upgrade your skills"): three
# of the open items, made ours. Options per video (decision 24), like the rest of this section.
def _outline_sprite(text, px, font, stops, sw):
    """RGBA float sprite of a word drawn as a stroke only (Outline Number: our own variant, 2026-12-10), the stroke in a vertical brand ramp."""
    from PIL import Image, ImageDraw
    l, t, r, b = font.getbbox(text)
    pad = int(px * 0.1) + sw
    w, h = r - l + 2 * pad, b - t + 2 * pad
    outer, inner = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
    ImageDraw.Draw(outer).text((pad - l, pad - t), text, font=font, fill=255, stroke_width=sw, stroke_fill=255)
    ImageDraw.Draw(inner).text((pad - l, pad - t), text, font=font, fill=255)
    ring = np.clip(np.asarray(outer, np.float32) - np.asarray(inner, np.float32), 0, 255) / 255
    rgb = np.array(_vgrad(h, w, stops), np.float32)
    return np.dstack([rgb, ring]).astype(np.float32)


def _type_cut(spr, frac):
    """The sprite with only its left share frac visible (typing, letter by letter when frac comes from _cuts)."""
    out = spr.copy()
    out[:, int(spr.shape[1] * frac):, 3] = 0
    return out


def _cuts(text, font):
    total = max(1.0, font.getlength(text))
    return [font.getlength(text[:i + 1]) / total for i in range(len(text))]


def _head_top(matte, face, W, H):
    """The top of the head (turban or hair) from the matte, else from the face track."""
    cx, chin = face["cx"] * W, face["chin"] * H
    top = face["top"] * H - 0.6 * face["fh"] * H
    if matte is not None:
        col = matte[: int(chin), int(max(0, cx - 0.25 * face["fw"] * W)):int(min(W, cx + 0.25 * face["fw"] * W))]
        rows = np.nonzero(col.max(axis=1) > 0.5)[0]
        if len(rows):
            top = min(top, float(rows.min()))
    return top


class Across:
    """Words Across (R29 "THAT'S   A   PROBLEM", 2026-12-10): 2-4 heavy words land one at a time, spread across the
    frame on one line above the head, 0.22 s apart, each from 1.25x with blur clearing; colours from --scheme (default
    white: the key word, the last, in the --red shade, the others white to ice; house: Logo Red key;
    --color white: all white to ice). --words "THAT'S,A,PROBLEM". On a tight shot with no room above the head the
    line passes behind it (add --frame down for room)."""
    def __init__(self, a, W, H, fh_px):
        from PIL import ImageFont
        words = [w.strip().upper() for w in (a.words or "").split(",") if w.strip()]
        if not 2 <= len(words) <= 4:
            sys.exit('across needs --words with 2 to 4 words, e.g. "THAT\'S,A,PROBLEM".')
        self.a, self.W, self.H = a, W, H
        px = 0.072 * H                                          # cap about 0.062H (theirs 0.055H)
        font = ImageFont.truetype(str(FONTS / "NHDisplay-Bold.otf"), int(px))
        sprs = []
        for i, w in enumerate(words):
            key = i == len(words) - 1 and a.color != "white"          # --color white: a white key word on a red wall
            grad = fx.WHITE_GRAD if a.color == "white" else fx.type_grad(a, "accent" if key else "word")
            sp = _word_sprite(w, px, font, grad, shadow=0.0)
            ys, xs = np.nonzero(sp[..., 3] > 0.01)
            sprs.append(sp[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
        total = sum(sp.shape[1] for sp in sprs)
        min_gap = 0.045 * W
        if total + min_gap * (len(sprs) - 1) > 0.88 * W:            # too long: shrink to fit
            sc = (0.88 * W - min_gap * (len(sprs) - 1)) / total
            sprs = [cv2.resize(sp, (max(1, int(sp.shape[1] * sc)), max(1, int(sp.shape[0] * sc))), interpolation=cv2.INTER_AREA) for sp in sprs]
            total = sum(sp.shape[1] for sp in sprs)
        self.sprs = sprs
        self.gap = (0.88 * W - total) / (len(sprs) - 1)           # justified across the frame, like theirs
        self.pos, self.behind = None, False
        self.times = [a.s + 0.12 + 0.22 * i for i in range(len(sprs))]

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        if self.pos is None:
            h = max(sp.shape[0] for sp in self.sprs)
            top = _head_top(matte, face, W, H)
            y = top - 0.03 * H - h
            self.behind = y < 0.075 * H
            if self.behind:
                print("note: little room above the head; Words Across pass behind it. Add --frame down for room.")
            y = max(0.075 * H, y)
            xs, x = [], 0.06 * W
            for sp in self.sprs:
                xs.append(x + sp.shape[1] / 2); x += sp.shape[1] + self.gap
            self.pos = (xs, y + h / 2)
        xs, cy = self.pos
        kout = 1 - fx.ease_in(_ramp(t, a.e - 0.25, 0.25))
        out = f.copy()
        for sp, x, t0 in zip(self.sprs, xs, self.times):
            p = 1 - (1 - _ramp(t, t0, 0.2)) ** 4
            if p <= 0:
                continue
            _paste(out, sp, x, cy, 1.25 - 0.25 * p, min(1.0, _ramp(t, t0, 0.1)) * kout * _fill(a), 10 * (1 - p) * W / 1080,
                   getattr(a, "glass", None))
        if self.behind and matte is not None:
            mm = matte[..., None]
            out = out * (1 - mm) + f * mm
        return out


class SidePanel:
    """Side Panel (R29 "We do BRANDING" / "Content strategy", 2026-12-10): an ink panel slides in behind the speaker over
    the half of the frame away from the face (0.2 s), a small bare line types on (Inter Bold 46 px), then the big line
    types on in Instrument Serif (upright; --font serif-italic for the italic), white to ice, a letter every 0.045 s (R29: 0.042 s). The
    words fill the panel's free column beside the head (measured on the matte), wrapping a word a line and shrinking to
    fit. A second pair after ";" slides the panel across to the other side (0.18 s) for the next line.
    --text "We do|BRANDING" or "We do|BRANDING;Our|strategy"; --word-at when the second pair starts (default: halfway).
    Needs a matte; the real room stays on the other half. On a tight shot add --frame down for a wider column."""
    def __init__(self, a, W, H, fh_px):
        pairs = [p.split("|") for p in (a.text or "").split(";") if p.strip()]
        if not pairs or len(pairs) > 2 or any(len(p) != 2 for p in pairs):
            sys.exit('panel needs --text "small line|BIG LINE" (one or two pairs, ";" between them).')
        self.a, self.W, self.H = a, W, H
        self.pairs = [(sm.strip(), bg.strip()) for sm, bg in pairs]
        bold = fx.find_font().replace("SemiBold", "Bold")
        self.small_path = bold if Path(bold).is_file() else fx.find_font()
        self.serif = str(fx.word_face(getattr(a, "font", None))[0])   # upright Instrument Serif (their BRANDING)
        # the slide across exists only with a second pair (2026-12-14: one pair with --word-at crashed on the missing pair)
        self.t2 = (a.word_at if a.word_at is not None else a.s + (a.e - a.s) / 2) if len(pairs) == 2 else None
        self.side, self.items = None, []
        rgb_top, rgb_bot = (34, 45, 59), (16, 22, 30)              # ink ramp, top to bottom (no blue cast)
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        self.panel_rgb = (np.array(rgb_top, np.float32) * (1 - g) + np.array(rgb_bot, np.float32) * g) / 255

    def _build(self, small, big, col):
        """Sprites for one pair, fitted to a column col px wide: the big line a word a line when needed, then shrunk."""
        from PIL import ImageFont
        W, H = self.W, self.H
        spx = 46 * W / 1080
        sf = ImageFont.truetype(self.small_path, int(spx))
        if sf.getlength(small) > col:
            spx = max(34 * W / 1080, spx * col / sf.getlength(small)); sf = ImageFont.truetype(self.small_path, int(spx))
        bpx = 0.085 * H
        bf = ImageFont.truetype(self.serif, int(bpx))
        lines = [big]
        if bf.getlength(big) > col and " " in big:
            lines = big.split()
        widest = max(bf.getlength(l) for l in lines)
        if widest > col:
            bpx = max(0.035 * H, bpx * col / widest); bf = ImageFont.truetype(self.serif, int(bpx))
            if bpx <= 0.045 * H:
                print("note: little room beside the head for the panel's words; add --frame down for room.")
        def trim(sp):                                             # the ink only, left and right (no side padding)
            c = np.nonzero(sp[..., 3].max(0) > 0.01)[0]
            return sp[:, max(0, c.min() - 2):c.max() + 2]
        return {"small": trim(_word_sprite(small, spx, sf, fx.WHITE_GRAD)), "small_cuts": _cuts(small, sf),
                # --color sky: the big line in Sky Type (owner, 2026-12-14: "Use sky for big words too"); else white to ice
                "big": [trim(_word_sprite(l, bpx, bf, fx.SKY_GRAD if getattr(self.a, "color", None) == "sky" else fx.WHITE_GRAD)) for l in lines],
                "big_cuts": [_cuts(l, bf) for l in lines], "n_small": len(small), "n_big": [len(l) for l in lines]}

    def _x0(self, side, k):
        W = self.W                                                # the panel's left edge for side -1 (left) / +1 (right)
        pw = 0.5 * W
        return (-pw + pw * k) if side < 0 else (W - pw * k)

    def __call__(self, f, matte, face, t, **_):
        a, W, H = self.a, self.W, self.H
        if not a.s <= t <= a.e:
            return f
        if self.side is None:                                     # the layout, once: the side away from the face; the
            self.side = 1 if face["cx"] < 0.5 else -1             # words over the head when they fit there (a wide shot
            top = _head_top(matte, face, W, H)                    # or Frame Down), else in the free column beside it
            full = {1: (0.55 * W, 0.95 * W), -1: (0.05 * W, 0.45 * W)}
            bh = lambda it: it["small"].shape[0] * 0.85 + sum(b.shape[0] * 0.78 for b in it["big"])
            for i, (sm, bg) in enumerate(self.pairs):
                sd = self.side if i == 0 else -self.side
                it = self._build(sm, bg, 0.40 * W)
                if top - 0.03 * H - bh(it) >= 0.12 * H:
                    it["x0"], it["ty"] = full[sd][0], top - 0.03 * H - bh(it)
                else:
                    ty = max(0.12 * H, top)
                    band = matte[int(ty):int(min(H, ty + bh(it)))] > 0.5
                    cols = np.nonzero(band.any(axis=0))[0]
                    p_l, p_r = (cols.min(), cols.max()) if len(cols) else (0.4 * W, 0.6 * W)
                    gap = 0.08 * W                               # the head sways: 0.04W clipped a "C" on the plant wall
                    x0, x1 = (max(0.55 * W, p_r + gap), 0.95 * W) if sd > 0 else (0.05 * W, min(0.45 * W, p_l - gap))
                    it = self._build(sm, bg, max(0.12 * W, x1 - x0))
                    it["x0"], it["ty"] = x0, ty
                self.items.append(it)
        kin = fx.ease_out(_ramp(t, a.s, 0.2)) * (1 - fx.ease_in(_ramp(t, a.e - 0.2, 0.2)))
        idx, side = 0, self.side
        x0 = self._x0(side, kin)
        if self.t2 is not None and t >= self.t2:                  # slide across for the second pair
            idx = 1
            m = fx.ease_out(_ramp(t, self.t2, 0.18))
            x0 = self._x0(side, kin) * (1 - m) + self._x0(-side, kin) * m
            side = -side
        pw = int(0.5 * W)
        xa, xb = int(max(0, x0)), int(min(W, x0 + pw))
        out = f.copy()
        if xb > xa:
            out[:, xa:xb] = self.panel_rgb[:, None, :] * 0.96 + out[:, xa:xb] * 0.04
        it = self.items[idx]
        t0 = (self.t2 + 0.2) if idx == 1 else (a.s + 0.25)
        n = int((t - t0) / 0.035) + 1 if t >= t0 else 0
        tx = it["x0"] + (x0 - self._x0(side, 1.0))                # the words ride in with the panel
        y = it["ty"]
        if n > 0:
            ss = it["small"]
            fx.over(out, _type_cut(ss, 1.0 if n >= it["n_small"] else it["small_cuts"][n - 1]), tx, y)
            y += ss.shape[0] * 0.85
        tb = t0 + it["n_small"] * 0.035 + 0.1
        done = 0
        for spr, cuts, nl in zip(it["big"], it["big_cuts"], it["n_big"]):
            nb = int((t - tb) / 0.045) + 1 - done if t >= tb else 0   # R29 "BRANDING": 8 letters in 0.34 s
            if nb > 0:
                fx.over(out, _type_cut(spr, 1.0 if nb >= nl else cuts[nb - 1]), tx, y)
            done += nl
            y += spr.shape[0] * 0.78
        mm = matte[..., None]
        return out * (1 - mm) + f * mm                            # the speaker in front of the panel


EFFECTS.update({"across": Across, "panel": SidePanel})

