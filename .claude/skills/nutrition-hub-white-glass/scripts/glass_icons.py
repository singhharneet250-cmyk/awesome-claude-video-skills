#!/usr/bin/env python3
"""Glass Icons without a card, moving over the speaker (owner, 2027-01-01: "Use peeking from behind and one big icon").
Run through fx_pro.py (effects iconpeek, iconword) or edit.json ("pro-iconpeek", "pro-iconword"):

    fx_pro.py iconpeek take.mp4 out.mp4 --at 0.4-3 --matte m.mp4 --icons "tub:redblue|dumbbell:deep" [--times 0.2,0.5]
    fx_pro.py iconword take.mp4 out.mp4 --at 4-6 --icons genuine:lime --text Genuine [--times 0,0.15] [--y 0.78]

iconpeek: 1-3 big icons slide out from behind the head (left, right, above), sway a little and slip back: the hook.
iconword: one icon pops on the chest, the word slides out beside it: a main point. The word is the caption while it shows.
Names and colours: assets/glass-icons.js. No shadow, no glow; the room stays sharp."""
import math, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlencode
import cv2, numpy as np
from depth_scene import ROOT, HERE, back, ease, load, place

FLOOR, OUT = 1500, .24          # lowest line of 1920; seconds to leave


class GlassIconScene:
    def __init__(self, a, W, H, face, m0):
        self.a, self.W, self.H, self.q, self.peek = a, W, H, H / 1920, a.effect == "iconpeek"; q = self.q; self.warnings = []
        ic = [x.strip() for x in (a.icons or "").split("|") if x.strip()]; most = 3 if self.peek else 1
        if not 1 <= len(ic) <= most: sys.exit(f"{a.effect} needs --icons with {'1 to 3 icons' if self.peek else 'one icon'}, such as tub:redblue")
        if not self.peek and not a.text: sys.exit("iconword needs --text (one or two words)")
        want = [dict(icon=x.split(":")[0], combo=(x.split(":") + ["blue"])[1]) for x in ic] + ([] if self.peek else [dict(text=a.text)])
        tmp = Path(tempfile.mkdtemp(prefix="nh_gicon_")); jobs = []
        for i, d in enumerate(want):
            o = tmp / f"{i}.png"; jobs.append((d, o, subprocess.Popen(["node", str(HERE / "render.cjs"), f"{ROOT / 'templates/glass-icon.html'}?{urlencode(d)}", "--size", "1080x1080", "--still", "0", "--transparent", "--ss", "2", "--keep-ss", "1", "--out", str(o)],
                                                                     stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)))
        pics = []
        for d, o, j in jobs:
            err = j.communicate()[1]
            if j.returncode or not o.exists(): sys.exit(f"{d}: {err[-500:]}")
            im = load(o); ys, xs = np.nonzero(im[..., 3] > .01)
            if not len(ys): sys.exit(f"{d}: nothing drawn; check the icon and colour names in assets/glass-icons.js")
            pics.append(im[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
        self.tm = [float(x) for x in a.times.split(",")] if a.times else ([.05, .2, .35][:len(pics)] if self.peek else [0., .12])
        if len(self.tm) != len(pics): sys.exit(f"--times: {len(pics)} times")
        top, chin, hx = face["top"] * 1920, face["chin"] * 1920, face["cx"] * 1080
        def fit(im, px):          # sized once, so each frame only moves it
            k = px * q / max(im.shape[:2]); return cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        if self.peek:
            if m0 is not None:          # the real top of the head, turban included (the face box starts at the forehead)
                M0 = m0 if m0.ndim == 2 else m0[..., 0]; ys = np.nonzero((M0 > .5).sum(1) > .03 * W)[0]; top = min(top, ys[0] / q) if len(ys) else top
            xs = np.nonzero(M0[int(top * q):int((top + .6 * (chin - top)) * q)].max(0) > .5)[0] if m0 is not None else []
            l, r = (xs.min() / q, xs.max() / q) if len(xs) else (hx - 250, hx + 250); hx = (l + r) / 2; size = 390; y = top + 60
            spot = [(max(l - 48, 200), y, -12), (min(r + 44, 888), y, 10), (hx, top - 105, 4)]          # left, right, above
            if len(pics) == 1: spot = [spot[1] if hx < 540 else spot[0]]          # one icon: the emptier side
            if top < 300: self.warnings.append("the head is near the top of the frame: little room for icons behind it, take a wider moment")
            self.items = []
            for im, (x, y_, rot), t in zip(pics, spot, self.tm):          # whole icon inside the picture, 44 px from its sides, sway and overshoot counted
                im = fit(im, size); g = math.radians(abs(rot) + 4); hw = (im.shape[1] * math.cos(g) + im.shape[0] * math.sin(g)) / 2 / q * 1.03 + 12
                self.items.append((im, min(max(x, 44 + hw), 1036 - hw), y_, rot, t))
            self.home = (hx, top + .45 * (chin - top))
            self.box = [0, int((top - 190) * q), W, int((top + 260) * q)]
        else:
            icon, word = pics; iw = 262; gap = 34; tw = word.shape[1] / 2; s = min(1.06, (930 - iw - gap) / tw); th = word.shape[0] / 2 * s
            if 160 * s < 84: self.warnings.append("the word is long and gets small: use one or two short words, or \"|\" for a second line")
            h = max(iw, th); cy = (a.y * 1920) if a.y and a.y != .07 else FLOOR - h / 2
            if cy - h / 2 < chin + 24: self.warnings.append("the icon reaches the beard: the speaker is close in this shot, take another moment")
            w = iw + gap + tw * s; x0 = 540 - w / 2
            self.items = [(fit(icon, iw), x0 + iw / 2, cy, 0, self.tm[0]), (cv2.resize(word, None, fx=s * q / 2, fy=s * q / 2, interpolation=cv2.INTER_AREA), x0 + iw + gap + tw * s / 2, cy + (h - th) / 2 - 4, 0, self.tm[1])]
            self.box = [int((x0 - 20) * q), int((cy - h / 2 - 10) * q), int((x0 + w + 20) * q), int((cy + h / 2 + 10) * q)]

    def cues(self):
        return [(t, *(("swish", -5) if self.peek else ("pop", -2) if i == 0 else ("swish", -7))) for i, t in enumerate(self.tm)] + ([(t + .2, "pop", -6) for t in self.tm] if self.peek else [])

    def __call__(self, f, t, k, m):
        q, u, left = self.q, t - self.a.s, self.a.e - t; o = f.copy(); z = ease(left / OUT)
        if self.peek: m = np.clip(m, 0, 1); m = np.clip(((m if m.ndim == 2 else m[..., 0]) - .35) / .6, 0, 1)
        for i, (im, x, y, rot, t0) in enumerate(self.items):
            v = u - t0
            if v <= 0: continue
            if self.peek:          # out from behind the head, a small overshoot, a slow sway, and back in
                g = back(v / .5, 1.3) * z; hx, hy = self.home
                place(o, im, (hx + (x - hx) * g + 5 * math.sin(1.1 * v + i)) * q, (hy + (y - hy) * g - 8 * math.sin(1.4 * v + 2 * i)) * q, .7 + .3 * min(g, 1.05), rot * g + 3 * math.sin(1.2 * v + i), 1., m)
            elif i == 0: place(o, im, x * q, (y - 5 * math.sin(1.6 * v)) * q, (.3 + .7 * back(v / .34)) * (.75 + .25 * z), -14 * (1 - ease(v / .34)) + 2 * math.sin(1.3 * v), ease(v / .1) * z)
            else: place(o, im, (x - 60 * (1 - ease(v / .3)) - 30 * (1 - z)) * q, y * q, 1., 0, ease(v / .2) * z)
        return o
