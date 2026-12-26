#!/usr/bin/env python3
"""Keep every caption readable across cuts (2026-12-26, the winter reel: "double check the blur effect for the captions").

captions.py picks one tone per caption (white with a dark halo, or ink with a light halo) from the talk. A word held over
a cut kept the tone of the shot before it: ink on the dark jacket, white on the paper b-roll. This pass looks at the
finished picture around each word, frame by frame, and changes words and halo together on the very frame the shot changes.

    python3 caption_tone.py captions.ass film.mp4 [--dry]     # rewrites captions.ass; --dry only reports

Key words (red), pills and Glass UI captions are left as they are.
"""
import argparse, math, re
from pathlib import Path

import cv2
import numpy as np

STYLE = {"ink": "NH-Caption-Ink", "white": "NH-Caption-Strong"}
RAMP = {"ink": ["7F5D40", "664B35", "4C3929", "362A1F", "2E231A", "261C15"],      # captions.py's six strips, top to bottom (BGR)
        "white": ["FFFFFF", "FFFFFF", "FFFFFF", "FEFDFC", "F9F3ED", "F4E8DE"]}
LOW, FPS = 2.5, 30                                        # under 2.5:1 a word is hard to read


def sec(x):
    h, m, s = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


def stamp(t):
    c = round(t * 100); return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ass", type=Path); ap.add_argument("film"); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    lines, caps = a.ass.read_text(encoding="utf-8").splitlines(), {}
    for i, l in enumerate(lines):
        if not l.startswith("Dialogue:"):
            continue
        f = l.split(",", 9)
        tone = "ink" if f[3] == STYLE["ink"] else "white" if f[3] in ("NH-Caption", STYLE["white"]) else None
        pos, an, col = re.search(r"\\pos\(([-\d.]+),([-\d.]+)\)", f[9]), re.search(r"\\an(\d)", f[9]), re.search(r"\\1c&H00(\w{6})&", f[9])
        if tone and pos and col and an and an[1] in "25":
            word = re.sub(r"\{.*?\}", "", f[9]).strip()
            c = caps.setdefault((f[1], f[2], word, pos[0]), dict(t0=sec(f[1]), t1=sec(f[2]), word=word, tone=tone,
                                an=an[1], x=float(pos[1]), y=float(pos[2]), rows=[], cols=[]))
            c["rows"].append(i); c["cols"].append(col[1])
    caps = [c for c in caps.values() if len(c["rows"]) == 6 and c["cols"] == RAMP[c["tone"]] and "\\N" not in c["word"]]
    at = {}
    for c in caps:
        c["n0"], c["n1"], c["bg"] = math.ceil(c["t0"] * FPS - 1e-6), math.ceil(c["t1"] * FPS - 1e-6), []
        for n in range(c["n0"], c["n1"]):
            at.setdefault(n, []).append(c)
    film, n = cv2.VideoCapture(str(a.film)), 0
    while at and n <= max(at) and film.grab():
        if n in at:
            g = cv2.cvtColor(film.retrieve()[1], cv2.COLOR_BGR2GRAY)
            for c in at[n]:                               # a ring just outside the word and its halo
                hw = len(c["word"]) * 27 + 12
                y0, y1 = (c["y"] - 100, c["y"] - 14) if c["an"] == "2" else (c["y"] - 46, c["y"] + 42)
                x0, x1, y0, y1 = int(max(16, c["x"] - hw)), int(min(1064, c["x"] + hw)), int(max(16, y0)), int(min(1904, y1))
                ring = [g[y0 - 10:y0, x0:x1], g[y1:y1 + 10, x0:x1], g[y0:y1, x0 - 14:x0], g[y0:y1, x1:x1 + 14]]
                c["bg"].append(float(np.mean([np.median(r) for r in ring])))
        n += 1
    out, changed = {}, 0
    for c in caps:
        def contrast(bg, tone):
            l = (bg / 255) ** 2.2
            return (l + .05) / .07 if tone == "ink" else 1.05 / (l + .05)
        tones, cur = [], c["tone"]
        for bg in c["bg"]:                                # change only where the word is hard to read and the other tone is clearer
            other = "white" if cur == "ink" else "ink"
            now, new = contrast(bg, cur), contrast(bg, other)
            if (now < LOW and new > 1.3 * now) or (now < 1.6 * LOW and new > 2 * now):
                cur = other
            tones.append(cur)
        k = 0
        while k < len(tones):                             # something passing behind for a moment is no reason to blink
            j = k
            while j < len(tones) and tones[j] == tones[k]:
                j += 1
            if 0 < k and j < len(tones) and j - k < 5:
                tones[k:j] = [tones[k - 1]] * (j - k)
            elif k == 0 and j < len(tones) and j < 3:
                tones[:j] = [tones[j]] * j
            k = j
        if not tones or all(t == c["tone"] for t in tones):
            continue
        cuts = [0] + [k for k in range(1, len(tones)) if tones[k] != tones[k - 1]] + [len(tones)]
        segs = [(c["t0"] if k == 0 else (c["n0"] + k) / FPS - .005, c["t1"] if j == len(tones) else (c["n0"] + j) / FPS - .005, tones[k])
                for k, j in zip(cuts, cuts[1:])]
        changed += 1
        print(f"  {c['t0']:.2f}-{c['t1']:.2f} s {c['word']}: " + ", then ".join(f"{t} from {s:.2f} s" for s, _, t in segs) + f" (was {c['tone']})")
        for i in c["rows"]:
            f = lines[i].split(",", 9)
            strip = int(re.search(r"\d+", f[0])[0])
            out[i] = [",".join([f[0], stamp(s), stamp(e), STYLE[t] if t != c["tone"] else f[3], *f[4:9],
                                re.sub(r"\\1c&H00\w{6}&", rf"\\1c&H00{RAMP[t][strip]}&", f[9])]) for s, e, t in segs]
    if changed and not a.dry:
        a.ass.write_text("\n".join(y for i, l in enumerate(lines) for y in out.get(i, [l])) + "\n", encoding="utf-8")
    print(f"caption tone: {changed} of {len(caps)} captions follow the shot change" if changed else f"caption tone: all {len(caps)} captions fit their shot")


if __name__ == "__main__":
    main()
