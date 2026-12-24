#!/usr/bin/env python3
"""Instagram product posts that adapt to the product (owner, 2026-12-24: nine reference posts, "Take information from
the product", "make them flexible accordingly the product", "Use only English for the instagram post"). templates/product-post.html draws them at 4:5, 2160x2700.

    python3 product_post.py new photo.jpg --work work          # cut the product out, read its colours, write product.json
    python3 product_post.py make work/product.json             # all the styles the facts allow, plus one labelled sheet
    python3 product_post.py make work/product.json --styles room,side

Styles: pill (breaks out of a wide pill, thin type), room (the label's colour, big word behind the lid, glass cards),
side (tall panel, sideways word, list), question (stacked question, three circles, one or two products),
number (sideways number, its unit, a ring of light), spot (one product in a pool of light, a fact on each side), tilt (the
pack leaning with a long shadow, tags pinned to its edge), rings (paper and rings, three stepping words, a round close-up).

What adapts by itself: the product's size and place (from the cut-out's width / height), the colours
(the label's key colour and its dark partner; white or ink words by contrast), the type (each line shrinks to its
place) and the glass cards (they stand beside the product, never on the label). Words: English only, and ONLY what the label says; fill them in product.json.

product.json keys (leave one out and its piece, or its style, is left out):
  products   [{"photo", "cut", "key", "panel"}]  one, or two for `question` ("cut" = your own transparent PNG)
  brand, name, line, word, short     "ALLMAX", "Creatine", "ALLMAX Essentials", the big word, the side-panel word
  headline   ["No added flavors", "or sweeteners."]          pill
  facts      [["400 g", "net weight", "weight"], ...]        pill, room, question; icons: scoop weight tub taste bolt leaf check star pill
  features   [["Free scoop", "scoop"], ...]                  number (2; left out = the first two facts)
  points     ["100 servings", ...]  callout ["7X concentrated", "vs monohydrate (label)"]     side
  question   ["Which", "Creatine", "for you?"]  circles [["ALLMAX", "line", "line"], ...]
  number     ["400", "GRAM"]
  title      ["Creatine HCl", "100 servings"]                spot: the bold line and the light one
  inside     ["What’s", "INSIDE", "the tub"]                 tilt: the leaning title; its tags are the first 4 points
  blend      "behind" (default: the big words mix into the background, an echo behind them, the pack in front) or "normal"
  bg         "white" (default: white with a soft hue of the pack) or "colour" (the strong room)
  closing    ["One tub.", "100 servings."]                  tilt: the line under the pack, two colours (default: the first fact)
  three      ["Scoop", "Shake", "Repeat"]                    rings; around: the words round the window; focus [x, y] and
             zoom: which part of the label the window shows (0..1 of the product, 1.15: a whole word or picture, never half a word)
  price, price_note   only the owner's own price; room and side show it
  key, panel          your own colours instead of the label's;  note, source   the two small lines
"""
import argparse
import hashlib
import json
import subprocess
import sys
import urllib.parse as u
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
STYLES = {"pill": ("headline", "facts"), "room": ("word", "facts"), "side": ("brand", "points"), "question": ("question",), "number": ("number",),
          "spot": ("title", "facts"), "tilt": ("inside", "points"), "rings": ("three", "facts")}
NAMES = {"pill": "Pill", "room": "Colour room", "side": "Side panel", "question": "Big question", "number": "Sideways number", "spot": "Spotlight", "tilt": "Leaning pack", "rings": "Rings"}


def cut(photo, out, up_to=1800):
    """The product on its own, never altered: a transparent PNG is used as it is; anything else is cut with BiRefNet-lite
    (MIT) and its edge refined on the full photo, then enlarged (Lanczos, brightness-only sharpening) to `up_to` px high."""
    im = Image.open(photo)
    if im.mode in ("RGBA", "LA") or "transparency" in im.info:
        rgba = np.asarray(im.convert("RGBA")).astype(np.float32)
        a, f = rgba[..., 3] / 255, rgba[..., :3]
        if a.min() > .9:
            im = im.convert("RGB")
    if im.mode not in ("RGBA", "LA") and "transparency" not in im.info:
        import cover_frame
        f = np.asarray(im.convert("RGB")).astype(np.float32)
        tmp = Path(out).with_suffix(".src.png")
        Image.fromarray(f.astype(np.uint8)).save(tmp)
        a = cover_frame.still_matte(tmp, Path(out).with_suffix(".matte.png"))
        # a hard product has a hard edge: tighten the soft matte, keep the largest piece (no splash drops, no props)
        a = np.clip((a - .35) / .4, 0, 1)
        n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), 8)
        if n < 2:
            sys.exit("no product found in the photo: send a clear front photo, or a transparent PNG as \"cut\"")
        big = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        cnt, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)      # no holes inside a pack
        solid = cv2.drawContours(np.zeros_like(big), cnt, -1, 1, -1)
        a = np.maximum(a * cv2.dilate(solid, np.ones((3, 3), np.uint8)), cv2.erode(solid, np.ones((5, 5), np.uint8))).astype(np.float32)
        for p in (tmp, Path(out).with_suffix(".matte.png")):
            p.unlink(missing_ok=True)
    ys, xs = np.nonzero(a > .03)
    p = 4
    y0, y1, x0, x1 = max(0, ys.min() - p), ys.max() + p, max(0, xs.min() - p), xs.max() + p
    f, a = f[y0:y1, x0:x1], a[y0:y1, x0:x1]
    k = max(1.0, min(2.6, up_to / a.shape[0]))
    if k > 1:
        n = (round(a.shape[1] * k), round(a.shape[0] * k))
        f = cv2.resize(f, n, interpolation=cv2.INTER_LANCZOS4)
        a = np.clip(cv2.resize(a, n, interpolation=cv2.INTER_CUBIC), 0, 1)
        y = f.mean(2)
        f = f + (np.clip(.6 * (y - cv2.GaussianBlur(y, (0, 0), .8 * k)), -20, 20) * (cv2.erode((a > .99).astype(np.uint8), np.ones((9, 9), np.uint8))))[..., None]
    inn = (a > .985).astype(np.float32)                                 # the old background's colour out of the edge
    e = (a > 0) & (a <= .985)
    num, den = cv2.GaussianBlur(f * inn[..., None], (0, 0), 2.4), cv2.GaussianBlur(inn, (0, 0), 2.4)
    ok = e & (den > .01)
    f[ok] = num[ok] / den[ok][:, None]
    out = Path(out)
    im = Image.fromarray(np.dstack([np.clip(f, 0, 255), a * 255]).round().astype(np.uint8), "RGBA")
    im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()).save(out)
    if k > 1.6:
        print(f"note: the photo is small, enlarged {k:.1f}x; a bigger one would be sharper")
    return out


def colours(cut_png):
    """The label's key colour (the most area x colourfulness) and its dark partner, from the cut-out."""
    im = Image.open(cut_png)
    im.thumbnail((360, 360))
    px = np.asarray(im.convert("RGBA")).reshape(-1, 4)
    px = px[px[:, 3] > 250][:, :3]
    lab = cv2.cvtColor(px[None].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[0]
    cv2.setRNGSeed(7)
    _, lb, c = cv2.kmeans(lab, 9, None, (3, 60, .1), 4, cv2.KMEANS_PP_CENTERS)
    share = np.bincount(lb.ravel(), minlength=9) / len(lb)
    chroma = np.hypot(c[:, 1], c[:, 2])
    hexa = lambda v: "#" + "".join(f"{int(round(max(0, min(1, x)) * 255)):02X}" for x in cv2.cvtColor(v[None, None].astype(np.float32), cv2.COLOR_LAB2RGB)[0, 0])
    score = share ** .6 * np.clip(chroma - 14, 0, None) * np.clip(c[:, 0] / 38, .25, 1)      # near-black "colour" is noise
    out = {}
    if score.max() > 4:
        k = int(np.argmax(score))
        out["key"] = hexa(c[k])
        dark = [i for i in range(9) if share[i] > .05 and 10 < c[i, 0] < 34 and 3.5 < chroma[i] and i != k]
        if dark:
            out["panel"] = hexa(c[max(dark, key=lambda i: share[i])])
    return out       # a black or white pack with no colour: the template's Logo Red


def cmd_new(a):
    w = Path(a.work)
    w.mkdir(parents=True, exist_ok=True)
    c = cut(a.photo, w / "cut.png")
    col = colours(c)
    pj = w / "product.json"
    if pj.exists():
        d = json.loads(pj.read_text())
        d["products"][0].update(photo=str(Path(a.photo).resolve()), cut="cut.png")
    else:
        d = {"products": [{"photo": str(Path(a.photo).resolve()), "cut": "cut.png"}], **col, "brand": "", "name": "", "line": "", "word": "", "short": "",
             "headline": [], "facts": [], "points": [], "callout": [], "question": [], "circles": [], "number": [], "title": [], "inside": ["What’s", "INSIDE", "the tub"], "three": ["Scoop", "Shake", "Repeat"], "around": "", "features": [], "price": ""}
    pj.write_text(json.dumps(d, indent=1, ensure_ascii=False))
    W, H = Image.open(c).size
    print(f"cut {W}x{H}, colours {col or 'none on the label: Logo Red'} → {c}\nnow fill {pj} with the label's own words, then: product_post.py make {pj}")


def cmd_make(a):
    import product_frame
    if hashlib.sha256(product_frame.LOGO.read_bytes()).hexdigest() != product_frame.LOGO_SHA:
        sys.exit("the logo file is not the original: stop and ask the owner for it")
    pj = Path(a.config).resolve()
    d = json.loads(pj.read_text())
    for i, p in enumerate(d["products"]):
        c = pj.parent / p.get("cut", f"cut{i + 1}.png")
        if not c.exists():
            cut(p["photo"], c)
        p["cut"] = str(c)
        auto = colours(c)
        p.setdefault("key", auto.get("key", "#D30204"))
    auto = colours(d["products"][0]["cut"])
    for k in ("key", "panel"):
        if not d.get(k) and auto.get(k):
            d[k] = auto[k]
    asked = a.styles.split(",") if a.styles else list(STYLES)
    if bad := [s for s in asked if s not in STYLES]:
        sys.exit(f"no style called {', '.join(bad)}: use {', '.join(STYLES)}")
    out = Path(a.out) if a.out else pj.parent
    out.mkdir(parents=True, exist_ok=True)
    todo = []
    for s in asked:
        if miss := [k for k in STYLES[s] if not d.get(k)]:
            print(f"{s}: left out, product.json has no {', '.join(miss)}")
        else:
            todo.append(s)
    q = lambda s: u.urlencode({"style": s, "data": json.dumps(d, ensure_ascii=False)})
    ps = [(s, subprocess.Popen(["node", str(HERE / "render.cjs"), f"{SKILL / 'templates/product-post.html'}?{q(s)}", "--still", "0", "--size", "2160x2700",
                                "--ss", "1" if a.draft else "2", "--out", str(out / f"{a.name}-{s}.png")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for s in todo]
    bad = 0
    for s, p in ps:
        log = p.communicate()[0]
        iss = [l for l in log.splitlines() if "[issue]" in l]
        bad += len(iss) + bool(p.returncode)
        print(f"{s}: " + ("FAILED\n" + log[-800:] if p.returncode else "ok" if not iss else "CHECK\n  " + "\n  ".join(iss)))
    done = [s for s in todo if (out / f"{a.name}-{s}.png").exists()]
    if len(done) > 1:
        cols = min(3, len(done))
        rows = -(-len(done) // cols)
        sh = Image.new("RGB", (cols * 876 + 12, rows * 1170 + 10), "#E9ECEF")
        dr = ImageDraw.Draw(sh)
        fo = ImageFont.truetype(str(SKILL / "assets/fonts/NHDisplay-Bold.otf"), 40)
        for i, s in enumerate(done):
            left = 12 + (i % cols) * 876 + (0 if i // cols < rows - 1 or len(done) % cols == 0 else (cols - len(done) % cols) * 438)
            dr.text((left + 6, i // cols * 1170 + 18), f"{i + 1}  {NAMES[s]}", font=fo, fill="#121418")
            sh.paste(Image.open(out / f"{a.name}-{s}.png").convert("RGB").resize((864, 1080), Image.LANCZOS), (left, i // cols * 1170 + 80))
        sh.save(out / f"{a.name}-sheet.png")
        print("sheet →", out / f"{a.name}-sheet.png")
    sys.exit(1 if bad else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("photo"); n.add_argument("--work", required=True); n.set_defaults(f=cmd_new)
    m = sub.add_parser("make"); m.add_argument("config"); m.add_argument("--styles"); m.add_argument("--out"); m.add_argument("--name", default="Post")
    m.add_argument("--draft", action="store_true", help="faster, no supersampling"); m.set_defaults(f=cmd_make)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
