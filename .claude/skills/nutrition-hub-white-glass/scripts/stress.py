#!/usr/bin/env python3
"""Stress the spoken words that carry the meaning (owner, 2026-12-26: "Make stress on words and try effects like zoom etc").

    python3 stress.py film.mov out.mov --clean before-captions.mp4 --ass captions.ass --spec energy.json

energy.json "words": [{"at": 8.09}, {"at": 13.67, "color": "blue"}]   the start of the caption, in seconds
Each one pops in bigger (1.4x, a small overshoot) and in colour (red by default); the caption it replaces is taken off with
the picture from before the captions, only in the band round the word. Zooms are in vfx_pass.py, the voice lift in tempo.py.
"""
import argparse, json, math, re, subprocess, tempfile
from pathlib import Path

import numpy as np

W, H, FPS, BAND, SIZE = 1080, 1920, 30, 125, 140
DARK = {"red": "FC472D", "orange": "FE6301", "blue": "01D0FE", "yellow": "FDCD01"}      # over the jacket and dark scenes
LIGHT = {"red": "DC2211", "orange": "D94E00", "blue": "0077B6", "yellow": "B87A00"}     # over the pale wall and paper scenes


def sec(x):
    h, m, s = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


def events(ass):
    """[start, end, x, y, text, style, raw head] of every caption in an .ass (its six gradient strips as one)."""
    out = {}
    for l in ass.read_text(encoding="utf-8").splitlines():
        if l.startswith("Dialogue:"):
            f = l.split(",", 9); p = re.search(r"\\pos\((\d+),(\d+)\)", f[9])
            if p:
                out.setdefault((sec(f[1]), sec(f[2])), [sec(f[1]), sec(f[2]), int(p[1]), int(p[2]), re.sub(r"\{[^}]*\}", "", f[9]), f[3], f])
    return sorted(out.values(), key=lambda e: e[0])


def pick(ass, words):
    ev, got = events(ass), []
    for w in words:
        e = min(ev, key=lambda e: abs(e[0] - w["at"]))
        if abs(e[0] - w["at"]) > .06:
            raise SystemExit(f"no caption starts at {w['at']} s (nearest: {e[4]} at {e[0]:.2f})")
        same = [x for x in ev if x[4] == e[4] and x[3] == e[3] and abs(x[0] - e[1]) < .02]         # a tone change splits a word
        got += [(e, e[1], w, True)] + [(x, x[1], w, False) for x in same[:1]]          # the second part keeps the size, in its own tone
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", type=Path); ap.add_argument("out", type=Path)
    for k in ("--clean", "--ass", "--spec"):
        ap.add_argument(k, type=Path, required=True)
    a = ap.parse_args(); words = pick(a.ass, json.loads(a.spec.read_text())["words"]); swap = {}
    head = a.ass.read_text(encoding="utf-8").split("\nDialogue:")[0]
    with tempfile.TemporaryDirectory(dir=a.out.parent) as td:
        for i, (e, end, w, pop) in enumerate(words):
            n0, n1 = math.ceil(e[0] * FPS - .01), math.ceil(end * FPS - .01); y0, y1 = max(0, e[3] - BAND) // 2 * 2, min(H, (e[3] + BAND) // 2 * 2)          # even rows: an odd crop loses one
            dark = "Ink" not in e[5]; hx = (DARK if dark else LIGHT)[w.get("color", "red")]; bgr = hx[4:] + hx[2:4] + hx[:2]
            if not w.get("keep"):          # red or orange on a brown shirt sinks: measure what is behind the word and take the scheme's yellow then (2026-12-29)
                g = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{(n0 + n1) / 2 / FPS:.3f}", "-i", str(a.clean), "-frames:v", "1", "-vf",
                                    f"crop=280:90:{int(min(max(e[2] - 140, 0), W - 280))}:{int(min(max(e[3] - 45, 0), H - 90))}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                lum = lambda c: (np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722]))
                if len(g) == 280 * 90 * 3:
                    bg = float(np.percentile(lum(np.frombuffer(g, np.uint8).reshape(-1, 3) / 255), 75 if dark else 25)); con = lambda h: (max(lum(np.array([int(h[j:j + 2], 16) / 255 for j in (0, 2, 4)])), bg) + .05) / (min(lum(np.array([int(h[j:j + 2], 16) / 255 for j in (0, 2, 4)])), bg) + .05)
                    pal = DARK if dark else LIGHT
                    if con(hx) < 2.5 and con(pal["yellow"]) > con(hx) + .6:
                        print(f"  {e[4]}: {w.get('color', 'red')} is only {con(hx):.1f}:1 here, yellow {con(pal['yellow']):.1f}:1", flush=True); hx = pal["yellow"]; bgr = hx[4:] + hx[2:4] + hx[:2]
            style = "NH-Caption-Strong" if dark else "NH-Caption-Ink"; x = min(max(e[2], 60 + 34 * len(e[4])), W - 60 - 34 * len(e[4]))
            t = (rf"{{\an5\pos({x},{e[3]})\blur6\fsp-7\1c&H{bgr}&" + (rf"\fscx70\fscy70\t(0,100,\fscx{SIZE + 12}\fscy{SIZE + 12})\t(100,190,\fscx{SIZE}\fscy{SIZE})" if pop
                    else rf"\fscx{SIZE}\fscy{SIZE}") + "}" + e[4])
            f = Path(td) / f"{i}.ass"; f.write_text(head + f"\nDialogue: 0,0:00:00.00,0:00:09.00,{style},,0,0,0,,{t}\n", encoding="utf-8")
            p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{max(0, n0 - .5) / FPS:.4f}", "-i", str(a.clean), "-frames:v", str(n1 - n0), "-an", "-vf",
                                f"setpts=N/{FPS}/TB,ass={f}:fontsdir={Path(__file__).resolve().parents[1] / 'assets/fonts'},crop={W}:{y1 - y0}:0:{y0}",
                                "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
            b = np.frombuffer(p.stdout, np.uint8).reshape(-1, y1 - y0, W, 3)
            for k in range(len(b)):
                swap[n0 + k] = (y0, y1, b[k])
            print(f"  {e[0]:.2f}-{end:.2f} s  {e[4]}  {w.get('color', 'red')}", flush=True)
        ramp_ = lambda h: np.clip(np.minimum(np.arange(h) + 1, np.arange(h)[::-1] + 1) / 20, 0, 1)[:, None, None].astype(np.float32)
        r = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", str(a.film), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=1 << 24)
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf",
                                "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-g", "60",
                                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(a.out)], stdin=subprocess.PIPE)
        n = 0
        while len(b := r.stdout.read(W * H * 3)) == W * H * 3:
            if n in swap:
                y0, y1, s = swap[n]; ramp = ramp_(y1 - y0); f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
                f[y0:y1] = (f[y0:y1] * (1 - ramp) + s * ramp + .5).astype(np.uint8); b = f.tobytes()
            enc.stdin.write(b); n += 1
        enc.stdin.close(); enc.wait(); r.wait()


if __name__ == "__main__":
    main()
