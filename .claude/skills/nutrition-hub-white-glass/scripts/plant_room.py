#!/usr/bin/env python3
"""Plant Room from a picture (2027-01-01): a plant photo on a plain grey or white backdrop is cut out by its colour, lit to match
and set, out of focus, in front of the dark ribbed wall from bg_plant.py --no-plant.

    python3 plant_room.py wall.png plant.jpg room.png [--x 0.20 --bottom 1.02 --h 0.9 --flip --bright 1.0 --warm 1.0 --blur 7 --dim 0.42]

--x = the plant's middle and --bottom its lowest point, as parts of the frame; --h = its height; --px --py = where the light falls on it (away from the face); --dim = the wall's light. Use only pictures that are free for
business use in a real reel.
"""
import argparse
import cv2, numpy as np
def cut(path, flip=False):
    """a plant on a plain grey or white backdrop -> (its picture 0-255, its see-through mask 0-1), cropped; None if it can't be read"""
    p = cv2.imread(str(path))
    if p is None: return None
    L = cv2.cvtColor(p.astype(np.float32) / 255, cv2.COLOR_BGR2Lab); c = np.hypot(L[..., 1], L[..., 2])
    lo = 9 + 10 * (L[..., 0] > 60); m = np.clip((c - lo) / 9, 0, 1)                      # the plant has colour, the backdrop has none
    m = np.maximum(m, ((L[..., 0] < 22) & (cv2.blur(m, (25, 25)) > .55)).astype(np.float32))   # deep shade between leaves stays
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > .4).astype(np.uint8)); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 0.002 * m.size])
    if not keep.any(): return None
    m *= cv2.dilate(keep.astype(np.uint8), np.ones((5, 5))); core = m > .95                 # the edge takes the leaf's own colour, no pale rim
    k = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 3)[..., None]; fill = cv2.GaussianBlur(p * core[..., None].astype(np.float32), (0, 0), 3) / np.maximum(k, 1e-3)
    f = np.where(core[..., None], p, np.where(k > .02, fill, 0)).astype(np.float32); ys, xs = np.where(keep); f, m = (q[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for q in (f, m))
    return (f[:, ::-1].copy(), m[:, ::-1].copy()) if flip else (f.copy(), m.copy())


def light(size, x, y, bright=1.0, warm=1.0, w=.30, h=.24):
    """one pool of warm side light at x, y (parts of the frame), as a gain per pixel"""
    W, H = size; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return (.10 + 1.05 * np.exp(-(((xx / W - x) / w) ** 2 + ((yy / H - y) / h) ** 2)))[..., None] * bright * np.float32([.55 / warm, 1.0, .92 * warm])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wall"); ap.add_argument("plant"); ap.add_argument("out"); ap.add_argument("--flip", action="store_true")
    for n, d in (("x", .2), ("bottom", 1.02), ("h", .9), ("bright", 1), ("warm", 1), ("blur", 7), ("dim", .42), ("px", .08), ("py", .40)): ap.add_argument("--" + n, type=float, default=d)
    a = ap.parse_args(); wall = cv2.imread(a.wall); got = cut(a.plant, a.flip)
    if wall is None: ap.error("cannot read " + a.wall)
    if got is None: ap.error("cannot read " + a.plant + ", or no plant stands out from its backdrop")
    f, m = got; H, B = wall.shape[:2]; s = a.h * H / f.shape[0]; M = np.float32([[s, 0, a.x * B - f.shape[1] * s / 2], [0, s, a.bottom * H - a.h * H]])
    m = cv2.warpAffine(m, M, (B, H)); f = cv2.warpAffine((f / 255) ** 2.2 , M, (B, H)) * m[..., None]; bl = a.blur * B / 1080
    m, f = (cv2.GaussianBlur(q, (0, 0), bl) for q in (m, f)) if bl > 0 else (m, f)
    F = f * light((B, H), a.px, a.py, a.bright, a.warm); w0 = (wall / 255.0) ** 2.2 * a.dim; sh = cv2.GaussianBlur(np.roll(m, int(.05 * B), 1), (0, 0), 28 * B / 1080)[..., None]
    o = w0 * (1 - .55 * sh) * (1 - m[..., None]) + F; o = np.clip(o, 0, 1) ** (1 / 2.2) + np.random.default_rng(1).normal(0, .006, (H, B, 1)); cv2.imwrite(a.out, np.clip(o * 255, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    main()
