#!/usr/bin/env python3
"""
Real glass over footage (learned from the owner's "liquid glass" reference): CSS blur only smears; real glass
bends light at a rigid rim, splits colour a little at the edge, and catches the light along its rim. An overlay
rendered on its own can't see the footage behind it, so this script does the glass at composite time: under every
glass panel it refracts the footage through a rounded slab (Snell, IOR 1.5), frosts it, adds a white tint until ink
text reads, puts a thin specular rim on the lit edge, then lays the overlay's words and icons on top.

    # 1) two passes of the same overlay (render.cjs): words and icons with clear panels, and the panel shapes
    node render.cjs "chat-takeover.html?bottom=560" --transparent --real-glass --out chat.mov
    node render.cjs "chat-takeover.html?bottom=560" --transparent --glass-mask --out chat.mask.mov
    # 2) composite them onto the footage at 10 s
    python3 glass.py take.mp4 out.mp4 --content chat.mov --mask chat.mask.mov --at 10

    # a side-by-side check: flat glass (today's near-opaque panels) on the left, real glass on the right
    python3 glass.py take.mp4 compare.mp4 --content chat.mov --mask chat.mask.mov --at 10 --compare flat.mov

timeline.py render does all of this for every overlay ("glass": "real" is the default; "flat" switches it off).

Options (sizes are for a 1080 px wide frame and scale with it):
  --strength 0.9  the iOS 27 Liquid Glass slider: 0 = opaque porcelain, 1 = completely clear. It sets the frost
                  and the auto tint together. House default since 2026-11-26 (owner): clear, 0.9
  --frost 8       blur of the footage seen through the glass, px (overrides the strength's frost; 0 = clear)
  --tint auto     white mixed into the glass: auto adapts to the footage so ink text reads (target luminance 0.85
                  at strength 0.4, 0.73 at 0.9), smoothed over time; or a number 0-1
  --rim 32        width of the thick rounded edge that bends the light, px
  --liquid 1.0    how far that edge bends the picture, easing from the edge to the flat face like a drop of
                  water (0 = a flat slab; the owner asked for a liquid, glossy look)
  --ior 1.5       index of refraction (1.5 = glass); higher bends more
  --dispersion 0.8  colour split at the rim (0 = none; real glass keeps it faint)
  --light 0.85    strength of the rim highlight (light from the top left, turning a little as the panel moves)
  --lens 0.12     the card is a glass lens (owner, 2026-11-26): what is behind it is magnified 1/(1-lens) in the middle
                  (1.14x by default), easing to 1x at the edge; 0.3-0.4 makes a magnifier for a label or a detail
  --grad 1.0      gradient tint (owner, 2026-11-26): warm peach at the lit corner, white, cool ice at the far corner
                  (light tints of the brand red and ice; 0 = plain porcelain white)
  --gloss 1.0     the polished-glass highlights: a soft sheen across the face toward the light, a bloom on the key
                  highlight, a fainter line on the far rim (light caught inside the slab) and fresnel on every edge
  --white-words   white words on the glass (glass-ui.html, R30): over dark footage the tint is white light (the
                  reference's look); over light footage it becomes a dark dimming layer so the words still read
  --variant clear  clear (strength 0.9, the house default) or regular (strength 0.4, frosted), after Apple's Liquid
                  Glass variants. Clear glass keeps the brand's ink text (owner's choice): its legibility layer is a
                  light porcelain one, where iOS puts a dark dimming layer under white text. No glow or shadow
                  around words, and no drop shadow under the glass
A panel "materializes" the way Apple's Liquid Glass does: as the overlay's reveal brings it in, the lensing, frost,
tint and rim grow together instead of a flat fade.
Audio and everything outside the overlay's time are copied from the footage. Needs ffmpeg, numpy and OpenCV.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import encode  # noqa: E402  (visually lossless output; encode.py deliver for the final file)

try:
    import cv2
except ImportError:
    sys.exit("glass.py needs OpenCV: pip install opencv-python-headless")


def probe(path):
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,color_space:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        v = next(s for s in d["streams"] if s.get("codec_type") == "video")
    except (json.JSONDecodeError, KeyError, StopIteration):
        sys.exit(f"Could not read {path}.")
    n, k = v.get("r_frame_rate", "30/1").split("/")
    return {"w": int(v["width"]), "h": int(v["height"]), "rate": v.get("r_frame_rate", "30/1"), "fps": float(n) / float(k or 1),
            "dur": float(d.get("format", {}).get("duration", 0) or 0), "audio": any(s.get("codec_type") == "audio" for s in d["streams"]),
            "matrix": "bt709" if v.get("color_space") == "bt709" else "bt601"}


def frames(path, w, h, fmt="rgb24", rate=None):
    """Frames as arrays (rgb24 / rgba), or raw bytes for yuv420p. The conversion rounds accurately: plain swscale
    rounding darkened every pass by about one level (2026-12-12)."""
    ch = {"rgba": 4, "yuv420p": 1.5}.get(fmt, 3)
    vf = f"scale={w}:{h}:flags=bicubic+accurate_rnd+full_chroma_int,format={fmt}" + (f",fps={rate}" if rate else "")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", vf, "-f", "rawvideo", "-pix_fmt", fmt, "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    size = int(w * h * ch)
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        yield b if fmt == "yuv420p" else np.frombuffer(b, np.uint8).reshape(h, w, int(ch))
    p.stdout.close()
    p.wait()


def merge_yuv(yb, out, f, W, H, matrix="bt601"):
    """Write the glass back into the untouched frame: only the pixels the glass or the overlay changed are converted
    (limited range, in the base's own matrix: BT.601 when untagged, as every untagged step of the pipeline writes);
    everything else keeps its original Y'CbCr bytes. Before 2026-12-12 every frame went YUV → RGB → YUV in 8 bits on every pass: after a dozen cards the whole
    reel was about 17 levels darker and its dark gradients stepped into rings."""
    ch = np.any(out != f, axis=2)
    if not ch.any():
        return yb
    buf = np.frombuffer(yb, np.uint8).copy()
    Y = buf[:W * H].reshape(H, W)
    U = buf[W * H:W * H * 5 // 4].reshape(H // 2, W // 2)
    V = buf[W * H * 5 // 4:].reshape(H // 2, W // 2)
    ys, xs = np.nonzero(ch)
    y0, y1 = int(ys.min()) & ~1, min(H, (int(ys.max()) + 2) & ~1)
    x0, x1 = int(xs.min()) & ~1, min(W, (int(xs.max()) + 2) & ~1)
    o = out[y0:y1, x0:x1].astype(np.float32); c = ch[y0:y1, x0:x1]
    r, g, b = o[..., 0], o[..., 1], o[..., 2]
    q = lambda v: np.clip(np.rint(v), 0, 255).astype(np.uint8)
    Y[y0:y1, x0:x1] = np.where(c, q(encode.ycbcr(r, g, b, matrix)[0]), Y[y0:y1, x0:x1])
    hh, ww = (y1 - y0) // 2, (x1 - x0) // 2
    _, u, v = encode.ycbcr(*(ch_.reshape(hh, 2, ww, 2).mean((1, 3)) for ch_ in (r, g, b)), matrix)
    c2 = c.reshape(hh, 2, ww, 2).any((1, 3))
    sl = (slice(y0 // 2, y1 // 2), slice(x0 // 2, x1 // 2))
    U[sl] = np.where(c2, q(u), U[sl])
    V[sl] = np.where(c2, q(v), V[sl])
    return buf.tobytes()


class Glass:
    def __init__(self, scale, frost, tint, rim=32, ior=1.5, dispersion=0.8, light=0.85, strength=0.9, gloss=1.0, liquid=1.0, grad=1.0, lens=0.12):
        # one slider, like iOS 27's Liquid Glass control: 0 = opaque porcelain, 1 = completely clear
        strength = float(np.clip(strength, 0, 1))
        if frost is None:
            frost = max(0.0, 14 - 15 * strength)
        self.target, self.tmin = 0.95 - 0.25 * strength, max(0.05, 0.6 - 0.62 * strength)
        self.s, self.frost, self.tint, self.ior, self.disp, self.light = scale, frost * scale, tint, ior, dispersion, light
        self.rim = max(4.0, rim * scale)
        self.grad = grad                                 # gradient tint: 0 = plain white
        self.lens = lens                                 # magnification in the middle: 1 / (1 - lens)
        self.gloss, self.liquid = gloss, liquid          # liquid: how far the rounded edge bends the picture (0 = none)
        self.t_smooth = {}                                     # per panel (in reading order)
        self.white_words = False                               # white words on the glass: dim instead of whiten on light footage
        self.dim = {}
        self.smoke, self.wisps, self.time = 0.0, 0.0, 0.0      # smoked glass: how dark; drifting smoke inside; the overlay's clock
        self.border = 1.0                                      # the edge lines (rim line, far edge, edge glow and shade); 0 = none
        self.W = None

    # gradient glass (owner, 2026-11-26): the tint runs from a warm peach at the lit corner, through white, to a cool
    # ice blue at the far corner, both light tints of the brand's red and ice, so ink text still reads everywhere
    WARM, COOL = np.array([255, 212, 206], np.float32), np.array([196, 216, 242], np.float32)

    def tint_field(self, inside, L, w, h):
        if self.grad <= 0 or not inside.any():
            return np.float32(255)
        ys, xs = np.nonzero(inside)
        cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
        hx, hy = max(1.0, (xs.max() - xs.min()) / 2), max(1.0, (ys.max() - ys.min()) / 2)
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        p = np.clip(((X - cx) * L[0] + (Y - cy) * L[1]) / (abs(L[0]) * hx + abs(L[1]) * hy), -1, 1)[..., None]   # +1 lit
        white = np.float32(255)
        col = np.where(p > 0, white + (self.WARM - white) * p, white + (self.COOL - white) * -p)
        return white + (col - white) * self.grad

    # Smoked glass (owner, 2026-12-22: "Also make glass ui smoke"): the same clear lens with a dark charcoal body, as a
    # smoked window: the room still shows and bends through it, the bright rim and sheen stay, white words read on a
    # light room without a shadow. --wisps adds soft smoke that drifts inside the pane.
    SMOKE = np.array([16, 17, 21], np.float32)

    def wisp_field(self, x0, y0, w, h):
        """Soft drifting smoke, 0-1, in frame coordinates: three octaves of smooth noise, stretched sideways and bent
        by a fourth, each moving at its own slow speed. Seeded, so every render and every patch gets the same smoke."""
        if not hasattr(self, "_noise"):
            rng = np.random.default_rng(22)
            self._noise = [cv2.GaussianBlur(np.pad(rng.random((256, 256), np.float32), 8, mode="wrap"), (0, 0), 1.6)[8:-8, 8:-8] for _ in range(4)]
            self._noise = [(n - n.min()) / (n.max() - n.min()) for n in self._noise]
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) + x0, np.arange(h, dtype=np.float32) + y0)
        X, Y, t = X / self.s, Y / self.s, self.time
        def at(i, px, dx, dy, u=X, v=Y):
            return cv2.remap(self._noise[i], np.mod(u / (px * 1.7) + dx * t, 256).astype(np.float32),
                             np.mod(v / px + dy * t, 256).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        bend = (at(3, 46, 0.35, -0.2) - 0.5) * 150
        f = 0.55 * at(0, 38, 0.5, 0.35, X + bend, Y + bend * 0.6) + 0.3 * at(1, 17, -0.6, 0.8, X, Y + bend) + 0.15 * at(2, 8, 0.9, 1.2)
        f = np.clip((f - 0.42) / 0.26, 0, 1)
        return cv2.GaussianBlur(f * f * (3 - 2 * f), (0, 0), 3.0 * self.s)

    def apply(self, base, mask):
        """base: HxWx3 uint8 footage; mask: HxW float 0-1 (the glass panels). Returns the footage with glass.
        Each separate panel is its own piece of glass (R30 check, 2026-12-11): its own materialize, lens centre and
        light, so in a stack that comes in pill by pill, a pill still being born is not drawn at full glass, and the
        lens of one pill does not pull toward the middle of the whole stack."""
        if mask.max() < 0.02:
            return base
        n, lab = cv2.connectedComponents((mask > 0.02).astype(np.uint8))
        if n <= 2:
            return self.panel(base, mask, base.copy(), 0)
        res = base.copy()
        for i in range(1, n):
            res = self.panel(base, np.where(lab == i, mask, 0).astype(np.float32), res, i - 1)
        return res

    def panel(self, base, mask, res, pid):
        """One panel's glass, bent from the plain footage (base) and laid into res."""
        H, W = mask.shape
        ys, xs = np.nonzero(mask > 0.02)
        pad = int(self.rim * 2 + self.frost * 3 + 8)
        y0, y1, x0, x1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1), max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
        m = mask[y0:y1, x0:x1]
        src = base[y0:y1, x0:x1].astype(np.float32)
        # materialize (Apple's Liquid Glass): a panel appears by bending light in, not by fading; its opacity in the
        # mask (the HTML reveal) drives the lensing, frost, tint and rim together
        k = float(np.clip(m.max(), 0, 1)) ** 0.8
        frosted = cv2.GaussianBlur(src, (0, 0), self.frost * k) if self.frost * k > 0.3 else src
        # the highlight answers movement: the light turns a little as the panel moves across the frame
        cy_, cx_ = [float(v.mean()) for v in np.nonzero(m > 0.5)] if (m > 0.5).any() else (H / 2 - y0, W / 2 - x0)
        ang = np.deg2rad(-124 + 28 * ((cx_ + x0) / W - 0.5) + 14 * ((cy_ + y0) / H - 0.5))
        L = np.array([np.cos(ang), np.sin(ang)])
        inside = (m > 0.5).astype(np.uint8)
        d = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
        u = np.clip(d / self.rim, 0, 1)
        z = np.sqrt(1 - (1 - u) ** 2)                            # a rounded slab: steep at the rim, flat in the middle
        z = cv2.GaussianBlur(z, (0, 0), 1.2)
        gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8
        gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8
        # liquid lensing (owner: "liquid glossy"): a thick, rounded edge pulls the picture in across the whole rim,
        # strongest at the edge and easing to nothing where the face turns flat, like a drop of water
        gn = np.sqrt(gx ** 2 + gy ** 2) + 1e-4
        amp = self.rim * (1 - 1 / self.ior) * 2.2 * self.liquid * k * cv2.GaussianBlur((1 - u) ** 2, (0, 0), 1.0)
        nx, ny = gx / gn * amp, gy / gn * amp
        X, Y = np.meshgrid(np.arange(x1 - x0, dtype=np.float32), np.arange(y1 - y0, dtype=np.float32))
        # glass lens (owner, 2026-11-26: "use glass card as glass lens"): the whole card is a convex lens, so what is
        # behind it is magnified, most in the middle (1 / (1 - lens): 1.14x at 0.12) and easing to 1x at the edge,
        # where the liquid rim takes over; it grows in with the card's materialize
        SX, SY = X, Y
        if self.lens > 0 and inside.any():
            iy, ix = np.nonzero(inside)
            cx, cy = (ix.min() + ix.max()) / 2, (iy.min() + iy.max()) / 2
            pl = np.clip(d / max(1.0, float(d.max())), 0, 1)
            pl = cv2.GaussianBlur(pl * pl * (3 - 2 * pl), (0, 0), 2.0)        # smooth, 0 at the edge, 1 deep inside
            f = 1 - self.lens * k * pl
            SX, SY = (cx + (X - cx) * f).astype(np.float32), (cy + (Y - cy) * f).astype(np.float32)
        out = np.empty_like(src)
        for c, kc in enumerate((1.0, 1.0 + 0.045 * self.disp, 1.0 + 0.09 * self.disp)):   # R, G, B bend a little differently
            out[..., c] = cv2.remap(np.ascontiguousarray(frosted[..., c]), SX - nx * kc, SY - ny * kc,
                                    cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ly = (out[..., 0] * 0.2126 + out[..., 1] * 0.7152 + out[..., 2] * 0.0722)[..., None]
        out = np.clip(ly + (out - ly) * (1 + 0.25 * k), 0, 255)            # vibrancy: the bent picture a touch richer
        lum = float((out[..., 0] * 0.2126 + out[..., 1] * 0.7152 + out[..., 2] * 0.0722)[m > 0.5].mean() / 255) if (m > 0.5).any() else 1.0
        if self.tint == "auto":
            t = float(np.clip((self.target - lum) / max(1e-3, 1 - lum), self.tmin, 0.9))   # light enough that ink text reads
            prev = self.t_smooth.get(pid)
            self.t_smooth[pid] = t if prev is None else prev + 0.12 * (t - prev)                   # no flicker
            t = self.t_smooth[pid] * k
            if self.lens >= 0.25:                                # a magnifier carries no text: show what it magnifies
                t = min(t, 0.12 * k)
        else:
            t = float(self.tint) * k
        tmap = t * (0.42 + 0.58 * u)                             # the rim stays clearer, so the bent picture shows there
        col = self.tint_field(inside, L, x1 - x0, y1 - y0)
        if self.white_words:
            # white words (Glass UI, R30): the tint layer is white light over dark footage, as on the reference, but over
            # light footage it turns into a dark dimming layer, as Apple puts under the clear glass, so the words read
            w = float(np.clip((lum - 0.42) / 0.2, 0, 1))
            prev = self.dim.get(pid)
            self.dim[pid] = w if prev is None else prev + 0.15 * (w - prev)
            col = col + (np.array([22, 22, 26], np.float32) - col) * self.dim[pid]
        out = out * (1 - tmap[..., None]) + col * tmap[..., None]
        if self.grad > 0:                                        # tinted glass filters the light it lets through
            out = out * (1 - 0.55 * k * (1 - col / 255))
        if self.smoke > 0:
            sm = self.smoke * k * (0.72 + 0.28 * u)                # the rim a little clearer, so the bent light shows there
            out = out * (1 - sm[..., None]) + self.SMOKE * sm[..., None]
            if self.wisps > 0:                                     # pale smoke drifting inside the dark pane
                wv = self.wisp_field(x0, y0, x1 - x0, y1 - y0) * self.wisps * 0.30 * k * u
                out = out + (np.array([198, 204, 214], np.float32) - out) * wv[..., None]
        g = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
        facing = np.clip(-(gx * L[0] + gy * L[1]) / g, -1, 1)   # +1 where the rim faces the light (top left)
        band = (1 - u) * (g > 1e-3)
        line = np.exp(-d / (1.0 * self.s)) * inside              # the rigid rim: a thin bright line all round
        lit, far = np.clip(facing, 0, 1), np.clip(-facing, 0, 1)
        # gloss (owner: "realistic glossy"), as polished glass shows it:
        #  key      a crisp specular along the rim that faces the light, brightest where the corner curves into it
        #  bloom    that highlight glows a little into the glass, as a bright reflection does in a lens
        #  far edge light caught inside the slab leaves a fainter line on the opposite rim, just past a soft shade
        #  fresnel  every edge reflects more than the face (grazing angle), so the rim reads glassy all round
        #  sheen    the polished face reflects a broad soft light: brighter toward the light, falling off across the
        #           panel with a soft edge; it moves as the panel moves, so it never looks painted on
        G = self.gloss * self.light * k
        # border (owner, 2027-01-02: "glass style without border"): the rim line, the far-edge line, the edge glow and the
        # edge shade fade with it; the bending, frost, smoke and the broad sheen stay, so it still reads as glass
        B = self.border
        key = (lit ** 2 * band ** 2.2 * 1.0 + line * (0.45 + 0.55 * lit)) * self.light * k * B
        bloom = cv2.GaussianBlur(key, (0, 0), 5.0 * self.s) * 0.6 * self.gloss
        back = (far ** 2 * np.exp(-d / (1.8 * self.s)) * 0.6 + far ** 3 * band ** 4 * 0.25) * G * B
        fres = band ** 2 * 0.18 * G * B
        ys_, xs_ = np.nonzero(inside)
        if len(ys_):
            pcx, pcy = (xs_.min() + xs_.max()) / 2, (ys_.min() + ys_.max()) / 2
            hx, hy = max(1.0, (xs_.max() - xs_.min()) / 2), max(1.0, (ys_.max() - ys_.min()) / 2)
            pr = ((X - pcx) * L[0] + (Y - pcy) * L[1]) / (abs(L[0]) * hx + abs(L[1]) * hy)   # +1 at the lit corner
            q = ((X - pcx) * -L[1] + (Y - pcy) * L[0]) / (abs(L[1]) * hx + abs(L[0]) * hy)   # across the light
            pr = pr + 0.22 * q ** 2                              # a softbox seen in a polished face: a curved edge
            ss_ = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((v - e0) / (e1 - e0), 0, 1))
            face = cv2.GaussianBlur(np.clip(u * 1.4, 0, 1), (0, 0), 2.0) * inside
            sheen = (0.10 * ss_(-0.6, 1.0, pr) + 0.24 * ss_(0.22, 0.46, pr)) * face * G
        else:
            sheen = 0.0
        shade = far * band ** 2 * 0.14 * self.light * k * (1 - np.exp(-d / (2.5 * self.s))) * B
        out = out * (1 - shade[..., None])
        out = out + (255 - out) * np.clip(sheen + fres, 0, 1)[..., None]
        out = out + (255 - out) * np.clip(key + bloom + back, 0, 1)[..., None]
        a = np.clip(m * 3, 0, 1)[..., None]                       # the shape is there at once; the glass itself grows in
        res[y0:y1, x0:x1] = np.clip(res[y0:y1, x0:x1].astype(np.float32) * (1 - a) + out * a, 0, 255).astype(np.uint8)
        return res


def over(base, rgba):
    a = rgba[..., 3:4].astype(np.float32) / 255
    return np.clip(base.astype(np.float32) * (1 - a) + rgba[..., :3].astype(np.float32) * a + 0.5, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base"); ap.add_argument("out")
    ap.add_argument("--content", required=True, help="overlay pass rendered with --transparent --real-glass")
    ap.add_argument("--mask", required=True, help="the same overlay rendered with --transparent --glass-mask")
    ap.add_argument("--at", type=float, default=0.0, help="where the overlay starts in the footage, seconds")
    ap.add_argument("--strength", type=float, help="0 opaque … 1 clear (default 0.9; 0.4 with --variant regular)")
    ap.add_argument("--frost", type=float)
    ap.add_argument("--tint", default="auto")
    ap.add_argument("--rim", type=float, default=32.0)
    ap.add_argument("--ior", type=float, default=1.5)
    ap.add_argument("--dispersion", type=float, default=0.8)
    ap.add_argument("--light", type=float, default=0.85)
    ap.add_argument("--lens", type=float, default=0.12, help="the card as a lens: magnification 1/(1-lens) in the middle (0 = flat; 0.3 = a magnifier)")
    ap.add_argument("--grad", type=float, default=1.0, help="gradient tint, warm peach (lit corner) to cool ice (0 = plain white)")
    ap.add_argument("--liquid", type=float, default=1.0, help="how far the thick rounded edge bends the picture (0 = flat slab)")
    ap.add_argument("--gloss", type=float, default=1.0, help="sheen, bloom, far-edge and fresnel highlights (0 = rim light only)")
    ap.add_argument("--variant", choices=["clear", "regular"], default="clear")
    ap.add_argument("--white-words", action="store_true", help="white words on the glass (Glass UI): the tint dims instead of whitening over light footage")
    ap.add_argument("--smoke", type=float, default=0.0, help="smoked glass: 0 = clear, 0.35 = light, 0.55 = medium (the Glass UI default since 2026-12-22); white words")
    ap.add_argument("--wisps", type=float, default=0.0, help="soft smoke drifting inside the smoked pane, 0-1")
    ap.add_argument("--border", type=float, default=1.0, help="the edge lines: 1 = rim line, far edge, edge glow (default); 0 = glass without a border (2027-01-02)")
    ap.add_argument("--compare", metavar="FLAT.mov", help="write a side-by-side: this flat-glass overlay left, real glass right")
    a = ap.parse_args()
    if a.tint != "auto":
        try:
            a.tint = float(a.tint)
        except ValueError:
            sys.exit("--tint is auto or a number 0-1")

    bi = probe(a.base)
    W, H = bi["w"], bi["h"]
    strength = a.strength if a.strength is not None else (0.9 if a.variant == "clear" else 0.4)
    glass = Glass(W / 1080, a.frost, a.tint, a.rim, a.ior, a.dispersion, a.light, strength, a.gloss, a.liquid, a.grad, a.lens)
    glass.white_words = a.white_words
    glass.smoke, glass.wisps = float(np.clip(a.smoke, 0, 0.95)), float(np.clip(a.wisps, 0, 1))
    glass.border = float(np.clip(a.border, 0, 1))
    start = int(round(a.at * bi["fps"]))
    content = frames(a.content, W, H, "rgba", bi["rate"])
    mask = frames(a.mask, W, H, "rgba", bi["rate"])
    flat = frames(a.compare, W, H, "rgba", bi["rate"]) if a.compare else None
    OW = W * 2 if flat else W
    # every frame of the base is written and its audio copied whole (no -shortest: with copied AAC it cut a few frames
    # off the end on every pass, 10 frames after six overlays, which clipped the last word)
    # the base goes through as Y'CbCr bytes; only the pixels under a card are converted (merge_yuv, 2026-12-12)
    raw = flat is None
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p" if raw else "rgb24", "-s", f"{OW}x{H}",
                            "-r", bi["rate"], "-i", "-", "-i", str(a.base), "-map", "0:v", "-map", "1:a?", *encode.WORK,
                            *(encode.color_tags(bi["matrix"]) if raw else []), "-c:a", "copy", "-movflags", "+faststart", a.out],
                           stdin=subprocess.PIPE)
    yuv = frames(a.base, W, H, "yuv420p", bi["rate"]) if raw else None
    n = 0
    for i, f in enumerate(frames(a.base, W, H, "rgb24", bi["rate"])):
        yb = next(yuv, None) if raw else None
        out, left = f, f
        if i >= start:
            c, m = next(content, None), next(mask, None)
            glass.time = (i - start) / bi["fps"]
            if c is not None and m is not None and (c[..., 3].any() or m[..., 3].any()):
                out = over(glass.apply(f, m[..., 3].astype(np.float32) / 255), c)
            if flat is not None:
                fl = next(flat, None)
                left = over(f, fl) if fl is not None else f
        if raw:
            if yb is None:                                  # the Y'CbCr reader ran short: convert this frame whole
                enc.stdin.write(encode.yuv420(out, bi["matrix"]))
            else:
                enc.stdin.write(yb if out is f else merge_yuv(yb, out, f, W, H, bi["matrix"]))
            n += 1
            continue
        out = np.concatenate([left, out], axis=1)
        cv2.line(out, (W, 0), (W, H), (255, 255, 255), max(2, W // 540))
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print(f"wrote {a.out} ({n} frames" + (", flat left | real right)" if flat is not None else ")"))


if __name__ == "__main__":
    main()
