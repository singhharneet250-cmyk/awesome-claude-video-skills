#!/usr/bin/env python3
"""Topic Scene and 3D Black and White Scene: the two depth covers, moving, over the speaker (owner, 2027-01-01: "I want to use newly
added styles in reels"). Run through fx_pro.py (effects topicscene, bwscene) or edit.json ("pro-topicscene", "pro-bwscene"):

    fx_pro.py topicscene take.mp4 out.mp4 --at 3.9-6.3 --matte m.mp4 --text "kyon laina chahida?" --lead "Protein powder" --times 0.6,1.5
        [--objects "scoop|dumbbell|whey.png"] [--bar blue|red|orange|green|#hex]
    fx_pro.py bwscene  take.mp4 out.mp4 --at 58-63 --matte m.mp4 --lead "Primary source" --text "Diet" --chip "Powder secondary" --times 0,1.7,2.7

The speaker stays where they are and keeps their own colour; the room stays sharp (owner: "Don't blur the background"): it only goes grey
(bwscene) or dark and calm (topicscene). Props fly in behind the head, beside the words and close to the lens, and drift slowly: near ones are
blurred and move more. The words are the caption, so no caption shows with them; they sit under the chin and end above y 1500 of 1920.
Objects: capsule, scoop, dumbbell (assets/props3d, our own renders) or see-through PNGs; only ones that fit the topic."""
import json, math, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlencode
import cv2, numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
BARS = dict(blue=("#18B4F7", "#0593DD"), red=("#FF3B2F", "#E01408"), orange=("#FF8A2B", "#F2600A"), green=("#2FBF5B", "#158A3C"))
FLOOR, OUT = 1500, .22          # the lowest word line of 1920; seconds to leave


def ease(x): x = min(max(x, 0.), 1.); return 1 - (1 - x) ** 3
def back(x, k=1.9): x = min(max(x, 0.), 1.) - 1; return 1 + (k + 1) * x ** 3 + k * x * x


def load(p):
    im = cv2.imread(str(p), -1)
    if im is None or im.ndim < 3 or im.shape[2] < 4: sys.exit(f"{p}: needs a see-through PNG (or capsule, scoop, dumbbell)")
    im = im[..., [2, 1, 0, 3]].astype(np.float32) / 255; im[..., :3] *= im[..., 3:]; return im


def place(f, im, cx, cy, s=1., rot=0., op=1., mask=None):
    """A premultiplied picture onto the frame, turned and sized round its middle; mask = where the speaker stands (they stay in front)."""
    if op <= .003 or s <= .01: return
    h, w = im.shape[:2]; r = math.radians(rot); c, n = math.cos(r) * s, math.sin(r) * s; W2, H2 = (abs(w * c) + abs(h * n)) / 2 + 2, (abs(w * n) + abs(h * c)) / 2 + 2
    x0, y0, x1, y1 = max(0, int(cx - W2)), max(0, int(cy - H2)), min(f.shape[1], int(cx + W2) + 1), min(f.shape[0], int(cy + H2) + 1)
    if x0 >= x1 or y0 >= y1: return
    M = np.float32([[c, -n, cx - x0 - c * w / 2 + n * h / 2], [n, c, cy - y0 - n * w / 2 - c * h / 2]]); o = cv2.warpAffine(im, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR) * op
    if mask is not None: o *= (1 - mask[y0:y1, x0:x1])[..., None]
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - o[..., 3:]) + o[..., :3]


def sticker(im, r=54):
    """A white die-cut edge of one even width round the word, small gaps closed (drawn at twice the size)."""
    d = cv2.distanceTransform((im[..., 3] < .5).astype(np.uint8), cv2.DIST_L2, 5); w = (d < r).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(1 - w)
    for i in range(1, n):
        if st[i, 4] < 9000: w[lab == i] = 1
    w = np.clip((cv2.GaussianBlur(w.astype(np.float32), (0, 0), 5) - .5) * 5 + .5, 0, 1)[..., None]; return im + np.concatenate([w] * 4, 2) * (1 - im[..., 3:])


class DepthScene:
    def __init__(self, a, W, H, face, m0):
        self.topic = a.effect == "topicscene"; self.a, self.W, self.H, self.q = a, W, H, H / 1920; q = self.q; self.warnings = []
        if not a.text: sys.exit(f"{a.effect} needs --text (the key words)")
        bar = a.bar or ("blue" if self.topic else "red"); bar = BARS.get(bar, (bar, bar)); parts = [p for p in (["lead", "key"] if self.topic else ["lead", "big", "chip"]) if p in ("key", "big") or getattr(a, p, None)]
        text = a.text.replace("|", "\n"); d = dict(style="topic" if self.topic else "bw3d", reel=True, lead=a.lead or "", key=text, big=text, chip=a.chip or "", series="", bar=bar, k=1, hx=0, top=0, head_x=0, head_y=0)
        tmp = Path(tempfile.mkdtemp(prefix="nh_depth_")); jobs = []
        for p in parts:          # every part of the words is its own picture, so each lands on its own spoken word
            o = tmp / f"{p}.png"; url = f"{ROOT / 'templates/cover-depth.html'}?" + urlencode({"data": json.dumps(d), "only": p})
            jobs.append((p, o, subprocess.Popen(["node", str(HERE / "render.cjs"), url, "--still", "0", "--transparent", "--ss", "2", "--keep-ss", "1", "--out", str(o)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)))
        self.parts = []
        for p, o, j in jobs:
            err = j.communicate()[1]
            if j.returncode: sys.exit(f"words: {err[-400:]}")
            im = load(o); im = sticker(im) if p == "big" else im; ys, xs = np.nonzero(im[..., 3] > .01)
            if not len(ys): sys.exit(f"words: nothing drawn for {p}")
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; self.parts.append([p, im[y0:y1, x0:x1], (x0 + x1) / 4, (y0 + y1) / 4, y0 / 2, y1 / 2])
        # the whole block: under the chin, above the floor, one size
        t, b = min(p[4] for p in self.parts), max(p[5] for p in self.parts); chin = face["chin"] * 1920 + 64; s = min(1., (FLOOR - chin) / (b - t)); self.ws = max(.62, s); off = FLOOR - b * self.ws
        if s < .62: self.warnings.append("the words reach the beard: the speaker stands low or close in this shot, take another moment or shorter words")
        for p in self.parts: p[2] = 540 + (p[2] - 540) * self.ws; p[3] = p[3] * self.ws + off
        self.box = [60, int((t * self.ws + off) * q), W - 60, int(FLOOR * q)]
        tm = [float(x) for x in a.times.split(",")] if a.times else [.1, .5, 1.][:len(self.parts)]
        if len(tm) != len(self.parts): sys.exit(f"--times: {len(self.parts)} times for {', '.join(p[0] for p in self.parts)}")
        self.tm = tm; self.lo = b * self.ws + off
        # props: (picture, x, y, width, blur, turn, depth, comes from, delay); depth 0 = behind the speaker, 1 = beside, 2 = at the lens
        ob = [x for x in (a.objects or ("scoop|dumbbell" if self.topic else "capsule|scoop|dumbbell")).split("|") if x]; ob = [load(f if (f := ROOT / f"assets/props3d/{x}.png").exists() else x) for x in ob]; g = lambda i: ob[i % len(ob)]
        hx, top, ch = face["cx"] * 1080, face["top"] * 1920, face["chin"] * 1920; far = -1 if hx > 540 else 1          # the emptier side
        side = lambda f_, m: 540 + f_ * m; mid = (top + ch) / 2 - 190
        if self.topic: P = [(g(0), side(-1, 455), 1752, 400, 9, -12, 2, (-260, 340), .05), (g(1), side(1, 450), 1735, 380, 11, 14, 2, (260, 340), .15), (g(0), side(far, 400), mid, 190, 3, 24, 0, (far * 320, -60), .22)]
        else: P = [(g(0), side(far, 405), mid, 215, 2.5, -25 * far, 0, (far * 320, 40), .05), (g(0), side(-far, 470), 190, 330, 9, 50, 2, (-far * 300, -320), .12), (g(1), side(1, 395), 1665, 290, 2, 8, 1, (320, 160), .2), (g(2), side(-1, 385), 1690, 320, 6, -12, 2, (-320, 240), .28)]
        self.props = []
        for im, x, y, w, bl, rot, dep, frm, dl in P:          # sized and blurred once; only moved afterwards
            k = w * q / im.shape[1]; r = math.hypot(*im.shape[:2]) * k; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); pd = int(3.2 * bl * q) + 2; im = cv2.copyMakeBorder(im, pd, pd, pd, pd, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
            im = cv2.GaussianBlur(im, (0, 0), max(.3, bl * q)); im[..., :3] *= {0: .82, 1: 1., 2: .9}[dep]; self.props.append((im, x, y, rot, dep, frm, dl))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = yy / H
        self.low = np.clip((v - .60) / .36, 0, 1)[..., None] ** 1.2 * (.62 if self.topic else .40); self.up = (np.clip(1 - v / .3, 0, 1) * .30)[..., None]
        self.lift = (np.exp(-(((xx - hx * q) / (.55 * W)) ** 2 + ((yy - (top + ch) / 2 * q) / (.26 * H)) ** 2)) * (.10 if self.topic else 0))[..., None] * np.float32([.55, .8, 1.])

    def cues(self):
        """Sounds in the kit's names: the room turns on a low hit, each word lands on its own."""
        kind = dict(lead=("swish", -6), key=("pop", -3), big=("thud", -2), chip=("pop", -4)); return [(0., "whoosh", -4), (.02, "sub", -3)] + [(t, *kind[p[0]]) for t, p in zip(self.tm, self.parts)]

    def __call__(self, f, t, k, m):
        a, q = self.a, self.q; u = t - a.s; left = a.e - t; go = ease(u / .34) * ease(left / OUT); m = np.clip(m, 0, 1)
        m = m if m.ndim == 2 else m[..., 0]; m = np.clip((m - .35) / .6, 0, 1); g = f @ np.float32([.299, .587, .114]); g3 = g[..., None]
        room = (f * .22 + g3 * .78) * .46 + self.lift if self.topic else np.clip((g3 - .5) * 1.06 + .5, 0, 1) * .74
        room = room * (1 - self.up); o = f + (room - f) * (go * (1 - m))[..., None]
        fly = lambda p: (ease((u - p[6]) / .62), ease(left / OUT))
        def put(p, mask=None):
            im, x, y, rot, dep, (dx, dy), _ = p; i, z = fly(p); w = (1 - i) + (1 - z) * .8; n = (.5, 1., 1.7)[dep]; x, y = x + dx * w + 7 * n * math.sin(.9 * u + x), y + dy * w - 9 * n * math.sin(.75 * u + y) - 5 * n * u
            place(o, im, x * q, y * q, 1 + .012 * n * u, rot + 42 * (1 - i) + 3.2 * n * math.sin(.7 * u + x), 1. if i > 0 else 0, mask)
        for p in self.props:
            if p[4] == 0: put(p, m)
        o *= 1 - self.low * go
        for p in self.props:
            if p[4] == 1: put(p)
        z = ease(left / OUT)
        for t0, (n, im, x, y, *_r) in zip(self.tm, self.parts):
            v = u - t0
            if v < 0: continue
            s = self.ws * q / 2; i = ease(v / .26); pop = back(v / .30)
            if n == "big": s *= (1.35 - .35 * ease(v / .16)) * (1 + .012 * max(0, v - .3)); dy, op = 0, ease(v / .09)          # lands like a stamp
            elif n == "key": s *= .72 + .28 * pop; dy, op = 0, ease(v / .12)
            else: dy, op = 46 * (1 - i), ease(v / .16)
            place(o, im, x * q, (y + dy + 30 * (1 - z)) * q, s, 0, op * z)
        for p in self.props:
            if p[4] == 2: put(p)
        return o
