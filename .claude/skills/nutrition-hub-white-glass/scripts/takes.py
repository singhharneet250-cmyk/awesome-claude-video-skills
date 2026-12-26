#!/usr/bin/env python3
"""
Take picker and pause cut: the editor's first pass (owner, 2026-12-19: "Full fiill the gaps", after Claude became the
director and editor of the reels, decisions 34 and 35). The Director's brief asks for each beat in its own take with a
second try and the hook three ways; this picks the best read of every beat and cuts its pauses, so the body take is
built from the best delivery instead of by ear.

  python3 takes.py pick script.txt takes/*.mov --out-dir picks/      # score every take, pick per beat
  python3 takes.py build picks/takes.json --out body.mov             # the picked reads, pauses cut, joined

script.txt: one beat per line, as the brief's script; "2: line" or "2 | line" names a beat, "1a:", "1b:", "1c:" are
alternatives for the same slot (the three hooks: the best read of any of them wins); "#" starts a comment.

pick, for every take and beat:
  - words: the local transcriber (transcribe.py, IndicWhisper Punjabi; --lang hi/en), cached as <take>.words.json in
    --out-dir/words (or --words-dir); the Roman drafts are matched to the script by consonant skeleton, so spelling
    differences ("menth" for "mehnat") don't count against a read
  - the read: the stretch of the take that says the line best; when a take restarts the line, the last clean read wins
    and the restarts are named
  - script match (40): how much of the line is said, in order
  - fluency (20): extra or repeated words (fumbles, fillers, false starts) and very long pauses
  - delivery (20): loudness, liveliness (how much the voice moves) and pace (about 2-4 words a second)
  - picture (20): the face found and its eyes, sharpness on the face (against the sharpest take) and a steady frame
  writes takes.json (every candidate and the picks), takes.md (the table and why) and takes.jpg (a frame of each
  candidate, the pick outlined in Logo Red). It makes no video.

build: each picked read from its speech onset to its offset (from the audio, not the word timings), every pause of
--pause s or more (0.35) shortened to --gap s (0.16: 0.10 s of room sound after the last word, 0.06 s before the next),
10 ms fades on every join so nothing clicks, then joined in slot order; --speed 1.1 speeds it up (voice kept natural by
atempo, as on the creatine reel); --match moves each read's colour to the other picks' median (per-channel gains of
0.85-1.15 and offsets matching each channel's level and spread, only on reads more than 2 ΔE off: a new look, so show a still and ask first, decision 29). The source's pixel
format and colour tags are kept (no colour conversion: decision 29); x264 CRF 8 slow and PCM sound, as the body takes always were. Also writes <out>.segments.json (take and line per
stretch) and <out>.words.json (the script's words over each line's speech) for timeline.py and captions.py. Check
the captions' words against what was said, as always (decision 6).
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 16000
HOP = 0.02                                   # audio frames of 20 ms
RED = (211, 2, 4)


# ---- script and words ------------------------------------------------------------------------------------------------
def read_script(path):
    beats, n = [], 0
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.match(r"^(\d+[a-z]?)\s*[:|]\s+(.*)$", line)
        if m:
            bid, text = m.group(1), m.group(2).strip()
        else:
            n += 1
            bid, text = str(n), line
        if m and bid[:-1].isdigit() and bid[-1].isalpha():
            slot = bid[:-1]
        else:
            slot = bid
        if bid.isdigit():
            n = int(bid)
        beats.append({"id": bid, "slot": slot, "text": text, "said": said_words(text)})
    if not beats:
        sys.exit(f"{path}: no lines")
    return beats


def said_words(text):
    """The line's words as spoken: hyphens split ("ghatto-ghatt" is two words), a number range is said with "ton"."""
    t = re.sub(r"(\d)\s*[-–]\s*(\d)", r"\1 ton \2", text)
    return [w for w in re.split(r"[\s\-–]+", t) if re.sub(r"[^\w]", "", w)]


def skel(word):
    """A word's consonant skeleton, so Roman spelling variants match: mehnat/menth -> mnt, phir/fir -> fr."""
    w = re.sub(r"[^a-z]", "", word.lower())
    for a, b in (("ph", "f"), ("w", "v"), ("z", "j"), ("q", "k"), ("ck", "k"), ("c", "k"), ("x", "ks")):
        w = w.replace(a, b)
    w = w.replace("kh", "k").replace("gh", "g").replace("jh", "j").replace("th", "t").replace("dh", "d") \
         .replace("bh", "b").replace("sh", "s").replace("kk", "k")
    core = re.sub(r"[aeiouyh]", "", w)
    core = re.sub(r"(.)\1+", r"\1", core)
    return core or w[:1]


def words_for(take, wdir, lang):
    j = wdir / f"{take.stem}.words.json"
    if not j.is_file():
        wdir.mkdir(parents=True, exist_ok=True)
        print(f"→ transcribe {take.name} ({lang})", flush=True)
        subprocess.run([sys.executable, HERE / "transcribe.py", str(take), "--lang", lang, "--out", str(j)], check=True)
    return [w for w in json.loads(j.read_text(encoding="utf-8")) if str(w.get("word", "")).strip()]


def restarts_before(script_words, words, i):
    """Earlier tries of the line in this take before word i: stretches that match the line's start (a false start)."""
    target = "".join(skel(w) for w in script_words)
    sk = [skel(w["word"]) for w in words[:i]]
    found, k = [], 0
    while k < len(sk):
        best = None
        acc = ""
        for j in range(k, len(sk)):
            acc += sk[j]
            if j - k + 1 < 2 or len(acc) < 0.2 * len(target):
                continue
            r = difflib.SequenceMatcher(None, target[:len(acc) + 2], acc, autojunk=False).ratio()
            if r >= 0.8 and (best is None or j > best[1] and r >= best[2] - 0.05):
                best = (k, j, r)
        if best and skel(words[best[0]]["word"])[:2] == target[:2]:
            found.append(best)
            k = best[1] + 1
        else:
            k += 1
    return found


def best_windows(script_words, words):
    """Every stretch of the take scored against the line; returns [(ratio, i, j)] best first."""
    target = "".join(skel(w) for w in script_words)
    sk = [skel(w["word"]) for w in words]
    n, k = len(words), len(script_words)
    out = []
    lo, hi = max(1, int(k * 0.5)), max(2, int(k * 1.7) + 2)
    for i in range(n):
        acc = ""
        for j in range(i, min(n, i + hi)):
            acc += sk[j]
            if j - i + 1 < lo:
                continue
            sm = difflib.SequenceMatcher(None, target, acc, autojunk=False)
            out.append((sm.ratio(), i, j))
    out.sort(key=lambda x: (-round(x[0], 2), -x[1]))      # near-ties: the later read wins (the last try is usually clean)
    return out


# ---- audio and picture -----------------------------------------------------------------------------------------------
_AUDIO = {}


def audio(take):
    if take not in _AUDIO:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(take), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True)
        x = np.frombuffer(r.stdout, np.float32)
        hop = int(SR * HOP)
        nfr = max(1, len(x) // hop)
        fr = x[:nfr * hop].reshape(nfr, hop) if len(x) >= hop else np.zeros((1, hop), np.float32)
        db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
        thr = max(-48.0, float(np.percentile(db, 90)) - 24)
        speech = db > thr
        # silent runs of 0.2 s or more
        sil, start = [], None
        for i, s in enumerate(list(speech) + [True]):
            if not s and start is None:
                start = i
            elif s and start is not None:
                if (i - start) * HOP >= 0.2:
                    sil.append((start * HOP, i * HOP))
                start = None
        _AUDIO[take] = {"x": x, "db": db, "speech": speech, "sil": sil, "dur": len(x) / SR}
    return _AUDIO[take]


def snap(take, a, b):
    """The read from its speech onset to its offset: the word timings are rough, the audio isn't."""
    A = audio(take)
    a2 = [z for s, z in A["sil"] if a - 0.8 <= z <= a + 0.15]
    b2 = [s for s, z in A["sil"] if b - 0.15 <= s <= b + 0.8]
    a = max(a2) if a2 else a
    b = min(b2) if b2 else b
    return max(0.0, a), min(A["dur"], max(b, a + 0.3))


def measure_audio(take, a, b, pause):
    A = audio(take)
    i0, i1 = int(a / HOP), max(int(a / HOP) + 1, int(b / HOP))
    db, sp = A["db"][i0:i1], A["speech"][i0:i1]
    pauses = [(s, z) for s, z in A["sil"] if s > a + 0.05 and z < b - 0.05 and z - s >= pause]
    x = A["x"][int(a * SR):int(b * SR)]
    talk = sp.sum() * HOP
    return {"loud": round(float(np.median(db[sp])) if sp.any() else -60.0, 1),
            "lively": round(float(np.std(db[sp])) if sp.sum() > 5 else 0.0, 1),
            "clip": round(float((np.abs(x) > 0.99).mean() * 100) if len(x) else 0.0, 3),
            "pauses": [[round(s, 2), round(z, 2)] for s, z in pauses], "talk": round(float(talk), 2)}


_FACE = None


def measure_picture(take, a, b):
    import cv2
    global _FACE
    if _FACE is None:
        _FACE = (cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"),
                 cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml"))
    face, eye = _FACE
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.2f}", "-t", f"{max(0.5, b - a):.2f}", "-i", str(take),
                        "-vf", "fps=2,scale=540:-2", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    h = 960
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(take)], capture_output=True, text=True).stdout.strip().split(",")
    if len(probe) == 2 and probe[0].isdigit():
        h = int(round(540 * int(probe[1]) / int(probe[0]) / 2) * 2)
    n = len(r.stdout) // (540 * h)
    frames = np.frombuffer(r.stdout[:n * 540 * h], np.uint8).reshape(n, h, 540) if n else np.zeros((0, h, 540), np.uint8)
    found = eyes = 0
    sharp, shifts, mid = [], [], None
    prev = None
    for k, g in enumerate(frames):
        f = face.detectMultiScale(g, 1.1, 5, minSize=(50, 50))
        if len(f):
            x, y, w, hh = max(f, key=lambda r_: r_[2] * r_[3])
            found += 1
            crop = g[y:y + hh, x:x + w]
            if len(eye.detectMultiScale(crop[:hh // 2], 1.1, 6, minSize=(10, 10))):
                eyes += 1
            sharp.append(float(cv2.Laplacian(crop, cv2.CV_64F).var()))
        else:
            sharp.append(float(cv2.Laplacian(g[h // 4:3 * h // 4, 135:405], cv2.CV_64F).var()))
        small = cv2.resize(g, (135, h // 4)).astype(np.float32)
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, small)
            shifts.append(float(np.hypot(dx, dy) * 4))
        prev = small
    n = max(1, len(frames))
    return {"face": round(found / n, 2), "eyes": round(eyes / n, 2), "sharp": round(float(np.median(sharp)) if sharp else 0.0, 1),
            "shake": round(float(np.median(shifts)) if shifts else 0.0, 1)}


def read_colour(take, a, b):
    """The read's colour from 3 frames: mean RGB (0-255), CIELAB and the RGB spread, for the colour match across takes."""
    import cv2
    rgb, px = [], []
    for t in (a + (b - a) * k for k in (0.25, 0.5, 0.75)):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(take), "-frames:v", "1", "-vf",
                              "scale=135:240", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == 135 * 240 * 3:
            px.append(np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.float32))
    if not px:
        return None, None, None
    allp = np.concatenate(px)
    m, sd = allp.mean(0), allp.std(0)
    lab = cv2.cvtColor(allp.reshape(-1, 1, 3) / 255, cv2.COLOR_RGB2LAB).reshape(-1, 3).mean(0)
    return [round(float(x), 2) for x in m], [round(float(x), 2) for x in lab], [round(float(x), 2) for x in sd]


# ---- scoring ---------------------------------------------------------------------------------------------------------
def score(c, sharpest):
    k = c["n_script"]
    match = 40 * min(1.0, max(0.0, (c["ratio"] - 0.4) / 0.5))
    extra = max(0, c["n_said"] - k - max(1, round(k * 0.15)))
    long_p = sum(1 for s, z in c["pauses"] if z - s > 0.8)
    flu = max(0.0, 20 - 3 * extra - 3 * c["repeats"] - 1 * long_p)
    loud = 6 if c["loud"] >= -32 else max(0.0, 6 - (-32 - c["loud"]) * 0.6)
    lively = 7 * min(1.0, c["lively"] / 6.0)
    pace = c["pace"]
    pace_p = 7 if 2.0 <= pace <= 5.0 else max(0.0, 7 - abs(pace - (2.0 if pace < 2.0 else 5.0)) * 5)
    clip = 0 if c["clip"] < 0.05 else 3
    deliv = max(0.0, loud + lively + pace_p - clip)
    pic = 8 * c["face"] + 4 * c["eyes"] + 5 * (min(1.0, c["sharp"] / sharpest) if sharpest else 1) + \
        (3 if c["shake"] < 3 else 1.5 if c["shake"] < 8 else 0)
    c["parts"] = {"match": round(match, 1), "fluency": round(flu, 1), "delivery": round(deliv, 1), "picture": round(pic, 1)}
    c["score"] = round(match + (flu + deliv + pic) * match / 40, 1)     # a read that doesn't say the line can't win on looks
    notes = []
    if c["restarts"]:
        notes.append(f"restarted {c['restarts']}x (at {', '.join(f'{t:.1f}' for t in c['restart_at'])} s): the last clean read is used")
    if extra:
        notes.append(f"{extra} extra word(s): a fumble or filler")
    if c["repeats"]:
        notes.append(f"{c['repeats']} repeated word(s)")
    if long_p:
        notes.append(f"{long_p} long pause(s), cut in the build")
    if c["loud"] < -32:
        notes.append(f"quiet ({c['loud']} dB): move the phone closer")
    if c["clip"] >= 0.05:
        notes.append("sound clipped: lower the input")
    if not 2.0 <= pace <= 5.0:
        notes.append(f"pace {pace} words/s ({'slow' if pace < 2.0 else 'fast'})")
    if c["face"] < 0.8:
        notes.append(f"face found in {int(c['face'] * 100)} % of the read")
    if c["shake"] >= 8:
        notes.append("shaky frame")
    c["notes"] = notes
    return c


def pick(a):
    beats = read_script(a.script)
    takes = [Path(t) for t in a.takes]
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    wdir = Path(a.words_dir) if a.words_dir else out / "words"
    cands = []
    for t in takes:
        words = words_for(t, wdir, a.lang)
        if not words:
            print(f"WARN  {t.name}: no words found (silent or not speech)")
            continue
        for b in beats:
            sw = b["said"]
            wins = best_windows(sw, words)
            if not wins or wins[0][0] < a.min_match:
                continue
            r, i, j = wins[0]
            restarts = restarts_before(sw, words, i)        # earlier tries of the same line in this take
            s, e = snap(t, float(words[i]["start"]), float(words[j]["end"]))
            au = measure_audio(t, s, e, a.pause)
            sk = [skel(w["word"]) for w in words[i:j + 1]]
            ssk = [skel(w) for w in sw]
            own = sum(1 for x, y in zip(ssk, ssk[1:]) if x == y and len(x) > 1)   # the line's own doubles aren't fumbles
            reps = max(0, sum(1 for x, y in zip(sk, sk[1:]) if x == y and len(x) > 1) - own)
            talk = max(0.3, au["talk"])
            cands.append({"take": str(t), "beat": b["id"], "slot": b["slot"], "text": b["text"], "start": round(s, 2),
                          "end": round(e, 2), "ratio": round(r, 3), "n_script": len(sw), "n_said": j - i + 1,
                          "said": " ".join(w["word"] for w in words[i:j + 1]), "repeats": reps,
                          "restarts": len(restarts), "restart_at": [round(float(words[x]["start"]), 2) for x, _, _ in restarts],
                          "pace": round(len(sw) / talk, 2), **au})
    keep = []
    for c in sorted(cands, key=lambda c: -c["ratio"]):
        if not any(k["take"] == c["take"] and k["slot"] != c["slot"] and
                   min(k["end"], c["end"]) - max(k["start"], c["start"]) > 0.5 * min(k["end"] - k["start"], c["end"] - c["start"])
                   for k in keep):
            keep.append(c)
    cands = keep
    if not cands:
        sys.exit("no take says any line of the script (check the script, the language, or --min-match)")
    for c in cands:
        c.update(measure_picture(Path(c["take"]), c["start"], c["end"]))
        c["rgb"], c["lab"], c["rgb_sd"] = read_colour(Path(c["take"]), c["start"], c["end"])
    sharpest = max(c["sharp"] for c in cands) or 1
    for c in cands:
        score(c, sharpest)
    picks, slots = [], []
    for b in beats:
        if b["slot"] not in slots:
            slots.append(b["slot"])
    for sl in slots:
        mine = sorted([c for c in cands if c["slot"] == sl], key=lambda c: -c["score"])
        texts = [b for b in beats if b["slot"] == sl]
        if not mine:
            picks.append({"slot": sl, "beat": texts[0]["id"], "text": texts[0]["text"], "take": None,
                          "notes": ["no take says this line: film it, or drop the beat"]})
            continue
        best = dict(mine[0])
        if len(mine) > 1 and mine[0]["score"] - mine[1]["score"] < 5:
            best["notes"] = best["notes"] + [f"close call with {Path(mine[1]['take']).name} ({mine[1]['score']}): "
                                             "check both by eye"]
        picks.append(best)
    labs = [p["lab"] for p in picks if p.get("lab")]
    if len(labs) > 1:                                   # colour across the picks: a take shot in other light stands out
        ref = np.median(np.array(labs), 0)
        for p in picks:
            if p.get("lab"):
                p["colour_de"] = round(float(np.linalg.norm(np.array(p["lab"]) - ref)), 1)
                if p["colour_de"] > 4:
                    p["notes"] = p["notes"] + [f"colour {p['colour_de']} ΔE off the other picks: build --match "
                                               "(shown on a still first, decision 29)"]
    res = {"script": beats, "pause": a.pause, "picks": picks, "candidates": cands}
    (out / "takes.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    md = ["# Take picker", "", f"{len(takes)} takes, {len(beats)} lines, {len(cands)} reads found. Score out of 100: "
          "script match 40, fluency 20, delivery 20, picture 20.", "",
          "| Beat | Line | Pick | Read | Score (match/fluency/delivery/picture) | Notes | Other reads |", "|---|---|---|---|---|---|---|"]
    for p in picks:
        if not p.get("take"):
            md.append(f"| {p['slot']} | {p['text'][:50]} | none | | | {'; '.join(p['notes'])} | |")
            continue
        others = sorted([c for c in cands if c["slot"] == p["slot"] and not (c["take"] == p["take"] and c["start"] == p["start"])],
                        key=lambda c: -c["score"])
        pp = p["parts"]
        md.append(f"| {p['beat']} | {p['text'][:50]} | {Path(p['take']).name} | {p['start']:.2f}-{p['end']:.2f} s | "
                  f"**{p['score']}** ({pp['match']}/{pp['fluency']}/{pp['delivery']}/{pp['picture']}) | "
                  f"{'; '.join(p['notes']) or 'clean'} | "
                  + ", ".join(f"{Path(c['take']).name} {c['score']}" for c in others[:3]) + " |")
    (out / "takes.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    sheet(res, out / "takes.jpg")
    print("\n".join(md[4:]))
    print(f"\nwrote {out / 'takes.json'}, {out / 'takes.md'}, {out / 'takes.jpg'}")


def sheet(res, path):
    from PIL import Image, ImageDraw, ImageFont
    rows = [p for p in res["picks"] if p.get("take")]
    if not rows:
        return
    W, H, cols = 180, 320, 4
    font_p = HERE.parent / "assets" / "fonts" / "Inter-Bold.ttf"
    try:
        f = ImageFont.truetype(str(font_p if font_p.is_file() else next((HERE.parent / "assets" / "fonts").glob("Inter*.ttf"))), 15)
    except Exception:
        f = ImageFont.load_default()
    im = Image.new("RGB", (60 + cols * (W + 10), len(rows) * (H + 40) + 10), "white")
    d = ImageDraw.Draw(im)
    for r, p in enumerate(rows):
        y = 10 + r * (H + 40)
        d.text((8, y + H // 2), p["beat"], fill=(32, 43, 56), font=f)
        mine = sorted([c for c in res["candidates"] if c["slot"] == p["slot"]], key=lambda c: -c["score"])[:cols]
        for k, c in enumerate(mine):
            x = 60 + k * (W + 10)
            t = (c["start"] + c["end"]) / 2
            fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", c["take"], "-frames:v", "1", "-vf",
                                 f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if len(fr) == W * H * 3:
                im.paste(Image.frombytes("RGB", (W, H), fr), (x, y))
            if c["take"] == p["take"] and c["start"] == p["start"]:
                d.rectangle((x - 3, y - 3, x + W + 2, y + H + 2), outline=RED, width=4)
            d.text((x, y + H + 6), f"{Path(c['take']).stem} {c['score']}", fill=(32, 43, 56), font=f)
    im.save(path, quality=88)


# ---- build -----------------------------------------------------------------------------------------------------------
def keep_ranges(take, s, e, pause, gap):
    """The read's speech with every pause of `pause` s or more shortened to `gap` s."""
    A = audio(take)
    ranges, cur = [], max(0.0, s - 0.08)
    for ps, pz in A["sil"]:
        if ps > s + 0.05 and pz < e - 0.05 and pz - ps >= pause:
            ranges.append((cur, ps + gap * 0.625))           # 0.10 s of room sound after the word
            cur = pz - gap * 0.375                           # 0.06 s before the next
    ranges.append((cur, min(A["dur"], e + 0.14)))
    return [(round(a, 3), round(b, 3)) for a, b in ranges if b - a > 0.05]


def build(a):
    res = json.loads(Path(a.picks).read_text(encoding="utf-8"))
    picks = [p for p in res["picks"] if p.get("take")]
    if not picks:
        sys.exit("no picks to build")
    pause = a.pause if a.pause is not None else res.get("pause", 0.35)
    takes = list(dict.fromkeys(p["take"] for p in picks))
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=pix_fmt,color_primaries,color_transfer,color_space,r_frame_rate", "-of", "json", takes[0]],
                        capture_output=True, text=True)
    st = (json.loads(pr.stdout or "{}").get("streams") or [{}])[0]
    pix = st.get("pix_fmt", "yuv420p")
    pix = pix if pix in ("yuv420p", "yuv420p10le", "yuv422p", "yuv422p10le") else "yuv420p"
    tags = []
    for k, opt in (("color_primaries", "-color_primaries"), ("color_transfer", "-color_trc"), ("color_space", "-colorspace")):
        if st.get(k) and st[k] != "unknown":
            tags += [opt, st[k]]
    # takes of different sizes (one sent as 720p; 2026-12-25) are fitted to one frame: --size, or the most common size
    def shown(t):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", t, "-frames:v", "1", "-f", "image2pipe", "-c:v", "ppm", "-"], capture_output=True).stdout
        m = re.match(rb"P6\s+(\d+)\s+(\d+)", r[:40])
        return (int(m.group(1)), int(m.group(2))) if m else None
    sizes = {t: shown(t) for t in takes}
    have = [z for z in sizes.values() if z]
    size = tuple(int(x) for x in a.size.lower().split("x")) if a.size else (max(set(have), key=have.count) if have else None)
    for t, z in sizes.items():
        if size and z and z[0] < size[0] * 0.95:
            print(f"WARN  {Path(t).name}: {z[0]}x{z[1]} is smaller than {size[0]}x{size[1]}, it will look softer: ask for the original file")
    num, _, den = str(st.get("r_frame_rate", "30/1")).partition("/")
    fps = float(num) / float(den or 1) if float(num or 0) else 30.0
    pieces = []                                              # cut on whole frames: picture and sound stay the same length
    for p in picks:
        for r0, r1 in keep_ranges(p["take"], p["start"], p["end"], pause, a.gap):
            f0, f1 = round(r0 * fps), round(r1 * fps)
            if f1 > f0:
                pieces.append((takes.index(p["take"]), f0 / fps, f1 / fps, p, f0, f1))
    gain = {}
    if a.match:                                          # each read's colour moved to the picks' median (decision 29: asked first)
        for p in picks:
            if not p.get("rgb_sd"):
                p["rgb"], p["lab"], p["rgb_sd"] = read_colour(p["take"], p["start"], p["end"])
        ok = [p for p in picks if p.get("rgb_sd")]
        if len(ok) > 1:
            ref_m = np.median(np.array([p["rgb"] for p in ok]), 0)
            ref_sd = np.median(np.array([p["rgb_sd"] for p in ok]), 0)
            ref_lab = np.median(np.array([p["lab"] for p in ok]), 0)
            for p in ok:
                if float(np.linalg.norm(np.array(p["lab"]) - ref_lab)) > 2:
                    # each channel's level and spread moved to the median's (gain 0.85-1.15, offset within 24 of 255)
                    g = np.clip(ref_sd / np.maximum(np.array(p["rgb_sd"]), 1), 0.85, 1.15)
                    o = np.clip(ref_m - g * np.array(p["rgb"]), -24, 24)
                    gain[id(p)] = (g, o)
                    print(f"  match {Path(p['take']).stem}: " + ", ".join(f"{c} x{g[k]:.3f} {o[k]:+.1f}" for k, c in enumerate("RGB")))
    fc, labels = [], ""
    for k, (i, r0, r1, p, f0, f1) in enumerate(pieces):
        d = r1 - r0
        g = gain.get(id(p))
        mix = (",lutrgb=" + ":".join(f"{c}='clip(val*{g[0][k]:.4f}+{g[1][k]:.2f},0,255)'" for k, c in enumerate("rgb"))
               + f",format={pix}") if g is not None else ""
        fit = (f",scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase:flags=lanczos,crop={size[0]}:{size[1]},setsar=1"
               if size and (a.size or len(set(have)) > 1) else "")
        fc.append(f"[{i}:v]trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS{fit}{mix},format={pix}[v{k}]")
        fc.append(f"[{i}:a]atrim=start={r0:.6f}:end={r1:.6f},asetpts=PTS-STARTPTS,aresample=48000,"
                  f"afade=t=in:d=0.01,afade=t=out:st={max(0, d - 0.01):.3f}:d=0.01[a{k}]")
        labels += f"[v{k}][a{k}]"
    fc.append(f"{labels}concat=n={len(pieces)}:v=1:a=1[vc][ac]")
    sp = a.speed
    if abs(sp - 1) > 1e-3:
        fc.append(f"[vc]setpts=PTS/{sp}[v];[ac]atempo={sp}[a]")
    else:
        fc.append("[vc]null[v];[ac]anull[a]")
    out = Path(a.out)
    cmd = ["ffmpeg", "-y", "-v", "error", "-nostdin"]
    for t in takes:
        cmd += ["-i", t]
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "8",
            "-pix_fmt", pix, *tags, "-c:a", "pcm_s16le", "-ar", "48000", str(out)]
    print(f"→ build {out.name}: {len(picks)} reads, {len(pieces)} pieces from {len(takes)} takes", flush=True)
    subprocess.run(cmd, check=True)
    # segments and words on the new timeline
    segs, words, t0 = [], [], 0.0
    for p in picks:
        mine = [(r0, r1) for i, r0, r1, q, *_ in pieces if q is p]
        dur = sum(r1 - r0 for r0, r1 in mine) / sp
        segs.append({"take": Path(p["take"]).stem, "start": round(t0, 3), "end": round(t0 + dur, 3), "text": p["text"],
                     "score": p.get("score")})
        # the line's words spread by letters over its speech (head 0.08 s and tail 0.14 s left out)
        speech = []
        acc = t0
        for k, (r0, r1) in enumerate(mine):
            a0 = r0 + (0.08 if k == 0 else a.gap * 0.375)
            a1 = r1 - (0.14 if k == len(mine) - 1 else a.gap * 0.625)
            speech.append((acc + (a0 - r0) / sp, acc + (a1 - r0) / sp))
            acc += (r1 - r0) / sp
        total = sum(max(0, y - x) for x, y in speech) or 1
        lw = p["text"].split()
        letters = sum(len(w) for w in lw) or 1
        def at(frac):
            left = frac * total
            for x, y in speech:
                if left <= y - x:
                    return x + left
                left -= max(0, y - x)
            return speech[-1][1]
        cum = 0
        for w in lw:
            s_ = at(cum / letters); cum += len(w); e_ = at(cum / letters)
            words.append({"word": w, "start": round(s_, 3), "end": round(e_, 3)})
        t0 += dur
    out.with_suffix(".segments.json").write_text(json.dumps(segs, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    out.with_suffix(".words.json").write_text(json.dumps(words, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    raw = sum(p["end"] - p["start"] for p in picks)
    print(f"wrote {out} ({t0:.2f} s; the reads were {raw:.2f} s with pauses), {out.with_suffix('.segments.json').name}, "
          f"{out.with_suffix('.words.json').name}")
    for s in segs:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f}  {s['take']:<10} {s['text'][:70]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick", help="score every take against the script and pick the best read per beat")
    p.add_argument("script")
    p.add_argument("takes", nargs="+")
    p.add_argument("--out-dir", default="picks")
    p.add_argument("--words-dir", help="cached <take>.words.json files (default: <out-dir>/words)")
    p.add_argument("--lang", default="pa", choices=["pa", "hi", "en"])
    p.add_argument("--pause", type=float, default=0.35, help="a silence this long (s) is a pause to cut")
    p.add_argument("--min-match", type=float, default=0.6, help="the least script match for a read to count")
    b = sub.add_parser("build", help="join the picked reads with their pauses cut")
    b.add_argument("picks")
    b.add_argument("--out", default="body.mov")
    b.add_argument("--pause", type=float, help="default: the pick's --pause")
    b.add_argument("--gap", type=float, default=0.16, help="what is left of each cut pause (s)")
    b.add_argument("--match", action="store_true", help="match each read's colour to the others' (a new look: show a still "
                   "and ask first, decision 29)")
    b.add_argument("--size", help="WxH of the body, e.g. 1080x1920 (default: the takes' own most common size)")
    b.add_argument("--speed", type=float, default=1.0, help="1.1 speeds the talk up 10 %% (atempo keeps the voice natural)")
    a = ap.parse_args()
    pick(a) if a.cmd == "pick" else build(a)


if __name__ == "__main__":
    main()
