#!/usr/bin/env python3
"""Falling Tubs: a 3:4 product post (owner, 2027-01-02: "Use the same theme style", "adopt that idea for future use").

    python3 falling_post.py make post.json --out post.png       # 2160x2880 PNG and a 1080x1440 JPG beside it

post.json
  scene   a photo of the packs already falling. It keeps its own light and shadows, so nothing looks pasted.
          erase: [[x0, y0, x1, y1], ...] in the photo's pixels: words of the ad to take off the plain background. The boxes must
          not touch a pack.
  packs   or your own cut-outs (product_post.py cut): [{"cut", "x", "y", "h", "rot", "blur", "keep", "rim"}, ...] at 1080x1440, the far ones first.
          Three or more flavours look best; let one or two leave the frame. key, light, dark: the room's colours
  glass   [light, second light]: the floating style, a colour room behind real ribbed glass; base [top, bottom]: the room's colours;
          a pack with "behind": true floats behind the glass. The foot turns to frosted white glass (the logo's black KHANNA needs a light ground).
  lines   three short lines, only words from the label;  top, width: their place
  slogan  [dark half, coloured half], cta: one line;  the logo is the original file, the contact comes from brand-private.json

The label is never redrawn: a small photo is enlarged plainly. AI sharpening was tested and bends small letters.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import private_brand  # noqa: E402


def fill(im, boxes):
    """The plain background under the erased words, grown smoothly from the pixels around all the boxes together (Laplace,
    solved small first, then finer), with a trace of grain so it doesn't look painted."""
    if not boxes:
        return im
    f = im.astype(np.float32)
    m = np.zeros(f.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boxes:
        m[max(0, y0):y1, max(0, x0):x1] = 1
    soft = cv2.GaussianBlur(f, (0, 0), 1)
    p = None
    for k in (16, 8, 4, 2, 1):
        n = (max(4, f.shape[1] // k), max(4, f.shape[0] // k))
        q = cv2.resize(m.astype(np.float32), n, interpolation=cv2.INTER_AREA) > .01
        w = cv2.resize((m == 0).astype(np.float32), n, interpolation=cv2.INTER_AREA)[..., None]
        g = cv2.resize(soft * (m == 0)[..., None], n, interpolation=cv2.INTER_AREA) / np.maximum(w, 1e-3)
        p = np.where(q[..., None], cv2.resize(p, n) if p is not None else g[~q].mean(0), g).astype(np.float32)
        for _ in range(400):
            e = np.pad(p, ((1, 1), (1, 1), (0, 0)), "edge")
            p[q] = ((e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4)[q]
    p += np.random.default_rng(1).normal(0, .8, f.shape[:2])[..., None]
    return np.clip(np.where(m[..., None] > 0, p, f), 0, 255).astype(np.uint8)


def scene(d, out):
    im = cv2.imread(d["scene"])
    if im is None:
        sys.exit(f"cannot read {d['scene']}")
    im = fill(im, d.get("erase", []))
    k = 2280 / im.shape[1]
    if k > 1:
        im = cv2.fastNlMeansDenoisingColored(im, None, 2, 4, 5, 15)
    u = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA).astype(np.float32)
    if k > 1:
        y = u.mean(2)
        d_ = cv2.GaussianBlur(np.abs(y - cv2.GaussianBlur(y, (0, 0), k)), (0, 0), 2 * k)   # how busy each place is
        busy = np.clip((cv2.dilate(d_, np.ones((int(5 * k),) * 2, np.uint8)) - 1.2) / 1.5, 0, 1)
        busy = cv2.GaussianBlur(busy, (0, 0), 2 * k)[..., None]
        u += busy * np.clip(.7 * (y - cv2.GaussianBlur(y, (0, 0), .75 * k)), -22, 22)[..., None]
        flat = cv2.GaussianBlur(u, (0, 0), 2.5 * k) + np.random.default_rng(2).normal(0, 1.3, y.shape)[..., None]
        u = u * busy + flat * (1 - busy)                     # the plain room without the small file's ripples
    if k > 1.6:
        print(f"note: the photo is small, enlarged {k:.1f}x; a bigger one would be sharper")
    if u.shape[0] < 2230:
        print("note: the photo is wider than square: its foot ends above the white panel")
    cv2.imwrite(str(out), np.clip(u, 0, 255).astype(np.uint8))


SAID = []


def grade(f, al, name):
    """Colour grading, measured on each pack (owner, 2027-01-02: "Always check Colour grading of everything"): washed-out blacks go
    down to a real black, a colour cast on the dark neutrals comes out, and dark packs land on one level, so two photos look
    shot together. It never touches the hue of a printed colour and prints what it found."""
    lab = cv2.cvtColor(np.clip(f, 0, 255).astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    L, A, B = (lab[..., i] for i in range(3))
    m = al > .98
    lo = float(np.percentile(L[m], 1))
    b = float(np.clip(lo - 4, 0, 10))
    L = np.clip((L - b) * 100 / (100 - b), 0, 100)
    say = f"{Path(name).stem}: black {lo:.0f} to {lo - b:.0f}"
    n = m & (np.hypot(A, B) < 9) & (L < 45)
    if n.sum() > .25 * m.sum():                               # a dark pack
        ca, cb, body = float(A[n].mean()), float(B[n].mean()), float(np.median(L[n]))
        w = np.exp(-(np.hypot(A, B) / 10) ** 2) * np.clip((70 - L) / 40, 0, 1)
        A, B = A - ca * w, B - cb * w
        L = L + float(np.clip(23 - body, -5, 5)) * np.exp(-((L - body) / 13) ** 2)
        say += f", body {body:.0f} to 23, cast {ca:+.1f}/{cb:+.1f} out"
    return cv2.cvtColor(np.dstack([L, A, B]).astype(np.float32), cv2.COLOR_LAB2BGR).clip(0, 1) * 255, say


def lit(p, d, out):
    """The room's light on a cut-out: a soft rim in the room's colour along its edge, so it sits in the room. The label's
    words and colours stay as they are. "keep" [x0, y0, x1, y1] (shares) shows only that part, for a prop in front of a pack:
    put the cut side behind the foot or another pack. "rim": 0 turns the light off, "grade": false the grading."""
    im = cv2.imread(str(p["cut"]), cv2.IMREAD_UNCHANGED)
    if im is None or im.shape[2] != 4:
        sys.exit(f"{p['cut']}: a transparent PNG is needed (product_post.py cut)")
    h, w = im.shape[:2]
    x0, y0, x1, y1 = p.get("keep", [0, 0, 1, 1])
    f, al = im[..., :3].astype(np.float32), im[..., 3].astype(np.float32) / 255
    def col(c):
        return np.array([int(c[i:i + 2], 16) for i in (5, 3, 1)], np.float32)
    if d.get("grade", True):
        f, say = grade(f, al, p["cut"])
        if say not in SAID:
            SAID.append(say)
            print("grade", say)
    if d.get("glass"):                                 # the glass glows with its second light on the left, its first on the right
        q = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
        c = (1 - q) * col(d["glass"][1]) + q * col(d["glass"][0])
    else:
        c = .65 * col(d.get("key", "#E3262B")) + .35 * col(d.get("light", "#FFC9C4"))
    k = h / 100
    m = int(4 * k)                                     # smooth the cut's small bumps, and sit just inside the old edge
    al = np.minimum(al, np.clip((cv2.GaussianBlur(np.pad(al, m), (0, 0), .45 * k)[m:-m, m:-m] - .56) * .9 * k + .5, 0, 1))
    e = al * np.clip(1 - 2 * (cv2.GaussianBlur(np.pad(al, int(4 * k)), (0, 0), 1.1 * k)[int(4 * k):-int(4 * k), int(4 * k):-int(4 * k)] - .5), 0, 1)
    e = (e * p.get("rim", .6))[..., None]
    f = 255 - (255 - f) * (255 - c * e) / 255
    o = np.dstack([f, al * 255])[round(y0 * h):round(y1 * h), round(x0 * w):round(x1 * w)]
    cv2.imwrite(str(out), np.clip(o, 0, 255).astype(np.uint8))
    return Path(out)


def glass_room(d, files, out):
    """Floating style: a colour room behind real ribbed glass (bg_glass.py's ray-traced plate). "glass": [light, second light] and
    "base": [top, bottom] are the room's colours. Packs with "behind": true float behind the pane: every rib is a lens that
    shows a wider slice than its own width, so shapes repeat softly from rib to rib as in real fluted glass. Returns the packs still in front."""
    from PIL import Image
    import bg_glass
    W, H, up = 2160, 2880, 2 * d.get("lift", 120)
    g = bg_glass.Glass("wave", size=(W, 3840), behind=False, colours=d["glass"])
    lin = lambda c: np.float32([(v / 255) ** 2.2 for v in bg_glass.hexrgb(c)[::-1]])
    light = sum(g.p[n] * np.float32(w) for n, w in g.weights(d.get("at", 2)).items())[up:up + H]
    y = light.sum(2)
    rib = y.sum(0) / np.maximum(cv2.GaussianBlur(y.sum(0)[None], (0, 0), 90)[0], 1e-6)      # the pane's own ribs, from the render
    a, b = (lin(c) for c in d.get("base", ["#B00F18", "#E8262C"]))
    v = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    room = np.broadcast_to(a * (1 - v) + b * v, (H, W, 3)).astype(np.float32)
    back = np.zeros((H, W, 4), np.float32)
    for p, f in zip(d["packs"], files):
        if p.get("behind"):
            i = Image.open(f).convert("RGBA")
            h = int(2 * p["h"])
            i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS).rotate(-p.get("rot", 0), Image.BICUBIC, expand=True)
            q = Image.new("RGBA", (W, H))
            q.paste(i, (round(2 * p["x"] - i.width / 2), round(2 * p["y"] - i.height / 2)))
            q = np.asarray(q).astype(np.float32) / 255
            n = np.dstack([q[..., 2::-1] ** 2.2 * q[..., 3:], q[..., 3]])
            back = n + back * (1 - n[..., 3:])
    if back[..., 3].any():
        back = cv2.GaussianBlur(back, (0, 0), d.get("haze", 26))      # soft: shapes and colours, no broken words beside ours
        back[..., :3] = back[..., :3] / (1 + 1.6 * back[..., :3])      # its white words calm down
        room = np.dstack([back[..., :3] * .8 + room * (1 - .68 * back[..., 3:]), back[..., 3]])
        dark = np.where((rib[2:-2] < np.minimum(rib[:-4], rib[4:])) & (rib[2:-2] <= rib[1:-3]) & (rib[2:-2] <= rib[3:-1]))[0] + 2
        pitch = 78.0                                            # a rib in the plate at this size; its phase from the dark joins
        ph = float(np.angle(np.exp(2j * np.pi * dark / pitch).sum()) / (2 * np.pi) * pitch) if len(dark) else 0
        x = np.arange(W, dtype=np.float32)
        mid = (np.floor((x - ph) / pitch) + .5) * pitch + ph
        m = np.repeat((mid + 2.2 * (x - mid))[None], H, 0).astype(np.float32)
        room = cv2.remap(room, m, np.repeat(np.arange(H, dtype=np.float32)[:, None], W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    light = light * (1 - .45 * room[..., 3:]) if room.shape[2] == 4 else light      # a pack blocks the light behind it
    o = room[..., :3] * (np.clip(rib, .25, 1.8) ** 1.1)[None, :, None] + light * d.get("glow", .9)
    o = bg_glass.tone(o * 1.1) + np.random.default_rng(1).normal(0, .006, (H, W, 1))
    cv2.imwrite(str(out), np.clip(o * 255, 0, 255).astype(np.uint8))
    return [{**p, "cut": f.as_uri()} for p, f in zip(d["packs"], files) if not p.get("behind")]


SHOT = """const{chromium}=require('playwright');const[,,u,o,j]=process.argv;(async()=>{const b=await chromium.launch();
const g=await b.newPage({viewport:{width:1080,height:1440},deviceScaleFactor:2});await g.addInitScript(require('fs').readFileSync(j,'utf8'));
await g.goto(u,{waitUntil:'load'});await g.waitForSelector('body[data-ready]',{timeout:20000});
if(await g.evaluate(()=>{const t=document.getElementById('t');return t.scrollWidth>t.clientWidth+1||t.offsetHeight>330}))console.log("WARN: the foot's text is too long");
await g.screenshot({path:o});await b.close()})().catch(e=>{console.error(e.message);process.exit(1)})"""


def make(d, out):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        if d.get("scene"):
            scene(d, t / "scene.png")
            d = {**d, "scene": (t / "scene.png").as_uri()}
        files = [lit(p, d, t / f"p{n}.png") for n, p in enumerate(d.get("packs", []))]
        if d.get("glass"):
            d = {**d, "packs": glass_room(d, files, t / "room.png"), "room": (t / "room.png").as_uri()}
        else:
            d["packs"] = [{**p, "cut": f.as_uri()} for p, f in zip(d.get("packs", []), files)]
        (t / "d.js").write_text(f"window.D={json.dumps(d)};window.NH_PRIVATE={json.dumps(private_brand.load())}", encoding="utf-8")
        (t / "shot.cjs").write_text(SHOT, encoding="utf-8")
        subprocess.run(["node", t / "shot.cjs", (HERE.parent / "templates/falling-tubs.html").as_uri(), Path(out).resolve(), t / "d.js"], check=True)
    im = cv2.imread(str(out))
    jpg = Path(out).with_suffix(".jpg")
    cv2.imwrite(str(jpg), cv2.resize(im, (1080, 1440), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print("wrote", out, "and", jpg)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cmd", choices=["make"])
    a.add_argument("json")
    a.add_argument("--out", default="falling-post.png")
    a = a.parse_args()
    make(json.load(open(a.json, encoding="utf-8")), a.out)
