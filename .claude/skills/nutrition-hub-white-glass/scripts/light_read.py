#!/usr/bin/env python3
"""
Reads how a take was lit, and says which room and grade suit it (2026-12-29, owner: "Blue purple is the side light",
"Also add skill to understanding studio lighting setup"). The setups and what to do with each: reference/studio-lighting.md.

  python3 light_read.py take.mov [--matte take-matte.mp4] [--at 1,3,5] [--sheet light.png] [--json light.json]

It cuts the speaker out and compares the garment's outer left and right with its middle. The same cloth is on both sides,
so what differs is light, not colour. A coloured difference is a coloured side light, and it is part of the look: the room
takes its colour and its side, and no grade removes it. Prints:
  side light   which side of the picture, its colour as #RRGGBB (what it adds over the middle), how strong
  key          the brighter side of the face, the light-to-shadow ratio and the pattern it makes on a chest-up shot
  face         how bright the face is (0-100, good is 45-70) and whether it is clipped or too dark
  room         the --bg glass: setting that agrees with the light

"left" and "right" are the picture's, not the speaker's. A garment with different colours left and right (an open jacket, a
print) can read as a side light: look at the sheet, and trust the collar or the skin over a print.
"""
import argparse
import colorsys
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
W, H = 1080, 1920
lin = lambda a: np.clip(a, 0, 1) ** 2.2
hexs = lambda bgr: "#%02X%02X%02X" % tuple(int(round(float(np.clip(v, 0, 1)) * 255)) for v in bgr[::-1])


def frame(path, t, gray=False):
    n = 1 if gray else 3
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "bgr24", "-"],
                       capture_output=True).stdout
    if len(b) != W * H * n:
        sys.exit(f"no picture at {t} s in {path}")
    return np.frombuffer(b, np.uint8).reshape(H, W, n)


def bands(M):
    """masks of the garment's outer left, middle and outer right, and of the face, from the matte"""
    solid = M > .95; ys = np.where((M > .9).sum(1) > 40)[0]
    if len(ys) < 300:
        sys.exit("no person found: give --matte, or another --at")
    a, b = ys[0], ys[-1]; w = (M[a:b] > .9).sum(1); wide = a + int(np.argmax(w > .8 * w.max()))          # the shoulders
    out = {k: np.zeros(M.shape, bool) for k in ("left", "middle", "right", "face")}
    for y in range(wide + int(.12 * (b - wide)), b - 10, 3):
        x = np.where(solid[y])[0]
        if len(x) < 200:
            continue
        x0, x1 = x[0] + 14, x[-1] - 14; s = x1 - x0
        for k, p, q in (("left", 0, .12), ("middle", .42, .62), ("right", .88, 1)):
            out[k][y, int(x0 + p * s):int(x0 + q * s)] = True
    for k in out:
        out[k] &= solid
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]; head = np.where(solid[a:wide])[1]; cx = np.median(head)
    out["face"] = solid & (yy > a + .45 * (wide - a)) & (yy < a + .85 * (wide - a)) & (abs(xx - cx) < .3 * (wide - a))
    return out


def side(L, R0):
    """what the edge light adds over the middle: (strength 0-, colour bgr linear, colourfulness 0-1)"""
    ratio = L / np.maximum(R0, 1e-4); add = np.maximum(ratio - .8 * ratio.min(), 0)          # the shared light taken out
    c = add / add.max(); return float(ratio.max() / ratio.min() - 1), c


def read(take, matte=None, at=(1, 3)):
    acc = {}; cut = None
    if not matte:
        import rvm_matte
        cut = rvm_matte.Matte()
    for t in at:
        F = frame(take, t); M = frame(matte, t, True)[..., 0].astype(np.float32) / 255 if matte else cut(F, cut=True)[1]
        f = lin(F.astype(np.float32) / 255); b = bands(M)
        for k, m in b.items():
            if k == "face":          # skin only: no beard, no turban
                ycc = cv2.cvtColor(F, cv2.COLOR_BGR2YCrCb); m = m & (ycc[..., 0] > 60) & (ycc[..., 1] > 132) & (ycc[..., 1] < 165)
            if m.sum() > 200:
                acc.setdefault(k, []).append(np.median(f[m], 0))
                if k == "face":
                    xs = np.where(m)[1]; mid = np.median(xs); x = np.arange(W)[None, :]
                    for h, q in (("fl", m & (x < mid - 10)), ("fr", m & (x > mid + 10))):
                        acc.setdefault(h, []).append(np.median(f[q], 0) if q.sum() > 60 else np.median(f[m], 0))
                    acc.setdefault("facemax", []).append(np.percentile(F[m].max(-1), 99) / 255)
    if not all(k in acc for k in ("left", "middle", "right")):
        sys.exit("the garment is not visible enough to read the light")
    m = {k: np.mean(v, 0) for k, v in acc.items()}
    y = lambda c: float(c @ np.float32([.0722, .7152, .2126])); out = {"at": list(at), "sides": {}}
    for k in ("left", "right"):
        s, c = side(m[k], m["middle"]); h, sat, _ = colorsys.rgb_to_hsv(*[float(x) for x in c[::-1]])
        out["sides"][k] = {"strength": round(s, 2), "colour": hexs(c ** (1 / 2.2)), "hue": round(h * 360), "luma": round(y(m[k]) / y(m["middle"]), 2)}
    a, b = out["sides"]["left"], out["sides"]["right"]; k = "left" if a["strength"] >= b["strength"] else "right"; top = out["sides"][k]
    cool = 170 <= top["hue"] <= 330; out["side_light"] = {"side": k, **top} if top["strength"] >= (.25 if cool else .45) else None
    fl, fr = (y(m["fl"]), y(m["fr"])) if "fl" in m else (a["luma"], b["luma"])          # the skin is one colour: a jacket and a shirt are not
    bright = "left" if fl >= fr else "right"; r = max(fl, fr) / max(1e-3, min(fl, fr))
    out["key"] = {"side": "front" if r < 1.25 else bright, "ratio": round(r, 2),
                  "pattern": "flat (soft light from the front, ring light or window ahead)" if r < 1.25 else "loop or 45-degree key" if r < 2.2 else "Rembrandt or short light" if r < 4 else "split or rim light"}
    if "face" in m:
        v = round(100 * y(m["face"]) ** (1 / 2.2)); out["face"] = {"level": v, "note": "clipped highlights" if max(acc["facemax"]) > .985 else "too dark: lift it" if v < 38 else "a little dark" if v < 45 else "bright" if v > 70 else "good"}
    if out["side_light"]:
        h = out["side_light"]["hue"] / 360; col = "#%02X%02X%02X" % tuple(round(255 * x) for x in colorsys.hsv_to_rgb(h, .72, 1))
        out["room"] = f"glass:wave:{col}:{k}"; out["why"] = f"the room's light comes from the {k} in the side light's own colour, so the light on the speaker has a source"
    else:
        out["room"] = "glass:wave:contrast"; out["why"] = "no coloured side light: the room is free, so its light is picked against the turban"
    return out


def sheet(take, matte, r, path):
    F = frame(take, r["at"][0]).copy()
    if matte:
        M = frame(matte, r["at"][0], True)[..., 0] / 255
    else:
        import rvm_matte
        M = rvm_matte.Matte()(F, cut=True)[1]
    for k, m in bands(M).items():
        m = cv2.dilate(m.astype(np.uint8), np.ones((3, 1))) > 0; F[m] = (F[m] * .6 + np.float32({"left": (255, 90, 90), "middle": (240, 240, 240), "right": (90, 200, 255), "face": (90, 255, 120)}[k]) * .4)
    P = np.full((H, 760, 3), 24, np.uint8); y = 120
    s = r["side_light"]; f = r.get("face", {})
    rows = [("SIDE LIGHT", f"{s['side']}, {s['colour']}, strength {s['strength']}" if s else "none", s and s["colour"]), ("KEY", f"{r['key']['side']}, ratio {r['key']['ratio']}", None),
            ("", r["key"]["pattern"].split(" (")[0], None), ("FACE", f"{f.get('level', '-')} / 100, {f.get('note', '')}", None), ("ROOM", r["room"], r["room"].split(":")[2] if "#" in r["room"] else None)]
    for a, b, c in rows:
        if a:
            cv2.putText(P, a, (40, y), cv2.FONT_HERSHEY_SIMPLEX, .9, (150, 150, 150), 2, cv2.LINE_AA); y += 50
        cv2.putText(P, b, (40, y), cv2.FONT_HERSHEY_SIMPLEX, .95, (245, 245, 245), 2, cv2.LINE_AA); y += 30
        if c:
            cv2.rectangle(P, (40, y), (300, y + 90), tuple(int(c[i:i + 2], 16) for i in (5, 3, 1)), -1); y += 100
        y += 60
    cv2.imwrite(path, np.hstack([F, P]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take"); ap.add_argument("--matte"); ap.add_argument("--at", default="1,3"); ap.add_argument("--sheet"); ap.add_argument("--json"); a = ap.parse_args()
    for p in (a.take, a.matte):
        if p and not Path(p).is_file():
            ap.error(f"file not found: {p}")
    r = read(a.take, a.matte, tuple(float(x) for x in a.at.split(",")))
    s = r["side_light"]; print("side light:", f"{s['side']} of the picture, {s['colour']} (hue {s['hue']}), strength {s['strength']}" if s else "none", f"\nkey:        {r['key']['side']}, ratio {r['key']['ratio']}: {r['key']['pattern']}")
    if "face" in r:
        print(f"face:       {r['face']['level']} of 100, {r['face']['note']}")
    print(f"room:       {r['room']}\n            {r['why']}")
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=1))
    if a.sheet:
        sheet(a.take, a.matte, r, a.sheet); print("wrote", a.sheet)


if __name__ == "__main__":
    main()
