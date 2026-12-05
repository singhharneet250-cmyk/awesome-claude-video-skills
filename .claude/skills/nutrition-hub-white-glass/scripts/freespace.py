#!/usr/bin/env python3
"""Free space under the chest, for placing cards (owner, 2026-12-03: "ALWAYS BELOW CHEST", "change the positions
according to the free space available and choose blur effect when needed").

For each item (a card or a low caption) and its time window it reports:
  - the chest line: the first row where the speaker's matte reaches 85% of its width at the safe floor, plus a margin.
    Cards start at or under it and end by the safe floor (y 1500 on 1080x1920);
  - the band between the two lines, and how busy it is: detail (edges) and motion (hands) per column;
  - for a card of width w: the calmest x centre inside the safe width (72..1008);
  - whether the bottom blur is needed under it (a busy or lively band). Put only the windows of items that sit in
    the band into "bottom_blur": {"when": ...}; when nothing sits low, the blur stays off.

  python3 scripts/freespace.py take.mov --matte matte.mp4 --item "3 g card:8.6-10.9:700" --item "lockup:22.3-23.9"
  (--json out.json writes the same numbers; width 0 or none = blur check only)
"""
import argparse
import json
import subprocess

import cv2
import numpy as np

W, H = 1080, 1920


def frames(path, a, b, n):
    out = []
    for t in np.linspace(a, b, n):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={W}:{H}",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
        if len(raw) < W * H:          # a window that runs to the very end of the take: no frame at its last instant
            continue
        out.append(np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.float32))
    return out


def analyse(src, matte, a, b, w, floor=1500, margin=30, samples=9):
    chest = []
    for mm in frames(matte, a, b, 5):
        wid = (mm > 128).sum(1)
        full = max(1.0, float(np.median(wid[floor - 50:floor])))
        chest.append(next((y for y in range(H // 2 - 60, floor) if wid[y] >= 0.85 * full), floor - 300))
    cl = int(np.median(chest)) + margin
    f = frames(src, a, b, samples)
    z = slice(cl, floor)
    det = np.mean([cv2.magnitude(cv2.Sobel(x, cv2.CV_32F, 1, 0), cv2.Sobel(x, cv2.CV_32F, 0, 1))[z] for x in f], 0)
    mot = np.mean([np.abs(f[i + 1] - f[i])[z] for i in range(len(f) - 1)], 0)
    cols = det.mean(0) / 40 + mot.mean(0) / 6                 # one score per column: detail + motion
    r = {"chest_line": cl, "band": [cl, floor], "detail": round(float(det.mean()), 1), "motion": round(float(mot.mean()), 2),
         "blur_needed": bool(det.mean() > 14 or mot.mean() > 2.5),
         "columns": [round(float(cols[i:i + 90].mean()), 2) for i in range(0, W, 90)]}
    if w:
        lo, hi = 72 + w // 2, W - 72 - w // 2
        xs = list(range(lo, hi + 1, 6)) if hi >= lo else [W // 2]
        best = min(xs, key=lambda c: cols[c - w // 2:c + w // 2].mean())
        r.update(x_centre=best, x=round(best / W, 3),
                 calm_side="right" if cols[W // 2:].mean() < cols[:W // 2].mean() else "left")
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source"); ap.add_argument("--matte", required=True)
    ap.add_argument("--item", action="append", required=True, help='"name:start-end[:width]" in seconds and px')
    ap.add_argument("--floor", type=int, default=1500); ap.add_argument("--margin", type=int, default=30)
    ap.add_argument("--json")
    o = ap.parse_args()
    out = {}
    for it in o.item:
        name, win, *rest = it.split(":")
        a, b = map(float, win.split("-")); w = int(rest[0]) if rest and rest[0] else 0
        r = out[name] = analyse(o.source, o.matte, a, b, w, o.floor, o.margin)
        print(f"{name:16s} chest line y {r['chest_line']}  band {r['band'][0]}-{r['band'][1]} ({r['band'][1] - r['band'][0]} px)"
              f"  detail {r['detail']:5.1f}  motion {r['motion']:4.2f}  -> blur {'NEEDED' if r['blur_needed'] else 'not needed'}"
              + (f"  calmest x centre {r['x_centre']} (x={r['x']}, calm side {r['calm_side']})" if w else ""))
        print("   left->right busyness:", " ".join(f"{c:.2f}" for c in r["columns"]))
    if o.json:
        json.dump(out, open(o.json, "w"), indent=1)


if __name__ == "__main__":
    main()
