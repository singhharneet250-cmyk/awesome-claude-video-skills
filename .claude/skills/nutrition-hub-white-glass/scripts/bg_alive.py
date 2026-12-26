#!/usr/bin/env python3
"""bg_alive.py: a photo room that lives (2026-12-25, owner: "Make background seems alive for transition as well as side affects").

Used by bg_camera.py --alive, with ONE wide photo given once and a --crop zoom,x,y for each place on the wall:
  python3 bg_camera.py take.mov --bg wall.jpg --alive --crop 1.35,.57,.48 --crop 1.15,.76,.58 --rooms 1,2,2,1 \\
          --cuts 4.9,6.9,15.3 --lamps ".479,.52;.829,.51" --out body_D.mov --matte-out matte_D.mp4
All the time: leaves sway, the lamps swing a little on their cords and breathe, the window light drifts over the wall, dust
floats behind the speaker and soft bokeh at the two sides in front. On a cut where the room number changes, the camera pans
along the wall to the next place (0.6 s, motion blur), the lamps flare and warm light comes in from the side; the face stays clear."""
import cv2
import numpy as np

WARM = np.float32([.42, .70, 1.0])          # BGR


class Alive:
    def __init__(self, path, crops, gain, blur, size, shots, pick, lamps, strength=1.0, seed=7):
        self.W, self.H = size; W, H = size
        im = cv2.imread(path)
        if im is None:
            raise SystemExit(f"cannot read {path}")
        self.fit = max(W / im.shape[1], H / im.shape[0]); z = max(c[0] for c in crops); s = self.fit * z
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA); self.zmax = z
        h, w = im.shape[:2]; self.w, self.h = w, h
        r = int(blur); v, u = np.mgrid[-r:r + 1, -r:r + 1]; disc = np.clip(blur + .5 - np.hypot(u, v), 0, 1).astype(np.float32)
        lin = (im.astype(np.float32) / 255) ** 2.2
        self.im = np.clip(cv2.filter2D(lin, -1, disc / disc.sum(), borderType=cv2.BORDER_REFLECT) * gain, 0, 1) ** (1 / 2.2)
        # what sways: leaves (green, not the teal glass) and the lamp cords; quarter size, soft, so pots and boxes keep still
        q = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
        b, g, rr = q[..., 0], q[..., 1], q[..., 2]
        leaf = ((g > rr * 1.04) & (g > b * 1.22) & (g > 25)).astype(np.float32) + ((g > b * 1.45) & (rr > 150) & (g > 165)).astype(np.float32)
        self.leaf = np.clip(cv2.GaussianBlur(np.clip(cv2.morphologyEx(leaf, cv2.MORPH_OPEN, np.ones((3, 3))), 0, 1), (0, 0), 7) * 1.5, 0, 1)
        self.lamps = [(x * w, y * h) for x, y in lamps]; cord = np.zeros_like(self.leaf); yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
        for x, y in self.lamps:
            down = np.clip(yy * 4 / y, 0, 1.12) * np.clip((y + .075 * h - yy * 4) / (.035 * h), 0, 1)
            cord = np.maximum(cord, np.exp(-((xx * 4 - x) / (.021 * w)) ** 4) * down)
        self.cord = cord.astype(np.float32); self.k = strength
        self.crops, self.shots, self.pick = crops, shots, pick
        self.turns = [(a, pick[i - 1], pick[i]) for i, (a, _) in enumerate(shots) if i and pick[i] != pick[i - 1]]
        g = np.random.default_rng(seed)
        self.dust = g.random((30, 5)); self.bokeh = g.random((12, 5))
        self.y8, self.x8 = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)

    def _place(self, t):
        c = np.float64(self.crops[self.pick[max(0, sum(t >= a - 1e-3 for a, _ in self.shots) - 1)]])
        for a, i, j in self.turns:
            u = (t - a + .28) / .6
            if 0 <= u <= 1:
                u = u * u * u * (u * (6 * u - 15) + 10); c = np.float64(self.crops[i]) * (1 - u) + np.float64(self.crops[j]) * u
        return c

    def hit(self, t):
        """(0-1 light of the turn at t, side it comes from)"""
        best = (0.0, 1)
        for a, i, j in self.turns:
            v = float(np.exp(-((t - a - .02) / (.13 if t < a else .24)) ** 2))
            if v > best[0]:
                best = (v, 1 if self.crops[j][1] >= self.crops[i][1] else -1)
        return best

    def _mat(self, t, bs, bx, anchor):
        z, cx, cy = self._place(t); W, H = self.W, self.H; k = self.zmax / z
        hw, hh = W * k / 2, H * k / 2; X = np.clip(cx * self.w, hw, self.w - hw); Y = np.clip(cy * self.h, hh, self.h - hh)
        # output pixel -> photo pixel: first undo the camera's scale about the face, then the place on the wall
        a = k / bs; return a, X - hw + k * (anchor[0] - (anchor[0] + bx) / bs), Y - hh + k * (anchor[1] - anchor[1] / bs)

    def room(self, t, bs, bx, anchor, sm=lambda x: x):
        W, H = self.W, self.H; a, tx, ty = self._mat(t, bs, bx, anchor); M = np.float32([[a, 0, tx], [0, a, ty]])
        inv = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
        n = 4                                                  # the sway field, small
        Mq = np.float32([[a * n / 4, 0, tx / 4], [0, a * n / 4, ty / 4]]); sz = (W // n, H // n)
        leaf = cv2.warpAffine(self.leaf, Mq, sz, flags=inv); cord = cv2.warpAffine(self.cord, Mq, sz, flags=inv)
        hit, _ = self.hit(t); y, x = np.mgrid[0:H // n, 0:W // n].astype(np.float32)
        px, py = (x * n * a + tx) / self.w, (y * n * a + ty) / self.h
        wind = self.k * (1 + 1.6 * hit)
        dx = leaf * wind * (5.5 * np.sin(1.9 * t + 34 * px) + 2.5 * np.sin(3.7 * t + 90 * px + 40 * py)) + cord * wind * 13 * np.sin(1.35 * t + 9 * px)
        dy = leaf * wind * 2.2 * np.sin(2.3 * t + 60 * py + 20 * px)
        gx = cv2.resize(np.float32(x * n + dx), (W, H), interpolation=cv2.INTER_LINEAR); gy = cv2.resize(np.float32(y * n + dy), (W, H), interpolation=cv2.INTER_LINEAR)
        o = cv2.remap(self.im, np.float32(gx * a + tx), np.float32(gy * a + ty), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        a2, tx2, _ = self._mat(t + 1 / 30, bs, bx, anchor); v = abs(tx2 - tx) / a * .55
        if v > 2:
            o = cv2.blur(o, (int(v) | 1, 1))
        X, Y = self.x8 * 8 / W, self.y8 * 8 / H
        d = X * .8 + Y * .45 + .045 * np.sin(.33 * t) + .02 * t * .35                                    # window light drifting over the wall
        beam = .5 + .5 * np.sin(d * 11); beam = beam * beam * (3 - 2 * beam) * np.clip(1.25 - Y * 1.1, 0, 1)
        shade = 1 - self.k * .085 * (1 - beam)
        L = np.zeros((H // 8, W // 8), np.float32)
        for i, (lx, ly) in enumerate(self.lamps):
            sway = self.k * (1 + 1.6 * hit) * 13 * np.sin(1.35 * t + 9 * lx / self.w)
            qx, qy = (lx - tx) / a / 8 - sway / 8, (ly - ty) / a / 8 + 3
            br = 1 + .10 * np.sin(2.1 * t + i * 2) + .06 * np.sin(5.3 * t + i) + 1.7 * hit
            r2 = (self.x8 - qx) ** 2 + (self.y8 - qy) ** 2
            L += br * (.34 * np.exp(-r2 / 7 ** 2) + .15 * np.exp(-r2 / 26 ** 2))
        dust = np.zeros((H // 4, W // 4), np.float32)
        for p, q, r, s, u in self.dust:
            x0 = (p + .012 * t * (s - .4) + .02 * np.sin(.5 * t + 9 * u)) % 1 * W / 4; y0 = (q - .016 * t * (.4 + r)) % 1 * H / 4
            cv2.circle(dust, (int(x0 * 16), int(y0 * 16)), int((.7 + 1.5 * r) * 16), .22 + .4 * (.5 + .5 * np.sin(1.3 * t + 12 * u)), -1, cv2.LINE_AA, 4)
        dust = cv2.GaussianBlur(dust, (0, 0), 1.1)
        o = o * cv2.resize(shade, (W, H))[..., None]
        add = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * WARM + cv2.resize(dust, (W, H))[..., None] * np.float32([.7, .88, 1]) * .55
        return np.float32(1 - (1 - np.clip(o, 0, 1)) * (1 - np.clip(add, 0, .95)))

    def front(self, out, t, al=None):
        """light at the two sides; with the cut-out (al) the floating specks stay off the speaker: on a dark jacket they
        look like stains (2026-12-25)"""
        W, H = self.W, self.H; X = self.x8 * 8 / W; Y = self.y8 * 8 / H; hit, side = self.hit(t)
        L = np.zeros((H // 8, W // 8), np.float32)
        for p, q, r, s, u in self.bokeh:
            x0 = (.10 * p if s < .5 else 1 - .10 * p) + .012 * np.sin(.6 * t + 7 * u); y0 = (q - .02 * t * (.5 + r)) % 1.1
            m = np.zeros_like(L); cv2.circle(m, (int(x0 * W / 8 * 16), int(y0 * H / 8 * 16)), int((3 + 5 * r) * 16), 1, -1, cv2.LINE_AA, 4)
            L += cv2.GaussianBlur(m, (0, 0), 1.2) * (.10 + .10 * (.5 + .5 * np.sin(.9 * t + 11 * u))) * (1 + hit)
        e = 1 - X if side > 0 else X
        leak = hit * .8 * np.exp(-(e / (.17 + .05 * np.sin(5 * Y + 3 * t))) ** 2)
        specks = cv2.resize(L * self.k, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        if al is not None:
            specks = specks * (1 - np.clip(al.reshape(H, W, 1), 0, 1))
        add = specks * np.float32([.55, .80, 1]) + \
            cv2.resize(leak * self.k, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * np.float32([.18, .52, 1])
        return 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(add, 0, .9))
