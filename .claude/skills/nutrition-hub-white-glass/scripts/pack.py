#!/usr/bin/env python3
"""
The publishing pack (owner, 2026-12-03; standing decision 16): after a reel's final render, a first draft of the
post text (Instagram Reel caption, YouTube Shorts title, description and tags, pinned comments). The reel cover comes
from cover_frame.py.
Only on the owner's ask (owner, 2026-12-13: the carousel "Don't make it in future"; the YouTube thumbnail only "when
I told you to make"): "thumbnail": true (or --thumbnail) renders the YouTube thumbnail (16:9, 3840x2160 JPG under
2 MB), "carousel": true (or --carousel) the Instagram carousel (4:5, 2160x2700 per slide, white and ice slides;
slide 1 from cover_frame.py crop). The slides are still drafted from the reel's cards, for the text's sources.

  python3 pack.py draft edit.json --out pack.json     a first pack.json from the reel's cards (read it, fix the words)
  python3 pack.py build pack.json --out pack          the text draft (+ the thumbnail / carousel when asked)

The draft reads the edit's cards in time order: a Big Scroll or a lockup becomes a headline slide, a number card
(bracket) a number slide with its source, panels a slide of tiles (an Echo Stack with the same source joins them),
and the CTA the last slide with the follow line and the varied-diet line. The words are the reel's own; the
draft never adds a number.

pack.json:
 {"handle": "(the private settings' handle)", "pair": "sans",            sans = Anton + Montserrat; inter = Inter only
  "carousel": false, "thumbnail": false,                       true only when the owner asks for one (2026-12-13)
  "slide1": "cover/Instagram-Carousel-1.png",                  carousel only: cover_frame.py crop (left out: no slide 1)
  "slides": [ {"kicker": "...", "title": ["line one", "line two"], "red": [1], "title_px": 150,
               "num": "3 g", "unit": "a day", "body": "...", "pills": ["Fish", "Chicken"],
               "tiles": [["≈ 750 g", "Tuna"]], "body2": "...", "cta": "Follow karo @...", "after": "...",
               "source": "...", "note": "..."} ],              every field optional; they stack in this order
  "thumb": {"frame_dir": "cover", "lead": "KI TUHANU PATA?", "punch": "CREATINE", "tail": "KHAANE VICH VI|HUNDA?"},
                                                               or "bg": a ready 16:9 picture instead of frame_dir
  "name": "Nutrition-Hub-Creatine-3g-Reel"}                    names the text file's table rows

Checks, carousel only (build stops on a FAIL): title lines wrap between words, and a word wider than the slide is set smaller; a
slide that still overflows, or needs titles under 72 px or body text under 30 px (at 1080 wide), fails. A slide with a number and no source line is a WARN, unless an earlier slide sources the same
number. The last slide must carry the varied-diet line when the reel is about a supplement (a WARN).
"""
import argparse
import html
import json
import private_brand  # noqa: E402  (the owner's handle, from the private reels repo)
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse as u
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "assets" / "fonts"
DIET = "Supplements balanced, varied diet di jagah nahi lainde. General jaankari, medical salah nahi."
SUPPLEMENT = re.compile(r"supplement|creatine|whey|protein powder|multivitamin|omega|bcaa|pre-?workout|capsule", re.I)


def die(msg):
    sys.exit(f"pack.py: {msg}")


# ---------------------------------------------------------------- draft
def params(template):
    page, _, q = template.partition("?")
    return page, {k: v[0] for k, v in u.parse_qs(q, keep_blank_values=True).items()}


def title_lines(text, n=2):
    """A headline split into two lines of about the same length (last line red)."""
    words = text.replace("|", " ").split()
    if len(words) < 2:
        return [text]
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def cmd_draft(a):
    e = json.load(open(a.edit))
    items = []                                                    # (start, kind, params)
    for o in e.get("overlays", []) + e.get("broll", []):
        page, q = params(o.get("template", ""))
        if "motion-kit" in page:
            items.append((float(o.get("start", 0)), q.get("scene"), q))
    for c in (e.get("lockups") or {}).get("cues", []):
        items.append((float(c["start"]), "lockup", c))
    items.sort(key=lambda x: x[0])
    handle = next((q.get("handle") for _, k, q in items if k == "cta" and q.get("handle")), private_brand.get("handle"))
    slides, tiles_by_src, cta = [], {}, None
    for i, (t, kind, q) in enumerate(items):
        if kind == "scroll":
            slides.append({"kicker": q.get("kicker", ""), "title": title_lines(q.get("text", "").rstrip(".")), "red": [1]})
        elif kind == "bracket":
            s = {"kicker": q.get("kicker", ""), "num": f"{q.get('num', '')} {q.get('unit', '')}".strip()}
            sub = q.get("sub", "")
            if sub:
                s["unit"] = sub.split(",")[0]
            if q.get("source"):
                s["source"] = q["source"]
            slides.append(s)
        elif kind == "panels":
            tl = [[v.strip(), k.strip()] for k, v in (p.split("|") for p in q.get("items", "").split(";") if "|" in p)]
            s = {"kicker": q.get("kicker", ""), "title": title_lines(q["title"]) if q.get("title") else ["(write the title)"], "red": [1],
                 "tiles": tl}                                    # never another reel's words (it once drafted the creatine title)
            if q.get("source"):
                s["source"] = q["source"]
                tiles_by_src[q["source"]] = s
            slides.append(s)
        elif kind == "echo":
            parts = [p.strip() for p in q.get("text", "").split("|")]
            if q.get("source") in tiles_by_src and len(parts) == 2:     # the Echo Stack finishes the panels' list
                tiles_by_src[q["source"]]["tiles"].append([parts[0].replace("KG", "kg"), parts[1].title()])
            else:
                slides.append({"title": parts, "red": [len(parts) - 1], **({"source": q["source"]} if q.get("source") else {})})
        elif kind == "lockup":
            nxt = items[i + 1] if i + 1 < len(items) else None
            if nxt and nxt[1] == "cta" and nxt[0] - float(q.get("end", t)) < 1.0:
                continue                                                 # said right before the CTA: its line, below
            slides.append({"title": [q.get("lead", ""), q.get("punch", "")], "red": [1]})
        elif kind == "cta":
            cta = {"title": [q.get("title", "Nutrition Hub Khanna")], "cta": f"Follow karo {handle}"}
            prev = items[i - 1] if i else None
            if prev and prev[1] == "lockup":
                cta["after"] = f"{prev[2].get('lead', '')} {prev[2].get('punch', '')} layi.".strip().capitalize()
    cta = cta or {"title": ["Nutrition Hub Khanna"], "cta": f"Follow karo {handle}"}
    text = json.dumps(e, ensure_ascii=False)
    if SUPPLEMENT.search(text):
        cta["note"] = DIET
    slides.append(cta)
    for s in slides:
        if not s.get("kicker"):
            s.pop("kicker", None)
    stem = Path(e.get("out", "Reel.mp4")).stem
    pack = {"name": stem, "handle": handle, "pair": "sans", "carousel": False, "thumbnail": False, "slide1": "cover/Instagram-Carousel-1.png",
            "slides": slides, "thumb": {"frame_dir": "cover", "lead": "", "punch": "", "tail": ""}}
    json.dump(pack, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"wrote {a.out}: slide 1 (the cover) + {len(slides)} slides. Read every line: the draft takes the reel's "
          f"words; set the thumbnail's lead, punch and tail.")


# ---------------------------------------------------------------- build
CSS = """
*{box-sizing:border-box;margin:0;padding:0}
.g{background-clip:text;-webkit-background-clip:text;color:transparent;padding:.2em .3em;margin:-.2em -.3em;display:inline-block}
.ink{background-image:linear-gradient(180deg,#46668C 0%,#202B38 55%,#121922 100%)}
.red{background-image:linear-gradient(180deg,#EF0706 0%,#FC2B16 18%,#FB0F0A 34%,#D30204 52%,#9A0102 70%,#930102 100%)}
.slate{background-image:linear-gradient(180deg,#7C90A6 0%,#596879 100%)}
.white{background-image:linear-gradient(180deg,#FFFFFF 0%,#FFFFFF 40%,#D6E3F2 100%)}
"""
SLIDE_CSS = """
html,body{width:1080px;height:1350px;overflow:hidden}
body{background:linear-gradient(135deg,#FFFFFF 0%,#F4F7FA 45%,#EAF0F6 100%);font-family:Q,sans-serif;color:#202B38;position:relative}
.orb{position:absolute;border-radius:50%;background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.95),rgba(255,255,255,0) 70%)}
.wrap{position:absolute;left:88px;right:88px;top:120px;bottom:120px;display:flex;flex-direction:column}
.mid{flex:1;display:flex;flex-direction:column;justify-content:center;padding-bottom:40px}
.kick{font:600 24px Q;letter-spacing:.3em;text-transform:uppercase}
.page{position:absolute;right:88px;top:122px;font:600 22px Q;letter-spacing:.2em;color:#8290A0}
h1{font:400 150px/1.0 L;text-transform:uppercase;letter-spacing:.005em}
h1 .l{display:block}
h1.num{line-height:.95;text-transform:none}
.body{font:500 40px/1.5 Q;color:#596879;margin-top:40px;max-width:900px}
.body.b2{font-size:34px;margin-top:30px}
.pills{display:flex;gap:18px;margin-top:22px;flex-wrap:wrap}
.pill{font:700 40px Q;padding:22px 36px;border-radius:999px;background:linear-gradient(160deg,#FFFFFF,#EAF0F6);outline:1px solid rgba(32,43,56,.08)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:36px}
.tile{border-radius:24px;background:linear-gradient(160deg,rgba(255,255,255,.95),rgba(255,255,255,.66));border:1.5px solid #fff;outline:1px solid rgba(32,43,56,.06);padding:26px 30px}
.tile b{display:block;font:700 50px Q}
.tile i{display:block;font:600 21px Q;font-style:normal;letter-spacing:.22em;text-transform:uppercase;color:#8290A0;margin-top:8px}
.foot{position:absolute;left:88px;bottom:66px;font:600 22px Q;letter-spacing:.2em;color:#8290A0}
.cta{display:inline-flex;align-items:center;gap:18px;margin-top:50px;padding:26px 38px;border-radius:999px;background:linear-gradient(160deg,#FFFFFF,#EAF0F6);outline:1px solid rgba(32,43,56,.08);font:700 40px Q;align-self:flex-start}
.dot{width:20px;height:20px;border-radius:50%;background:linear-gradient(135deg,#FC2B16,#D30204 60%,#A80103)}
.note{font:500 24px/1.5 Q;color:#8290A0}
"""
FIT = """<script>
window.__fit = async () => {
  await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  const wrap = document.querySelector('.wrap'); if (!wrap) return {};
  const W = wrap.getBoundingClientRect().width, out = {shrunk: []};
  const width = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect().width; };
  for (const h of document.querySelectorAll('h1')) {       // lines may wrap between words; no single word may overflow
    let px = parseFloat(getComputedStyle(h).fontSize), start = px;
    const widest = () => { h.style.width = 'min-content'; const w = Math.max(...[...h.querySelectorAll('.l')].map(width)); h.style.width = ''; return w; };
    while (px > 60 && widest() > W) { px *= 0.97; h.style.fontSize = px + 'px'; }
    if (px < start) out.shrunk.push(Math.round(start) + '→' + Math.round(px));
  }
  for (let i = 0; i < 14 && wrap.scrollHeight > wrap.clientHeight + 2; i++)
    for (const el of document.querySelectorAll('h1,.body')) el.style.fontSize = parseFloat(getComputedStyle(el).fontSize) * 0.96 + 'px';
  out.overflow = wrap.scrollHeight > wrap.clientHeight + 2;
  const px = sel => Math.min(...[...document.querySelectorAll(sel)].map(e => parseFloat(getComputedStyle(e).fontSize)), 999);
  out.small = px('h1') < 72 || px('.body') < 30;           // shrunk past what reads on a phone
  return out;
};
</script>"""


def faces(pair):
    if pair == "inter":                              # Inter only: ExtraBold for the loud lines, Medium to Bold for the rest
        q = "".join(f'@font-face{{font-family:"Q";src:local("Inter {n}");font-weight:{w}}}'
                    for w, n in ((500, "Medium"), (600, "SemiBold"), (700, "Bold")))
        return '@font-face{font-family:"L";src:local("Inter ExtraBold");font-weight:400}' + q, ("400", "Inter")
    return (f'@font-face{{font-family:"L";src:url("file://{FONTS}/Anton-Regular.ttf");font-weight:400}}'
            f'@font-face{{font-family:"Q";src:url("file://{FONTS}/Montserrat-Variable.ttf");font-weight:100 900}}'), ("400", "Anton")


def esc(t):
    return html.escape(str(t), quote=False)


def slide_html(s, n, total, handle, pair):
    ff, _ = faces(pair)
    n_t = len(s.get("title", []))
    red = set(s.get("red", [n_t - 1] if n_t > 1 else []))      # the last line red; a one-line title stays ink
    top = f'<div class="kick g slate">{esc(s["kicker"])}</div>' if s.get("kicker") else "<div></div>"
    mid = ""
    if s.get("title"):
        px = f' style="font-size:{s["title_px"]}px"' if s.get("title_px") else ""
        mid += f"<h1{px}>" + "".join(f'<span class="l g {"red" if i in red else "ink"}">{esc(l)}</span>'
                                     for i, l in enumerate(s["title"])) + "</h1>"
    if s.get("num"):
        gap = ";margin-top:36px" if s.get("title") else ""     # air under a title (2026-12-12)
        mid += f'<h1 class="num" style="font-size:{s.get("num_px", 300)}px{gap}"><span class="l g ink">{esc(s["num"])}</span></h1>'
        if s.get("unit"):
            mid += f'<h1 style="font-size:110px;margin-top:64px"><span class="l g red">{esc(s["unit"])}</span></h1>'
    if s.get("body"):
        mid += f'<div class="body">{esc(s["body"])}</div>'
    if s.get("pills"):
        mid += '<div class="pills">' + "".join(f'<span class="pill"><span class="g ink">{esc(p)}</span></span>' for p in s["pills"]) + "</div>"
    if s.get("tiles"):
        mid += '<div class="grid">' + "".join(f'<div class="tile"><b class="g ink">{esc(v)}</b><i>{esc(k)}</i></div>'
                                              for v, k in s["tiles"]) + "</div>"
    if s.get("body2"):
        mid += f'<div class="body b2">{esc(s["body2"])}</div>'
    if s.get("cta"):
        mid += f'<div class="cta"><span class="dot"></span><span class="g ink">{esc(s["cta"])}</span></div>'
    if s.get("after"):
        mid += f'<div class="body" style="margin-top:18px;font-size:30px">{esc(s["after"])}</div>'
    notes = [x for x in (s.get("source"), s.get("note")) if x]
    note = f'<div class="note">{"<br>".join(esc(x) for x in notes)}</div>' if notes else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{ff}{CSS}{SLIDE_CSS}</style></head><body>'
            '<div class="orb" style="width:900px;height:900px;left:-300px;top:-260px"></div>'
            '<div class="orb" style="width:700px;height:700px;right:-260px;bottom:-200px;opacity:.7"></div>'
            f'<div class="page">{n} / {total}</div><div class="wrap">{top}<div class="mid">{mid}</div>{note}</div>'
            f'<div class="foot">{esc(handle.upper())}</div>{FIT}</body></html>')


def thumb_bg(fd, out):
    """The 16:9 background from the 4K cover frame: the room above the head, stretched and blurred, with the
    speaker on the right half (head to chest), its left edge feathered, and a dark fade toward the words."""
    f = cv2.cvtColor(cv2.imread(str(fd / "frame4k.png")), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    H, W = f.shape[:2]
    rec = json.load(open(fd / "frame.json"))
    face = rec.get("face")
    if not face:
        die(f"{fd}/frame.json has no face box: run cover_frame.py frame again")
    TW, TH = 3840, 2160
    y0, y1 = (face["top"] - 0.8 * face["fh"]) * H, (face["chin"] + 0.42 * face["fh"]) * H
    stage = f[: max(64, int(y0 * 0.95))]
    bg = cv2.GaussianBlur(cv2.resize(stage, (TW, TH), interpolation=cv2.INTER_CUBIC), (0, 0), 60)
    ch = y1 - y0; cw = ch * (TW / 2) / TH
    cx = face["cx"] * W + 0.03 * W
    x0 = int(round(min(max(cx - cw / 2, 0), W - cw))); y0 = int(round(max(y0, 0)))
    crop = f[y0:int(round(y0 + ch)), x0:int(round(x0 + cw))]
    person = cv2.resize(crop, (TW // 2, TH), interpolation=cv2.INTER_LANCZOS4 if crop.shape[0] < TH else cv2.INTER_AREA)
    xs = np.linspace(0, 1, TW // 2, dtype=np.float32)
    fe = np.clip(xs / 0.30, 0, 1); fe = (fe * fe * (3 - 2 * fe))[None, :, None]
    canvas = bg.copy()
    canvas[:, TW // 2:] = canvas[:, TW // 2:] * (1 - fe) + person * fe
    X = np.linspace(0, 1, TW, dtype=np.float32)
    dark = np.clip(1 - X / 0.62, 0, 1) ** 1.3 * 0.9
    canvas = canvas * (1 - dark[None, :, None]) + np.array([11, 17, 24], np.float32) / 255 * dark[None, :, None]
    Image.fromarray((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)


def thumb_html(t, bg, pair):
    ff, (lw, lf) = faces(pair)
    tail = "<br>".join(esc(x) for x in t.get("tail", "").split("|"))
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{ff}{CSS}'
            'html,body{width:1920px;height:1080px;overflow:hidden}'
            f'body{{background:url("file://{bg}") center/cover}}'
            '.col{position:absolute;left:112px;top:0;bottom:0;width:1000px;display:flex;flex-direction:column;justify-content:center}'
            '</style></head><body><div class="col wrap">'
            f'<div><span class="g white" style="font:600 48px Q;letter-spacing:.2em">{"<br>".join(esc(x) for x in t.get("lead", "").upper().split("|"))}</span></div>'
            f'<h1 style="font:{lw} 250px/1 L;letter-spacing:.005em;margin-top:28px;white-space:nowrap"><span class="l g red">{esc(t.get("punch", "").upper())}</span></h1>'
            f'<div style="margin-top:82px"><span class="g white" style="font:600 52px/1.35 Q;letter-spacing:.2em">{tail.upper()}</span></div>'
            f'</div>{FIT}</body></html>')


SHOT = r"""
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[1]), res = {};
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  for (const [html, png, w, h] of jobs) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await p.goto('file://' + html); res[png] = await p.evaluate(() => window.__fit());
    await p.screenshot({ path: png }); await p.close();
  }
  await b.close(); console.log(JSON.stringify(res));
})().catch(e => { console.error(e); process.exit(1); });
"""


def numbers(s):
    text = " ".join(str(v) for k, v in s.items() if k not in ("source", "note", "red", "title_px", "num_px"))
    return set(re.findall(r"\d+(?:[.,]\d+)?", text))


def cmd_build(a):
    p = json.load(open(a.pack))
    base = Path(a.pack).resolve().parent
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="pack_"))
    pair, handle = p.get("pair", "sans"), p.get("handle") or private_brand.get("handle")
    carousel = bool(p.get("carousel") or getattr(a, "carousel", False))   # off by default (owner, 2026-12-13)
    thumbnail = bool(p.get("thumbnail") or getattr(a, "thumbnail", False)) # only when the owner asks (2026-12-13)
    slides = p.get("slides", []) if carousel else []
    s1 = base / p["slide1"] if p.get("slide1") and carousel else None
    if s1 and not s1.is_file():
        die(f"slide 1 {s1} isn't there: make it with cover_frame.py crop, or leave \"slide1\" out")
    first = 2 if s1 else 1
    total = len(slides) + first - 1
    if total > 20:
        die(f"{total} slides: Instagram takes 20 at most (10 reads best)")
    warns, sourced = [], set()
    for i, s in enumerate(slides):
        nums = numbers(s)
        if s.get("source"):
            sourced |= nums
        elif nums - sourced:
            warns.append(f"slide {i + first}: {', '.join(sorted(nums - sourced))} with no source line (every number has a unit and a source)")
    allt = json.dumps(p, ensure_ascii=False)
    if SUPPLEMENT.search(allt) and slides and "varied diet" not in json.dumps(slides[-1], ensure_ascii=False):
        warns.append("the last slide has no varied-diet line, and the pack is about a supplement")
    jobs, names = [], []
    for i, s in enumerate(slides):
        n = i + first
        h = work / f"slide{n}.html"; h.write_text(slide_html(s, n, total, handle, pair))
        png = out / f"Instagram-Carousel-{n}.png"
        jobs.append([str(h), str(png), 1080, 1350]); names.append(png)
    t = p.get("thumb") or {}
    thumb_png = work / "thumb.png"
    if not thumbnail:
        pass
    elif t.get("punch"):
        bg = base / t["bg"] if t.get("bg") else work / "thumb_bg.png"
        if not t.get("bg"):
            thumb_bg(base / t.get("frame_dir", "cover"), bg)
        h = work / "thumb.html"; h.write_text(thumb_html(t, bg, pair))
        jobs.append([str(h), str(thumb_png), 1920, 1080])
    else:
        warns.append("no thumbnail: set thumb.lead, thumb.punch and thumb.tail")
    res = {}
    if jobs:
        r = subprocess.run(["node", "-e", SHOT, json.dumps(jobs)], capture_output=True, text=True)
        if r.returncode:
            die("the slides didn't render:\n" + r.stderr[-1500:])
        res = json.loads(r.stdout.strip().splitlines()[-1])
    fails = [f"{Path(k).name} overflows: shorten the words" for k, v in res.items() if v.get("overflow")]
    fails += [f"{Path(k).name}: too much text (it would need titles under 72 px or body under 30 px): shorten it"
              for k, v in res.items() if v.get("small") and not v.get("overflow")]
    for k, v in res.items():
        if v.get("shrunk"):
            print(f"  {Path(k).name}: title set smaller to fit ({', '.join(v['shrunk'])} px)")
    if s1:
        dst = out / "Instagram-Carousel-1.png"
        im = Image.open(s1)
        if im.size != (2160, 2700):
            fails.append(f"slide 1 is {im.size[0]}x{im.size[1]}, not 2160x2700")
        if s1.resolve() != dst.resolve():
            im.save(dst)
        names.insert(0, dst)
    if thumb_png.is_file():
        tj = out / "YouTube-Thumbnail-3840x2160.jpg"
        im = Image.open(thumb_png).convert("RGB")
        for q in (95, 92, 90, 87, 85):
            im.save(tj, quality=q, subsampling=0 if q >= 92 else 2, optimize=True)
            if tj.stat().st_size < 2_000_000:
                break
        print(f"  {tj.name}: {tj.stat().st_size / 1e6:.2f} MB (quality {q})")
        (out / "small").mkdir(exist_ok=True)
        im.resize((1920, 1080), Image.LANCZOS).save(out / "small" / "YouTube-Thumbnail-1920x1080.jpg", quality=92)
    for png in names:
        (out / "small").mkdir(exist_ok=True)
        Image.open(png).convert("RGB").resize((1080, 1350), Image.LANCZOS).save(out / "small" / png.name)
    if names:                                                     # one look at the whole carousel
        tw, th, gap = 432, 540, 24
        ov = Image.new("RGB", (len(names) * (tw + gap) + gap, th + 2 * gap), (234, 240, 246))
        for i, png in enumerate(names):
            ov.paste(Image.open(png).convert("RGB").resize((tw, th), Image.LANCZOS), (gap + i * (tw + gap), gap))
        ov.save(out / "Carousel-Overview.png")
    text = out / "Publishing-Text.md"
    if not text.exists():
        text.write_text(publishing_text(p, names, first, carousel, thumbnail))
        print(f"  {text.name}: a first draft (the table and sources" + (", alt text" if carousel else "") + "); write the captions in it")
    shutil.rmtree(work, ignore_errors=True)
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print(f"{'FAIL' if fails else 'PASS'}: " + (f"{len(names)} slides at 2160x2700, " if carousel else "no carousel (owner, 2026-12-13), ") +
          ("thumbnail 3840x2160" if thumbnail and (out / 'YouTube-Thumbnail-3840x2160.jpg').exists() else "no thumbnail (only when asked)") +
          f" in {out}/" + (" (1080 copies in small/, Carousel-Overview.png to look at)" if carousel else ""))
    if fails:
        sys.exit(1)


def publishing_text(p, names, first, carousel=False, thumbnail=False):
    name = p.get("name", "Reel")
    alt, srcs = [], []
    for i, s in enumerate(p.get("slides", [])):
        bits = [s.get("kicker"), " ".join(s.get("title", [])), " ".join(x for x in (s.get("num"), s.get("unit")) if x),
                s.get("body"), ", ".join(s.get("pills", [])), "; ".join(f"{v} {k}" for v, k in s.get("tiles", [])),
                s.get("body2"), s.get("cta"), s.get("after")]
        alt.append(f"{i + first}. " + ". ".join(b.rstrip(".") for b in bits if b) + "." +
                   (f" Source: {s['source'].removeprefix('Source:').strip()}." if s.get("source") else ""))   # no "Source: Source:"
        if s.get("source") and s["source"] not in srcs:
            srcs.append(s["source"])
    one = "1. The reel cover, cropped to 4:5.\n" if first == 2 else ""
    row = (f"| Instagram post (carousel, {len(names)} slides, 4:5) | none | `Instagram-Carousel-1.png` … `-{len(names)}.png`, "
           f"in order (2160x2700) |\n") if carousel else ""
    post = (f"""## Instagram post: carousel caption
```
(one line per slide, then the sources and the varied-diet line)
```

**Alt text** (Instagram: Advanced settings > Accessibility):
{one}{chr(10).join(alt)}

""") if carousel else ""
    return f"""# {name}: publishing pack

## Which file goes where

| Where | Video | Image |
|---|---|---|
| Instagram Reel | `{name}.mp4` (the delivery file, CRF 14, the file linked to the owner) | Cover: `{name}-Cover-4K.png` |
{row}| YouTube Shorts | `{name}.mp4` (the same file) | the 9:16 cover if the app offers a thumbnail |
{"| YouTube (16:9) | same master | `YouTube-Thumbnail-3840x2160.jpg` |" + chr(10) if thumbnail else ""}
## Sources (every number on screen)
{chr(10).join(f"- {x}" for x in srcs) or "- (none on the slides)"}

## Instagram Reel: caption
```
(write it from what the reel says: hook question, the key points, save/share line, follow line, sources, the
varied-diet line, 3-5 hashtags)
```

**Pinned comment** (Reel):
```
(one question that invites a comment)
```

{post}## YouTube Shorts
**Title** (pick one, under 60 characters):
**Description:**
**Tags:**
**Pinned comment:**
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draft"); d.add_argument("edit"); d.add_argument("--out", default="pack.json")
    b = sub.add_parser("build"); b.add_argument("pack"); b.add_argument("--out", default="pack")
    b.add_argument("--carousel", action="store_true", help="render the Instagram carousel too (only on the owner's ask, 2026-12-13)")
    b.add_argument("--thumbnail", action="store_true", help="render the YouTube thumbnail too (only on the owner's ask, 2026-12-13)")
    a = ap.parse_args()
    {"draft": cmd_draft, "build": cmd_build}[a.cmd](a)


if __name__ == "__main__":
    main()
