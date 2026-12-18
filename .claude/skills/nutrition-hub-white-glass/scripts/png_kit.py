#!/usr/bin/env python3
"""
PNGs for the videos and posts, made here or taken from open, free sources (owner, 2026-12-18: "Add png skiils to
generate and add pngs from open free sources"). Every PNG gets a sidecar <png>.json with its source, licence and the
credit line when one is needed, and only sources free for business use are searched unless --credit-ok.

Sources (all fetched from the npm registry, cached once under ~/.cache/nh-png or $NH_PNG_CACHE):
  emoji3d     Microsoft Fluent Emoji 3D (MIT; @lobehub/fluent-emoji-3d): 3,390 glossy 3D emoji, 256 px
  fluent      Fluent Emoji, colour (MIT; @iconify-json/fluent-emoji): vectors, any size
  noto        Google Noto Emoji (Apache-2.0; @iconify-json/noto): vectors, any size
  lucide, tabler, ph, mdi, material-symbols, icon-park, healthicons   line and solid icons (ISC / MIT / Apache-2.0),
              any size, drawn in a brand colour or gradient (red, white, ink, or any #hex)
  twemoji, streamline-emojis   CC-BY-4.0: only with --credit-ok, and the credit goes in the post or video text
  (OpenMoji is CC-BY-SA, share-alike: not used.) Emoji names come from emojibase (MIT).

    python3 png_kit.py search "cold drink"                      # the best matches in every source, with licence
    python3 png_kit.py sheet "samosa, cold drink, dumbbell" --out options.png   # a picture of the options to show
    python3 png_kit.py get emoji3d:cup-with-straw --out cup.png              # the 3D emoji (512 px: --size 512)
    python3 png_kit.py get fluent:french-fries --size 1024 --out fries.png   # a colour emoji, sharp at any size
    python3 png_kit.py get lucide:dumbbell --size 512 --color red --out db.png   # an icon in Logo Red's gradient
    python3 png_kit.py cutout photo.jpg --out item.png         # a photo's subject on transparency (BiRefNet-lite)
    python3 png_kit.py draw drawing.svg --size 1024 --out art.png   # an original SVG drawing to PNG
    python3 png_kit.py get emoji3d:water-wave --emoji water    # also into assets/emoji for pro-kit / fx_pro --icons

The PNGs are transparent and trimmed to their content. The logo is never fetched or redrawn here (decision 1), and
no brand logos, app icons or other companies' marks come from these sets into a reel.
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
CACHE = Path(os.environ.get("NH_PNG_CACHE", Path.home() / ".cache" / "nh-png"))
REG = "https://registry.npmjs.org/"

ICONIFY = {   # set: licence, kind (colour sets keep their colours; mono sets take the brand colour), credit
    "fluent": ("fluent-emoji", "MIT", "colour", "Fluent Emoji by Microsoft (MIT)"),
    "noto": ("noto", "Apache-2.0", "colour", "Noto Emoji by Google (Apache-2.0)"),
    "lucide": ("lucide", "ISC", "mono", "Lucide icons (ISC)"),
    "tabler": ("tabler", "MIT", "mono", "Tabler Icons (MIT)"),
    "ph": ("ph", "MIT", "mono", "Phosphor Icons (MIT)"),
    "mdi": ("mdi", "Apache-2.0", "mono", "Material Design Icons (Apache-2.0)"),
    "material-symbols": ("material-symbols", "Apache-2.0", "mono", "Material Symbols by Google (Apache-2.0)"),
    "icon-park": ("icon-park", "Apache-2.0", "mono", "IconPark by ByteDance (Apache-2.0)"),
    "healthicons": ("healthicons", "MIT", "mono", "Health Icons (MIT)"),
    "twemoji": ("twemoji", "CC-BY-4.0", "colour", "Twemoji by Twitter and contributors, CC-BY 4.0"),
    "streamline-emojis": ("streamline-emojis", "CC-BY-4.0", "colour", "Streamline Emojis by Streamline, CC-BY 4.0"),
}
CREDIT_SETS = {"twemoji", "streamline-emojis"}
SEARCH_ORDER = ["emoji3d", "fluent", "noto", "healthicons", "lucide", "tabler", "ph", "material-symbols", "mdi", "icon-park"]
COLORS = {   # brand gradients, top to bottom (decision 5): Logo Red from the logo's H, white, ink
    "red": ["#EF0706", "#D30204", "#930102"], "white": ["#FFFFFF", "#F1F3F6", "#DDE2E8"], "ink": ["#2A2E35", "#121418", "#0B0D10"]}


def die(msg):
    sys.exit(f"png_kit: {msg}")


def npm_tarball(pkg):
    """The package's latest tarball, cached; its files are read in place (nothing extracted to disk)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    safe = pkg.replace("/", "__").replace("@", "")
    tgz = CACHE / f"{safe}.tgz"
    if not tgz.is_file():
        meta = subprocess.run(["curl", "-s", "-m", "30", REG + pkg + "/latest"], capture_output=True, text=True).stdout
        try:
            url = json.loads(meta)["dist"]["tarball"]
        except (ValueError, KeyError):
            die(f"couldn't read {pkg} from the npm registry")
        if not url.startswith(REG):
            die(f"unexpected tarball address for {pkg}")
        print(f"fetching {pkg} (once)…", file=sys.stderr)
        r = subprocess.run(["curl", "-s", "-f", "-m", "600", "-o", str(tgz) + ".part", url])
        if r.returncode:
            die(f"download of {pkg} failed")
        os.replace(str(tgz) + ".part", tgz)
    return tarfile.open(tgz)


def iconify(set_key):
    pkg = "@iconify-json/" + ICONIFY[set_key][0]
    idx = CACHE / f"iconify-{set_key}.json"
    if idx.is_file():
        return json.loads(idx.read_text())
    t = npm_tarball(pkg)
    data = json.load(t.extractfile("package/icons.json"))
    idx.write_text(json.dumps(data))
    return data


def emoji_names():
    idx = CACHE / "emojibase-en.json"
    if idx.is_file():
        return json.loads(idx.read_text())
    t = npm_tarball("emojibase-data")
    rows = json.load(t.extractfile("package/en/compact.json"))
    out = [{"label": r["label"], "hex": r["hexcode"].lower(), "tags": r.get("tags", [])} for r in rows if "hexcode" in r]
    idx.write_text(json.dumps(out))
    return out


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def emoji3d_file(hexcode):
    t = npm_tarball("@lobehub/fluent-emoji-3d")
    names = set(t.getnames())
    for h in (hexcode, hexcode.replace("-fe0f", ""), hexcode + "-fe0f"):
        n = f"package/assets/{h}.webp"
        if n in names:
            return Image.open(io.BytesIO(t.extractfile(n).read())).convert("RGBA")
    return None


# everyday words for the shop's reels -> the names the emoji and icon sets use
SYNONYMS = {"cold drink": "cup with straw soda soft drink", "soft drink": "cup with straw soda", "soda": "cup with straw",
            "chai": "teacup hot beverage", "tea": "teacup hot beverage", "coffee": "hot beverage", "gym": "weight lifting dumbbell",
            "workout": "weight lifting dumbbell", "roti": "flatbread", "dal": "curry", "rice": "cooked rice",
            "protein": "meat egg poultry", "shake": "cup with straw", "supplement": "pill capsule", "water": "droplet glass water",
            "sweat": "sweat droplets", "alcohol": "beer wine", "sleep": "sleeping zzz", "heart": "anatomical heart",
            "muscle": "flexed biceps", "fruit": "red apple banana", "vegetable": "broccoli leafy green", "junk food": "hamburger pizza french fries",
            "fried": "french fries", "egg": "egg cooking", "milk": "glass of milk", "salad": "green salad", "fire": "fire",
            "calories": "fire", "time": "alarm clock", "check": "check mark", "cross": "cross mark", "samosa": "samosa"}


def search(query, credit_ok=False, per=6):
    """Every source ranked by how many of the words (and their everyday synonyms) a name holds; whole-word hits
    rank above parts of words, shorter names above longer ones."""
    q = query.lower().strip()
    toks = [w for w in re.split(r"[^a-z0-9]+", (q + " " + SYNONYMS.get(q, "")).strip()) if w]
    if not toks:
        return []
    def score(name, extra=()):
        words = name.split("-")
        whole = sum(1 for t in set(toks) if t in words or t in extra)
        part = sum(1 for t in set(toks) if t not in words and any(len(t) > 3 and t in w for w in words))
        if not whole and not part:
            return 0
        return whole * 10 + part * 3 + (25 if name == slug(q) else 0) - len(words) * 0.7
    res = []
    rows = emoji_names()
    cand = sorted(((score(slug(r["label"]), r["tags"]), r) for r in rows), key=lambda x: -x[0])
    res += [("emoji3d", slug(r["label"]), s) for s, r in cand[:per] if s > 0]
    sets = SEARCH_ORDER[1:] + (sorted(CREDIT_SETS) if credit_ok else [])
    for k in sets:
        data = iconify(k)
        names = list(data["icons"]) + list(data.get("aliases", {}))
        best = sorted(((score(n), n) for n in names), key=lambda x: -x[0])[:per]
        res += [(k, n, s) for s, n in best if s > 0]
    own = sorted(Path(SKILL / "assets" / "emoji").glob("*.webp"))
    res = [("house", f.stem, 50.0) for f in own if slug(q) == f.stem or f.stem in toks] + res
    return res


def svg_of(set_key, name):
    data = iconify(set_key)
    icons, aliases = data["icons"], data.get("aliases", {})
    n, seen = name, 0
    while n not in icons and n in aliases and seen < 8:
        n, seen = aliases[n]["parent"], seen + 1
    if n not in icons:
        die(f"{set_key}:{name} not found; try: png_kit.py search {name.replace('-', ' ')}")
    ic = icons[n]
    w, h = ic.get("width", data.get("width", 16)), ic.get("height", data.get("height", 16))
    return w, h, ic["body"]


def paint(body, color):
    """A one-colour icon in a brand gradient or a flat colour; colour sets keep their own colours."""
    if color in COLORS:
        c = COLORS[color]
    elif re.fullmatch(r"#?[0-9a-fA-F]{6}", color or ""):
        c = ["#" + color.lstrip("#")] * 2
    else:
        c = COLORS["red"]
    stops = "".join(f'<stop offset="{i / (len(c) - 1):.2f}" stop-color="{v}"/>' for i, v in enumerate(c))
    grad = f'<defs><linearGradient id="nhg" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient></defs>'
    body = body.replace("currentColor", "url(#nhg)")
    # some sets draw in plain black or dark grey instead of currentColor (IconPark): those take the brand colour too
    body = re.sub(r'(fill|stroke)="(#000|#000000|black|#333|#333333|#2f2f2f)"', r'\1="url(#nhg)"', body, flags=re.I)
    return grad + body


def render_svgs(jobs):
    """[(svg_text, size_px, out_png)] rendered in one headless Chromium, transparent, then trimmed."""
    if not jobs:
        return
    with tempfile.TemporaryDirectory() as td:
        spec = []
        for i, (svg, size, out) in enumerate(jobs):
            p = Path(td) / f"{i}.html"
            p.write_text(f'<!doctype html><html><body style="margin:0;background:transparent">'
                         f'<div id="c" style="width:{size}px;height:{size}px">{svg}</div></body></html>')
            spec.append([str(p), size, str(Path(td) / f"{i}.png")])
        js = Path(td) / "r.cjs"
        js.write_text("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
                      "const p=await b.newPage({viewport:{width:64,height:64}});"
                      "for(const [f,s,o] of JSON.parse(process.argv[2])){await p.setViewportSize({width:s,height:s});"
                      "await p.goto('file://'+f);await p.locator('#c').screenshot({path:o,omitBackground:true});}"
                      "await b.close();})();")
        r = subprocess.run(["node", str(js), json.dumps(spec)], capture_output=True, text=True)
        if r.returncode:
            die("rendering failed: " + r.stderr[-600:])
        for (svg, size, out), (_, _, png) in zip(jobs, spec):
            trim(Image.open(png).convert("RGBA")).save(out)


def trim(im, pad=0.03):
    bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if not bb:
        return im
    im = im.crop(bb)
    p = int(max(im.size) * pad)
    out = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
    out.paste(im, (p, p))
    return out


def sidecar(out, **rec):
    Path(str(out) + ".json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))


def get(ref, size, color, out, credit_ok=False):
    if ":" not in ref:
        die("give source:name, e.g. emoji3d:cup-with-straw or lucide:dumbbell (png_kit.py search finds them)")
    src, name = ref.split(":", 1)
    if src == "house":
        f = SKILL / "assets" / "emoji" / f"{name}.webp"
        if not f.is_file():
            die(f"no house emoji {name}")
        im = Image.open(f).convert("RGBA")
        if size and size != im.width:
            im = im.resize((size, size), Image.LANCZOS)
        trim(im).save(out)
        sidecar(out, source="the skill's own emoji set (assets/emoji)", name=name, license="see assets/emoji/LICENSE.txt and emoji.json")
        return
    if src == "emoji3d":
        rows = {slug(r["label"]): r for r in emoji_names()}
        r = rows.get(slug(name))
        if not r:
            die(f"no emoji named {name}; try: png_kit.py search {name.replace('-', ' ')}")
        im = emoji3d_file(r["hex"])
        if im is None:
            die(f"{name} has no 3D version; try fluent:{slug(name)} (colour, any size)")
        if size and size != im.width:
            im = im.resize((size, size), Image.LANCZOS)
            if size > 256:
                print("note: the 3D emoji are drawn at 256 px; above that they soften (fluent: is sharp at any size)",
                      file=sys.stderr)
        trim(im).save(out)
        sidecar(out, source="Microsoft Fluent Emoji 3D (@lobehub/fluent-emoji-3d)", name=r["label"], unicode=r["hex"],
                license="MIT", credit="", note="free for business use; no credit needed")
        return
    if src not in ICONIFY:
        die(f"unknown source {src}: use emoji3d or one of {', '.join(ICONIFY)}")
    if src in CREDIT_SETS and not credit_ok:
        die(f"{src} is CC-BY: it needs a credit line in the post. Add --credit-ok to take it anyway.")
    pkg, lic, kind, credit = ICONIFY[src]
    w, h, body = svg_of(src, name)
    if kind == "mono":
        body = paint(body, color or "red")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%">{body}</svg>'
    render_svgs([(svg, size or 512, out)])
    sidecar(out, source=f"@iconify-json/{pkg}", name=name, license=lic,
            credit=credit if src in CREDIT_SETS else "", note="free for business use" + ("" if src not in CREDIT_SETS else "; put the credit in the post text"),
            color=(color or "red") if kind == "mono" else "own colours")


def cutout(photo, out):
    sys.path.insert(0, str(HERE))
    import cv2
    import numpy as np
    from cover_frame import still_matte
    with tempfile.TemporaryDirectory() as td:
        rgb = Image.open(photo).convert("RGB")
        src = Path(td) / "in.png"
        rgb.save(src)
        a = still_matte(src, Path(td) / "a.png")
        im = np.dstack([np.asarray(rgb), (np.clip(a, 0, 1) * 255).astype(np.uint8)])
        trim(Image.fromarray(im, "RGBA")).save(out)
    sidecar(out, source=f"cut out of {Path(photo).name} (BiRefNet-lite, MIT)", license="the photo's own",
            note="only photos the owner took or has the right to use; products stay unaltered (decision 21)")
    _ = cv2


def draw(svg_file, size, out):
    svg = Path(svg_file).read_text(encoding="utf-8")
    svg = re.sub(r"<svg\b", '<svg width="100%" height="100%"', svg, count=1) if "width=\"100%\"" not in svg else svg
    render_svgs([(svg, size, out)])
    sidecar(out, source=f"original drawing ({Path(svg_file).name})", license="the owner's", credit="")


def sheet(queries, out, credit_ok=False):
    """The top matches for each word, one row each, labelled with source and licence: a picture to choose from."""
    from PIL import ImageDraw, ImageFont
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for q in [x.strip() for x in queries.split(",") if x.strip()]:
            hits = search(q, credit_ok, per=2)[:8]
            cells, jobs = [], []
            for i, (src, name, _) in enumerate(hits):
                p = Path(td) / f"{slug(q)}-{i}.png"
                if src in ("emoji3d", "house"):
                    try:
                        get(f"{src}:{name}", 256, None, p)
                    except SystemExit:
                        continue
                else:
                    w, h, body = svg_of(src, name)
                    if ICONIFY[src][2] == "mono":
                        body = paint(body, "red")
                    jobs.append((f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%">{body}</svg>', 256, p))
                cells.append((src, name, p))
            render_svgs(jobs)
            rows.append((q, [(s, n, Image.open(p)) for s, n, p in cells if Path(p).is_file()]))
    cw, ch = 200, 250
    W = 180 + cw * max(1, max((len(r[1]) for r in rows), default=1))
    img = Image.new("RGB", (W, ch * max(1, len(rows))), "white")
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype(str(SKILL / "assets/fonts/Geist-SemiBold.ttf"), 18)
        fs = ImageFont.truetype(str(SKILL / "assets/fonts/Geist-SemiBold.ttf"), 13)
    except OSError:
        f = fs = ImageFont.load_default()
    for r, (q, cells) in enumerate(rows):
        y = r * ch
        d.text((16, y + ch // 2 - 10), q, fill="#121418", font=f)
        for c, (src, name, im) in enumerate(cells):
            x = 180 + c * cw
            im = im.copy(); im.thumbnail((150, 150))
            img.paste(im, (x + (cw - im.width) // 2, y + 20 + (150 - im.height) // 2), im)
            lic = {"emoji3d": "MIT", "house": "ours"}.get(src) or ICONIFY[src][1]
            d.text((x + 10, y + 182), f"{src}:{name}"[:26], fill="#121418", font=fs)
            d.text((x + 10, y + 202), lic, fill="#5a6270", font=fs)
        d.line((0, y + ch - 1, W, y + ch - 1), fill="#e6e8ec")
    img.save(out)
    print("wrote", out)


def to_emoji(png, key):
    """Also save as assets/emoji/<key>.webp so pro-kit's ?emoji= and fx_pro.py --icons can use it by name."""
    dst = SKILL / "assets" / "emoji" / f"{key}.webp"
    im = Image.open(png).convert("RGBA")
    im.thumbnail((256, 256), Image.LANCZOS)
    canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    canvas.paste(im, ((256 - im.width) // 2, (256 - im.height) // 2), im)
    canvas.save(dst, "WEBP", quality=92)
    reg = SKILL / "assets" / "emoji" / "emoji.json"
    m = json.loads(reg.read_text())
    side = json.loads(Path(str(png) + ".json").read_text()) if Path(str(png) + ".json").is_file() else {}
    m[key] = side.get("unicode") or f"{side.get('source', 'png_kit')} ({side.get('license', '')})"
    reg.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    print("added", dst.name, "to assets/emoji")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--credit-ok", action="store_true")
    g = sub.add_parser("get"); g.add_argument("ref"); g.add_argument("--out"); g.add_argument("--size", type=int)
    g.add_argument("--color", help="mono icons: red (Logo Red gradient, default), white, ink or #hex")
    g.add_argument("--credit-ok", action="store_true"); g.add_argument("--emoji", help="also save as assets/emoji/<name>.webp")
    c = sub.add_parser("cutout"); c.add_argument("photo"); c.add_argument("--out", required=True)
    dr = sub.add_parser("draw"); dr.add_argument("svg"); dr.add_argument("--size", type=int, default=1024); dr.add_argument("--out", required=True)
    sh = sub.add_parser("sheet"); sh.add_argument("queries"); sh.add_argument("--out", default="png-options.png")
    sh.add_argument("--credit-ok", action="store_true")
    a = ap.parse_args()
    if a.cmd == "search":
        for src, name, sc in search(a.query, a.credit_ok):
            lic = {"emoji3d": "MIT", "house": "ours"}.get(src) or ICONIFY[src][1]
            print(f"{src}:{name:<40} {lic}")
    elif a.cmd == "get":
        out = a.out or f"{slug(a.ref.split(':', 1)[-1])}.png"
        get(a.ref, a.size, a.color, out, a.credit_ok)
        print("wrote", out, Image.open(out).size)
        if a.emoji:
            to_emoji(out, a.emoji)
    elif a.cmd == "cutout":
        cutout(a.photo, a.out); print("wrote", a.out)
    elif a.cmd == "draw":
        draw(a.svg, a.size, a.out); print("wrote", a.out)
    elif a.cmd == "sheet":
        sheet(a.queries, a.out, a.credit_ok)


if __name__ == "__main__":
    main()
