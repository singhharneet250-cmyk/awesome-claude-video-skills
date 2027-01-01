#!/usr/bin/env python3
"""Grade a cut-out (paper-cut character, product, prop) to the light of the picture behind it.

  paper_grade.py measure bg.jpg                          the picture's light, as numbers
  paper_grade.py put bg.jpg cutout.png out.jpg [--x .5 --feet .9 --h .5 --sink .04 --raw]
      --x centre, --feet ground line, --h height: shares of the frame.  --raw = no grade (the "before")
      --sink how deep the feet stand in grass, as a share of the figure's height (0 on rock, wood or floor)

What it matches: black and white level, the colour of the lights and of the shadows, how strong the colours are, how
dark the ground is where the feet stand, a light rim on the bright side, a soft light wrap and a shadow on the ground.
Skin keeps its own hue (half the tint), and the background itself is never changed. Needs cv2 and numpy.
"""
import argparse, json
import cv2, numpy as np
f32 = np.float32
lab = lambda im: cv2.cvtColor(im.astype(f32) / 255, cv2.COLOR_BGR2LAB)
bgr = lambda L: np.clip(cv2.cvtColor(L.astype(f32), cv2.COLOR_LAB2BGR), 0, 1) * 255


def measure(bg, x=.5, feet=.9):
    s = cv2.resize(bg, (360, int(360 * bg.shape[0] / bg.shape[1])), interpolation=cv2.INTER_AREA)
    L = lab(s); l = L[..., 0]; h, w = l.shape; q = lambda p: float(np.percentile(l, p)); ab = lambda m: L[m][:, 1:].mean(0)
    top = l[:h // 2]; side = float(top[:, 2 * w // 3:].mean() - top[:, :w // 3].mean())
    g = l[int(h * max(0, feet - .06)):int(h * min(1, feet + .04)) + 1, int(w * max(0, x - .2)):int(w * min(1, x + .2)) + 1]
    G = L[int(h * max(0, feet - .06)):int(h * min(1, feet + .04)) + 1, int(w * max(0, x - .2)):int(w * min(1, x + .2)) + 1]
    return dict(black=q(2), mid=q(50), white=q(98), high_ab=[float(v) for v in ab(l >= q(92))], low_ab=[float(v) for v in ab(l <= q(8))],
                chroma=float(np.hypot(L[..., 1], L[..., 2]).mean()), side=side, ground=float(g.mean()), ground_hi=float(np.percentile(g, 96)), ground_ab=[float(v) for v in G[..., 1:].reshape(-1, 2).mean(0)])


def cap(v, m):
    v = np.array(v, f32); n = np.hypot(*v); return v * min(1, m / n) if n > 0 else v


def grade(cut, a, m):
    """cut: BGR 0..255, a: alpha 0..1 (same size), m: measure() -> graded BGR"""
    L = lab(cut); l = L[..., 0]; on = a > .9; h = l.shape[0]
    lo, hi = np.percentile(l[on], [1, 99]); bk = np.clip(m['black'] + 4, 6, 20); wt = np.clip(m['white'] - 1, 82, 97)
    t = np.clip((l - lo) / max(hi - lo, 1), 0, 1); new = bk + t * (wt - bk)
    new = l + (new - l) * .75                                             # three quarters of the way: still paper
    ys = np.where(on.any(1))[0]; y = np.clip((np.arange(h) - ys[0]) / max(ys[-1] - ys[0], 1), 0, 1)[:, None]
    dark = np.clip((48 - m['ground']) / 48, 0, 1) * np.clip((95 - m['ground_hi']) / 45, .3, 1)                          # a dark ground: the light falls off to the feet
    new = new * (1 - .42 * dark * y ** 1.6)
    back = np.clip((72 - m['ground_hi']) / 40, 0, 1)                         # nothing bright on the ground: we see the shaded side
    new = new * (1 - .17 * back)
    hue = np.degrees(np.arctan2(L[..., 2], L[..., 1])); ch = np.hypot(L[..., 1], L[..., 2])
    skin = ((hue > 38) & (hue < 74) & (ch > 18) & (ch < 52) & (l > 38)).astype(f32)
    tint = cap(m['high_ab'], 14)[None, None] * (t ** 1.2)[..., None] * .85 + cap(m['low_ab'], 8)[None, None] * ((1 - t) ** 2)[..., None] * .6
    tint = tint + cap(m['ground_ab'], 9)[None, None] * (.35 * y ** 3)[..., None]      # the ground's colour bounces up
    sat = np.clip(.70 + m['chroma'] / 100, .76, 1.0); knee = np.where(ch > 48, (48 + (ch - 48) * .5) / np.maximum(ch, 1), 1)[..., None]  # no neon
    out = np.dstack([new, L[..., 1:] * knee * (sat + (1 - sat) * .5 * skin[..., None]) + tint * (1 - .5 * skin[..., None])])
    return bgr(out)


def put(bg, cut4, x=.5, feet=.9, hh=.5, raw=False, sink=0):
    H, W = bg.shape[:2]; a = cut4[..., 3]; ys, xs = np.where(a > 40); c = cut4[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = hh * H / c.shape[0]; c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    A = np.zeros((H, W), f32); C = np.zeros((H, W, 3), f32); ch, cw = c.shape[:2]; y0, x0 = int(feet * H - ch), int(x * W - cw / 2)
    sy, sx = max(0, -y0), max(0, -x0); ey, ex = min(ch, H - y0), min(cw, W - x0)
    A[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = c[sy:ey, sx:ex, 3] / 255.; C[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = c[sy:ey, sx:ex, :3]
    B = bg.astype(f32)
    if raw: return (B * (1 - A[..., None]) + C * A[..., None]).astype(np.uint8)
    m = measure(bg, x, feet); u = H / 1920.
    C = grade(C, A, m)
    blur = lambda im, s: cv2.GaussianBlur(im, (0, 0), max(.5, s * u))
    edge = np.clip(A - blur(A, 9), 0, 1) * 2 * A                           # light wrap: the picture's light creeps over the edge
    wrap = blur(B, 40); wl = wrap.max(-1) / 255
    k = np.clip(edge * .3 * wl, 0, .22)[..., None] * (.3 + .7 * C.max(-1, keepdims=True) / 255); C = C * (1 - k) + wrap * k    # blacks stay black
    d = 7 * u * (1 if m['side'] > 0 else -1); M = f32([[1, 0, -d], [0, 1, 6 * u]])        # rim: top edge on the bright side
    rim = blur(np.clip(A - cv2.warpAffine(A, M, (W, H)), 0, 1), 1.5) * A * (.35 + .65 * C.max(-1) / 255)
    light = bgr(np.array([[[min(97, m['white']), *cap(m['high_ab'], 16)]]], f32))[0, 0]
    k = np.clip(rim * np.clip(.2 + abs(m['side']) / 45, .2, .5), 0, 1)[..., None]; C = C * (1 - k) + light * k
    sh = np.zeros((H, W), f32); w2 = cw * .40                                       # shadow: small and dark, then wide and soft
    for ry, op, s in ((.045, .50, 9), (.10, .28, 26)):
        e = np.zeros((H, W), f32); cv2.ellipse(e, (int(x * W - np.sign(m['side']) * cw * .05), int(feet * H - 8 * u)), (int(w2 * (1 if s < 20 else 1.3)), int(cw * ry)), 0, 0, 360, 1, -1)
        sh = 1 - (1 - sh) * (1 - op * blur(e, s))
    dk = bgr(np.array([[[4, *cap(m['low_ab'], 6)]]], f32))[0, 0]
    B = B * (1 - sh[..., None]) + dk * sh[..., None]
    if sink:                                                               # blades of the picture's own grass over the shoes
        base = int(feet * H); n = np.random.default_rng(3); dp = sink * hh * H; yy = np.arange(H)[:, None]
        A = A * np.clip((base - dp * .22 - yy) / (dp * .3) + 1, 0, 1).astype(f32)         # the soles fade into the ground
        y1 = min(H - 1, base + int(dp * 1.5)); x0, x1 = int(max(0, x * W - cw * .55)), int(min(W - 1, x * W + cw * .55))
        gl = lab(B[max(0, base - int(dp * .5)):y1 + 1, x0:x1 + 1])[..., 0]; lim = np.percentile(gl, 45); layer = C * A[..., None] + B * (1 - A[..., None]); base0 = layer.copy()
        soft = blur(bg.astype(f32), 2); SS = 4
        for i in range(int((x1 - x0) / (3.2 * u))):
            bx = n.uniform(x0, x1); by = base + n.uniform(0, dp * .5); ln = dp * n.uniform(.5, 1.5); lean = n.normal(0, ln * .28); wd = n.uniform(2.2, 4.6) * u
            for _ in range(6):                                              # a colour from the picture's own grass, the brighter half
                c0 = soft[int(n.integers(max(0, base - int(dp * .5)), y1 + 1)), int(n.integers(x0, x1 + 1))]
                if lab(c0[None, None])[0, 0, 0] >= lim: break
            pts = np.array([[bx - wd, by], [bx - wd * .5 + lean * .4, by - ln * .55], [bx + lean, by - ln], [bx + wd * .6 + lean * .4, by - ln * .5], [bx + wd, by]]) * SS
            X0, Y0 = int(pts[:, 0].min() // SS) - 1, int(pts[:, 1].min() // SS) - 1; X1, Y1 = int(pts[:, 0].max() // SS) + 2, int(pts[:, 1].max() // SS) + 2
            if X0 < 0 or Y0 < 0 or X1 > W or Y1 > H: continue
            mk = np.zeros(((Y1 - Y0) * SS, (X1 - X0) * SS), np.uint8); cv2.fillPoly(mk, [np.int32(pts - [X0 * SS, Y0 * SS])], 255)
            mk = cv2.resize(mk, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA).astype(f32)[..., None] / 255 * np.linspace(1, .0, Y1 - Y0)[:, None, None] ** .35
            r = layer[Y0:Y1, X0:X1]; r[:] = r * (1 - mk) + c0 * n.uniform(.85, 1.08) * mk
        shp = cv2.Laplacian(gl.astype(f32), cv2.CV_32F).std() / (gl.std() + 2)        # a blurred ground gets blurred blades
        s2 = float(np.clip((.35 - shp) * 14, 0, 4)); d = layer - base0
        if s2 > .3: layer = base0 + blur(d, s2)
        return np.clip(layer, 0, 255).astype(np.uint8)
    return np.clip(B * (1 - A[..., None]) + C * A[..., None], 0, 255).astype(np.uint8)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['measure', 'put']); p.add_argument('bg'); p.add_argument('cut', nargs='?'); p.add_argument('out', nargs='?')
    p.add_argument('--x', type=float, default=.5); p.add_argument('--feet', type=float, default=.9); p.add_argument('--h', type=float, default=.5); p.add_argument('--raw', action='store_true'); p.add_argument('--sink', type=float, default=0)
    o = p.parse_args(); bg = cv2.imread(o.bg)
    if bg is None: p.error('cannot read ' + o.bg)
    if o.cmd == 'measure': print(json.dumps(measure(bg, o.x, o.feet), indent=1, default=float))
    else:
        if not (o.cut and o.out): p.error('put needs bg, cutout and out')
        c = cv2.imread(o.cut, cv2.IMREAD_UNCHANGED)
        if c is None or c.ndim < 3 or c.shape[2] < 4: p.error('the cut-out must be a PNG with a see-through background')
        cv2.imwrite(o.out, put(bg, c, o.x, o.feet, o.h, o.raw, o.sink), [cv2.IMWRITE_JPEG_QUALITY, 95])
