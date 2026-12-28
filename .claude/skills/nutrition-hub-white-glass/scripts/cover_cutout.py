#!/usr/bin/env python3
"""The cut-out covers (owner's references, 2026-12-27): quote card, paper poster, torn paper, ribbed glass, icon tiles. templates/cover-cutout.html.

    python3 cover_cutout.py prep frame.png --work dir --name funny [--bw]    the cut-out and the outline
    python3 cover_cutout.py make params.json --work dir --out Cover-4K.png   2160x3840
    python3 cover_cutout.py combos params.json --work dir --out sheet.jpg    try colour schemes and type styles, named, on one sheet
                            [--schemes brand,fire,turban] [--types clean,tall,mix]   or  --pairs fire:tall,gold:bold

One "scheme" colours the words, the icons, the marker line and the paper together (owner, 2026-12-27: "adopt similar colours
schemes for icons as well as typography"): brand, red, gold, fire, split, turban (the colour of the turban in that frame), or your
own {"good": ..., "bad": ..., "hint": ...}. "type" picks the headline letters: clean, tall, bold, wide, round, mix.
In the words, "@good", "@bad" and "@hint" are colours by role ("@pop" = a lone big word); a plain hex stays as it is.

params.json: {"style": "quote|poster|torn|ribbed|tiles|tall|outline|card", "person": "funny", "k": 1.2, "head_x": 540, "head_y": 560, ...the words}.
The person is a real frame of the owner, never redrawn; --bw turns it black and white with fine print dots, skin at its own
lightness. The face follows the topic (owner, 2026-12-27: "Choose my face expression according to the topic style"):
serious for a warning, a raised eyebrow for a joke, a warm smile for tips; pick it by eye from the clips."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlencode

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def prep(a):
    from cover_frame import person_layer, still_matte
    w = Path(a.work); w.mkdir(parents=True, exist_ok=True); n = w / a.name
    al = still_matte(a.frame, f"{n}_m.png"); H, Wd = al.shape
    if (Wd, H) != (2160, 3840):
        sys.exit(f"{a.frame} is {Wd}x{H}; it needs a 2160x3840 camera frame")
    b = al > .5; top = int(np.nonzero(b.sum(1))[0].min()); band = b[top:top + int(.12 * H)]; i = band.sum(1).argmax()
    xs = np.nonzero(band[i])[0]; hw, hx = len(xs), (xs[0] + xs[-1]) / 2
    person_layer(a.frame, f"{n}.png", hw / Wd, hx / Wd, top / H, (1.01, 1.02), alpha=al)
    im = np.asarray(Image.open(f"{n}.png")).astype(np.float32)
    if a.bw:
        g = im[..., :3] @ np.array([.299, .587, .114], np.float32) / 255
        g = np.clip(g + .30 * (g - cv2.GaussianBlur(g, (0, 0), 14)), 0, 1)     # local contrast only: folds, beard, cloth;
                                                                              # no stretch, so skin keeps its own lightness
        yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32); p = 9.0
        d = (np.cos((xx + yy) * np.pi / p) * np.cos((xx - yy) * np.pi / p))   # 45 degree print dots
        g = np.clip(g + d * .10 * (1 - np.abs(2 * g - 1)) ** .6, 0, 1)
        im[..., :3] = g[..., None] * 255
        Image.fromarray(im.astype(np.uint8), "RGBA").save(f"{n}_bw.png")
    # the hand-cut outline: the body grown by 34 px of 1080, then straight cuts
    m = cv2.resize((al > .5).astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_AREA); m = cv2.copyMakeBorder(m, 200, 0, 200, 200, cv2.BORDER_CONSTANT)
    m = np.vstack([m, np.repeat(m[-1:], 300, 0)]); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); q = cv2.approxPolyDP(c, 15, True)[:, 0]
    json.dump({"top": top / 2, "hx": hx / 2, "hw": hw / 2, "poly": [[int(x) - 200, int(y) - 200] for x, y in q]}, open(f"{n}.json", "w"))
    print(a.name, "head", round(hx / 2), round(top / 2), "width", round(hw / 2), "outline points", len(q))


def skin(rgb, m, H):
    """The middle of the face: its lightness (0-100), colour strength and hue angle in Lab (skin sits near 40-65 degrees)."""
    k = H / 1920; cx, cy, q = (m["hx"] - .06 * m["hw"]) * k, (m["top"] + .74 * m["hw"]) * k, .15 * m["hw"] * k
    c = rgb[int(cy - q):int(cy + q), int(cx - q):int(cx + q)].astype(np.float32) / 255; L = cv2.cvtColor(c, cv2.COLOR_RGB2LAB).reshape(-1, 3)
    L = np.median(L[(L[:, 0] > 25) & (L[:, 0] < 85)], 0); return float(L[0]), float(np.hypot(L[1], L[2])), float(np.degrees(np.arctan2(L[2], L[1])))


def grade(work, name, look, out):
    """Colour grade of the cut-out for its room. The skin keeps its hue and lightness (measured, printed); only its lamp cast goes.
    room   = daylight for the grey room: the yellow lamp cast out, gentle contrast
    studio = one key light on the face, falling off to the edges, cool shadows, the turban's colour calmer"""
    m = json.load(open(f"{work}/{name}.json")); im = np.asarray(Image.open(f"{work}/{name}.png")).copy(); H, W = im.shape[:2]; k = H / 1920
    was = skin(im[..., :3], m, H); lab = cv2.cvtColor(im[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB); L, a, b = cv2.split(lab)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); hw = m["hw"] * k; fx, fy = (m["hx"] - .06 * m["hw"]) * k, (m["top"] + .78 * m["hw"]) * k
    d = np.hypot((xx - fx) / (.62 * hw), (yy - fy) / (.72 * hw)); face = np.exp(-(d ** 4))
    # the lamp cast: skin strength eased towards 32, hue untouched
    f = min(1.0, 32 / max(was[1], 1)); f = 1 - (1 - f) * (.55 if look == "room" else .45); a *= f; b *= f
    if look == "studio":
        key = np.clip(1 - .62 * np.clip((d - .5) / 1.05, 0, 1) ** .95, .38, 1); L = L * key
        sh = np.clip(1 - L / 46, 0, 1) ** 1.2 * (1 - .6 * face); a += sh * 1.5; b -= sh * 5           # cool shadows
        c = 1 - .24 * (1 - face); a *= c; b *= c
        L = L + 5.5 * np.sin((np.clip(L, 0, 100) / 100 - .5) * 2 * np.pi) * (1 - face)
    else:
        L = L + 3 * np.sin((np.clip(L, 0, 100) / 100 - .5) * 2 * np.pi) * (1 - face)
    if look == "studio":
        im[..., 3] = np.clip((im[..., 3].astype(np.float32) / 255 - .58) * 1.9 + .5, 0, 1) * 255          # a crisp edge on the dark room
    o = np.clip(cv2.cvtColor(cv2.merge([np.clip(L, 0, 100), a, b]).astype(np.float32), cv2.COLOR_LAB2RGB), 0, 1); im[..., :3] = (o * 255 + .5).astype(np.uint8)
    Image.fromarray(im).save(out); now = skin(im[..., :3], m, H)
    print(f"{name} {look}: skin lightness {was[0]:.0f} -> {now[0]:.0f}, strength {was[1]:.0f} -> {now[1]:.0f}, hue {was[2]:.0f} -> {now[2]:.0f} degrees")


def crumple(out, seed=5, W=1080, H=1920):
    """Crumpled paper as a grey light map: flat facets between sharp folds, lit from the top left."""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); z = np.zeros((H, W), np.float32)
    for _ in range(46):
        t, cx, cy, s = r.uniform(0, np.pi), r.uniform(0, W), r.uniform(0, H), r.uniform(160, 520)
        d = (xx - cx) * np.cos(t) + (yy - cy) * np.sin(t)
        z += r.choice([-1, 1]) * r.uniform(.25, 1) * np.abs(d) * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * s * s))
    gy, gx = np.gradient(cv2.GaussianBlur(z, (0, 0), 1.1)); g = -(gx * .7 + gy * .7)
    g = g / (np.percentile(np.abs(g), 97) + 1e-6); g += cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * .22
    cv2.imwrite(str(out), cv2.resize(np.clip(120 + g * 46, 20, 230).astype(np.uint8), (W * 2, H * 2), interpolation=cv2.INTER_CUBIC))


def dither(o, seed=7):
    return np.clip(o + np.random.default_rng(seed).normal(0, 3.0, o.shape[:2] + (1,)).astype(np.float32) + .5, 0, 255).astype(np.uint8)


def room(out, glow=("#8A8C92", "#3C3E44", "#17181B", "#060607"), centre=(540, 1010)):
    """A dark room with one soft glow behind the speaker, worked out in fine steps and dithered: no rings after Instagram."""
    h = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) for c in glow]; yy, xx = np.mgrid[0:960, 0:540].astype(np.float32)
    d = np.hypot(xx - centre[0] / 2, (yy - centre[1] / 2) * .82) / 520
    o = np.stack([np.interp(d, (0, .42, .8, 1.15), [h[k][c] for k in range(4)]) for c in range(3)], -1).astype(np.float32)
    Image.fromarray(dither(cv2.resize(cv2.GaussianBlur(o, (0, 0), 30), (2160, 3840), interpolation=cv2.INTER_CUBIC))).save(out)


SKY = {"grey": ((20, 34, 96, 206, 236), (21, 36, 99, 208, 237), (24, 41, 106, 212, 240)),
       "ice": ((10, 17, 62, 172, 222), (17, 30, 88, 200, 236), (26, 46, 114, 222, 246))}         # winter: cool charcoal down to frost


def light_pack(src, m, room, pale, out):
    """The pack graded into the room (owner, 2026-12-27: "Colour grading according for realistic appearance"): one key light from the left,
    the curve of the tub, the room's colour in its blacks and on its rims. Only light and colour change; every label word stays as printed."""
    im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32); H, W = im.shape[:2]; q = W / 1080; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = (xx / q - m["hx"]) / (m["hw"] / 2); h = np.clip((yy / q - m["top"]) / m["h"], 0, 1); av = np.clip(np.abs(v), 0, 1); rgb = im[..., :3] / 255; amb = np.float32(room) / 255
    gain = 1.03 + .15 * np.exp(-((v + .50) / .30) ** 2) - .20 * np.clip(v, 0, 1) ** 2.2 - .13 * av ** 8 - .10 * h ** 5; rgb = rgb * gain[..., None]
    y = rgb @ np.float32([.2126, .7152, .0722]); air = (.030 + (.20 if pale else .26) * av ** 9) * (1 - .55 * np.clip(y, 0, 1)); rgb = rgb * (1 - air[..., None] * .5) + amb * air[..., None]          # room light in the blacks and on the rims
    sp = (.17 * np.exp(-((v + .70) / .055) ** 2) + .07 * np.exp(-((v + .58) / .16) ** 2) + .07 * np.exp(-((v - .86) / .035) ** 2)) * np.clip(1.15 - .55 * h, 0, 1); key = np.float32([1, 1, 1]) if pale else np.float32([.80, .93, 1]); rgb = 1 - (1 - np.clip(rgb, 0, 1)) * (1 - sp[..., None] * key)
    im[..., :3] = np.clip(rgb, 0, 1) * 255; Image.fromarray(im.astype(np.uint8), "RGBA").save(out)


def fluted(pack, sky, cx, echo, out, tone=None):
    """Real fluted glass for product posts (owner, 2026-12-27: "give glass more realistic appearance"). Every flute is a small lens: it
    shows a squeezed piece of what stands behind it, splits the colours a little at its edge, and carries its own highlights,
    dark joins and soft room light. The pack behind the glass is a wide, soft copy; the sharp, untouched pack stands in front."""
    H, W = 3840, 2160; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); pale = sky.min() > 180; back = np.broadcast_to(sky, (H, W, 3)).copy()
    # light behind the glass: a slanted window beam and a glow behind the pack, so the flutes have something to bend
    ln = (xx - cx) * .80 + (yy - 1500) * .60; beam = np.exp(-((ln + 760) / 250) ** 2) + .8 * np.exp(-((ln - 330) / 120) ** 2) + .7 * np.exp(-((ln - 1150) / 300) ** 2)
    back *= (1 + (.05 if pale else .30) * (beam - beam.mean()))[..., None]
    if tone is not None:          # the room keeps its original colour (owner, 2026-12-27: "Use original background colour"); the pack in the glass keeps its own
        back *= np.clip(cv2.GaussianBlur((sky[:, :1] - (6 if pale else 0)) / np.maximum(tone, 1), (0, 0), sigmaX=1, sigmaY=60).reshape(H, 1, 3), .5, 1.8)
    if echo:
        w = cv2.warpAffine(pack, np.float32([[echo, 0, cx * (1 - echo)], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)); al = w[..., 3:] / 255
        w = cv2.GaussianBlur(np.dstack([w[..., :3] * al, al]), (0, 0), 9); back = w[..., :3] * (.70 if pale else .84) + back * (1 - w[..., 3:] * (.70 if pale else .84))
    F = 150.0; u = ((xx + 30) % F) / F * 2 - 1; mid = xx - u * F / 2; au = np.abs(u); z = np.sqrt(np.clip(1 - (u * .97) ** 2, 0, 1))          # z: how far the curve faces us
    bend = (u * 1.55 + np.sign(u) * au ** 5 * 1.5) * F / 2; r = np.zeros((H, W, 3), np.float32)
    for i, g in enumerate((.955, 1.0, 1.045)):          # red, green and blue bend by slightly different amounts
        r[..., i] = cv2.remap(back[..., i], mid + bend * g * 1.15, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    rng = np.random.default_rng(5); n = cv2.resize(cv2.GaussianBlur(rng.random((24, 16), np.float32), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC); n = np.clip((n - .5) * 5 + .75, .3, 1.3)
    soft = .55 + .45 * np.cos((yy / H - .30) * 5.2); lit = n * soft
    shade = 1 - (.14 if pale else .30) * (1 - z) ** .9 - (.05 if pale else .08) * np.clip(u, 0, 1)
    r *= shade[..., None] ** (np.float32([1.25, 1.05, .85]) if pale else np.float32([1.1, 1, .8]))
    hi = np.exp(-((u + .52) / .085) ** 2) * .85 + np.exp(-((u + .40) / .26) ** 2) * .30 + np.exp(-((u - .74) / .05) ** 2) * .42 + np.exp(-((u + .93) / .03) ** 2) * .55; hi = np.clip(hi * lit, 0, 1)[..., None] * (.62 if pale else .40)
    r = r + (255 - r) * hi
    join = np.exp(-((1 - au) / .035) ** 2)[..., None]; r *= 1 - join * (np.float32([.30, .22, .13]) if pale else np.float32([.50, .46, .34]))
    if tone is None:          # first pass: what the glass alone does to the room's colour, row by row
        return r.mean(1, keepdims=True)
    a = pack[..., 3:] / 255; r = r * (1 - a) + np.clip(pack[..., :3], 0, 255) * a; Image.fromarray(dither(r)).save(out)


def ribs(person, m, k, x, y, out, face=1.0, sky="grey", echo=0):
    """The speaker on a charcoal-to-white sky behind ribbed glass. Each rib bends the picture at its edges; over the face the ribs are off."""
    im = cv2.warpAffine(np.asarray(Image.open(person)).astype(np.float32), np.float32([[k, 0, x * 2], [0, k, y * 2]]), (2160, 3840), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    yy, xx = np.mgrid[0:3840, 0:2160].astype(np.float32); t = yy[..., None] / 3840; a = np.clip(im[..., 3:] / 255, 0, 1)
    s = np.stack([np.interp(t[:, 0, 0], (0, .2, .42, .62, 1), v) for v in (SKY[sky] if isinstance(sky, str) else sky)], -1).astype(np.float32)[:, None]
    if "h" in m:          # a product post: true fluted glass
        cx = (x + m["hx"] * k) * 2; fluted(im, s, cx, echo, out, fluted(im, s, cx, 0, out)); return
    pic = np.clip(im[..., :3], 0, 255) * a + s * (1 - a)
    P = 150.0; u = ((xx + 30) % P) / P * 2 - 1; hw = m["hw"] * k * 2; cx, cy = (x + (m["hx"] - .05 * m["hw"]) * k) * 2, (y + (m["top"] + .74 * m["hw"]) * k) * 2
    rx, ry = .44 * hw, .70 * hw
    d = np.hypot((xx - cx) / rx, (yy - cy) / ry); off = np.clip((d - face) / .30, 0, 1); off = off * off * (3 - 2 * off)
    pic = cv2.remap(pic, xx + off * 118 * np.sign(u) * np.abs(u) ** 2.6, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sheen = (np.exp(-((u + .93) / .07) ** 2) * 20 - np.exp(-((u - .93) / .09) ** 2) * 16 - u * 4) * (.12 + .88 * off)
    Image.fromarray(dither(pic + sheen[..., None])).save(out)


def real(frame, person, k, x, y, blur, dim, out, glass=None, warm=True):
    """The take's own room out of focus, without the speaker's colours leaking into it; glass = the finished picture blurred for a card."""
    M = np.float32([[k / 4, 0, x / 2], [0, k / 4, y / 2]]); f = np.asarray(Image.open(frame).convert("RGB")).astype(np.float32); p = np.asarray(Image.open(person)).astype(np.float32)
    small = lambda i, b: cv2.warpAffine(cv2.GaussianBlur(i, (0, 0), 1.6), M, (540, 960), flags=cv2.INTER_LINEAR, borderMode=b)
    rgb, a = small(f, cv2.BORDER_REFLECT), small(p[..., 3], cv2.BORDER_CONSTANT) / 255
    w = 1 - cv2.dilate(a, np.ones((9, 9), np.uint8)); w = np.clip(w, 0, 1) + 1e-5; r = np.zeros_like(rgb); d = np.zeros_like(w)
    for s, g in ((blur, 1.0), (blur * 5, 1e-3), (blur * 14, 1e-6)):          # near colours first, far ones only where the speaker stood
        r += g * cv2.GaussianBlur(rgb * w[..., None], (0, 0), s); d += g * cv2.GaussianBlur(w, (0, 0), s)
    r = r / d[..., None] * dim * np.float32([1.07, 1, .90] if warm else [1, 1, 1]);          # a little warmer: the room light is green
    yy, xx = np.mgrid[0:960, 0:540]; r *= (1 - (.38 if warm else .06) * np.clip(np.hypot((xx - 270) / 420, (yy - 430) / 640), 0, 1) ** 2)[..., None]
    Image.fromarray(dither(cv2.resize(r, (2160, 3840), interpolation=cv2.INTER_CUBIC))).save(out)
    if glass:
        c = small(p[..., :3] * (p[..., 3:] / 255), cv2.BORDER_CONSTANT); c = c + r * (1 - a[..., None])
        Image.fromarray(dither(cv2.resize(cv2.GaussianBlur(c, (0, 0), 7), (2160, 3840), interpolation=cv2.INTER_CUBIC))).save(glass)


def spot(src, out, print_=None, brow=None):
    """Black and white, with only the turban keeping its own colour. The face is not reshaped or repainted."""
    im = np.asarray(Image.open(src)).copy(); L, a, b = cv2.split(cv2.cvtColor(im[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB))
    m = ((a > 26) & (a > b * 1.15)).astype(np.uint8)
    if brow:
        m[int(brow):] = 0          # a red sweater is not the turban
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)          # the turban is the largest red area
    keep = cv2.GaussianBlur(cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))).astype(np.float32), (0, 0), 3)
    if print_:          # the dotted black and white print with the turban's colour laid over it
        L = .5 * L + .5 * cv2.cvtColor(np.asarray(Image.open(print_))[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[..., 0]
        L = L * keep + (1 - keep) * cv2.cvtColor(np.asarray(Image.open(print_))[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[..., 0]
    rgb = cv2.cvtColor(cv2.merge([L, a * keep, b * keep]), cv2.COLOR_LAB2RGB); im[..., :3] = np.clip(rgb * 255 + .5, 0, 255); Image.fromarray(im).save(out)


SCENE = ("behind", "frame", "scatter", "lockup")          # the older reel covers: word behind the head, frame escape, depth scatter, lockup
WHITE = "#FFFFFF"
SCHEMES = {     # good = the answer, bad = the key or warning word, hint = the number and the marker line; the icons use only these and white
    "brand": {},                                                            # the template's own: blue, red, yellow
    "red": dict(good=WHITE, bad="#FF4B33", hint="#FF8A75", icons=["#FF4B33", WHITE, WHITE, "#FF4B33"], plate=["#FF5A3C", "#D30204", "#940102", "#2A0304"], chip=["#F0321C", "#D30204"]),
    "gold": dict(good=WHITE, bad="#FDCD01", hint="#FE8A2E", icons=["#FDCD01", WHITE, WHITE, "#FDCD01"], heat=["#FFB52E", "#FE8A01", "#A85A00", "#4A2600"],
                 plate=["#FE8A2E", "#E06A00", "#9A4300", "#2A1302"], chip=["#EE7A10", "#D25E00"], ink="#B84E00", paper="#C75A06"),
    "fire": dict(good="#FDCD01", bad="#FF4B33", hint="#FE8A2E", icons=["#FDCD01", "#FF4B33", "#FE8A2E", "#FDCD01"], heat=["#FF9A2E", "#F9240A", "#B8200A", "#5A0E06"],
                 plate=["#FE7A1E", "#E3300C", "#A5120A", "#2A0604"], chip=["#F4621A", "#DE3A0C"], ink="#C9280A", paper="#D23A0C"),
    "split": dict(good="#01D0FE", bad="#FE8A2E", hint=WHITE, icons=["#01D0FE", "#FE8A2E", "#FE8A2E", "#01D0FE"], heat=["#FF9A4A", "#FE6301", "#A84200", "#4A1D00"],
                  chip=["#EE7A10", "#D25E00"], ink="#B84E00", paper="#0C62B8"),
    "ice": dict(good=WHITE, bad="#38D6FF", hint="#BDEFFF", icons=["#38D6FF", WHITE, WHITE, "#38D6FF"], heat=["#8FE6FF", "#1FB4E6", "#0B6C9A", "#062F48"],
                plate=["#38C4F0", "#0E8CC4", "#075A86", "#031F30"], chip=["#1A9FD6", "#0B78AE"], ink="#0A6C9C", paper="#0E6E9E"),
    # bright pairs for product images only (owner, 2026-12-27: "Use bright colours combination ...", "Just for product images"): one colour floods the room, its
    # opposite takes the key word. light = the pale rooms and paper, sky = ribbed glass top to foot, glow = the icon room, base = the deep foot
    "electric": dict(good=WHITE, bad="#FFE600", hint="#FFE600", icons=["#FFE600", WHITE, "#FFE600", WHITE], heat=["#FFE600", "#FFC400", "#0A5CFF", "#0636B8"], plate=["#0A84FF", "#0A4DFF", "#0636D6", "#0428A0"],
                     chip=["#FF3B1F", "#F0220A"], ink="#F0220A", paper="#0A55FF", title="#FFE600", light=["#FFF59A", "#FFEE33", "#FFE100", "#FFD000"], sky=["#0428A0", "#0644E0", "#0A7BFF", "#19B8FF", "#5AD4FF"],
                     glow=["#36C2FF", "#0A7BFF", "#0644E0", "#042C9E"], base="#03207A"),
    # white hues for product posts (owner, 2026-12-27: "Make one with white hues background"): ink words, the label's blue in the white
    "white": dict(good="#14171C", bad="#E0100A", hint="#0A4DE0", icons=["#0A6BFF", "#E0100A", "#0A6BFF", "#E0100A"], heat=["#FFFFFF", "#DCEBF8", "#0A6BFF", "#0636B8"], plate=["#0A84FF", "#0A4DFF", "#0636D6", "#0428A0"],
                  chip=["#FF2A14", "#DB0F08"], ink="#D30204", paper="#0A55FF", title="#FFFFFF", light=["#FFFFFF", "#FAFCFE", "#E9F2FA", "#D6E6F5"], sky=["#FFFFFF", "#FBFDFF", "#EEF5FB", "#DCEAF6", "#C6DCF0"], base="#FFFFFF", pale=True),
    "hot": dict(good=WHITE, bad="#FFE94A", hint="#FFE94A", icons=["#FFE94A", WHITE, "#FFE94A", WHITE], heat=["#FFE94A", "#FFC21A", "#FF4A12", "#C41406"], plate=["#FF4B1F", "#F5260B", "#D30204", "#9A0203"],
                chip=["#0A6BFF", "#0A4DE0"], ink="#0A4DE0", paper="#F5260B", title="#FFE94A", light=["#FFF3B0", "#FFE24A", "#FFC821", "#FFB000"], sky=["#A80304", "#E3170A", "#FF4B1F", "#FF8A1F", "#FFC24A"],
                glow=["#FFA62E", "#FF5A1F", "#E3170A", "#9E0304"], base="#6E0203"),
    "berry": dict(good=WHITE, bad="#FFE94A", hint="#FFE94A", icons=["#FFE94A", WHITE, "#FFE94A", WHITE], heat=["#FFE94A", "#FFC21A", "#F0187A", "#7A0A8C"], plate=["#FF3D94", "#E81580", "#A80E9A", "#5E0C86"],
                  chip=["#6A24F0", "#5414D0"], ink="#6A24F0", paper="#E81580", title="#FFE94A", light=["#FFE3F1", "#FFC2DF", "#FF9CCB", "#FF82BD"], sky=["#4A0A86", "#8C12A6", "#E81580", "#FF5AA0", "#FFA0C4"],
                  glow=["#FF6FB0", "#E81580", "#8C12A6", "#4A0A80"], base="#360662"),
    "lime": dict(good=WHITE, bad="#D4FF1F", hint="#D4FF1F", icons=["#D4FF1F", WHITE, "#D4FF1F", WHITE], heat=["#D4FF1F", "#A8F000", "#00A05A", "#045C3A"], plate=["#00B85C", "#009A4E", "#007A42", "#045232"],
                 chip=["#FF4B1F", "#F0300A"], ink="#F0300A", paper="#009A4E", title="#D4FF1F", light=["#F2FFC0", "#DCFF5A", "#C8F52A", "#B4E614"], sky=["#034A2E", "#007A42", "#00B85C", "#5CDC4A", "#C8F52A"],
                 glow=["#7CE84A", "#00B85C", "#007A42", "#034A2E"], base="#02321F"),
}
TYPES = ("clean", "tall", "bold", "wide", "round", "mix")


def turban(src):
    """A scheme from the turban itself: its own hue, lifted until it reads on a dark room."""
    im = np.asarray(Image.open(src).resize((540, 960))); lab = cv2.cvtColor(im[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    c = np.hypot(lab[..., 1], lab[..., 2]); top = np.nonzero(im[..., 3].max(1) > 128)[0].min(); m = (im[..., 3] > 200) & (c > 30); m[top + 150:] = False      # above the brow only
    if m.sum() < 400:
        sys.exit("the turban has too little colour for this scheme: pick another one")
    a, b = np.median(lab[m][:, 1]), np.median(lab[m][:, 2]); h = float(np.hypot(a, b)); a, b = a / h, b / h

    def tone(L, s):
        r = cv2.cvtColor(np.float32([[[L, a * s, b * s]]]), cv2.COLOR_LAB2RGB)[0, 0]; return "#%02X%02X%02X" % tuple(int(round(float(v) * 255)) for v in np.clip(r, 0, 1))
    key, soft = tone(66, 56), tone(82, 30)
    return dict(good=WHITE, bad=key, hint=soft, icons=[key, WHITE, WHITE, key], heat=[tone(70, 50), tone(55, 66), tone(36, 52), tone(18, 32)],
                plate=[tone(58, 62), tone(47, 62), tone(32, 50), tone(10, 20)], chip=[tone(50, 62), tone(44, 60)], ink=tone(40, 62), paper=tone(42, 60))


def colours(q, w):
    """The params with their scheme filled in: "@good", "@bad" and "@hint" in the words become its colours."""
    c = q.get("scheme", "brand"); c = c if isinstance(c, dict) else turban(w / f"{q['person']}.png") if c == "turban" else SCHEMES.get(c)
    if c is None:
        sys.exit(f"scheme {q['scheme']!r}: use {', '.join(SCHEMES)}, turban or your own colours")
    if q.get("type", "clean") not in TYPES:
        sys.exit(f"type {q['type']!r}: use {', '.join(TYPES)}")
    if isinstance(q.get("scheme"), dict) and "icons" not in c:
        c = dict(c, icons=[c.get(k, WHITE) for k in ("good", "bad", "hint", "word")])
    r = {"@good": "#01D0FE", "@bad": "#FC472D", "@hint": "#FDCD01", "@word": WHITE, "@pop": c.get("pop", c.get("bad", "#FDCD01")), **{"@" + k: v for k, v in c.items() if isinstance(v, str)}}
    f = lambda v: [f(i) for i in v] if isinstance(v, list) else r.get(v, v) if isinstance(v, str) else v
    return dict({k: f(v) for k, v in q.items()}, colors=c)


def finish(path, pill=False):
    """Fine grain over the darkened lower half and the speaker, never on the handle pill (y 1540-1650) or its logo."""
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32); n = np.random.default_rng(8).normal(0, 2.4, im.shape[:2]).astype(np.float32)
    n[im.min(-1) > 200] = 0
    if pill:
        n[3080:3300] = 0
    Image.fromarray(np.clip(im + n[..., None] + .5, 0, 255).astype(np.uint8)).save(path)


def layers(q, w):
    """The pictures a cover needs (cut-out, room, paper): the same for every colour scheme and type style."""
    n = q["person"]; m = json.load(open(w / f"{n}.json")); k = float(q.get("k", 1.2))
    d = dict(q, person=str(w / (f"{n}.png" if q["style"] in ("quote", "ribbed", "tiles", "tall", "outline", "card", *SCENE) else f"{n}_bw.png")), poly=m["poly"], k=k,
             x=round(float(q.get("head_x", 540)) - m["hx"] * k, 1), y=round(float(q.get("head_y", 560)) - m["top"] * k, 1))
    if q["style"] == "poster":
        d["paper"] = str(w / "paper.png"); crumple(d["paper"], int(q.get("seed", 5)))
    if q["style"] in ("quote", "ribbed", "tiles", "tall", "outline", "card", *SCENE) and q.get("grade", True):
        look = "studio" if q["style"] in ("tiles", "tall") else "room"; d["person"] = str(w / f"{n}_{look}.png"); grade(w, n, look, d["person"])
    if q["style"] == "tall" and q.get("spot", True):
        spot(d["person"], w / f"{n}_spot.png"); d["person"] = str(w / f"{n}_spot.png")
    if q["style"] in ("torn", "poster") and q.get("spot"):          # "spot": true keeps the turban's own colour on the print
        spot(w / f"{n}.png", w / f"{n}_bwspot.png", w / f"{n}_bw.png", (m["top"] + 1.02 * m["hw"]) * 2); d["person"] = str(w / f"{n}_bwspot.png")
    if q["style"] == "ribbed" and "h" in m:
        sk = colours(q, w)["colors"].get("sky", ["#8A919C"] * 5)[2]; rm = [int(sk[i:i + 2], 16) for i in (1, 3, 5)]; light_pack(d["person"], m, rm, min(rm) > 180, w / f"{n}_lit.png"); d["person"] = str(w / f"{n}_lit.png")
    if q["style"] in ("ribbed", "tiles"):
        d["room"] = str(w / f"{q['style']}.png")
        c = colours(q, w)["colors"]; room(d["room"], *([c["glow"]] if "glow" in c else [])) if q["style"] == "tiles" else ribs(d["person"], m, k, d["x"], d["y"], d["room"], sky=[[int(h[i:i + 2], 16) for h in ([c["sky"][1], *c["sky"][1:3], c["sky"][2], c["sky"][3]] if q.get("echo") else c["sky"])] for i in (1, 3, 5)] if "sky" in c else q.get("sky", "grey"), echo=q.get("echo", 0))
    if q["style"] in ("outline", "card"):          # "frame" = the full picture the cut-out came from
        d["room"] = str(w / f"{q['style']}.png"); d["glass"] = str(w / "glass.png")
        real(q["frame"], d["person"], k, d["x"], d["y"], q.get("blur", 9), q.get("dim", .62), d["room"], d["glass"] if q["style"] == "card" else None, not q.get("prod"))
    if q["style"] in SCENE:          # the real room behind; the frame family has a sharper one inside its frame
        fr = q["style"] != "behind"; d["room"] = str(w / f"{q['style']}_room.png"); d["inside"] = str(w / f"{q['style']}_in.png")
        real(q["frame"], d["person"], k, d["x"], d["y"], 26 if fr else 3, 1.0 if fr or q.get("prod") else .92, d["room"], warm=not q.get("prod"))
        if fr:
            real(q["frame"], d["person"], k, d["x"], d["y"], 3, .93 if q.get("prod") else .85, d["inside"], warm=not q.get("prod"))
    return d


def shot(q, d, w, out, size="2160x3840"):
    v = {**colours(q, w), **{k: d[k] for k in d if k not in q or k in ("person", "k")}}
    r = subprocess.run(["node", str(HERE / "render.cjs"), f"{HERE.parent / 'templates/cover-cutout.html'}?" + urlencode({"style": q["style"], "data": json.dumps(v)}),
                        "--still", "0", "--size", size, "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])


def make(a):
    q = json.load(open(a.params)); w = Path(a.work).resolve(); shot(q, layers(q, w), w, a.out)
    if q["style"] in ("ribbed", "tiles", "tall"):
        finish(a.out, q.get("profile"))
    print("wrote", a.out)


def combos(a):
    """Every scheme with every type style asked for, at half size, each with its name: the owner picks from the sheet."""
    from concurrent.futures import ThreadPoolExecutor
    from PIL import ImageDraw, ImageFont
    q = json.load(open(a.params)); w = Path(a.work).resolve(); d = layers(q, w); t = w / f"combos-{q['style']}"; t.mkdir(exist_ok=True)
    c = [tuple(p.split(":")) for p in a.pairs.split(",")] if a.pairs else [(s, y) for y in a.types.split(",") for s in a.schemes.split(",")]
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda i: shot(dict(q, scheme=c[i][0], type=c[i][1]), d, w, t / f"{i}.png", "1080x1920"), range(len(c))))
    n = a.cols or (min(len(c), 6) if a.pairs else len(a.schemes.split(","))); W, H, g = 540, 960, 24; rows = -(-len(c) // n); im = Image.new("RGB", (n * (W + g) + g, rows * (H + 84) + g), "#F3F3F4")
    dr = ImageDraw.Draw(im); f = ImageFont.truetype(str(HERE.parent / "assets/fonts/NHDisplay-Bold.otf"), 38)
    for i, (s, y) in enumerate(c):
        X, Y = g + i % n * (W + g), i // n * (H + 84); dr.text((X, Y + 24), f"{a.tag}{i + 1}  {s.title()} + {y.title()}", font=f, fill="#16181C")
        im.paste(Image.open(t / f"{i}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, Y + 84))
    im.save(a.out, quality=93); print("wrote", a.out, len(c), "combinations")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True)
x = s.add_parser("prep"); x.add_argument("frame"); x.add_argument("--work", required=True); x.add_argument("--name", required=True); x.add_argument("--bw", action="store_true"); x.set_defaults(f=prep)
x = s.add_parser("make"); x.add_argument("params"); x.add_argument("--work", required=True); x.add_argument("--out", required=True); x.set_defaults(f=make)
x = s.add_parser("combos"); x.add_argument("params"); x.add_argument("--work", required=True); x.add_argument("--out", required=True); x.add_argument("--cols", type=int)
x.add_argument("--schemes", default="brand,red,gold,fire,split,turban"); x.add_argument("--types", default="clean"); x.add_argument("--tag", default="", help="the cover's letter: J1, J2, ..."); x.add_argument("--pairs", help="fire:tall,gold:bold,..."); x.set_defaults(f=combos)
if __name__ == "__main__":
    a = p.parse_args(); a.f(a)
