#!/usr/bin/env python3
"""Burn Change over footage (R44, 2027-01-01): at a cut, the next shot burns in over the last frame of the shot before it,
behind a ragged bright edge that starts at one point (--x --y, shares of the frame). Same maths as assets/burn.js.
Run through fx_pro.py: fx_pro.py burn film.mp4 out.mp4 --at 12.4 [--dur 1.0] [--x .5 --y .6] [--color orange]
or edit.json "pro-burn" with "at". Use it on a join into or out of b-roll, or between two states of one picture: the old
shot stands still while it burns, so never while the speaker's old shot should still be talking."""
import cv2, numpy as np


class Burn:
    def __init__(self, a, W, H, fps, last, colour=None):
        self.a, self.last, self.W, self.H = a, last, W, H
        self.edge = np.float32(colour if colour is not None else (1, .62, .22))          # RGB
        rng = np.random.default_rng(7); n = np.zeros((H, W), np.float32)
        for c, k in ((5, .5), (11, .27), (23, .13), (48, .05)): n += k * cv2.resize(rng.random((int(c * H / W) + 2, c + 1), np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x / W - (a.x if a.x_given else .5)) * W / H; y = y / H - (a.y if a.y_given else .6); y *= np.where(y > 0, .85, 1.25)
        f = np.hypot(x, y) * 1.05 + (n - .5) * .50; lo, hi = np.percentile(f, .5), f.max(); self.f = (f - lo) / (hi - lo)          # 0 where it starts, 1 the last corner

    def cues(self): return [(0., "whoosh", -4), (.55 * self.a.dur, "sub", -7)]

    def __call__(self, f, t, k, m):
        p = (t - self.a.s + 1e-4) / self.a.dur
        if p < 0 or p >= 1: return f
        q = (p * 1.18 - .09 - self.f)[..., None]; w = np.clip(q / .012 + .5, 0, 1)
        o = self.last * (1 - w) + f * w; e = np.exp(-np.abs(q) / .016); halo = np.where(q < 0, np.exp(np.minimum(q, 0) / .05), np.exp(-np.maximum(q, 0) / .022)) * min(1, p / .08, (1 - p) / .08)
        o = o + self.edge * halo * .55; e = np.clip(e * 1.15, 0, 1) * min(1, p / .08, (1 - p) / .08)
        return np.clip(o * (1 - e) + np.float32((1, .985, .93)) * e, 0, 1)
