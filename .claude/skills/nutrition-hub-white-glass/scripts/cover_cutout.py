#!/usr/bin/env python3
"""The cut-out covers (owner's references, 2026-12-27): quote card, paper poster, torn paper. templates/cover-cutout.html.

    python3 cover_cutout.py prep frame.png --work dir --name funny [--bw]    the cut-out and the outline
    python3 cover_cutout.py make params.json --work dir --out Cover-4K.png   2160x3840

params.json: {"style": "quote|poster|torn", "person": "funny", "k": 1.2, "head_x": 540, "head_y": 560, ...the words}.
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


def make(a):
    q = json.load(open(a.params)); w = Path(a.work).resolve(); n = q["person"]; m = json.load(open(w / f"{n}.json")); k = float(q.get("k", 1.2))
    d = dict(q, person=str(w / (f"{n}.png" if q["style"] == "quote" else f"{n}_bw.png")), poly=m["poly"], k=k,
             x=round(float(q.get("head_x", 540)) - m["hx"] * k, 1), y=round(float(q.get("head_y", 560)) - m["top"] * k, 1))
    if q["style"] == "poster":
        d["paper"] = str(w / "paper.png"); crumple(d["paper"], int(q.get("seed", 5)))
    r = subprocess.run(["node", str(HERE / "render.cjs"), f"{HERE.parent / 'templates/cover-cutout.html'}?" + urlencode({"style": q["style"], "data": json.dumps(d)}),
                        "--still", "0", "--size", "2160x3840", "--out", a.out], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    print("wrote", a.out)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True)
x = s.add_parser("prep"); x.add_argument("frame"); x.add_argument("--work", required=True); x.add_argument("--name", required=True); x.add_argument("--bw", action="store_true"); x.set_defaults(f=prep)
x = s.add_parser("make"); x.add_argument("params"); x.add_argument("--work", required=True); x.add_argument("--out", required=True); x.set_defaults(f=make)
if __name__ == "__main__":
    a = p.parse_args(); a.f(a)
