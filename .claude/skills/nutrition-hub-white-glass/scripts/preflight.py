#!/usr/bin/env python3
"""preflight.py: the mistakes that once reached the owner, checked on every plan (2026-12-25, owner: "Upgrade yourself to
remove every errors"). timeline.py check, beats, plan and render call problems(e); alone: preflight.py edit.json

  captions   a caption word that is big on screen at the same moment (decision 6); an unknown caption style; no captions at all
  titles     a numbered list with a number missing: the talk says "Panjvi" but no title starts with "5."
  exposure   the face in the take: blown out (over 20 % of the skin at full brightness) or too dark
Each problem is (level, text) like the other rules; add a check here whenever a new kind of mistake turns up."""
import json, re, subprocess, sys
from pathlib import Path
from urllib.parse import parse_qsl

ORD = [("pehli", "pehla", "pahli"), ("dooji", "dooja", "duji", "duja", "dusri"), ("teeji", "teeja", "tiji", "tija", "tisri"),
       ("chauthi", "chautha", "chothi"), ("panjvi", "panjva", "panjvin", "paanchvi"), ("chhevi", "chheva"), ("sattvi", "sattva")]
TEXT = ("items", "label", "tag", "word", "words", "text", "foods", "win", "lose", "a", "b", "lines", "lead", "title")
SMALL = {"di", "de", "da", "te", "nu", "ne", "vi", "ta", "hai", "ton", "vich", "naal", "layi", "ate"}
norm = lambda s: re.findall(r"[a-z0-9%]+", s.lower())


def cues(e):
    p = str(e.get("_words") or "")
    if not p or not Path(p).is_file():
        return []
    if p.lower().endswith(".srt"):
        sec = lambda v: sum(float(x) * m for x, m in zip(v.strip().replace(",", ".").split(":"), (3600, 60, 1)))
        out = []
        for blk in Path(p).read_text(encoding="utf-8").strip().split("\n\n"):
            ln = blk.strip().splitlines()
            if len(ln) >= 3 and "-->" in ln[1]:
                a, b = ln[1].split("-->"); out.append((sec(a), sec(b), re.sub(r"\{.*?\}", "", " ".join(ln[2:]))))
        return out
    w = json.loads(Path(p).read_text(encoding="utf-8")); w = w.get("words", []) if isinstance(w, dict) else w
    return [(x["start"], x["end"], x.get("word", x.get("text", ""))) for x in w]


def screen(e):
    """(start, end, words) of every big text on screen"""
    out = []
    for f in e.get("effects", []):
        t = " ".join(re.sub(r":[a-z#0-9:]+", "", x) for k in ("lines", "words", "word", "text") for x in str(f.get(k) or "").split("|"))
        out.append((float(f["start"]), float(f["end"]), t))
    for o in e.get("overlays", []) + [b for b in e.get("broll", []) if b.get("template")]:
        q = dict(parse_qsl(o["template"].partition("?")[2]))
        t = " ".join(re.sub(r"(^|,)[\w-]+:[\w#-]+:", " ", q[k]) for k in TEXT if q.get(k))
        out.append((float(o["start"]), float(o.get("end") or o["start"] + o.get("_dur", 3)), t))
    return out


def face(take):
    """(share of the face's skin at full brightness, its median brightness) over six frames; None = no face found"""
    import cv2
    import numpy as np
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", take], capture_output=True, text=True).stdout or 0)
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); r = []
    for k in range(6):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{d * (k + .5) / 6:.2f}", "-i", take, "-frames:v", "1", "-vf", "scale=540:-2",
                              "-c:v", "png", "-f", "image2pipe", "-"], capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(raw, np.uint8), 1) if raw else None
        fs = det.detectMultiScale(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 1.1, 6, minSize=(70, 70)) if im is not None else ()
        if len(fs):
            x, y, w, h = max(fs, key=lambda b: b[2] * b[3]); c = im[y + h // 5:y + h, x + w // 5:x + w - w // 5]
            s = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); m = (s[..., 0] > 4) & (s[..., 0] < 24) & (s[..., 1] > 45) & (s[..., 2] > 60)
            if m.sum() > 300:
                r.append(((c[m].max(1) > 250).mean(), np.median(c[m].max(1))))
    return tuple(np.median(np.array(r), 0)) if r else None


def problems(e):
    out, cap, cs, sc = [], e.get("captions"), cues(e), screen(e)
    if cap:
        if cap.get("style") and cap["style"] not in ("footage", "strong", "ink", "glass"):
            out.append(("FAIL", f"captions style \"{cap['style']}\": footage, strong, ink or glass (or leave it out)"))
        if not cs:
            out.append(("FAIL", "captions are on but there is no caption in the words file"))
        rep = []          # a depth scene takes its own captions out of a words.json (timeline.py cap_words); an .srt is the editor's
        own = [] if str(e.get("_words")).lower().endswith(".srt") else [(f["start"] + float(str(f.get("times", "0")).split(",")[0]) - .05, f["end"]) for f in e.get("effects", []) if f.get("effect") in ("pro-topicscene", "pro-bwscene")]
        own += [] if str(e.get("_words")).lower().endswith(".srt") else [(float(b["start"]) - .05, float(b["end"])) for b in e.get("broll", []) if "tub-steps.html" in str(b.get("template"))]
        icw = [] if str(e.get("_words")).lower().endswith(".srt") else [(f["start"], f["end"], str(f.get("text"))) for f in e.get("effects", []) if f.get("effect") == "pro-iconword"]
        for a, b, t in cs:
            if any(x <= a < y for x, y in own):
                continue
            for x, y, big in sc:
                hit = [w for w in norm(t) if w not in SMALL and w in norm(big)]
                if hit and icw and any(x0 - .05 <= a < y0 and hit[0] in norm(tx) for x0, y0, tx in icw):
                    continue                          # Icon and Word takes its own word out of the captions
                if hit and a < y - .05 and b > x + .05:
                    rep.append(f"{hit[0]} {a:.1f} s"); break
        if rep:
            out.append(("FAIL", f"{len(rep)} caption words repeat a word that is big on screen (decision 6): " + ", ".join(rep[:8]) + (" ..." if len(rep) > 8 else "")))
    said = [w for p in sorted(Path(e["_base"]).glob("*.words.json"))[:1] for *_, t in cues({"_words": p}) for w in norm(t)] or [w for *_, t in cs for w in norm(t)]
    have = {int(m) for *_, t in sc for m in re.findall(r"(?<!\d)(\d{1,2})\.\s", t)}
    if len(have) >= 2:
        miss = [n + 1 for n, v in enumerate(ORD) if n + 1 not in have and any(w in said for w in v)]
        if miss:
            out.append(("FAIL", "numbered titles: the talk names number " + ", ".join(map(str, miss)) + " but no title on screen does"))
    try:
        f = face(str(e["_src"]))
    except Exception as x:
        f = None; out.append(("WARN", f"face exposure not checked: {x}"))
    if f and f[0] > .20:
        out.append(("FAIL", f"the face is too bright: {f[0] * 100:.0f} % of the skin is blown out (bg_camera.py --correct, or the grade)"))
    elif f and f[1] < 95:
        out.append(("WARN", f"the face is dark (median {f[1]:.0f} of 255)"))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__); sys.exit()
    p = Path(sys.argv[1]).resolve(); e = json.loads(p.read_text()); e["_base"] = p.parent; e["_src"] = p.parent / e["source"]
    e["_words"] = str(p.parent / e["words"]) if e.get("words") else None
    r = problems(e); print("\n".join(f"{a}  {b}" for a, b in r) or "preflight: OK"); sys.exit(any(a == "FAIL" for a, _ in r))
