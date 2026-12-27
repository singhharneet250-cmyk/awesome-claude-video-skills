#!/usr/bin/env python3
"""VFX laid over a finished reel (owner, 2026-12-26: "Make original video version with more energetic background and vfx"):
effects on the cuts and coloured light sweeping behind the speaker on the big words. No scene is rendered again.

    python3 vfx_pass.py film.mov out.mov --spec energy.json --matte take-matte.mp4

energy.json, times in the finished reel's seconds:
  {"cuts":  [{"at": 4.933, "fx": "zoomcut"}, {"at": 15.267, "fx": "glitch"}, {"at": 26.367, "fx": "streak", "color": "red"},
             {"at": 64.3, "fx": "flash"}],
   "light": [{"at": 1.2, "color": "#F91C00"}],          a soft beam crosses the room behind the speaker in 0.7 s
   "zoom":  [{"at": 7.7, "end": 9.1, "kind": "punch", "from": 1, "to": 1.07},   in on a word in 4 frames, held to "end" (a cut)
             {"at": 1.15, "kind": "hit"},             a big word lands: 1.05 and back in 0.4 s with a short shake
             {"at": 70.95, "end": 72.9, "kind": "push", "to": 1.08}],            a slow push in; "release": true eases it back
   "words": [{"at": 8.09}],                          read by stress.py: the caption pops bigger and in colour
   "lift":  [[8.09, 8.47]],                          read by tempo.py: the voice 2.5 dB up on these seconds
   "sfx":   [{"t": 1.2, "sfx": "impact"}]}              read by tempo.py
zoomcut and streak come from fx_pro.py, glitch and flash from slide.py. The sound is copied from the film.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

import cv2
import numpy as np

HERE, W, H, FPS = Path(__file__).resolve().parent, 1080, 1920, 30
PAD, SPAN, PEAK = 15, 0.7, 0.42                          # frames round a cut; the sweep's seconds and strength


def run(c):
    p = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"{c[1]}: {p.stderr[-600:]}")


def frames(f, n0=0, n=None, gray=False):
    c = ["ffmpeg", "-v", "error", "-nostdin", *(["-ss", f"{max(0, n0 - .5) / FPS:.4f}"] if n0 else []), "-i", str(f),
         *(["-frames:v", str(n)] if n else []), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "bgr24", "-"]
    p, k = subprocess.Popen(c, stdout=subprocess.PIPE, bufsize=1 << 24), W * H * (1 if gray else 3)
    while len(b := p.stdout.read(k)) == k:
        yield np.frombuffer(b, np.uint8).reshape((H, W) if gray else (H, W, 3))
    p.stdout.close(); p.wait()


def zoomed(f, t, zs):
    """One frame with the zooms running at t seconds, round the face; the words at the sides keep their margin in a hit."""
    z, rush, dx, dy = 1.0, 0.0, 0.0, 0.0
    for c in zs:
        u, kind = t - c["at"] + .5 / FPS, c.get("kind", "punch")
        if u < 0 or (kind != "hit" and t > c["end"] - .5 / FPS):
            continue
        if kind == "hit":
            pk = c.get("to", 1.05) - 1; q = u * FPS
            if q < 13:
                k = min(q / 2.5, 1) if q < 2.5 else (1 - (q - 2.5) / 10.5) ** 2
                z = max(z, 1 + pk * k); rush = max(rush, .03 * k if q < 5 else 0)
                dx += 7 * k * np.sin(q * 2.4); dy += 9 * k * np.cos(q * 2.1)
            continue
        a, b, L = c.get("from", 1), c["to"], c["end"] - c["at"]
        if kind == "push":
            p = min(u / L, 1); v = a + (b - a) * p * p * (3 - 2 * p)
        else:
            p = min(u * FPS / 4, 1); v = a + (b - a) * (1 - (1 - p) ** 3) + .012 * min(u / L, 1); rush = max(rush, .05 * (1 - p))
        if c.get("release"):
            p = np.clip((c["end"] - t) * FPS / 9, 0, 1); v = 1 + (v - 1) * p * p * (3 - 2 * p)
        z = v if c.get("from") else max(z, v)
    if z < 1.0005:
        return f
    cx, cy = W * .5, H * .42; lim = (z - 1) * W * .5 - 1; dx, dy = np.clip(dx, -max(lim, 0), max(lim, 0)), np.clip(dy, -max(lim, 0), max(lim, 0))
    warp = lambda k: cv2.warpAffine(f, np.float32([[k, 0, cx - k * cx + dx], [0, k, cy - k * cy + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if rush < .004:
        return warp(z)
    return np.mean([warp(z + rush * i / 5).astype(np.float32) for i in range(6)], 0).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", type=Path); ap.add_argument("out", type=Path)
    ap.add_argument("--spec", type=Path, required=True); ap.add_argument("--matte", type=Path)
    a = ap.parse_args(); sp = json.loads(a.spec.read_text()); new = {}
    with tempfile.TemporaryDirectory(dir=a.out.parent) as td:
        td = Path(td)
        for i, c in enumerate(sp.get("cuts", [])):
            n = round(c["at"] * FPS); n0 = max(0, n - PAD); t = (n - n0) / FPS; src, dst = td / f"{i}.mp4", td / f"{i}x.mp4"
            run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{max(0, n0 - .5) / FPS:.4f}", "-i", a.film, "-frames:v", 2 * PAD, "-an", "-vf", f"setpts=N/{FPS}/TB", "-r", FPS,
                 "-c:v", "libx264", "-qp", 0, "-preset", "ultrafast", src])
            if c["fx"] in ("glitch", "flash"):
                run([sys.executable, HERE / "slide.py", src, dst, f"--{c['fx']}", f"{t:.4f}"])
            else:
                run([sys.executable, HERE / "fx_pro.py", c["fx"], src, dst, "--at", f"{t:.4f}", *(["--color", c["color"]] if c.get("color") else [])])
            old, got = list(frames(src)), list(frames(dst))
            if len(old) != len(got):
                sys.exit(f"{c['fx']} at {c['at']}: {len(got)} frames for {len(old)}")
            hit = [k for k in range(len(got)) if np.abs(old[k][::8, ::8].astype(int) - got[k][::8, ::8]).mean() > 1.5]
            print(f"  {c['at']:.2f} s {c['fx']}: {len(hit)} frames changed", flush=True)
            new.update({n0 + k: got[k] for k in hit})
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32); u = xx / W + (yy / H - .4) * .35          # the beam leans
        light = {}
        for l in sp.get("light", []):
            n, k = round(l["at"] * FPS), round(SPAN * FPS)
            light.update({n + j: (j / (k - 1), l) for j in range(k)})
        for n in list(light):                             # a cut ends the sweep: it belongs to the shot before it
            if any(c - 6 <= n < c + 8 for c in (round(x["at"] * FPS) for x in sp.get("cuts", []))):
                del light[n]
        mt = dict(zip(sorted(light), [None] * len(light)))
        for l in sp.get("light", []):
            n, k = round(l["at"] * FPS), round(SPAN * FPS)
            for j, m in enumerate(frames(a.matte, n, k, True)):
                mt[n + j] = m
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-i", str(a.film), "-map", "0:v", "-map", "1:a?", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                                "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-colorspace", "bt709", "-color_primaries", "bt709",
                                "-color_trc", "bt709", "-c:a", "copy", str(a.out)], stdin=subprocess.PIPE)
        for n, f in enumerate(frames(a.film)):
            f = new.get(n, f)
            if n in light and mt.get(n) is not None:
                p, l = light[n]; h = l["color"].lstrip("#"); col = np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32)
                x = -.35 + 1.7 * (1 - (1 - p) ** 1.6) if l.get("dir", "lr") == "lr" else 1.35 - 1.7 * (1 - (1 - p) ** 1.6)
                beam = np.exp(-((u - x) / .2) ** 2) + .45 * np.exp(-((u - x + .32) / .08) ** 2)
                al = cv2.resize(beam, (W, H)) * PEAK * np.sin(np.pi * p) ** .6 * (1 - mt[n].astype(np.float32) / 255)
                lum = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
                al = (np.clip(al, 0, .6) * np.clip((lum - 60) / 110, 0, 1))[..., None]      # on the wall, not on the words
                f = np.clip(f * (1 - al) + (col * .8 + 255 * .2) * al + .5, 0, 255).astype(np.uint8)
            enc.stdin.write(zoomed(f, n / FPS, sp.get("zoom", [])).tobytes())
        enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
