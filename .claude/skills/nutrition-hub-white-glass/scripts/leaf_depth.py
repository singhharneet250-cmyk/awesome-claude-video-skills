#!/usr/bin/env python3
"""Leaf Depth (2027-01-01; owner: "use depth scatter, sometimes leaves visible and sometimes they blur", "background should look real
and alive"): a living plant room behind and in front of the speaker.

  behind   the ribbed glass with its moving light (bg_glass.py), the plant's soft shadow on it, and the plant, leaves swaying
  front    a few big leaves close to the camera at the frame's edges, dark and out of focus, away from the face
  focus    the camera's focus travels: the plant comes up sharp, then melts away while the near leaves clear a little. The speaker is
           always sharp
  attire   the glass takes its two colours from what the speaker wears ("make them flexible according to different attires"): the turban
           and the clothes are measured, and the pair that stands furthest from both wins (--colours auto, the default)
  grade    one grade over speaker, leaves and glass: --grade rich (default), natural, or off. It never lightens the skin
  air      fine dust in the light, and the light on the leaves breathing with the glass

    python3 leaf_depth.py person.mov matte.mp4 plant.jpg out.mp4                       # the living glass alone (default)
    python3 leaf_depth.py person.mov matte.mp4 plant.jpg out.mp4 --leaves full --near near.jpg --focus "0:soft,1.5:sharp,3.6:soft,5.2:sharp"
    ... --still 2.5      one frame, out.png as the output

person.mov = the speaker cut out on black (person_cutout.py take.mov person.mov --bg black.png --no-grade --shadow 0 --wrap 0 --matte-out
matte.mp4). Use only plant pictures that are free for business use in a real reel. Sound is copied from person.mov.
"""
import argparse, subprocess, sys
from multiprocessing import get_context
import cv2, numpy as np
import bg_glass
from plant_room import cut, light

W, H = 1080, 1920; H_ = H
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for n in ("person", "matte", "plant", "out"): ap.add_argument(n)
ap.add_argument("--near"); ap.add_argument("--leaves", choices=("none", "far", "full"), default="none", help="none: the living glass alone (default; the owner, 2027-01-01: \"with leaves it seems artificial\"); far: one dark, blurred plant behind; full: the sharp plant and the near leaves"); ap.add_argument("--focus", default="0:soft,1.5:sharp,3.6:soft,5.2:sharp"); ap.add_argument("--still", type=float); ap.add_argument("--no-flip", action="store_true")
ap.add_argument("--colours", default="auto", help="the glass's two lights: auto (from the clothes), a name from PAIRS, or #AAAAAA,#BBBBBB"); ap.add_argument("--grade", choices=("rich", "natural", "off"), default="rich"); ap.add_argument("--live", type=float, default=.55)
for n, d in (("x", 0.0), ("bottom", 1.06), ("h", .82), ("bright", .62), ("warm", 1.0), ("px", .02), ("py", .42), ("dim", .62), ("key", 1.0), ("sway", 1.0)): ap.add_argument("--" + n, type=float, default=d)
ap.add_argument("--clean", action="store_true", help="take out scraps of an orange room left at the elbows")

PAIRS = {"blue-pink": ("#1E78FF", "#FF2E7E"), "teal-blue": ("#00B8C4", "#1E78FF"), "blue-violet": ("#1E78FF", "#8A4DFF"), "teal-violet": ("#00B8C4", "#8A4DFF"), "violet-pink": ("#8A4DFF", "#FF2E7E"), "amber-red": ("#FF9A2E", "#F0322A"), "blue-amber": ("#1E78FF", "#FF9A2E"),
         # from the owner's four reference posts (2027-01-01: "add these colours combination and colour tones", "for background too"), measured
         "night": ("#014EEA", "#175CD8"), "steel": ("#7F97A6", "#04A7ED"), "slate": ("#637A82", "#8FA9B2"), "ember": ("#D9561A", "#F08A3C"), "gold": ("#D08A2A", "#EDBF73"), "sky-orange": ("#2580E0", "#F35F2D"),
         "ice": ("#FFFFFF", "#A0D6FD")}          # ice is a light room: white to sky, royal blue at the bottom; only when asked for
TYPE = {"night": "#FFFFFF #4FD521 #4290F5", "ice": "#2463EB #2B8A0E #10214A", "steel": "#FFFFFF #04A7ED", "slate": "#FFFFFF #04A7ED", "ember": "#FFFFFF #FFD9A8", "gold": "#FFFFFF #EDBF73", "sky-orange": "#FFFFFF #FF8A5C"}          # words on that room: main, key, second

def lch(bgr):
    L, A, B = cv2.cvtColor(np.float32(bgr).reshape(-1, 1, 3), cv2.COLOR_BGR2Lab).reshape(-1, 3).T; return L, np.hypot(A, B), np.degrees(np.arctan2(B, A)) % 360
def attire(frames):
    """(head, clothes), each (lightness, colour strength, hue), from a few cut-out frames"""
    out = []
    for lo, hi in ((.0, .20), (.52, .95)):                                    # parts of the person's height: the turban, hair or cap; the clothes
        px = []
        for F, m in frames:
            ys = np.where((m > .9).sum(1) > 20)[0]
            if not len(ys): continue
            y0, h = ys[0], ys[-1] - ys[0]; k = np.zeros_like(m, bool); k[int(y0 + lo * h):int(y0 + hi * h)] = True; px.append(F[k & (m > .97)][::7])
        if not px: return None
        L, C, H = lch(np.concatenate(px)); a = np.radians(H); mid = np.degrees(np.arctan2((C * np.sin(a)).sum(), (C * np.cos(a)).sum())); k = C > np.median(C) * .6
        out.append((float(np.median(L)), float(np.median(C)), float((mid + np.percentile((H[k] - mid + 180) % 360 - 180, 70)) % 360)))          # the warmer side of the spread: coloured set lights pull a cloth to violet
    return out
def suit(wear):
    """the pair furthest in colour from the turban and the clothes; greyish clothes barely vote, a light in the clothes' own colour loses"""
    def score(pair):
        v = 0
        for (L, C, H), w in zip(wear, (.45, .55)):
            g = min(1, C / 22); d = []
            for c in pair:
                h = lch([int(c[i:i + 2], 16) / 255 for i in (5, 3, 1)])[2][0]; d.append(abs((h - H + 180) % 360 - 180) / 180)
            v += w * g * (.7 * min(d) + .3 * max(d))
        return v
    (hl, hc, hh), (cl, cc, ch) = wear; v = {n: score(c) for n, c in PAIRS.items() if n != "ice"}; warm = hc > 20 and (hh < 80 or hh > 330)
    for n in ("slate", "steel"): v[n] -= .30                                  # grey walls are calm: a choice, not the automatic pick
    if cc < 12 and cl < 34: v["night"] += .22                                 # black clothes: one deep blue and a rim of light
    elif cc < 14 and cl > 62: v["ember" if not warm else "slate"] += .22      # white or pale clothes: a toned wall, never a pale one
    best = sorted(v, key=lambda n: -v[n] - (.03 if n in ("teal-blue", "blue-pink") else 0)); return best, {n: round(float(v[n]), 2) for n in best[:4]}

def keys(s):
    k = []
    for q in s.split(","):
        t, v = q.split(":"); k.append((float(t), {"sharp": 1.0, "soft": 0.0}[v.strip()]))
    return sorted(k)
def focus(t):
    v = K[0][1]
    for s, g in K[1:]:
        u = min(1, max(0, (t - s + .35) / .7)); v += (g - v) * u * u * u * (u * (6 * u - 15) + 10)      # a 0.7 s focus pull, like a hand on the lens
    return v
def soft(q, r):
    if r < .4: return q
    k = 4 if r > 14 else 2 if r > 5 else 1                                                                # big blurs at a smaller size: same look, faster
    if k > 1: q = cv2.resize(q, (W // k, H // k), interpolation=cv2.INTER_AREA)
    d = int(r / k * 2) | 1; c = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)).astype(np.float32); q = cv2.GaussianBlur(cv2.filter2D(q, -1, c / c.sum(), borderType=cv2.BORDER_REPLICATE), (0, 0), max(.6, r / k * .25))   # a lens disc, not fog
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR) if k > 1 else q
def bend(L, t, amp, root, ph):
    """leaves move from their root: nothing at the stem, most at the tips, each a little out of step"""
    X, Y = GX, GY; r = np.hypot((X - root[0]) / W, (Y - root[1]) / H); a = amp * r ** 1.3
    dx = a * (np.sin(1.25 * t + ph + X / 260) * 9 + np.sin(2.9 * t + Y / 170 + ph) * 2.6); dy = a * (np.sin(1.05 * t + 1.1 + ph + X / 210) * 6 + np.sin(3.3 * t + X / 120) * 1.6)
    return cv2.remap(L, X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def place(c, h, x, y, rot=0, gain=None):
    f, m = c; s = h * H / f.shape[0]; M = cv2.getRotationMatrix2D((f.shape[1] / 2, f.shape[0] / 2), rot, s); M[0, 2] += x * W - f.shape[1] / 2; M[1, 2] += y * H - f.shape[0] / 2
    fl = cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC; a = np.clip(cv2.warpAffine(m, M, (W, H), flags=fl), 0, 1); g = np.clip(cv2.warpAffine((f / 255) ** 2.2, M, (W, H), flags=fl), 0, 1) * a[..., None]
    return np.dstack([g * gain, a]).astype(np.float32)
def dress(F, m):
    """the clothes' own colour back: where the old set's violet light fell, the cloth takes the hue it has elsewhere; a white collar goes neutral.
    The turban and the face are left alone, and clothes of one even colour don't change"""
    if WEAR is None or a.grade == "off": return F
    ys = np.where((m > .9).sum(1) > 60)[0]
    if not len(ys): return F
    L = cv2.cvtColor(F, cv2.COLOR_BGR2Lab); C = np.hypot(L[..., 1], L[..., 2]); H = np.degrees(np.arctan2(L[..., 2], L[..., 1])); cl, cc, ch = WEAR[1]
    y = np.clip((GY - ys[0] - .41 * (ys[-1] - ys[0])) / (.06 * H_), 0, 1); d = (H - ch + 180) % 360 - 180; cool = np.clip((H + 105) / 20, 0, 1) * np.clip((8 - H) / 14, 0, 1)
    yc = np.clip((GY - ys[0] - .27 * (ys[-1] - ys[0])) / (.03 * H_), 0, 1); white = yc * cool * np.clip((L[..., 0] - min(cl + 8, 50)) / 7, 0, 1) * (np.clip((-40 - H) / 12, 0, 1) if cc > 8 else 1) * np.clip((72 - C) / 12, 0, 1); t = y * (1 - white) * np.clip((-d - 6) / 14, 0, 1) * np.clip((d + 165) / 15, 0, 1) * (.92 if cc > 8 else 0) * np.clip((L[..., 0] - .45 * cl) / (.25 * cl), 0, 1) * np.clip((C - 12) / 8, 0, 1)          # not the dark mic or the beard
    nh = np.radians(H - d * t); C = C + (cc - C) * t * .8; C = C * (1 - .85 * white); L[..., 1], L[..., 2] = C * np.cos(nh), C * np.sin(nh); return np.clip(cv2.cvtColor(L, cv2.COLOR_Lab2BGR), 0, 1)
def grade(o):
    """display values 0-1: a soft S curve round the skin's level, cool shadows, warm lights"""
    k = {"off": 0, "natural": .55, "rich": 1}[a.grade]
    if not k: return o
    Y = .45 * (o * np.float32([.07, .72, .21])).sum(-1, keepdims=True) + .55 * o.max(-1, keepdims=True); d = Y - .36; sat = (o.max(-1, keepdims=True) - o.min(-1, keepdims=True)) / np.maximum(o.max(-1, keepdims=True), .02); o = o * (1 + k * .30 * (1 - .85 * sat) * d * np.clip(1 - Y, 0, 1) / np.maximum(Y, .10) * np.where(d > 0, .55, .9)); g = o.mean(-1, keepdims=True)
    return o + k * (np.float32([.016, .004, -.008]) * np.clip(1 - Y / .30, 0, 1) * np.clip(Y / .05, 0, 1) + np.float32([-.014, 0, .010]) * np.clip((Y - .45) / .4, 0, 1)) + k * .05 * (o - g)
def leafgrade(P):
    """leaves: neon yellow-green down to a deep natural green"""
    if a.grade == "off": return P
    k = .6 if a.grade == "natural" else 1; a_ = P[..., 3:]; c = np.clip(P[..., :3] / np.maximum(a_, .02), 0, 1) ** (1 / 2.2); L = cv2.cvtColor(c, cv2.COLOR_BGR2Lab); H = np.degrees(np.arctan2(L[..., 2], L[..., 1])); C = np.hypot(L[..., 1], L[..., 2])
    H2 = np.radians(H + k * 14 * np.clip((132 - H) / 25, 0, 1)); C = C * (1 - .22 * k * np.clip((C - 35) / 30, 0, 1)); L[..., 1], L[..., 2] = C * np.cos(H2), C * np.sin(H2); L[..., 0] *= 1 - .08 * k
    return np.dstack([np.clip(cv2.cvtColor(L, cv2.COLOR_Lab2BGR), 0, 1) ** 2.2 * a_, P[..., 3]]).astype(np.float32)
def cast(frames):
    """how much violet side light the take carries, 0 to 1, read on the face: only then is it turned back"""
    v = []
    for F, m in frames:
        ys = np.where((m > .9).sum(1) > 20)[0]
        if len(ys):
            y0, h = ys[0], ys[-1] - ys[0]; k = (m > .97); k[:int(y0 + .24 * h)] = k[int(y0 + .36 * h):] = False; L, C, H = lch(F[k]); v.append(((C > 4) & (H > 255) & (L > 20)).mean())
    return float(np.clip(np.median(v) * 8 - .2, 0, 1)) if v else 0.0
def relight(F, m):
    """the old set's purple side light eases to the room's warm key; the far side falls off a little cooler"""
    L = cv2.cvtColor(F, cv2.COLOR_BGR2Lab); cool = np.clip(-L[..., 2] / 18, 0, 1); L[..., 2] += 1 + (5.5 + 7 * cool) * CAST; L[..., 1] -= (3.5 * cool + 1) * CAST
    xx, yy = GX / W, GY / H; k = np.clip(1.10 - .55 * np.clip((xx - .42) / .5, 0, 1) ** 1.2, 0, 1.2) * (1 - .5 * np.clip((yy - .6) / .4, 0, 1)) * a.key
    return np.clip(cv2.cvtColor(L, cv2.COLOR_Lab2BGR), 0, 1) ** 2.2 * k[..., None] * (1 + np.clip((xx - .5) / .5, 0, 1)[..., None] * np.float32([.22, .02, -.10]))
def setup(args):
    global a, K, GX, GY, GL, PL, NR, DU, GR, WEAR, CAST, ICE, RIM
    cv2.setNumThreads(1); a = args; K = keys(a.focus); WEAR = a.wear; CAST = a.cast; ICE = a.room == "ice"; RIM = bool(WEAR and WEAR[1][0] < 28 and WEAR[1][1] < 30 and not ICE); GY, GX = np.mgrid[0:H, 0:W].astype(np.float32); c = a.colours.split(",")
    GL = bg_glass.Glass("wave", behind=False, colours=(c[:2] if not ICE else ["#9AA6B0", "#9AA6B0"]), side="left", live=a.live, hits=[], third=None if ICE else c[1]); p = cut(a.plant, not a.no_flip)
    PL = place(p, a.h, a.x, a.bottom - a.h / 2, 0, light((W, H), a.px, a.py, a.bright, a.warm) + (.30 * np.float32([.9, 1, .9]) if ICE else 0)); PL = leafgrade(PL); NR = []
    if a.leaves == "far":                                                     # a real plant at the back of a dark room: little light, the wall's colour in it
        g = PL[..., :3].mean(-1, keepdims=True); tint = np.float32([int(c[0][i:i + 2], 16) / 255 for i in (5, 3, 1)]) ** 2.2; PL[..., :3] = (PL[..., :3] * .6 + g * .4) * .30 + g * tint * .22
    if a.near and a.leaves == "full":
        n = cut(a.near); dark = light((W, H), .0, .82, .34, 1.1, .35, .25); rim = light((W, H), .9, .10, .30, .8, .3, .2)
        NR = [(place(n, .50, .00, 1.00, -28, dark), (-40, H + 60), 1.7), (place(n, .40, 1.03, .03, 205, rim), (W + 60, -60), 1.5)]   # low left, high right: never the face
    r = np.random.default_rng(4); DU = np.column_stack([r.random((46, 4)), r.uniform(.5, 1, 46)]); GR = r.normal(0, .007, (H, W, 1)).astype(np.float32)
def frame(j):
    i, F, m = j; t = i / 30; s = focus(t); F = F.astype(np.float32) / 255; m = m.astype(np.float32) / 255
    if a.clean:
        lab = cv2.cvtColor(F, cv2.COLOR_BGR2Lab); e = (cv2.dilate((m < .5).astype(np.uint8), np.ones((61, 61))) > 0) | (GX > .84 * W)
        bad = ((lab[..., 2] > 13) & (lab[..., 0] > 30) & (lab[..., 2] > lab[..., 1] * .75) & e & (GY > .62 * H)).astype(np.uint8); bad = cv2.dilate(cv2.morphologyEx(bad, cv2.MORPH_OPEN, np.ones((2, 2))), np.ones((15, 15)))
        b = np.clip(cv2.GaussianBlur(bad.astype(np.float32), (0, 0), 5) * 1.3, 0, 1)[..., None]; F = F * (1 - b) + np.float32([.045, .035, .075]) * m[..., None] * b      # the gap reads as a dark fold; a hole there flickers
    m2 = m
    F = relight(dress(np.clip(F / np.clip(m, .2, 1)[..., None], 0, 1), m), m); m2 = np.clip((m2 - .28) / .68, 0, 1)[..., None]
    room = GL.room(t, 1 + .010 * np.sin(.5 * t))
    if ICE:                                                                   # the ribs stay, the wall turns to daylight
        g = room.mean(-1); rib = np.clip(g / np.maximum(cv2.blur(g, (61, 1)), .03), .5, 1.5)[..., None]; x = np.clip(GX / W * 1.15 - .12 + .12 * np.sin(.6 * t) + .06 * np.sin(1.1 * t + GY / 500), 0, 1)[..., None]
        room = (1 + (np.float32([.992, .84, .63]) - 1) * x * x * (3 - 2 * x)) * (.80 + .17 * rib); room = np.clip(room, 0, 1) ** 2.2
    else: room = room ** 2.2 * a.dim
    w = GL.weights(t); breathe = .90 + .20 * w["main"] + .05 * np.sin(2.1 * t)
    if a.leaves == "far": s = -.15
    P = bend(PL, t, a.sway, (a.x * W, a.bottom * H), .4); sh = soft(np.roll(P[..., 3], (18, int(60 + 10 * np.sin(.6 * t))), (0, 1)), 26)[..., None]
    if a.leaves == "none": sh = sh * 0
    P = soft(P, 1.0 + 17 * (1 - s)) if a.leaves in ("far", "full") else P * 0; bg = room * (1 - sh * (np.float32([.20, .30, .42]) if ICE else .6)) * (1 - P[..., 3:]) + P[..., :3] * breathe
    for x, y, z, q, b in DU:                                                                              # dust drifting up through the light
        px, py = ((x + .012 * np.sin(.7 * t + q * 9) + .01 * t * (z - .5)) % 1) * W, ((y - .018 * t * (.4 + z)) % 1) * H
        k = b * (.25 + .75 * max(0, np.sin(1.3 * t + q * 20))) * .08; R = 2.2 + 5 * z; x0, y0 = int(px - 3 * R), int(py - 3 * R); x1, y1 = int(px + 3 * R) + 1, int(py + 3 * R) + 1
        if x0 > 0 and y0 > 0 and x1 < W and y1 < H:
            d = np.hypot(GX[y0:y1, x0:x1] - px, GY[y0:y1, x0:x1] - py); bg[y0:y1, x0:x1] += (np.clip(R - d + .5, 0, 1) * k / R ** .8)[..., None] * np.float32([.9, .9, 1]) * (.15 + bg[y0:y1, x0:x1] * 3)
    bg *= 1 - (.15 if ICE else .35) * soft(np.roll(m2[..., 0], 26, 1), 40)[..., None]; mg = soft(m2[..., 0], 9)[..., None]; wrap = soft(bg * (1 - m2), 24) * (1 - mg) * (.5 if ICE else 1.3)
    if RIM:                                                                   # dark clothes: a thin line of the wall's light along the shoulders
        e = np.clip(m2[..., 0] - soft(m2[..., 0], 5), 0, 1)[..., None] * np.clip((.80 - GY / H) / .2, 0, 1)[..., None]; wrap = wrap + e * (.06 + 1.5 * soft(bg * (1 - m2), 40))
    o = bg * (1 - m2) + np.clip(F + wrap, 0, 1) * m2
    for L, root, amp in NR:
        L = soft(bend(L, t * .9, a.sway * amp, root, 2.0), 15 + 20 * s); o = o * (1 - L[..., 3:]) + L[..., :3] * breathe
    if ICE: k = (.80 * np.clip((GY / H - .74) / .26, 0, 1) ** 1.2)[..., None] * (1 - .65 * m2); o = o * (1 - k) + np.float32([.83, .125, .018]) * k          # royal blue rising from the bottom
    else: o *= (1 - .55 * np.clip((GY / H - .8) / .2, 0, 1) ** 1.5)[..., None]
    return np.clip((grade(np.clip(o, 0, 1) ** (1 / 2.2)) + GR) * 255 + .5, 0, 255).astype(np.uint8)
def reader(f): return subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v:0", "-vf", f"scale={W}:{H},fps=30", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
def few(n=5):
    """a few frames over the take, small, for the clothes"""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a0.person], capture_output=True, text=True).stdout or 0); out = []
    for i in range(n):
        q = [subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, d - .1) * i / n:.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout for f in (a0.person, a0.matte)]
        if all(len(x) == 270 * 480 * 3 for x in q): out.append([np.frombuffer(x, np.uint8).reshape(480, 270, 3).astype(np.float32) / 255 for x in q])
    return [(F, m[..., 0]) for F, m in out]
def jobs(only=None):
    p, m = reader(a0.person), reader(a0.matte); n = W * H * 3; i = 0
    while True:
        x, y = p.stdout.read(n), m.stdout.read(n)
        if len(x) < n or len(y) < n: break
        if only is None or i == only: yield i, np.frombuffer(x, np.uint8).reshape(H, W, 3), np.frombuffer(y, np.uint8).reshape(H, W, 3)[..., 0]
        if only is not None and i >= only: p.kill(); m.kill(); break
        i += 1

if __name__ == "__main__":
    a0 = ap.parse_args()
    try: assert keys(a0.focus)
    except Exception: ap.error('--focus is written "0:soft,1.5:sharp,..."')
    for f in filter(None, (a0.plant, a0.near)):
        if cut(f) is None: ap.error(f"cannot read {f}, or no plant stands out from its backdrop")
    fr = few(); a0.wear = attire(fr); a0.cast = cast(fr); a0.room = a0.colours
    if a0.colours == "auto":
        best, sc = suit(a0.wear) if a0.wear else (["blue-pink"], {}); a0.room = best[0]
        if a0.wear: print("turban or hair: light %.0f colour %.0f hue %.0f | clothes: light %.0f colour %.0f hue %.0f" % (*a0.wear[0], *a0.wear[1]), "| set light %.2f" % a0.cast, "-> room", best[0], "| next best", sc)
    if a0.room in PAIRS: a0.colours = ",".join(PAIRS[a0.room])
    elif len(a0.colours.split(",")) != 2 or any(len(c) != 7 or c[0] != "#" for c in a0.colours.split(",")): ap.error("--colours: auto, " + ", ".join(PAIRS) + ", or #AAAAAA,#BBBBBB")
    if a0.room in TYPE: print("words on this room (main, key, second):", TYPE[a0.room])
    if a0.still is not None:
        setup(a0); g = [frame(j) for j in jobs(round(a0.still * 30))]
        if not g: ap.error("--still is past the end")
        cv2.imwrite(a0.out, g[0]); sys.exit()
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", a0.person, "-map", "0:v", "-map", "1:a?", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-crf", "6", "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "320k", "-shortest", a0.out], stdin=subprocess.PIPE)
    n = 0
    with get_context("spawn").Pool(4, setup, (a0,)) as pool:          # fresh workers: a fork after OpenCV has used its threads hangs
        for g in pool.imap(frame, jobs(), chunksize=2): e.stdin.write(g.tobytes()); n += 1
    e.stdin.close(); sys.exit(e.wait() or print(f"{a0.out}: {n} frames"))
