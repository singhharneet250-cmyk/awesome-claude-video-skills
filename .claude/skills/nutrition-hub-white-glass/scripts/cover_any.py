#!/usr/bin/env python3
"""One brief, any cover style (owner, 2026-12-27: "Make them flexible"). The same words, face, colours and letters go into every style;
the tool places the speaker by the size of the head, shrinks words to the room beside it and checks each cover.

    python3 cover_cutout.py prep frame.png --work w --name winter --bw         # once per face (a 2160x3840 camera frame)
    python3 cover_any.py brief.json --work w --out sheet.jpg                   # every style on one named sheet
    python3 cover_any.py brief.json --work w --out covers/ --styles ribbed,torn --final     # the picked ones: 4K PNG + 1080x1920 JPG

brief.json: {"person": "winter", "frame": "frame.png", "lead": "Sardiyan diyan", "key": "5 galtiyan", "line": "Fitness goal ton door",
             "points": ["Paani", "Protein", ...], "scheme": "ice", "type": "bold"}
optional: "word" (one word for behind the head), "fact" and "source" (quote card), "series" (the small top-left words), "product" (a cut-out PNG,
frame style), "sky", "spot", and "set": {"torn": {...}} to change anything in one style only. Quote: "back" (a picture behind, e.g. the reel's own glass), "lead_px", "quote_px", "quote_w". A point can name its icon: ["Paani", "water"].
A product post (3:4, 2160x2880): python3 cover_any.py cut.png --work w --name rage      # the clean cut-out, once
    then a brief with "pack": "rage", "maker": "logo.png", "slogan", "cta" and the label's own words (confirmed by the owner first); English only.
    "letters" on the ribbed style: "lockup" = the name behind the lid (also "small", "flavour", "size"); "panel" = the Colour Panel stack ("flavour", "list": ["a", "b*"], * = bold).
    It has nine styles: ribbed torn quote poster tiles tall card behind frame. The product is never altered or covered.

Styles: ribbed torn outline quote poster tiles tall card panel editorial frame product behind scatter lockup topic bw3d.
topic (Topic Series) and bw3d (3D Black and White; owner, 2027-01-01) put blurred things in front of and behind the speaker: "objects": [cut-out PNG or
a 3D prop's name, ...] (capsule, scoop, dumbbell in assets/props3d/; "product" counts as the first one; topic needs the real product of its topic), "bar": "blue", "red",
"orange", "green" or a hex. bw3d: "Asli ya nakli?" splits into the sticker word and the chip; or "set": {"bw3d": {"big": ..., "chip": ...}}.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cover_cutout as cc

NAMES = dict(ribbed="Ribbed Glass", torn="Torn Paper", outline="Outline Word", quote="Quote Card", poster="Red Paper", tiles="Floating Icons", tall="Tall Word", card="Glass Card",
             panel="Colour Panel", editorial="Editorial", frame="Frame Escape", product="Frame + Product", behind="Word Behind Head", scatter="Depth Scatter", lockup="Lockup", topic="Topic Series", bw3d="3D Black and White")
#        head width, centre x, top y, on 1080x1920
PLACE = dict(ribbed=(464, 524, 330), torn=(452, 542, 925), outline=(492, 575, 425), quote=(441, 540, 545), poster=(500, 560, 548), tiles=(520, 545, 415), tall=(530, 560, 768),
             card=(500, 560, 330), frame=(430, 540, 545), product=(400, 380, 600), behind=(470, 540, 530), scatter=(420, 540, 545), lockup=(430, 540, 545), topic=(440, 540, 330), bw3d=(520, 580, 392))
BARS = dict(blue=("#18B4F7", "#0593DD"), red=("#FF3B2F", "#E01408"), orange=("#FF8A2B", "#F2600A"), green=("#2FBF5B", "#158A3C"))
#        product posts: widest, top, foot, centre x, on the same 1080x1920 page (words stay in the 3:4 crop)
PACK = dict(ribbed=(640, 380, 1205, 540), torn=(520, 930, 1555, 540), quote=(600, 540, 1222, 540), poster=(660, 380, 1195, 540), tiles=(470, 480, 1200, 540), tall=(600, 700, 1420, 540), card=(560, 370, 1045, 540),
            frame=(620, 590, 1310, 540), behind=(640, 560, 1310, 540))
SCENES = ("card", "behind", "frame")
POST = dict(poster="Colour Paper", behind="Word Behind")
ICONS = (("water", "paani water hydrat"), ("protein", "protein anda ande egg"), ("sweet", "pinni mitha sweet sugar ladoo"), ("walk", "walk steps cardio sair"), ("gym", "gym workout exercise lift muscle training"),
         ("sleep", "neend sleep rest recovery sona"), ("phone", "reel phone mobile screen"), ("sun", "sun dhupp vitamin garmi"), ("snow", "winter sardi thand snow"), ("heart", "heart dil bp"),
         ("pill", "capsule tablet pill omega multi"), ("scoop", "scoop creatine whey powder dose"), ("clock", "time timing der waqt baad pehla"), ("flame", "calorie fat burn energy caffeine"), ("seal", "seal genuine asli"), ("flame", "raz flavour flavor"),
         ("date", "date expiry mfg"), ("licence", "fssai licen"), ("bill", "bill invoice"), ("label", "label price"), ("food", "khana food diet roti saag nutrition meal"), ("alert", "galti mistake risk side"))


def icon(t):
    return next((k for k, w in ICONS if any(x in t.lower() for x in w.split())), "check")


def split(t, n):
    """Words over at most n lines, as even as they go."""
    w = t.split(); best = None
    for c in range(1, min(n, len(w)) + 1):
        def go(rest, k):
            if k == 1:
                yield [" ".join(rest)]; return
            for i in range(1, len(rest) - k + 2):
                for r in go(rest[i:], k - 1):
                    yield [" ".join(rest[:i])] + r
        for r in go(w, c):
            m = max(map(len, r))
            if best is None or m < best[0]:
                best = (m, r)
    return best[1] if best else []


def params(b, st, m):
    """The style's own params from the shared brief."""
    lead, key, line = b.get("lead", ""), b["key"], b.get("line", ""); pts = [p if isinstance(p, list) else [p, icon(p)] for p in b.get("points", [])]; lab = [p[0] for p in pts]
    n = re.match(r"(\d[\d,.]*\+?)\s+(.+)", key); num, noun = (n[1], n[2]) if n else ("", key); two = [[num + " ", "@hint"], [noun, "@bad"]] if n else [[key, "@bad"]]
    word = b.get("word") or max((w for w in (noun + " " + lead).split()), key=len); series = b.get("series", "")
    q = dict(style="frame" if st == "product" else st, person=b["person"], frame=b["frame"], scheme=b.get("scheme", "brand"), type=b.get("type", "clean"), profile=False)
    if b.get("pack"):
        return pack(b, st, m, q, lead, key, line, pts, lab)
    if st in PLACE:
        W, hx, hy = PLACE[st]; hw, top = m["hw"], m["top"]; k = max(1.0, W / hw, b.get("k", 0))
        x = min(0.0, max(1080 - 1080 * k, hx - m["hx"] * k)); y = max(hy - top * k, 1920 - 1920 * k)        # the camera picture always reaches the edges
        hx, hy = x + m["hx"] * k, y + top * k; L, R = hx - .42 * hw * k, hx + .42 * hw * k; q.update(k=round(k, 4), head_x=round(hx, 1), head_y=round(hy, 1))
        room = lambda v, need=130: v if v > need else 0
        lw, rw = room(L - 64 - 24), room(1016 - R - 24)
    if st == "ribbed":
        q.update(t1=[[lead or line, "#fff"]], t2=[[key, "@pop"]], left=split(", ".join(lab[:3]), 2) if lw else [], right=split(line, 2) if rw and lead else [], lw=lw, rw=rw, ly=round(hy + .95 * hw * k), ry=round(hy + .88 * hw * k), sky=b.get("sky", "grey"))
    elif st == "torn":
        o = 40 * k; a, z = hx - hw * k / 2 - o - 12, hx + hw * k / 2 + o + 12; l, r = [p.upper() for p in lab[3:6]] or [p.upper() for p in split(line, 3)], ["JAWAAB", "REEL", "VICH"]
        q.update(sub=series or "Nutrition Hub Khanna", tags=lab[:3], t1=(line if lead else " ").upper(), t2=(lead or line).upper(), t3=key.upper(), left=l if a - 84 > 110 and len(l) > 1 else [], right=r if 996 - z > 110 else [], lx=round((84 + a) / 2), rx=round((z + 996) / 2),
                 lw=a - 84, rw=996 - z, ly=1040, ry=1040, spot=b.get("spot", True))
    elif st == "outline":
        q.update(word=key, lead=(lead + ":") if lead else "", wy=606, w=950, arrow=[min(262, 64 + lw), 720] if lw else None, note=lab[:3] if lw else [], ny=895, lw=lw, big=line, sub="", dim=.74)
    elif st == "quote":
        q.update(lead=lead, big=word, ghost=word[1:4], base=606, card=1180, sub=b.get("sub", key if key != word else line), quote=b.get("fact") or ", ".join(lab) + (f". {line}." if line else "."), source=b.get("source", ""))
    elif st == "poster":
        q.update(tr1=(lead or key).upper(), tr2="" if len(lead) > 12 else line.upper(), title=key, script=line, bl=series, br=", ".join(lab[:4]), foot="SAVE KARO  •  SHARE KARO", logo="none", spot=b.get("spot", False))
    elif st == "tiles":
        up = min(55, max(0, R - 795)); xy = [(182, 560, -20), (902, round(508 - up), 17), (182, 930, -13), (min(914, round(898 + up / 3)), 915, 21)]          # a head on the right never hides a label
        q.update(top=(line or lead).split()[:5], t1=[[lead or line, "#fff"]], t2=two, tiles=[[i, t, *xy[j]] for j, (t, i) in enumerate(pts[:4])])
    elif st == "tall":
        one = len(key) <= 11; q.update(lead=(lead if one else f"{lead} {num}").strip().upper(), word=(key if one else noun).upper(), wy=362, h=420, side=split(line, 2), sy=1262)
    elif st == "card":
        q.update(kicker=lead, title=two, chips=pts[:4], foot=line or lead, save="Save karo", cy=1112, cb=1648, blur=4, dim=.7)
    elif st in ("frame", "product", "behind"):
        q.update(lead="", word=b.get("word") or (lead if 0 < len(lead) < 15 else (lead.split() or [word])[0]), line=line, big=key, wy=round(hy + 62))
    elif st == "scatter":
        long = len(lead) > 16; q.update(lead=lead if long else line, w1=word if long else lead or word, sub=line if long else "", word=key, wy=round(hy + 48))          # a long line would vanish behind the head
    elif st == "lockup":
        q.update(lead=lead, word=key, line=line, wy=round(hy + 62))
    elif st in ("topic", "bw3d"):
        c = b.get("bar", "blue" if st == "topic" else "red"); ob = [x for x in [b.get("product")] if x] + list(b.get("objects", [])) or ([] if st == "topic" else ["capsule", "scoop", "dumbbell"])
        q.update(bar=BARS.get(c, (c, c)), objects=[str(f if (f := cc.HERE.parent / f"assets/props3d/{x}.png").exists() else Path(x).resolve()) for x in ob])
        for x in q["objects"]:
            if not Path(x).exists():
                sys.exit(f"no picture or 3D prop at {x}")
        if st == "topic":
            q.update(lead=lead or line, key="\n".join(split(key, 2)) if len(key) > 17 else key)
        else:
            a, _, z = key.partition(" ya "); q.update(lead=lead or line, big="\n".join(split(a, 2)) if len(a) > 11 else a, chip=f"ya {z}" if z else (line if lead else ""), series=series or "Nutrition Hub Khanna")
    if st == "product":
        q["product"] = str(Path(b["product"]).resolve()); q["px0"] = 70 if hx > 590 else 690          # on the empty side, never over the face
    elif st == "panel":
        h = len(lab) // 2; q.update(l1=lead or line, chip=num, big=noun.capitalize(), l3=line, list=";".join(t + "*" * (i == h) for i, t in enumerate(lab)), card=series or "Check karo", rows=";".join(lab), val="box", icon=b.get("icon", "lens"))
    elif st == "editorial":
        L = split(lead or line, 2 if len(lead) < 18 else 3); L[-1] = f"*{L[-1]}*"; q.update(lines="|".join(L), px=min(165, int(900 / (.54 * max(map(len, L))))), rule_l=series or line, rule_r="|".join(lab[:3]).lower(), front=noun if len(noun) < 13 else None, front_tone="paper", front_box="auto",
                 **(dict(back=num, back_box="auto") if num else dict(back="?", back_box="auto") if "?" in key + lead else {}))
    q.update(b.get("set", {}).get(st, {})); return q


def pack(b, st, m, q, lead, key, line, pts, lab):
    """A product post: the pack stands clear of the words, with the maker's logo, the slogan and the contact lines."""
    lock = st == "ribbed" and b.get("letters"); W, top, foot, cx = (560, 600, 1290, 540) if lock == "lockup" else (620, 800, 1510, 540) if lock else PACK[st]; k = min(W / m["hw"], (foot - top) / m["h"]); hy = foot - m["h"] * k; word = b.get("word") or key; sl = b.get("slogan", ""); half = m["hw"] * k / 2
    q.update(prod=True, grade=False, spot=False, k=round(k, 4), head_x=cx, head_y=round(hy, 1), foot_y=foot, hw=m["hw"], maker=str(Path(b["maker"]).resolve()) if b.get("maker") else "", cta=b.get("cta", ""), pline="  •  ".join(lab[:3]))
    if q["maker"]:
        i = Image.open(q["maker"]).convert("RGBA"); a = np.asarray(i).astype(float); q.update(maker_r=round(i.width / i.height, 4), maker_white=bool(a[a[..., 3] > 128][:, :3].min(1).mean() > 200))
    side = cx - half - 88; lr = dict(left=split(lab[0], 2) if side > 110 else [], right=split(lab[1], 2) if side > 110 and len(lab) > 1 else [])
    if st == "ribbed":
        q.update(t1=[[lead, "#fff"]], t2=[[key, "@pop"]], lw=side, rw=side, ly=760, ry=760, **lr)
        if lock == "panel":          # the Colour Panel letters: a line with a block, the giant name, the accent line, a short list beside the name
            a, _, z = lead.rpartition(" "); q.update(lock="panel", echo=b.get("echo", 1.75), l1=a, chip=z, big=key, l3=b.get("flavour", line), list=b.get("list") or lab[:3], slogan=sl, left=[], right=[])
        elif lock:          # the lockup letters: the name behind the lid; "lead" in two parts, "small" on top, "flavour" and "size" under the pack
            a, _, z = lead.rpartition(" "); wy = round(hy + 30); q.update(lock="lockup", word=word.upper(), wy=wy, wh=wy - 424, ws=1.3 if len(word) < 5 else 1, lead=b.get("small", ""), lead_y=396, t1=a, t2=z, flav=b.get("flavour", line), size=b.get("size", lab[0] if lab else ""), slogan=sl, left=[], right=[])
    elif st == "torn":
        q.update(sub="", tags=[], t1=line.upper(), t2=lead.upper(), t3=key.upper(), left=[x.upper() for x in lr["left"]], right=[x.upper() for x in lr["right"]], lx=round(76 + side / 2), rx=round(1004 - side / 2), lw=side - 10, rw=side - 10, ly=1200, ry=1200)
    elif st == "quote":
        q.update(lead="", big=word, ghost=word[1:4], base=650, card=1252, sub=sl, quote=f"{lead}: {', '.join(lab)}.", source="")
    elif st == "poster":
        q.update(tr1="", tr2="", title=key, script=sl, bl="", br="", foot="", logo="none")
    elif st == "tiles":
        xy = [(178, 600, -14), (902, 560, 13), (178, 960, -9), (902, 940, 15)]; q.update(top=[], t1=[[lead, "#fff"]], t2=[[key, "@bad"]], tiles=[[i, t, *xy[j]] for j, (t, i) in enumerate(pts[:4])])
    elif st == "tall":
        q.update(lead=lead.upper(), word=word.upper(), wy=440, h=330, side=[], sy=0)
    elif st == "card":
        q.update(kicker=lead, title=[[key, "@bad"]], chips=pts[:4], foot=sl, save=b.get("save", "Save this"), cy=1066, cb=1572, blur=4, dim=1.0)
    else:
        q.update(lead="", word=word, line=line or q["pline"], big=lead, wy=round(hy + 62))
    if st in SCENES:
        q["frame"] = "@dark" if st == "card" else "@light"
    q.update(b.get("set", {}).get(st, {})); return q


def cutpack(cut, w, name):
    """A clean product cut-out on the page every style shares: its own colours and label, untouched."""
    im = Image.open(cut).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()); r = min(1500 / im.width, 2400 / im.height, 1.0); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    c = Image.new("RGBA", (2160, 3840)); x, y = (2160 - im.width) // 2, 400; c.paste(im, (x, y)); w.mkdir(parents=True, exist_ok=True); c.save(w / f"{name}.png"); c.save(w / f"{name}_bw.png")
    al = np.asarray(c.getchannel("A").resize((1080, 1920))) > 128; g = cc.cv2.dilate(al.astype(np.uint8), cc.cv2.getStructuringElement(cc.cv2.MORPH_ELLIPSE, (41, 41)))
    p = cc.cv2.approxPolyDP(max(cc.cv2.findContours(g, cc.cv2.RETR_EXTERNAL, cc.cv2.CHAIN_APPROX_NONE)[0], key=cc.cv2.contourArea), 9, True)[:, 0]
    json.dump({"top": y / 2, "hx": 540, "hw": im.width / 2, "h": im.height / 2, "poly": p.tolist()}, open(w / f"{name}.json", "w")); print(name, "product", im.width, "x", im.height)


def draw(b, st, w, out, size):
    shown = [b.get("product")] + [x for x in b.get("objects", []) if not (cc.HERE.parent / f"assets/props3d/{x}.png").exists()]
    if st in ("product", "topic", "bw3d") and any(shown) and re.search(r"nakli|fake|duplicate", " ".join(str(b.get(k, "")) for k in ("lead", "key", "line", "word")).lower()):
        sys.exit("a real brand on a fake-supplement cover reads as calling that brand fake: use 3D props, or a style without the product")
    m = json.load(open(w / f"{b['person']}.json")); q = params(b, st, m); per = w / f"any-{st}"; per.mkdir(exist_ok=True)
    for f in w.glob(f"{b['person']}*"):          # every style works on its own copy, so they can be drawn side by side
        if not (per / f.name).exists():
            (per / f.name).symlink_to(f.resolve())
    if st in ("panel", "editorial"):
        from cover_frame import auto_boxes, person_layer
        c = cc.colours(q, w)["colors"]; lay = per / "person.png"; pl = (.41, .666, .495, (1.01, 1.02)) if st == "panel" else (.244, .79, .406, (.80, .875))
        person_layer(w / f"{b['person']}.png", lay, *pl); v = {k: x for k, x in q.items() if k not in ("style", "person", "frame", "scheme", "type", "profile", "k", "head_x", "head_y") and x is not None}
        v.update(person=str(lay), hl=v.get("hl") or c.get("ink", "#D30204"))
        if st == "editorial":
            auto_boxes(v, lay)
        v = {k: str(x) for k, x in v.items() if k != "x" or x}; url = f"{cc.HERE.parent / f'templates/cover-{st}.html'}?"; shoot = lambda o, s, e: run(url + urlencode({**v, **e}), o, s)
    elif st in ("topic", "bw3d"):
        plate(b["frame"], w / f"{b['person']}.png", per / "plate.jpg"); d = dict(q, hx=m["hx"], top=m["top"], room=str(per / "plate.jpg"), person=str(w / f"{b['person']}.png"))
        url = f"{cc.HERE.parent / 'templates/cover-depth.html'}?"; shoot = lambda o, s, e: run(url + urlencode({"data": json.dumps(d), **e}), o, s)
    else:
        for x in (f"{b['person']}_room.png", f"{b['person']}_studio.png", f"{b['person']}_spot.png", f"{b['person']}_bwspot.png"):
            (per / x).unlink(missing_ok=True)
        if q.get("frame", "").startswith("@"):          # a product has no room of its own: a soft one in its colour
            c = cc.colours(q, per)["colors"]; f = per / "backdrop.png"; pale = c.get("pale", "#DCE9F2")
            cc.room(f, tuple(c.get("light") or ("#FFFFFF", "#FAFCFD", pale, pale)) if q["frame"] == "@light" else tuple(c.get("glow") or c.get("plate", ["#5B6068", "#3C3E44", "#17181B", "#060607"])), (540, 800)); q["frame"] = str(f)
        q.setdefault("hw", m["hw"]); d = cc.layers(q, per); v = {**cc.colours(q, per), **{k: d[k] for k in d if k not in q or k in ("person", "k")}}
        url = f"{cc.HERE.parent / 'templates/cover-cutout.html'}?"; shoot = lambda o, s, e: run(url + urlencode({"style": q["style"], "data": json.dumps(dict(v, check=1)), **e}), o, s)
    shoot(out, size, {})
    if st in ("ribbed", "tiles", "tall"):
        cc.finish(out)
    msg = []
    if st in PLACE:          # words only, on magenta: inside the grid crop, clear of the sides and of the face
        t = per / "words.png"; shoot(t, "1080x1920", {"layers": "words"}); a = np.asarray(Image.open(t).convert("RGB")).astype(int); on = np.abs(a - a[1919, 1079]).max(-1) > 60
        ys, xs = np.nonzero(on); k = q["k"]; cx, cy = q["head_x"] - .05 * m["hw"] * k, q["head_y"] + .80 * m["hw"] * k; yy, xx = np.mgrid[0:1920, 0:1080]; face = ((xx - cx) / (.27 * m["hw"] * k)) ** 2 + ((yy - cy) / (.40 * m["hw"] * k)) ** 2 < 1
        body = ys < (1700 if st == "poster" else 1920)
        for bad, t in ((xs.min() < 40 or xs.max() > 1040, f"words reach the side ({xs.min()}-{xs.max()})"), (ys.min() < 240 or ys[body].max() > 1682, f"words leave the grid crop ({ys.min()}-{ys[body].max()})"), (not b.get("pack") and (on & face).sum() > 60, "words on the face")):
            if bad:
                msg.append(t)
    print(f"{NAMES[st]:17s}", "; ".join(msg) or "ok", flush=True); return not msg


def plate(frame, cut, out):
    """The speaker's own room without the speaker: the wall grows softly into the gap, so no edge of the person is left behind."""
    cv2 = cc.cv2
    if not Path(frame).is_file():
        sys.exit(f"no camera frame at {frame}: these styles use the speaker's own room")
    im = cv2.resize(cv2.imread(str(frame)), (540, 960), interpolation=cv2.INTER_AREA).astype(np.float32); al = cv2.resize(cv2.imread(str(cut), -1)[..., 3], (540, 960), interpolation=cv2.INTER_AREA)
    m = (cv2.dilate(al, np.ones((9, 9))) < 128).astype(np.float32)[..., None]; o, ow = im * 0, m * 0
    for s in (5, 14, 40, 120):
        k, kw = cv2.GaussianBlur(im * m, (0, 0), s), cv2.GaussianBlur(m[..., 0], (0, 0), s)[..., None]; c = np.clip(kw * 3, 0, 1) * (1 - ow); o += c * k / np.maximum(kw, 1e-4); ow += c
    cv2.imwrite(str(out), np.clip(o / np.maximum(ow, 1e-4), 0, 255), [cv2.IMWRITE_JPEG_QUALITY, 95])


def b_pack(a):
    if a.name:
        cutpack(a.brief, Path(a.work), a.name)
    return bool(a.name)


def run(url, out, size):
    r = subprocess.run(["node", str(cc.HERE / "render.cjs"), url, "--still", "0", "--size", size, "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{out}: {r.stderr[-500:]}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("brief"); p.add_argument("--work", required=True); p.add_argument("--out")
    p.add_argument("--name"); p.add_argument("--styles", default="all"); p.add_argument("--final", action="store_true", help="4K PNG and 1080x1920 JPG of each style, in the folder --out"); p.add_argument("--cols", type=int, default=5); a = p.parse_args()
    if b_pack(a):
        return
    b = json.load(open(a.brief)); w = Path(a.work).resolve(); b.setdefault("person", b.get("pack")); b.setdefault("frame", ""); every = list(PACK) if b.get("pack") else list(NAMES); sel = every if a.styles == "all" else a.styles.split(",")
    if a.styles == "all" and "product" in sel and not b.get("product"):
        sel.remove("product")
    if set(sel) - set(every):
        sys.exit(f"not a style here: {', '.join(set(sel) - set(every))}: use {', '.join(every)}")
    out = Path(a.out); t = out if a.final else w / "any-sheet"; t.mkdir(parents=True, exist_ok=True); f = lambda st: t / (f"{'Post' if b.get('pack') else 'Cover'}-{(POST.get(st, NAMES[st]) if b.get('pack') else NAMES[st]).replace(' + ', '-').replace(' ', '-')}-4K.png" if a.final else f"{st}.png")
    with ThreadPoolExecutor(3) as ex:
        good = list(ex.map(lambda st: draw(b, st, w, f(st), "2160x3840" if a.final else "1080x1920"), sel))
    if a.final:
        for st in sel:
            im = Image.open(f(st)).convert("RGB")
            if b.get("pack"):
                im = im.crop((0, 480, 2160, 3360)); im.save(f(st))
            im.resize((1080, im.height // 2), Image.LANCZOS).save(str(f(st)).replace("-4K.png", f"-1080x{im.height // 2}.jpg"), quality=96, subsampling=0)
    else:
        post = bool(b.get("pack")); W, H, g, n = (576, 768, 24, min(a.cols, 3)) if post else (432, 768, 24, a.cols); rows = -(-len(sel) // n); im = Image.new("RGB", (n * (W + g) + g, rows * (H + 76) + g), "#F3F3F4"); dr = ImageDraw.Draw(im); ft = ImageFont.truetype(str(cc.HERE.parent / "assets/fonts/NHDisplay-Bold.otf"), 34)
        for i, st in enumerate(sel):
            X, Y = g + i % n * (W + g), i // n * (H + 76); dr.text((X, Y + 22), f"{list(NAMES).index(st) + 1}  " + (POST.get(st, NAMES[st]) if post else NAMES[st]), font=ft, fill="#16181C"); x = Image.open(f(st)).convert("RGB"); im.paste((x.crop((0, 240, 1080, 1680)) if post else x).resize((W, H), Image.LANCZOS), (X, Y + 76))
        im.save(out, quality=92)
    print("wrote", out, "-", sum(good), "of", len(sel), "passed the check")


if __name__ == "__main__":
    main()
