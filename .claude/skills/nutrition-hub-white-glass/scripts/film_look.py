#!/usr/bin/env python3
"""Film Look: a quiet cinema finish over a whole reel (owner, 2026-12-29: "make it cinematic with final rendering").

Soft S-curve, cool shadows, a touch of warmth in the lights, darker corners and a hair of still grain (moving grain made the file 46 % bigger) that keeps the
dark walls free of bands (the soft room's own contour lines are smoothed first). Skin is held (no lighter, no other hue), white words and paper stay white, no black bars and
no glow. tempo.py uses it through energy.json: "film": 1 (0.5 = half as strong).

    python3 film_look.py in.png out.png [--strength 1]      one still, to look at
    python3 film_look.py in.mov out.mov [--strength 1]      a film (lossless, the sound copied)
"""
import argparse, subprocess
from pathlib import Path

import cv2
import numpy as np


def cube(path, k=1.0, n=33):
    g = np.linspace(0, 1, n); b, gg, r = np.meshgrid(g, g, g, indexing="ij")
    x = np.stack([r, gg, b], -1).reshape(-1, 3)                                      # .cube order: red runs fastest
    s = lambda t, d: np.clip(t / d, 0, 1) ** 2 * (3 - 2 * np.clip(t / d, 0, 1))
    L = x @ [.2126, .7152, .0722]; mx, mn = x.max(1), x.min(1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (x[:, 1] - x[:, 2]), 2 * x[:, 0] - x[:, 1] - x[:, 2])) % 360
    skin = np.exp(-((hue - 22) / 16) ** 2) * s(sat - .12, .15) * (1 - s(sat - .75, .15)) * s(L - .06, .1)
    white = s(L - .72, .18) * (1 - s(sat - .1, .2))
    d = np.abs((hue - 5 + 180) % 360 - 180); red = np.exp(-(np.maximum(d - 22, 0) / 14) ** 2) * s(sat - .1, .2)      # skin, turban, clothes, red marks
    vivid = s(mx - .8, .15) * s(sat - .55, .25)                                                                   # the graphics' own colours
    k_ = k * (1 - .8 * np.maximum(skin, red)) * (1 - white) * (1 - .8 * vivid)
    e = .5 * L + .5 * mx                                                              # a strong colour is not a shadow
    y = e + .085 * k_ * np.sin(2 * np.pi * (e - .5)) * np.where(e < .5, 1.0, .8)      # the S: 0, .5 and 1 stay put
    o = x * (y / np.maximum(e, 1e-4))[:, None]
    m = (o @ [.2126, .7152, .0722])[:, None]; o = m + (o - m) * (1 + .10 * k_)[:, None]
    lo, hi = (1 - s(L, .45)) * s(L, .03), s(L - .4, .4)
    o = o + (k_ * lo)[:, None] * np.array([-.014, .004, .020]) + (k_ * hi)[:, None] * np.array([.022, .006, -.024])
    Path(path).write_text(f"LUT_3D_SIZE {n}\n" + "\n".join("%.6f %.6f %.6f" % tuple(v) for v in np.clip(o, 0, 1)) + "\n")


def corners(path, k=1.0, w=1080, h=1920):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx / w - .5) / .62, (yy / h - .47) / .66); v = 1 - .34 * k * np.clip((d - .62) / .55, 0, 1) ** 1.6
    cv2.imwrite(str(path), np.repeat((v * 65535 + .5).astype(np.uint16)[..., None], 3, 2))


def graph(work, k=1.0, v="0:v", c="1:v"):
    """The filter graph from [v] with the corner picture as input [c], ending in [film]."""
    work = Path(work); cube(work / "film.cube", k); corners(work / "corners.png", k)
    return (f"[{v}]scale=in_color_matrix=bt709:in_range=tv,format=gbrp16le,deband=1thr=0.012:2thr=0.012:3thr=0.012:range=28:blur=1,lut3d=file='{work / 'film.cube'}':interp=tetrahedral[g];[{c}]format=gbrp16le[q];"
            f"[g][q]blend=all_mode=multiply:shortest=1,noise=alls=3,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[film]")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path); ap.add_argument("out", type=Path); ap.add_argument("--strength", type=float, default=1)
    a = ap.parse_args(); still = a.src.suffix.lower() in (".png", ".jpg", ".jpeg"); w = a.out.resolve().parent
    g = graph(w, a.strength)
    if still:
        g = g.replace("in_color_matrix=bt709:in_range=tv,", "", 1).replace("scale=,", "").replace("scale=format", "format").replace("scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "format=rgb24")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(a.src), *([] if still else ["-loop", "1", "-framerate", "30"]), "-i", str(w / "corners.png"),
                    "-filter_complex", g, "-map", "[film]", *(["-frames:v", "1"] if still else ["-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]), str(a.out)], check=True)


if __name__ == "__main__":
    main()
