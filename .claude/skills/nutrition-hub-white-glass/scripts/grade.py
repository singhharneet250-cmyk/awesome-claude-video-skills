#!/usr/bin/env python3
"""The colour desk (R43, 2026-12-27: the ten colour skills of the "50 editing skills" reel): scopes, the skin tone line,
a contrast curve, one colour at a time (HSL secondaries), a light window on the face, and a look you can repeat.

    python3 grade.py scopes take.mov scopes.png --at 5 20 40      # picture, RGB parade, vectorscope with the skin line, numbers
    python3 grade.py auto take.mov --work grade/                  # measures the take, writes look.json, look.cube, before-after.png
    python3 grade.py auto take.mov --work grade/ --like old/look.json    # brings this take to an earlier reel's look
    python3 grade.py build look.json                              # after a hand edit of look.json: the .cube again
    python3 grade.py window take.mov --work grade/ --gain 1.10    # a soft oval of light on the face (never over 1.15)

`auto` and `window` print the line for edit.json: "correct": "lut3d=...". It goes on after the grade, before every graphic,
so type, cards and the logo keep their own colours. Offer it on the before-after still first (decision 14).

look.json (every key optional):
  gain [r, g, b]   white balance and exposure, multiplied in   black, white  the levels that become 0 and 1
  contrast         an S curve: 0 none, 0.15 gentle, 0.3 strong (0.35 at most)
  pivot            the light level the curve turns on. `auto` puts it on the skin, so contrast never lightens or darkens it
  sat              all colours: 1 = as shot
  skin             0-1: how far the skin's hue is turned to the skin line (never more than 8 degrees). Its lightness is
                   NEVER changed: a grade must not make a person fairer
  colors           {"red": {"hue": 0, "sat": 1.1, "light": 0}, ...}  red orange yellow green cyan blue magenta; hue in
                   degrees, sat as a factor, light -0.2 to 0.2. Skin colours are held back, so a face never changes with it
  stats            what `auto` measured on the finished picture, used by --like
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SKIN_LINE = 123.0          # degrees on the vectorscope (the I axis): every healthy skin tone sits close to it
SKIN_OK = 6.0              # degrees either side that need nothing
HUES = {"red": 0, "orange": 30, "yellow": 55, "green": 120, "cyan": 185, "blue": 225, "magenta": 305}
LUMA = np.array([.2126, .7152, .0722], np.float32)
N = 33


def size(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"cannot read {path}: {r.stderr.strip()[:200]}")
    d = json.loads(r.stdout); s = d["streams"][0]
    W, H = s["width"], s["height"]
    if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in s.get("side_data_list", [])):   # an iPhone clip stored on its side
        W, H = H, W
    return W, H, float(d["format"]["duration"])


def frame(path, t, w=540, vf=""):
    W, H, _ = size(path); h = round(H * w / W / 2) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf",
                          (vf + "," if vf else "") + f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True)
    if len(raw.stdout) != w * h * 3:
        sys.exit(f"no frame at {t:.2f} s in {path}: {raw.stderr.decode()[:300]}")
    return np.frombuffer(raw.stdout, np.uint8).reshape(h, w, 3).astype(np.float32) / 255


def cbcr(rgb):
    y = rgb @ LUMA
    return y, (rgb[..., 2] - y) / 1.8556, (rgb[..., 0] - y) / 1.5748


def face_box(img):
    import cv2
    g = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    c = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    f = c.detectMultiScale(g, 1.08, 6, minSize=(img.shape[1] // 9,) * 2)
    return max(f, key=lambda b: b[2] * b[3]) if len(f) else None


def skin_px(img, box):
    """The cheeks and nose only: the beard, the turban and the eyes are left out by place, then by colour."""
    x, y, w, h = box
    p = img[int(y + .42 * h):int(y + .68 * h), int(x + .2 * w):int(x + .8 * w)].reshape(-1, 3)
    Y, b, r = cbcr(p)
    ok = (r > .015) & (b < .005) & (Y > .12) & (Y < .95)
    return p[ok]


def angle(px):
    _, b, r = cbcr(px)
    return float(np.degrees(np.arctan2(r.mean(), b.mean())))


def measure(imgs):
    faces = [(im, face_box(im)) for im in imgs]
    sk = [skin_px(im, b) for im, b in faces if b is not None]
    sk = np.concatenate(sk) if sk else np.zeros((0, 3), np.float32)
    a = np.concatenate([im.reshape(-1, 3) for im in imgs]); Y = a @ LUMA
    d = {"black": round(float(np.percentile(Y, .5)), 3), "white": round(float(np.percentile(Y, 99.5)), 3),
         "middle": round(float(np.median(Y)), 3), "clipped": round(float((a.max(1) > .995).mean()), 4),
         "mean": [round(float(v), 4) for v in a.mean(0)], "faces": sum(b is not None for _, b in faces)}
    if len(sk) > 200:
        y, b, r = cbcr(sk)
        d.update(skin_light=round(float(np.median(y)), 3), skin_angle=round(angle(sk), 1),
                 skin_rgb=[round(float(v), 4) for v in sk.mean(0)], skin_sat=round(float(np.hypot(b, r).mean()), 3))
    return d


# ---- the look ----------------------------------------------------------------------------------------------------------
def rgb_hsl(a):
    mx, mn = a.max(-1), a.min(-1); d = mx - mn; l = (mx + mn) / 2
    s = np.where(d < 1e-6, 0, d / np.maximum(1 - np.abs(2 * l - 1), 1e-6))
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; q = np.maximum(d, 1e-6)
    h = np.where(mx == r, ((g - b) / q) % 6, np.where(mx == g, (b - r) / q + 2, (r - g) / q + 4)) * 60
    return np.where(d < 1e-6, 0, h), s, l


def hsl_rgb(h, s, l):
    c = (1 - np.abs(2 * l - 1)) * s; hp = (h % 360) / 60; x = c * (1 - np.abs(hp % 2 - 1)); z = np.zeros_like(c)
    k = np.floor(hp).astype(int) % 6
    r = np.choose(k, [c, x, z, z, x, c]); g = np.choose(k, [x, c, c, x, z, z]); b = np.choose(k, [z, z, x, c, c, x])
    return np.stack([r, g, b], -1) + (l - c / 2)[..., None]


def near(h, centre, inner, outer):
    d = np.abs((h - centre + 180) % 360 - 180)
    k = np.clip((outer - d) / (outer - inner), 0, 1)
    return k * k * (3 - 2 * k)


def turn(a, deg, w):
    """Turns the colour part of `a` by `deg` on the vectorscope, by the weight w. The light part (Y) stays."""
    y, b, r = cbcr(a); t = np.radians(deg) * w
    b2, r2 = b * np.cos(t) - r * np.sin(t), b * np.sin(t) + r * np.cos(t)
    R, B = y + 1.5748 * r2, y + 1.8556 * b2
    return np.stack([R, (y - LUMA[0] * R - LUMA[2] * B) / LUMA[1], B], -1)


def apply(a, k):
    a = np.asarray(a, np.float32) * np.array(k.get("gain", [1, 1, 1]), np.float32)
    lo, hi = k.get("black", 0), k.get("white", 1)
    a = np.clip((a - lo) / max(hi - lo, .2), 0, None)
    top = (max(k.get("gain", [1, 1, 1])) - lo) / max(hi - lo, .2)
    if top > 1.001:                                                                   # a soft shoulder, only when something would clip
        q = (top - .88) / .12 - 1; x = np.clip((a - .88) / (top - .88), 0, 1)
        a = np.where(a > .88, .88 + .12 * (1 + q) * x / (1 + q * x), a)
    c = min(float(k.get("contrast", 0)), .35)
    if c:
        y = a @ LUMA; y0 = np.clip(y, 0, 1)
        y1 = y0 + 2 * c * (y0 - k.get("pivot", .5)) * y0 * (1 - y0)                   # an S curve on the light; it turns on the pivot
        q = y1 / np.maximum(y, 1e-4)
        q = np.where(q > 1, 1 + (q - 1) * np.clip((1 - a.max(-1)) / .15, 0, 1), q)     # a channel near white gets no push: walls never burn out
        a = a * q[..., None]
    if k.get("sat", 1) != 1:
        y = (a @ LUMA)[..., None]; a = y + (a - y) * float(k["sat"])
    if k.get("skin") and k.get("skin_from") is not None:
        deg = float(np.clip(SKIN_LINE - k["skin_from"], -8, 8)) * float(k["skin"])
        _, b, r = cbcr(a); ang = np.degrees(np.arctan2(r, b)); chroma = np.hypot(b, r)
        a = turn(a, deg, near(ang, k["skin_from"], 14, 30) * np.clip((chroma - .01) / .03, 0, 1))
    a = np.clip(a, 0, 1)
    if k.get("colors"):
        # skin is an orange: a change to orange, red or yellow must not grey or redden a face (tested 2026-12-27). Colours
        # with the hue and the mild strength of skin are held back; stronger ones (wood, a turban, a pack) still change.
        _, b, r = cbcr(a); m = np.hypot(b, r)
        free = 1 - near(np.degrees(np.arctan2(r, b)), SKIN_LINE + 3, 16, 30) * np.clip((.24 - m) / .07, 0, 1)
        h, s, l = rgb_hsl(a); dh, ds, dl = np.zeros_like(h), np.ones_like(h), np.zeros_like(h)
        for name, v in k["colors"].items():
            if name not in HUES:
                sys.exit(f"unknown colour '{name}': use one of {', '.join(HUES)}")
            w = near(h, HUES[name], 12, 32) * np.clip(s / .12, 0, 1) * free           # greys and skin are left alone
            dh += w * v.get("hue", 0); ds *= 1 + w * (v.get("sat", 1) - 1); dl += w * float(np.clip(v.get("light", 0), -.2, .2))
        a = hsl_rgb(h + dh, np.clip(s * ds, 0, 1), np.clip(l + dl * 4 * l * (1 - l), 0, 1))
    return np.clip(a, 0, 1)


def cube(k, path):
    g = np.linspace(0, 1, N, dtype=np.float32)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")
    out = apply(np.stack([r, gg, b], -1).reshape(-1, 3), k)
    Path(path).write_text(f"LUT_3D_SIZE {N}\n" + "\n".join("%.6f %.6f %.6f" % tuple(v) for v in out) + "\n")


def esc(p):
    return str(Path(p).resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def lut_vf(path):
    return f"format=gbrp10le,lut3d=file='{esc(path)}':interp=tetrahedral"


# ---- pictures ----------------------------------------------------------------------------------------------------------
def scopes_img(img, title):
    import cv2
    H = 720; h, w = img.shape[:2]; pic = cv2.resize((img * 255).astype(np.uint8), (round(w * H / h), H), interpolation=cv2.INTER_AREA)
    pw = 220; par = np.zeros((H, pw * 3, 3), np.float32)
    for c in range(3):
        xs = np.repeat(np.arange(w)[None] * pw // w, h, 0).ravel(); ys = ((1 - img[..., c]) * (H - 1)).astype(int).ravel()
        m = np.histogram2d(ys, xs, bins=[H, pw], range=[[0, H], [0, pw]])[0]
        par[:, c * pw:(c + 1) * pw, c] = np.clip(m / max(np.percentile(m[m > 0], 90), 1), 0, 1) ** .6
        par[:, c * pw:(c + 1) * pw] += par[:, c * pw:(c + 1) * pw, c:c + 1] * .25
    par = (np.clip(par, 0, 1) * 255).astype(np.uint8).copy()
    for v in (0, .25, .5, .75, 1):
        cv2.line(par, (0, int((1 - v) * (H - 1))), (pw * 3, int((1 - v) * (H - 1))), (70, 70, 70), 1)
    V = np.zeros((H, H, 3), np.uint8); _, b, r = cbcr(img.reshape(-1, 3)); s = H * 1.25
    xs, ys = (H / 2 + b * s).astype(int), (H / 2 - r * s).astype(int); ok = (xs >= 0) & (xs < H) & (ys >= 0) & (ys < H)
    V[ys[ok], xs[ok]] = np.clip(img.reshape(-1, 3)[ok] * 200 + 55, 0, 255)
    cv2.circle(V, (H // 2, H // 2), H // 2 - 6, (80, 80, 80), 1)
    a = np.radians(SKIN_LINE); end = (int(H / 2 + np.cos(a) * (H / 2 - 8)), int(H / 2 - np.sin(a) * (H / 2 - 8)))
    cv2.line(V, (H // 2, H // 2), end, (255, 255, 255), 1); cv2.putText(V, "skin line", (end[0] + 8, end[1] + 22), 0, .6, (255, 255, 255), 1, 16)
    box = face_box(img)
    if box is not None:
        p = skin_px(img, box)
        if len(p):
            _, b, r = cbcr(p); q = (int(H / 2 + b.mean() * s), int(H / 2 - r.mean() * s)); cv2.circle(V, q, 11, (255, 60, 40), 2, 16)
    row = np.concatenate([pic, np.zeros((H, 12, 3), np.uint8), par, np.zeros((H, 12, 3), np.uint8), V], 1)
    bar = np.zeros((44, row.shape[1], 3), np.uint8); cv2.putText(bar, title, (10, 30), 0, .72, (255, 255, 255), 1, 16)
    return np.concatenate([bar, row], 0)


def save(path, img):
    import cv2
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), img[..., ::-1]):
        sys.exit(f"could not write {path}")


def words(d):
    s = f"black {d['black'] * 100:.0f}%  white {d['white'] * 100:.0f}%  middle {d['middle'] * 100:.0f}%  clipped {d['clipped'] * 100:.1f}%"
    if "skin_angle" in d:
        s += f"  skin light {d['skin_light'] * 100:.0f}%  skin {d['skin_angle']:.0f} deg (line {SKIN_LINE:.0f})"
    return s


def times(dur, at):
    if at:
        bad = [t for t in at if not 0 <= t < dur]
        if bad:
            sys.exit(f"--at {bad[0]} is outside the video (0 to {dur:.1f} s)")
        return at
    return [dur * k for k in (.08, .25, .42, .58, .75, .92)]


# ---- commands ----------------------------------------------------------------------------------------------------------
def c_scopes(a):
    dur = size(a.take)[2]; rows = []
    for t in times(dur, a.at)[:6 if a.at else 3]:
        im = frame(a.take, t); d = measure([im]); print(f"{t:6.2f} s  {words(d)}"); rows.append(scopes_img(im, f"{t:.1f} s   {words(d)}"))
    save(a.out, np.concatenate(rows, 0)); print(f"wrote {a.out}")


def c_auto(a):
    dur = size(a.take)[2]; ts = times(dur, a.at); im = [frame(a.take, t, vf=a.pre) for t in ts]; d = measure(im)
    print("now:   " + words(d))
    k = {"gain": [1, 1, 1], "black": 0, "white": 1, "contrast": 0, "sat": 1, "skin": 0, "colors": {}}; why = []
    ref = json.loads(Path(a.like).read_text()).get("stats") if a.like else None
    if a.like and not ref:
        sys.exit(f"{a.like} has no \"stats\": run auto on that take first")
    if ref:                                        # an earlier reel's look: its balance, black and white points, then its skin
        # by the person's skin, never by the whole scene: two rooms have different colours, and evening out their average
        # put a green cast on the picture (tested 2026-12-27). Only the balance moves, never the light.
        old = json.loads(Path(a.like).read_text())
        if "skin_rgb" in d and "skin_rgb" in ref:
            g = np.array(ref["skin_rgb"]) / np.maximum(np.array(d["skin_rgb"]), 1e-3); g /= float(g @ LUMA)
            k["gain"] = [round(float(v), 3) for v in np.clip(g, .96, 1.04)]
            why.append(f"white balance matched to {Path(a.like).parent.name or a.like} by the skin")
        else:
            why.append("no face in one of the two: the balance is left alone")
        for q in ("contrast", "sat", "colors"):
            k[q] = old.get(q, k[q])
        why.append("its contrast, colour strength and colour changes copied")
    else:
        if d["black"] > .03:
            k["black"] = round(min(d["black"] - .02, .06), 3); why.append("washed-out blacks set down")
        spread = d["white"] - d["black"]
        k["contrast"] = .10 if spread > .85 else .18; why.append("a gentle contrast curve, turning on the skin")
    f = measure([apply(x, dict(k, contrast=0)) for x in im])
    if "skin_light" in f:
        k["pivot"] = round(float(np.clip(f["skin_light"], .3, .7)), 3)
    f = measure([apply(x, k) for x in im])
    if "skin_light" in f and "skin_light" in d and abs(f["skin_light"] - d["skin_light"]) > .01:
        k["gain"] = [round(v * d["skin_light"] / f["skin_light"], 3) for v in k["gain"]]              # the black and white points moved the skin: set it back
        f = measure([apply(x, k) for x in im])
    if "skin_angle" in f:
        off = SKIN_LINE - f["skin_angle"]
        if abs(off) > SKIN_OK:
            k["skin"] = round(1 - SKIN_OK / 2 / abs(off), 2); k["skin_from"] = f["skin_angle"]
            why.append(f"skin turned {float(np.clip(off, -8, 8)) * k['skin']:+.1f} degrees towards the skin line")
        else:
            why.append("skin already on the line: left alone")
    else:
        why.append("no face found: skin not checked")
    k["stats"] = measure([apply(x, k) for x in im]); w = Path(a.work); w.mkdir(parents=True, exist_ok=True)
    (w / "look.json").write_text(json.dumps(k, indent=1)); cube(k, w / "look.cube")
    print("after: " + words(k["stats"])); print("did:   " + "; ".join(why))
    sheet(a.take, ts, (a.pre + "," if a.pre else "") + lut_vf(w / "look.cube"), a.pre, w / "before-after.png")
    print(f"wrote {w / 'look.json'}, look.cube, before-after.png\nedit.json: \"correct\": {json.dumps(lut_vf(w / 'look.cube'))}")


def sheet(take, ts, vf, pre, out):
    import cv2
    rows = []
    for name, f in (("before", pre), ("after", vf)):
        r = []
        for t in ts[1:4] if len(ts) > 3 else ts:
            im = (frame(take, t, vf=f) * 255).astype(np.uint8).copy()
            cv2.rectangle(im, (0, 0), (150, 44), (0, 0, 0), -1); cv2.putText(im, name, (12, 31), 0, .9, (255, 255, 255), 2, 16); r.append(im)
        rows.append(np.concatenate(r, 1))
    save(out, np.concatenate(rows, 0))


def c_build(a):
    p = Path(a.look); k = json.loads(p.read_text()); cube(k, p.with_suffix(".cube")); print(f"wrote {p.with_suffix('.cube')}")


def c_window(a):
    if not 1 < a.gain <= 1.15:
        sys.exit("--gain is 1.01 to 1.15: more looks like a lamp and changes the person's skin tone")
    W, H, dur = size(a.take); bs = [face_box(frame(a.take, t, vf=a.pre)) for t in np.linspace(.03, .97, 14) * dur]; bs = [b for b in bs if b is not None]
    if len(bs) < 4:
        sys.exit("no steady face in this take: a window would light the wrong place")
    b = np.array(bs, np.float32) * W / 540; m = np.median(b, 0); move = float(np.abs(b[:, 0] - m[0]).max() / m[2])
    if move > .6:
        sys.exit(f"the face moves by {move:.0%} of its width: a fixed window would slide off it")
    import cv2
    cx, cy, rx, ry = m[0] + m[2] / 2, m[1] + m[3] * .52, m[2] * .62, m[3] * .74
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); q = np.hypot((xx - cx) / rx, (yy - cy) / ry); k = np.clip((1.75 - q) / 1.35, 0, 1)
    w = Path(a.work); w.mkdir(parents=True, exist_ok=True)
    # the soft edge is wide, so 8 bits would step: a 16-bit mask
    cv2.imwrite(str(w / "window.png"), (k * k * (3 - 2 * k) * 65535).astype(np.uint16))
    g = a.gain; crv = f"curves=all='0/0 0.25/{.25 * (1 + (g - 1) * .8):.4f} 0.5/{.5 * g:.4f} 0.75/{min(.75 * (1 + (g - 1) * .7), .93):.4f} 1/1'"
    vf = (f"format=gbrp10le,split[wa][wb];[wb]{crv}[wl];movie=filename='{esc(w / 'window.png')}',format=gbrp10le[wm];"
          f"[wa][wl][wm]maskedmerge")
    (w / "window.vf").write_text(vf); sheet(a.take, [dur * .25, dur * .5, dur * .75], (a.pre + "," if a.pre else "") + vf, a.pre, w / "window-before-after.png")
    print(f"face at {cx:.0f},{cy:.0f}, moves {move:.0%} of its width\nwrote {w / 'window.png'}, window.vf, window-before-after.png\nedit.json: \"correct\": {json.dumps(vf)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("scopes"); p.add_argument("take"); p.add_argument("out"); p.add_argument("--at", type=float, nargs="*"); p.set_defaults(f=c_scopes)
    for n, f in (("auto", c_auto), ("window", c_window)):
        p = s.add_parser(n); p.add_argument("take"); p.add_argument("--work", default="grade"); p.add_argument("--at", type=float, nargs="*")
        p.add_argument("--pre", default="", help="ffmpeg filters that run before it (the reel's own grade)"); p.set_defaults(f=f)
        p.add_argument(*(("--like",) if n == "auto" else ("--gain",)), **({} if n == "auto" else {"type": float, "default": 1.08}))
    p = s.add_parser("build"); p.add_argument("look"); p.set_defaults(f=c_build)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
