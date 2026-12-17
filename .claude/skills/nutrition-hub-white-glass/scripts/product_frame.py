#!/usr/bin/env python3
"""
Product image: the frame-escape post, the house look for every product image (owner, 2026-12-04: "Save this for in
future products image", after the MYO-PRO Muscle Pro post). A 4:5 post at 2160x2700:

  - a light ice stage with a soft glow top left
  - a white-rimmed card (rim 16, radius 44 at 1080 wide; lit rose top left to cool ice) with a deep ink studio inside
    and a cool spotlight behind the product; its faint vertical stripes are wanted (owner: "Add the faint vertical
    stripes"), so the studio is written without dither
  - the REAL product photo, cut out, centred, its lid breaking out over the card's top edge (frame escape), the big
    red word behind the lid
  - the product's base melts into a soft, mostly vertical blur in the centre of the card, behind the slam-lead line
    (owner: "blur creatine hcl + citrulline section (in the centre portion)"), then fades to ink for the slam
  - the words (templates/cover-9x16.html, Anton + Montserrat): lead = the brand, small and tracked at the top;
    punch = the product name, huge, red; slam_lead = the key ingredients, tracked; slam = one label feature, big white
  - the bottom plate: near-opaque white glass with the ORIGINAL logo, the phone and the handle, and the varied-diet
    line under it (CLAUDE.md 9)

Every word comes from the label (no claims the label doesn't make, no numbers without a unit and a source). The label
is never altered: the photo is only scaled (Lanczos) and cut out; the blur starts below the label's last line.

Steps (the work dir keeps every piece, so one step can be redone):
  cut     the product from a photo on near-white (per-row fill, soft edge, the white fringe taken out). A photo that
          already has transparency is used as it is.
     python3 product_frame.py cut photo.png --work work [--lid-arc 0.09]
       --lid-arc 0.09  draw the top 9% of the product from its outline's convex hull: for a lid whose top surface is
                       nearly white (tubs). Leave it off for bottles and pouches (a hull would fill beside the neck).
  frame   the picture without words: frame.png, front.png (the part above the card, RGBA, in front of the big word),
          frame_plate.png (with the contact plate and the note)
     python3 product_frame.py frame --work work [--k auto] [--bottom 0.727] [--blur 0.657,0.684] [--no-plate]
  render  the post from the template, 2160x2700
     python3 product_frame.py render --work work --lead MYO-PRO --punch "MUSCLE PRO" \\
         --slam-lead "CREATINE HCL + CITRULLINE" --slam CAFFEINE-FREE --out Product-Post.png
  make    all three in one go (the same options)
     python3 product_frame.py make photo.png --work work --lid-arc 0.0925 --lead MYO-PRO --punch "MUSCLE PRO" \\
         --slam-lead "CREATINE HCL + CITRULLINE" --slam CAFFEINE-FREE --out Product-Post.png

Layout (shares of the height; the Muscle Pro values are the defaults, and they rebuild that post pixel for pixel):
the product is scaled to stand 0.537 of the height (at most 0.62 of the width) with its base at --bottom 0.727; the
card top is at 0.305, so a tall product breaks out by about 0.115. The blur runs from 0.657 (sharp) to 0.684 (full), sigma 26 px, side-to-side 0.4 of that,
across the centre ±0.30 of the width; the fade to ink runs 0.66 to 0.71. The words: punch at y 0.026, lead 46 px,
slam_lead and slam at slam_y 0.672, slam 100 px. Check the blur zone on the result: if the label has a line lower
than 0.655 (for example a net weight), move the blur down (--blur 0.67,0.69) or the product up (--bottom).
"""
import argparse
import hashlib
import json
import private_brand  # noqa: E402  (the owner's phone and handle, from the private reels repo)
import subprocess
import sys
import urllib.parse as up
from pathlib import Path

import numpy as np
from PIL import Image

SK = Path(__file__).resolve().parents[1]
LOGO = SK / "assets/logo/nutrition-hub-logo.png"
LOGO_SHA = "1ceaeb7a9ca284fa859de4009237dc52d1827656518150a81f4de6922c20e28d"
FONTS = SK / "assets/fonts"
W, H = 2160, 2700


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def smooth(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def rrect(x0, y0, x1, y1, r):
    """Anti-aliased rounded rectangle coverage."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    qx, qy = np.abs(xx - cx) - (hx - r), np.abs(yy - cy) - (hy - r)
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return np.clip(0.5 - d, 0, 1)


# ---------------------------------------------------------------------------------------------------------- cut
def cmd_cut(a):
    import cv2
    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    src = Image.open(a.photo)
    if src.mode in ("RGBA", "LA") or "transparency" in src.info:
        al = np.asarray(src.convert("RGBA"))[..., 3]
        if al.min() < 250:
            src.convert("RGBA").save(work / "cutout.png")
            print("the photo has transparency: used as the cut-out →", work / "cutout.png")
            return
    I = np.asarray(src.convert("RGB")).astype(np.float32)
    border = np.concatenate([I[:4].reshape(-1, 3), I[-4:].reshape(-1, 3), I[:, :4].reshape(-1, 3), I[:, -4:].reshape(-1, 3)])
    if np.median(border.min(1)) < 235:
        sys.exit("the photo isn't on a near-white background: send a transparent PNG cut-out, or a photo on white")
    d = 255 - I.min(2)
    m = d > 6
    fill = np.zeros(m.shape, np.uint8)
    for y in range(m.shape[0]):                        # the product is convex in every row (tubs, bottles, pouches)
        r = np.nonzero(m[y])[0]
        if len(r) > 3:
            fill[y, r.min():r.max() + 1] = 1
    fill = cv2.morphologyEx(fill, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    inner = cv2.erode(fill, np.ones((3, 3), np.uint8), iterations=1).astype(np.float32)   # only the outermost px is soft
    band = cv2.dilate(fill, np.ones((3, 3), np.uint8), iterations=1).astype(np.float32) - inner
    al = np.maximum(inner, band * np.clip((d - 3) / 22, 0, 1))
    al = np.clip(cv2.GaussianBlur(al, (0, 0), 0.6), 0, 1) * cv2.dilate(fill, np.ones((3, 3), np.uint8))
    al[inner > 0] = 1
    if a.lid_arc > 0:
        # the lid's top arc from the outline's convex hull, anti-aliased at 8x (its top surface is nearly white)
        ys = np.nonzero(fill.any(1))[0]
        top = int(ys.min() + round(a.lid_arc * (ys.max() - ys.min())))
        hull = cv2.convexHull(cv2.findNonZero(fill[:top + 20]))
        S = 8
        big = np.zeros((m.shape[0] * S, m.shape[1] * S), np.uint8)
        cv2.fillPoly(big, [((hull.astype(np.float32) + 0.5) * S).astype(np.int32)], 255, lineType=cv2.LINE_AA)
        geo = cv2.resize(big, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        w = np.clip((top - np.arange(m.shape[0], dtype=np.float32)) / 10, 0, 1)[:, None]
        al = al * (1 - w) + geo * w
    rgb = I.copy()
    e = (al > 0.02) & (al < 0.999)
    rgb[e] = np.clip((I[e] - (1 - al[e, None]) * 255) / al[e, None], 0, 255)   # the white fringe out of the edge
    Image.fromarray(np.dstack([rgb, al * 255]).round().astype(np.uint8), "RGBA").save(work / "cutout.png")
    x, y, w_, h_ = cv2.boundingRect((al > 0.5).astype(np.uint8))
    print(f"cut → {work / 'cutout.png'}: product {w_}x{h_} at ({x},{y})")


# -------------------------------------------------------------------------------------------------------- frame
def cmd_frame(a):
    import cv2
    work = Path(a.work)
    S = W / 1080
    yy = (np.arange(H, dtype=np.float32)[:, None] + .5) / H
    xx = (np.arange(W, dtype=np.float32)[None, :] + .5) / W

    # stage: ice at the top to a cool mid grey at the card, a soft light top left
    t = smooth(yy / 0.62)
    stage = hexc("#EEF2F7") * (1 - t[..., None]) + hexc("#B9C4D1") * t[..., None]
    glow = np.exp(-(((xx - 0.18) / 0.55) ** 2 + ((yy - 0.05) / 0.35) ** 2))[..., None]
    stage = np.broadcast_to(stage, (H, W, 3)) * (1 - 0.6 * glow) + 0.6 * glow

    # card: white rim, lit rose top left → white → cool ice far corner
    x0, x1, y0 = 141, W - 141, round(a.card * H)
    rim, rad = 16 * S, 44 * S
    card = rrect(x0, y0, x1, H + 400, rad)[..., None]
    inner = rrect(x0 + rim, y0 + rim, x1 - rim, H + 400, rad - rim)[..., None]
    d = ((xx - x0 / W) + (yy - y0 / H)) / 2
    rimc = hexc("#FFF1EE") * (1 - smooth(d / 0.25)[..., None]) + np.ones(3, np.float32) * smooth(d / 0.25)[..., None]
    rimc = rimc * (1 - 0.5 * smooth((d - 0.35) / 0.3)[..., None]) + hexc("#DCE6F2") * 0.5 * smooth((d - 0.35) / 0.3)[..., None]

    # the studio inside: the ink ramp and a cool spotlight behind the product (no dither: its faint stripes stay)
    ti = smooth((yy - y0 / H) / (1 - y0 / H))
    studio = hexc("#3B5169") * (1 - ti[..., None]) + hexc("#151D27") * ti[..., None]
    spot = np.exp(-(((xx - 0.5) / 0.30) ** 2 + ((yy - 0.50) / 0.30) ** 2))[..., None]
    studio = np.broadcast_to(studio, (H, W, 3)) + (hexc("#C4D8F2") - studio) * 0.30 * spot

    # the product: scaled to stand --height of the frame (at most --max-width wide), centred, base at --bottom
    p = Image.open(work / "cutout.png").convert("RGBA")
    al = np.asarray(p)[..., 3]
    ys, xs = np.nonzero(al > 128)
    top, bot, cx = ys.min(), ys.max(), (xs.min() + xs.max()) / 2
    k = a.k if a.k != "auto" else None
    if k is None:
        k = min(a.height * H / (bot - top), a.max_width * W / (xs.max() - xs.min()))
        k = round(k, 3)
    else:
        k = float(k)
    if k > 1.0:
        print(f"note: the photo is upscaled ×{k:.2f}; for the sharpest label ask for a bigger photo "
              f"(the product at least {round(a.height * H)} px tall)")
    lid = round(a.bottom - (bot - top) * k / H, 3)
    if lid > a.card - 0.03:
        print(f"note: the product's top ({lid:.3f}) is barely above the card ({a.card}): little frame escape; "
              f"raise --bottom or the size")
    P = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    px0, py0 = round(W / 2 - cx * k), round(lid * H - top * k)
    if px0 < 0 or py0 < 0:
        sys.exit("the product runs off the canvas: lower --k or --height")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(P.crop((0, 0, min(P.width, W - px0), min(P.height, H - py0))), (px0, py0))
    L = np.asarray(layer, np.float32) / 255
    prod, pa = L[..., :3], L[..., 3:]

    inside = studio * (1 - pa) + prod * pa
    if a.blur:
        # the base melts into a soft, mostly vertical blur across the centre, behind the slam-lead line
        bs, bf = (float(v) for v in a.blur.split(","))
        sig = a.blur_sigma * W / 2160
        r0 = max(0, int(bs * H) - int(3 * sig) - 4)
        slab = np.ascontiguousarray(inside[r0:])
        want = smooth((yy[r0:] - bs) / (bf - bs)) * (1 - smooth((np.abs(xx - 0.5) - a.blur_halfwidth) / 0.07))
        want = (want * sig)[..., None]
        levels = [0.0] + [sig * f for f in (0.08, 0.16, 0.28, 0.45, 0.7, 1.0)]
        stack = [slab] + [cv2.GaussianBlur(slab, (0, 0), sigmaX=l * a.blur_x, sigmaY=l) for l in levels[1:]]
        bl = np.zeros_like(slab)
        for i in range(len(levels) - 1):
            lo, hi = levels[i], levels[i + 1]
            wgt = np.clip((want - lo) / (hi - lo), 0, 1)
            inb = ((want >= lo) & (want <= hi)).astype(np.float32)
            bl += inb * (stack[i] * (1 - wgt) + stack[i + 1] * wgt)
            want = np.where(inb > 0, -1.0, want)             # each pixel takes one interval only
        inside = np.array(inside)
        inside[r0:] = bl
    fs, ff = (float(v) for v in a.fade.split(","))
    fade = (0.92 * smooth((yy - fs) / (ff - fs)) ** 1.1)[..., None]
    inside = inside * (1 - fade) + hexc("#0E141B") * fade
    keep = np.clip(((y0 + rim + 0.006 * H) - (yy * H)) / (0.004 * H), 0, 1)[..., None]   # the escape
    frame = stage * (1 - card) + rimc * card
    frame = frame * (1 - inner) + inside * inner
    frame = frame * (1 - pa * keep) + prod * (pa * keep)
    Image.fromarray((np.clip(frame, 0, 1) * 255 + .5).astype(np.uint8)).save(work / "frame.png")
    front = np.dstack([prod, pa[..., 0] * keep[..., 0]])
    Image.fromarray((np.clip(front, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(work / "front.png")
    meta = {"k": k, "lid": round(lid, 4), "bottom": a.bottom, "card": a.card, "blur": a.blur, "fade": a.fade}
    (work / "frame.json").write_text(json.dumps(meta, indent=1))
    print(f"frame → {work / 'frame.png'}: product ×{k} ({P.width}x{P.height}), top {lid:.3f}, base {a.bottom}, "
          f"card {a.card}; blur {a.blur or 'off'}: the label's lowest line must sit above {float(a.blur.split(',')[0]) - 0.002 if a.blur else '-'}")
    if not a.no_plate:
        plate(a, work)


def plate(a, work):
    """The bottom contact plate (owner, 2026-12-04: "add nutrition hub logo and contact information in the bottom
    section"): near-opaque white glass, the ORIGINAL logo left, the phone and the handle right, the note under it."""
    if hashlib.sha256(LOGO.read_bytes()).hexdigest() != LOGO_SHA:
        sys.exit("the logo file is not the original: stop and ask the owner for it")
    c = lambda v: v / 2                                   # device px → CSS px (DPR 2)
    lw = c(a.logo_w); lh = lw * 1043 / 1508
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Montserrat";src:url("file://{FONTS}/Montserrat-Variable.ttf");font-weight:100 900}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;background:transparent;overflow:hidden}}
.g{{background-clip:text;-webkit-background-clip:text;color:transparent;display:inline-block;padding:.12em .2em;margin:-.12em -.2em}}
.ink{{background-image:linear-gradient(180deg,#46668C 0%,#202B38 55%,#121922 100%)}}
.slate{{background-image:linear-gradient(180deg,#7C90A6 0%,#596879 100%)}}
.white{{background-image:linear-gradient(180deg,#FFFFFF 0%,#FFFFFF 40%,#D6E3F2 100%)}}
.plate{{position:absolute;left:{c(232)}px;right:{c(232)}px;top:{c(a.plate_top)}px;height:{c(a.plate_h)}px;border-radius:24px;
  background:linear-gradient(135deg,rgba(255,244,242,.97) 0%,rgba(255,255,255,.97) 38%,rgba(234,240,246,.96) 100%);
  border:1.5px solid rgba(255,255,255,.95);display:flex;align-items:center;justify-content:center;gap:34px;padding:0 36px}}
.plate img{{width:{lw}px;height:{lh}px;margin-top:{-0.14 * lh / 2:.1f}px;margin-bottom:{-0.04 * lh / 2:.1f}px;display:block}}
.div{{width:1.5px;align-self:stretch;margin:34px 0;background:linear-gradient(180deg,rgba(32,43,56,0),rgba(32,43,56,.16),rgba(32,43,56,0))}}
.col{{display:flex;flex-direction:column;gap:14px}}
.row{{display:flex;align-items:center;gap:16px}}
.ic{{width:46px;height:46px;border-radius:50%;flex:none;display:grid;place-items:center;
  background:linear-gradient(135deg,#46668C,#202B38 60%,#121922)}}
.ic svg{{width:24px;height:24px}}
.ph{{font:700 44px/1.1 Montserrat;white-space:nowrap;font-variant-numeric:tabular-nums;letter-spacing:.01em}}
.hd{{font:600 32px/1.2 Montserrat;white-space:nowrap;letter-spacing:.01em}}
.note{{position:absolute;left:0;right:0;top:{c(a.note_y)}px;text-align:center;font:500 28px/1.3 Montserrat}}
</style></head><body>
<div class="plate">
  <img src="file://{LOGO}" alt="Nutrition Hub logo">
  <div class="div"></div>
  <div class="col">
    <div class="row"><span class="ic"><svg viewBox="0 0 24 24"><path fill="#fff" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25c1.1.37 2.3.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></span>
      <span class="ph g ink">{a.phone}</span></div>
    <div class="row"><span class="ic" style="font:700 26px/1 Montserrat;color:#fff;padding-bottom:3px">@</span>
      <span class="hd g slate">{a.handle.lstrip("@")}</span></div>
  </div>
</div>
<div class="note"><span class="g white">{a.note}</span></div>
<script>window.__ready=Promise.all([document.fonts.load('700 46px "Montserrat"'),document.fonts.load('600 32px "Montserrat"'),
document.fonts.load('500 28px "Montserrat"'),...[...document.images].map(i=>i.decode())]);</script>
</body></html>"""
    (work / "plate.html").write_text(html)
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const [html, png] = process.argv.slice(1);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  await p.goto('file://' + html); await p.evaluate(() => window.__ready);
  const r = await p.evaluate(() => { const q = s => document.querySelector(s).getBoundingClientRect();
    const col = q('.col'), pl = q('.plate'), img = q('.plate img');
    return { plate: [pl.left, pl.top, pl.right, pl.bottom], col: [col.left, col.top, col.right, col.bottom],
             logo: [img.left, img.top, img.right, img.bottom] }; });
  await p.screenshot({ path: png, omitBackground: true }); await b.close(); console.log(JSON.stringify(r));
})().catch(e => { console.error(e); process.exit(1); });
"""
    r = subprocess.run(["node", "-e", js, str((work / "plate.html").resolve()), str((work / "plate.png").resolve())],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    box = json.loads(r.stdout.strip().splitlines()[-1])
    fr = Image.open(work / "frame.png").convert("RGBA")
    fr.alpha_composite(Image.open(work / "plate.png").convert("RGBA"))
    fr.convert("RGB").save(work / "frame_plate.png")
    print("plate →", work / "frame_plate.png", {k: [round(v * 2) for v in b] for k, b in box.items()})


# ------------------------------------------------------------------------------------------------------- render
def cmd_render(a):
    work = Path(a.work).resolve()
    bg = work / ("frame.png" if a.no_plate else "frame_plate.png")
    q = {"bg": str(bg), "front": str(work / "front.png"), "pair": "sans", "tone": "ink", "punch_style": "slam",
         "punch_tone": "red-deep", "slam_tone": "light", "lead_px": "46", "y": "0.026", "slam_y": "0.672",
         "slam_px": "100", "lead": a.lead, "punch": a.punch, "slam_lead": a.slam_lead, "slam": a.slam}
    for kv in a.set or []:
        key, _, val = kv.partition("=")
        q[key] = val
    out = Path(a.out).resolve()
    r = subprocess.run(["node", str(SK / "scripts/render.cjs"), f"{SK / 'templates/cover-9x16.html'}?{up.urlencode(q)}",
                        "--still", "0", "--size", f"{W}x{H}", "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    im = Image.open(out)
    print(f"post → {out} ({im.width}x{im.height}); look at it full size: the lid over the big word, the label sharp "
          f"above the blur, the slam lines clear")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cut_args(p):
        p.add_argument("--lid-arc", dest="lid_arc", type=float, default=0.0,
                       help="draw this top share of the product from its convex hull (tubs with a white lid: about 0.09; Muscle Pro 0.0925)")

    def frame_args(p):
        p.add_argument("--k", default="auto", help="scale of the photo (auto: --height of the frame)")
        p.add_argument("--height", type=float, default=0.537, help="the product's height, share of the frame")
        p.add_argument("--max-width", dest="max_width", type=float, default=0.62)
        p.add_argument("--bottom", type=float, default=0.727, help="the product's base, share of the height")
        p.add_argument("--card", type=float, default=0.305, help="the card's top edge, share of the height")
        p.add_argument("--fade", default="0.66,0.71", help="the fade to ink: start,full")
        p.add_argument("--blur", default="0.657,0.684", help="the centre blur: start (sharp),full; '' for none")
        p.add_argument("--blur-sigma", dest="blur_sigma", type=float, default=26, help="px at 2160 wide")
        p.add_argument("--blur-x", dest="blur_x", type=float, default=0.4, help="side-to-side share of the blur")
        p.add_argument("--blur-halfwidth", dest="blur_halfwidth", type=float, default=0.30, help="share of the width")
        p.add_argument("--no-plate", dest="no_plate", action="store_true", help="no contact plate and note")
        p.add_argument("--plate-top", dest="plate_top", type=float, default=2160)
        p.add_argument("--plate-h", dest="plate_h", type=float, default=370)
        p.add_argument("--logo-w", dest="logo_w", type=float, default=440)
        p.add_argument("--note-y", dest="note_y", type=float, default=2584)
        p.add_argument("--phone", default=private_brand.get("phone"))
        p.add_argument("--handle", default=private_brand.get("handle"))
        p.add_argument("--note", default="Supplements add to a varied diet; they don't replace it.")

    def render_args(p):
        p.add_argument("--lead", required=True, help="the brand, small and tracked (from the label)")
        p.add_argument("--punch", required=True, help="the product name, the big red word")
        p.add_argument("--slam-lead", dest="slam_lead", required=True, help="the key ingredients (from the label)")
        p.add_argument("--slam", required=True, help="one label feature, big and white")
        p.add_argument("--set", action="append", help="any other cover-9x16.html query key=value (e.g. slam_px=120)")
        p.add_argument("--out", required=True)

    c = sub.add_parser("cut"); c.add_argument("photo"); c.add_argument("--work", required=True); cut_args(c)
    f = sub.add_parser("frame"); f.add_argument("--work", required=True); frame_args(f)
    r = sub.add_parser("render"); r.add_argument("--work", required=True); render_args(r)
    r.add_argument("--no-plate", dest="no_plate", action="store_true")
    m = sub.add_parser("make"); m.add_argument("photo"); m.add_argument("--work", required=True)
    cut_args(m); frame_args(m); render_args(m)
    a = ap.parse_args()
    if a.cmd == "cut":
        cmd_cut(a)
    elif a.cmd == "frame":
        cmd_frame(a)
    elif a.cmd == "render":
        cmd_render(a)
    else:
        cmd_cut(a); cmd_frame(a); cmd_render(a)


if __name__ == "__main__":
    main()
