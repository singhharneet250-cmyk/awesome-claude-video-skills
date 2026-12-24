#!/usr/bin/env python3
"""
Person-aware effects for talking-head footage (SKILL.md §4 G–H). Both follow the speaker's
face (person_track.py) and use a person matte (person_matte.py) so things pass behind them.

ORBIT (R5): ceramic spheres, or word chips, burst out from behind the speaker's head onto a ring
and turn slowly around it; then they fold back behind the head.
    python3 fx.py orbit in.mp4 out.mp4 --at 3.0-6.0                       # 8 spheres, 1 red
    python3 fx.py orbit in.mp4 out.mp4 --at 3-6 --words "Whey,Creatine,Omega-3,Multivitamin"
    python3 fx.py orbit in.mp4 out.mp4 --at 3-6 --tilt 70                 # a 3D ring: the back half passes behind
  --spheres 8 --accent 1   count and how many are Logo Red    --radius 1.8  (face heights)
  --speed 30 (degrees/s)   --tilt 0 = a flat ring around the head (R5); 50-75 = a tilted ring
  --matte head (default: a head-and-shoulders shape from the face track) | wall | FILE

FRAME ESCAPE: the picture shrinks into a porcelain frame on the White Glass stage while the
speaker's head and hands stay outside it, as if stepping out of the frame.
    python3 fx.py escape in.mp4 out.mp4 --at 2.0-5.0 --matte wall          # plain wall behind the speaker
    python3 fx.py escape in.mp4 out.mp4 --at 2-5 --matte person_matte.mp4  # matte from CapCut or Runway
  --stage ice (white to ice-mist) | blur (the room, blurred and washed light)
  --top 0.35   where the frame's top edge sits, in face heights below the chin

MORE (the R7 pack, fx_pack.py): sticky, wipe (before + after), pullback, scatter (depth scatter), bgswap
(green screen without a green screen), radio (Radio Hook: the hook narrowed and muted while the voice plays through a
small speaker, opening at --word-at; 2026-12-06); R27 outline, textbody; the R28/R29 options (2026-12-10): colorpop,
spotlight, ribbon, silhouette, dust, bignum (--stroke), iconpop, across, panel; behind --reveal type and --font
anton|serif|serif-italic (second pass, 2026-12-10). See fx_pack.py for each one's options and rules.

All follow the head at the full frame rate (motion_track.py), so nods and leans are followed; with the
head matte, detected hands pass in front of orbit spheres (--no-hands to switch off).
Timing: 0.6 s in (ease-out, no overshoot), 0.45 s out (ease-in), held in between (SKILL.md §5).
Each run also writes <out>.sfx.json (a soft whoosh on the move) for sfx.py --cues.
Audio is copied unchanged. Needs numpy, OpenCV 4.10, Pillow and ffmpeg.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

try:
    import cv2
except ImportError:
    sys.exit("fx.py needs OpenCV: pip install opencv-python-headless==4.10.0.84")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import encode  # noqa: E402  (visually lossless output; encode.py deliver for the final file)

WHITE = np.array([1.0, 1.0, 1.0], np.float32)
ICE = np.array([0xEA, 0xF0, 0xF6], np.float32) / 255
INK = np.array([0x20, 0x2B, 0x38], np.float32) / 255
ORANGE = np.array([0xD3, 0x02, 0x04], np.float32) / 255   # Logo Red (owner, 2026-11-27); the name stays for compatibility
IN_S, OUT_S = 0.6, 0.45
R28_MATTE = ("colorpop", "spotlight", "ribbon", "silhouette", "bignum", "panel")   # R28/R29 options (2026-12-10) that need a real outline
STEADY = ("bignum", "dust", "spotlight", "iconpop", "across", "panel")                        # held still on the median face of the window


# ---------------------------------------------------------------- video io
def probe(path):
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,color_space:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    try:
        info = json.loads(r.stdout)
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        num, den = (float(x) for x in v["r_frame_rate"].split("/"))
        dur = float(info["format"]["duration"])
    except (json.JSONDecodeError, StopIteration, KeyError, ValueError, ZeroDivisionError):
        sys.exit(f"Could not read {path}. Is it a video file?")
    fps = num / den
    return {"w": int(v["width"]) // 2 * 2, "h": int(v["height"]) // 2 * 2, "fps": fps, "rate": v["r_frame_rate"],
            "dur": dur, "frames": int(round(dur * fps)), "audio": any(s["codec_type"] == "audio" for s in info["streams"]),
            "matrix": "bt709" if v.get("color_space") == "bt709" else "bt601"}      # the Y'CbCr matrix its pixels use


class _Frame(np.ndarray):
    """An RGB frame straight from the decoder. .yuv holds its original Y'CbCr bytes, so Writer passes an untouched frame
    through exactly (2026-12-12). The array is read-only: a step that draws makes a new array, which has no .yuv."""
    yuv = None


def frames(video, info, s=0.0, e=None, raw=False):
    """Yield (frame index, time, RGB uint8 frame) from s to e. raw=True also keeps each frame's own yuv420p bytes
    (frame.yuv) for Writer: a frame written back unchanged is then bit-exact, not re-converted."""
    W, H = info["w"], info["h"]
    e = info["dur"] if e is None else e
    def dec(fmt, vf):
        return subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", str(video),
                                 "-vf", vf, "-f", "rawvideo", "-pix_fmt", fmt, "-"],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)   # a reader stopped early would print "broken pipe"
    p = dec("rgb24", f"scale={W}:{H}:{encode.RGB_SCALE},format=rgb24,fps={info['rate']}")
    q = dec("yuv420p", f"scale={W}:{H}:{encode.RGB_SCALE},format=yuv420p,fps={info['rate']}") if raw else None
    k0, n, nq = int(round(s * info["fps"])), W * H * 3, W * H * 3 // 2
    k = 0
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        if q is not None:
            yb = q.stdout.read(nq)
            if len(yb) == nq:
                f = f.view(_Frame); f.yuv = yb
        yield k0 + k, (k0 + k) / info["fps"], f
        k += 1
    for x in (p, q):
        if x is not None:
            x.stdout.close(); x.wait()


class Writer:
    """Frames in, a WORK-quality file out. A frame that still carries its decoder bytes (frames(raw=True), unchanged)
    goes through exactly; any other frame is converted with rounding (encode.yuv420) in the input's matrix, and the file
    is tagged to match, so no step darkens the picture or mixes BT.601 and BT.709 pixels."""
    def __init__(self, out, info, audio_from):
        self.matrix = info.get("matrix", "bt601")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{info['w']}x{info['h']}",
               "-r", info["rate"], "-i", "-"]
        if audio_from and info["audio"]:
            cmd += ["-i", str(audio_from), "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
        cmd += [*encode.WORK, *encode.color_tags(self.matrix), "-movflags", "+faststart", str(out)]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    def write(self, rgb):
        yb = getattr(rgb, "yuv", None)
        self.p.stdin.write(yb if yb is not None else encode.yuv420(rgb, self.matrix))

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.p.stdin.close()
        err = self.p.stderr.read().decode(errors="replace")
        if self.p.wait():
            sys.exit("ffmpeg failed:\n" + err[-2000:])


# ---------------------------------------------------------------- easing and drawing
def ease_out(x):   # close to cubic-bezier(.22,1,.36,1): fast start, settles exactly at 1
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 4


def ease_in(x):
    x = min(max(x, 0.0), 1.0)
    return x ** 3


def envelope(t, s, e):
    """0 → 1 over IN_S after s, 1 → 0 over OUT_S before e."""
    if t < s or t > e:
        return 0.0
    return min(ease_out((t - s) / IN_S), 1 - ease_in(1 - (e - t) / OUT_S) if e - t < OUT_S else 1.0)


def resize(spr, size):
    """cv2.resize for sprites, including 5-channel glass chips (OpenCV's area resize takes at most 4 channels)."""
    if spr.shape[2] <= 4:
        return cv2.resize(spr, size, interpolation=cv2.INTER_AREA)
    return np.dstack([cv2.resize(spr[..., :4], size, interpolation=cv2.INTER_AREA),
                      cv2.resize(np.ascontiguousarray(spr[..., 4]), size, interpolation=cv2.INTER_AREA)])


def glass_under(dst, shape, x, y):
    """Clear Liquid Glass (glass.py, the house default) under a sprite's shape, in place on dst (float RGB 0-1):
    the footage behind is bent at the rim, lightly frosted and lit."""
    import glass as G
    h, w = shape.shape
    H, W = dst.shape[:2]
    X0, Y0 = int(x), int(y)
    P = int(0.15 * h) + 12
    rx0, ry0, rx1, ry1 = max(X0 - P, 0), max(Y0 - P, 0), min(X0 + w + P, W), min(Y0 + h + P, H)
    sx0, sy0, sx1, sy1 = max(0, rx0 - X0), max(0, ry0 - Y0), min(w, rx1 - X0), min(h, ry1 - Y0)
    if rx0 >= rx1 or ry0 >= ry1 or sx0 >= sx1 or sy0 >= sy1 or shape.max() < 0.02:
        return
    m = np.zeros((ry1 - ry0, rx1 - rx0), np.float32)
    sl = (slice(Y0 + sy0 - ry0, Y0 + sy1 - ry0), slice(X0 + sx0 - rx0, X0 + sx1 - rx0))
    m[sl] = shape[sy0:sy1, sx0:sx1]
    sc = W / 1080
    hp = float((shape > 0.5).any(1).sum())                         # the pill's height: a small chip gets a thin rim
    g = G.Glass(sc, None, "auto", min(32.0, 0.3 * hp) / sc)       # the house glass: clear, liquid, glossy
    dst[ry0:ry1, rx0:rx1] = g.apply(dst[ry0:ry1, rx0:rx1] * 255, m) / 255


def over(dst, rgba, x, y):
    """Alpha-composite an RGBA float sprite onto dst (float RGB) with its top-left at (x, y). A 5-channel sprite
    (RGBA + glass shape, from chip()) gets clear Liquid Glass under its shape first."""
    if rgba.shape[2] == 5:
        glass_under(dst, rgba[..., 4], x, y)
        rgba = rgba[..., :4]
    h, w = rgba.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(int(x), 0), max(int(y), 0), min(int(x) + w, W), min(int(y) + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    s = rgba[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    a = s[..., 3:4]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a


TYPE_OPACITY = 0.7      # big type, ribbons and beams a little see-through (owner, 2026-12-10: "Use current with some
                        # transparency", then "Use 70 with colour gradient with orginal logo colour scheme"; it was
                        # solid, then 0.8). --opacity 0.2-1.0 per effect; 1 = solid
GLASS_TINT = 0.45                                             # red glass: the Logo Red ramp laid into the glass


def type_opacity(a):
    """The opacity of an effect's big type, ribbon or beam: --opacity, else the house default (TYPE_OPACITY)."""
    v = getattr(a, "opacity", None)
    return TYPE_OPACITY if v is None else float(min(1.0, max(0.2, v)))
_GLASS_NOTE = []                                              # the light-room note, printed once


def vgrad(h, w, stops):
    """A vertical brand ramp as a float RGB field (top to bottom), h x w."""
    ys = np.linspace(0, 1, max(1, h), dtype=np.float32)
    pos = np.array([q[0] for q in stops], np.float32)
    cols = np.array([q[1] for q in stops], np.float32) / 255
    col = np.stack([np.interp(ys, pos, cols[:, c]) for c in range(3)], -1)
    return np.repeat(col[:, None, :], max(1, w), 1).astype(np.float32)


def glass_layer(dst, shape, kind, x=0, y=0, tint=None):
    """Big type, ribbons and beams made of Liquid Glass (owner, 2026-12-10: "Use glass effects for typography", "Glass
    effects for ribbon and light beams too"), in place on dst. shape: 0-1 coverage with its top-left at (x, y) (a
    sprite's alpha, or a full-frame mask at 0, 0). kind "clear": the house glass (glass.py through glass_under): the
    footage seen through is bent at every rim, magnified a little, frosted, tinted rose to ice and glossy; no fill, no
    shadow, no glow. kind "red": the same glass with the Logo Red ramp laid in at 45 % (tint: a field the size of
    shape, else a vertical Logo Red ramp), like coloured glass. Small text never takes it (decision 17)."""
    if shape is None or float(shape.max()) < 0.02:
        return
    ys, xs = np.nonzero(shape > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sh = np.ascontiguousarray(shape[y0:y1, x0:x1], np.float32)
    X, Y = int(x) + x0, int(y) + y0
    if kind == "clear" and not _GLASS_NOTE:                     # clear glass on a light room reads faintly
        reg = dst[max(0, Y):max(0, Y) + sh.shape[0], max(0, X):max(0, X) + sh.shape[1]]
        if reg.size and float(np.median(reg @ np.array([0.2126, 0.7152, 0.0722], np.float32))) > 0.55:
            print("note: the room behind the glass is light; clear glass reads faintly there. --glass red reads better.")
        _GLASS_NOTE.append(1)
    glass_under(dst, sh, X, Y)
    if kind == "red":
        col = tint[y0:y1, x0:x1] if tint is not None else vgrad(y1 - y0, x1 - x0, ORANGE_GRAD)
        over(dst, np.dstack([col, sh * GLASS_TINT]).astype(np.float32), X, Y)


def sphere(d, accent=False):
    """A shaded ceramic sphere (or Logo Red), soft studio light, with a contact shadow, RGBA."""
    ss = 3
    D = int(d * ss)
    pad = int(D * 0.35)
    size = D + 2 * pad
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = size / 2
    nx, ny = (xx - c) / (D / 2), (yy - c) / (D / 2)
    r2 = nx * nx + ny * ny
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    L = np.array([-0.45, -0.62, 0.64]); L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    spec = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** 60
    rim = (1 - nz) ** 3
    base = ORANGE if accent else np.array([0.955, 0.965, 0.975], np.float32)
    col = base * (0.62 + 0.42 * lam[..., None])
    col = col * (1 - 0.35 * rim[..., None]) + ICE * 0.35 * rim[..., None]          # ice-mist studio reflection
    col = col + (0.75 if not accent else 0.55) * spec[..., None]
    col = col * (1 - 0.06 * np.clip(ny, 0, 1)[..., None])                         # slightly darker underneath
    alpha = np.clip((1 - np.sqrt(r2)) * D / 2, 0, 1)                               # 1 px anti-aliased edge
    sh = np.exp(-(((xx - c) / (0.42 * D)) ** 2 + ((yy - c - 0.55 * D) / (0.12 * D)) ** 2))   # contact shadow
    sh_a = 0.22 * sh * (1 - alpha)
    rgba = np.zeros((size, size, 4), np.float32)
    rgba[..., :3] = np.clip(col, 0, 1) * alpha[..., None] + INK * (sh_a / np.maximum(sh_a + alpha, 1e-6))[..., None] * (1 - alpha[..., None])
    rgba[..., 3] = np.clip(alpha + sh_a, 0, 1)
    rgba[..., :3] = np.where(rgba[..., 3:4] > 0, rgba[..., :3], 0)
    small = cv2.resize(rgba, (size // ss, size // ss), interpolation=cv2.INTER_AREA)
    return small


def find_font():
    for p in ("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf", "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf"):
        if Path(p).is_file():
            return p
    out = subprocess.run(["fc-match", "-f", "%{file}", "Inter:semibold"], capture_output=True, text=True).stdout.strip()
    if "inter" not in out.lower():
        sys.exit("Word chips need the Inter font (SKILL.md §3). Install it, or use spheres.")
    return out


INK_GRAD = ((0.0, (70, 102, 140)), (0.62, (32, 43, 56)), (1.0, (18, 25, 34)))      # = assets/gradients.js, top to bottom
ORANGE_GRAD = ((0.0, (242, 58, 36)), (0.55, (211, 2, 4)), (1.0, (154, 1, 3)))


# Sky Type (R26, owner 2026-12-10: "Adopt the colour grading of the typography used in the video. Behind the head and
# other"): measured from R26's big words: deep sky on the left, a pale glint band, bright sky on the right, run along a
# diagonal; behind the head it also fades out toward its bottom, into the room
SKY_GRAD = ((0.0, (56, 150, 222)), (0.40, (90, 180, 231)), (0.58, (190, 230, 248)), (0.72, (112, 196, 238)), (1.0, (150, 214, 243)))


def text_grad(im, xy, text, font, anchor="mm", stops=INK_GRAD):
    """Draw text on an RGBA PIL image in a vertical brand gradient (owner, 2026-11-26: gradient type). SKY_GRAD runs
    along the diagonal instead (left and a little up = deep, right = bright) and fades the word's lower part."""
    from PIL import Image, ImageDraw
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=font, fill=255, anchor=anchor)
    box = mask.getbbox()
    if not box:
        return im
    y0, y1 = box[1], box[3]
    ys = np.clip((np.arange(im.size[1], dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)
    pos = np.array([p for p, _ in stops], np.float32)
    layer = np.zeros((im.size[1], im.size[0], 4), np.uint8)
    if stops is SKY_GRAD:
        x0, x1 = box[0], box[2]
        xs = np.clip((np.arange(im.size[0], dtype=np.float32) - x0) / max(1, x1 - x0), 0, 1)
        u = np.clip(0.8 * xs[None, :] + 0.2 * (1 - ys[:, None]), 0, 1)                       # H x W along the diagonal
        layer[..., :3] = np.stack([np.interp(u, pos, [c[k] for _, c in stops]) for k in range(3)], -1).astype(np.uint8)
        fade = 1 - 0.6 * np.clip((ys - 0.55) / 0.45, 0, 1) ** 1.5                           # the foot melts into the room
        layer[..., 3] = (np.asarray(mask).astype(np.float32) * fade[:, None]).astype(np.uint8)
    else:
        col = np.stack([np.interp(ys, pos, [c[k] for _, c in stops]) for k in range(3)], -1)     # H x 3
        layer[..., :3] = col[:, None, :].astype(np.uint8)
        layer[..., 3] = np.asarray(mask)
    return Image.alpha_composite(im, Image.fromarray(layer, "RGBA"))


def fill_grad_stops(rgb):
    """The diagonal fill gradient of a solid colour, as assets/gradients.js makes it: brand red and ink use their
    ramps, white goes to ice, any other colour runs from 26% lighter to 8% deeper."""
    r, g, b = rgb
    if (r, g, b) == (211, 2, 4):
        return ((0.0, (252, 43, 22)), (0.58, (211, 2, 4)), (1.0, (148, 1, 2)))
    if (r, g, b) == (32, 43, 56):
        return INK_GRAD
    if min(r, g, b) > 245:
        return ((0.0, (255, 255, 255)), (0.4, (255, 255, 255)), (1.0, (234, 240, 247)))
    return ((0.0, tuple(c + (255 - c) * 0.26 for c in rgb)), (0.58, tuple(rgb)), (1.0, tuple(c * 0.92 for c in rgb)))


def grad_shape(im, shape, box, rgb, alpha=255, **kw):
    """Draw a PIL shape ("rounded_rectangle", "ellipse", ...) filled with the brand diagonal gradient of rgb
    (owner, 2026-11-26: gradients on everything): lighter at the top left, deeper at the bottom right."""
    from PIL import Image, ImageDraw
    mask = Image.new("L", im.size, 0)
    getattr(ImageDraw.Draw(mask), shape)(box, fill=alpha, **kw)
    x0, y0, x1, y1 = [float(v) for v in box]
    H, W = im.size[1], im.size[0]
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    p = np.clip(((X - x0) / max(1.0, x1 - x0) * 0.5 + (Y - y0) / max(1.0, y1 - y0) * 0.5), 0, 1)   # 0 top left, 1 bottom right
    stops = fill_grad_stops(rgb)
    pos = [s for s, _ in stops]
    col = np.stack([np.interp(p, pos, [c[k] for _, c in stops]) for k in range(3)], -1)
    layer = np.dstack([col.astype(np.uint8), np.asarray(mask)])
    return Image.alpha_composite(im, Image.fromarray(layer, "RGBA"))


def warm_cool(W, H):
    """The glass tint ramp as a colour field, warm peach (top left) → white → cool ice (bottom right), float RGB."""
    X, Y = np.meshgrid(np.linspace(-1, 1, W, dtype=np.float32), np.linspace(-1, 1, H, dtype=np.float32))
    p = np.clip(-(X * 0.6 + Y * 0.8), -1, 1)[..., None]                     # +1 top left
    warm, cool = np.array([255, 212, 206], np.float32) / 255, np.array([196, 216, 242], np.float32) / 255
    return np.where(p > 0, 1 + (warm - 1) * p, 1 + (cool - 1) * -p)


def chip(word, height, glass=True):
    """A clear Liquid Glass pill with an ink word and no shadow: RGBA (the word) plus a 5th channel, the pill's shape,
    where over() puts real glass under the word. glass=False: the old porcelain pill with its shadow."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    ss = 2
    hpx = int(height * ss)
    font = ImageFont.truetype(find_font(), int(hpx * 0.46))
    tw = int(font.getlength(word))
    w = tw + int(hpx * 1.1)
    pad = int(hpx * 0.4)
    box = (pad, pad, pad + w, pad + hpx)
    im = Image.new("RGBA", (w + 2 * pad, hpx + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((pad, pad + hpx * 0.12, pad + w, pad + hpx + hpx * 0.12), hpx // 2, fill=(32, 43, 56, 50))
    shadow = shadow.filter(ImageFilter.GaussianBlur(hpx * 0.16))
    pill = Image.new("L", im.size, 0)
    ImageDraw.Draw(pill).rounded_rectangle(box, hpx // 2, fill=255)
    if not glass:                                               # clear glass: no shadow beside the word (owner)
        im = Image.alpha_composite(im, shadow)
    d = ImageDraw.Draw(im)
    if not glass:
        d.rounded_rectangle(box, hpx // 2, fill=(255, 255, 255, 238), outline=(32, 43, 56, 26), width=ss)
    im = text_grad(im, (pad + w / 2, pad + hpx / 2), word, font, "mm")
    im = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    if glass:
        a = np.dstack([a, np.asarray(pill.resize(im.size, Image.LANCZOS)).astype(np.float32) / 255])
    return a


# ---------------------------------------------------------------- effects
def orbit_frame(out, matte, face, t, a, sprites, W, H):
    k = envelope(t, a.s, a.e)
    if k <= 0:
        return out
    fh = face["fh"] * H
    cx = face["cx"] * W
    # flat ring: around the face (the matte hides anything crossing it); tilted ring: centred at the chin,
    # so its front half passes over the chest and its back half behind the head, never across the face
    cy = (face["top"] + face["chin"]) / 2 * H if not a.tilt else face["chin"] * H + 0.25 * fh
    half = max(sp.shape[1] for sp in sprites) / 2
    r_fit = min(cx, W - cx) - half - 72 * W / 1080              # keep every item inside the side safe margins
    r = min(a.radius * fh, 0.44 * W, max(r_fit, 1.0 * fh)) * k  # burst out from behind the head, fold back in
    tilt = np.radians(a.tilt)
    back = out.copy()
    front_items = []
    n = len(sprites)
    ring = np.zeros((H, W), np.float32)
    ring_back = np.zeros((H, W), np.float32)
    sweep = 360 * ease_out((t - a.s) / 0.7)
    ry = r * np.cos(tilt)
    if not a.no_ring and r > 4:
        th = max(2, int(round(W / 420)))
        if a.tilt:
            cv2.ellipse(ring_back, (int(cx), int(cy)), (int(r), int(ry)), 0, 180, 180 + min(sweep, 180), 1.0, th, cv2.LINE_AA)
            if sweep > 180:
                cv2.ellipse(ring, (int(cx), int(cy)), (int(r), int(ry)), 0, 0, sweep - 180, 1.0, th, cv2.LINE_AA)
        else:
            cv2.ellipse(ring_back, (int(cx), int(cy)), (int(r), int(r)), 0, -90, -90 + sweep, 1.0, th, cv2.LINE_AA)
    ring_alpha = 0.55 * k
    RING = warm_cool(W, H)                                    # the ring in the glass tint ramp (gradients on everything)
    back = back * (1 - ring_alpha * ring_back[..., None]) + RING * ring_alpha * ring_back[..., None]
    order = []
    for i, spr in enumerate(sprites):
        th_i = 2 * np.pi * i / n + np.radians(a.speed) * (t - a.s)
        z = np.sin(th_i) * np.sin(tilt)
        x = cx + r * np.cos(th_i)
        y = cy + r * np.sin(th_i) * np.cos(tilt)
        scale = (1 + 0.18 * z) * (0.6 + 0.4 * k)
        order.append((z, x, y, scale, spr))
    for z, x, y, scale, spr in sorted(order, key=lambda o: o[0]):
        s = resize(spr, (max(2, int(spr.shape[1] * scale)), max(2, int(spr.shape[0] * scale))))
        s = s.copy(); s[..., 3:] *= min(1.0, k * 1.4)
        if a.tilt and z > 0:
            front_items.append((s, x, y))
        else:
            over(back, s, x - s.shape[1] / 2, y - s.shape[0] / 2)
    m = matte[..., None]
    out = out * m + back * (1 - m)                             # the speaker stays in front of the back half
    out = out * (1 - ring_alpha * ring[..., None]) + RING * ring_alpha * ring[..., None]
    for s, x, y in front_items:
        over(out, s, x - s.shape[1] / 2, y - s.shape[0] / 2)
    return out


def rounded_mask(W, H, x0, y0, x1, y1, rad):
    m = np.zeros((H, W), np.uint8)
    rad = int(max(0, min(rad, (x1 - x0) / 2, (y1 - y0) / 2)))
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    cv2.rectangle(m, (x0 + rad, y0), (x1 - rad, y1), 255, -1)
    cv2.rectangle(m, (x0, y0 + rad), (x1, y1 - rad), 255, -1)
    for cxy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad), (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        cv2.circle(m, cxy, rad, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255


WHITE_GRAD = ((0.0, (255, 255, 255)), (0.55, (255, 255, 255)), (1.0, (214, 227, 242)))   # captions over footage: white → ice

# The white colour scheme for the big type, ribbons and beams (owner, 2026-12-10: "Use 70 with colour gradient with
# orginal logo colour scheme", then "Commit and push the white colour scheme don't add golden instead of use white"):
# big words and beams white to ice, numbers, key words and ribbons in a red measured on the logo's H, all at 70 %. No
# gold: the logo's gold stays the logo's own. The logo file itself is never redrawn or restyled (decision 1).
LOGO_RED = ((0.0, (239, 7, 6)), (0.18, (252, 43, 22)), (0.34, (251, 15, 10)), (0.52, (211, 2, 4)),
            (0.70, (154, 1, 2)), (1.0, (147, 1, 2)))                           # the H's face (the red text gradient)
# Shades of red (owner, 2026-12-10: "Also use some light shade of red", "Show some different shades of red"), each a
# top-to-bottom ramp from the logo's H (measured on its face): its lit top, its middle, the whole letter, its shaded
# foot; blush is a paler tint of its highlight. --red picks one for the red parts; the default is light.
RED_SHADES = {
    "blush": ((0.0, (255, 224, 216)), (0.5, (253, 180, 162)), (1.0, (252, 138, 112))),
    "light": ((0.0, (252, 126, 98)), (0.25, (252, 71, 45)), (0.5, (252, 36, 22)), (0.75, (251, 14, 10)), (1.0, (236, 2, 6))),
    "bright": ((0.0, (252, 36, 22)), (0.25, (251, 14, 10)), (0.5, (236, 2, 6)), (0.75, (211, 1, 4)), (1.0, (189, 1, 4))),
    "deep": LOGO_RED,
    "wine": ((0.0, (189, 1, 4)), (0.35, (162, 1, 3)), (0.65, (147, 1, 2)), (1.0, (106, 1, 2))),
}
TYPE_RED = "light"      # owner, 2026-12-10: "Also use some light shade of red"
_HOUSE_RED = ((0.0, (252, 43, 22)), (0.55, (211, 2, 4)), (1.0, (148, 1, 2)))
TYPE_SCHEME = "white"   # owner, 2026-12-10; "house" = before: white words, Logo Red numbers, ribbons and beams, solid
SCHEMES = {             # role -> ramp. word: big words; num: big numbers; accent: Words Across' key word;
                        # stage: a word on the white Frame Escape stage; ribbon; beam (the spotlight). "red" = the --red shade
    "white": {"word": WHITE_GRAD, "num": "red", "accent": "red", "stage": LOGO_RED, "ribbon": "red", "beam": WHITE_GRAD},
    "house": {"word": WHITE_GRAD, "num": _HOUSE_RED, "accent": _HOUSE_RED, "stage": ORANGE_GRAD, "ribbon": _HOUSE_RED,
              "beam": _HOUSE_RED},
}


RED_AUTO = ("bignum", "across", "ribbon")      # the effects with a red part


def room_lum(video, s, e, box=(0.0, 0.45, 0.0, 1.0)):
    """The room's median luminance (0-1) in the upper part of the frame, where the big type sits,
    or in box (top, bottom, left, right; shares of the frame); None if unreadable."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(s + e) / 2:.2f}", "-i", str(video), "-frames:v", "1",
                          "-vf", "scale=108:192", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(raw) < 108 * 192 * 3:
        return None
    f = np.frombuffer(raw[:108 * 192 * 3], np.uint8).reshape(192, 108, 3)[int(box[0] * 192):int(box[1] * 192), int(box[2] * 108):int(box[3] * 108)].astype(np.float32) / 255
    return float(np.median(f @ np.array([0.2126, 0.7152, 0.0722], np.float32)))


def room_red(video, s, e):
    """The recommended red for the room (owner, 2026-12-10: "Use the recommended setting", after the shades sheet):
    light on a red or dark room, where deeper reds sink in; deep on a light room, where a light red turns faint. Read
    from the upper part of the frame (where the big type sits) in the middle of the effect."""
    lum = room_lum(video, s, e)
    if lum is None:
        return TYPE_RED
    return "deep" if lum > ROOM_LIGHT else TYPE_RED


ROOM_LIGHT = 0.55       # median luminance above which a room counts as light
ROOM_PALE = 0.72        # above this (a white or cream wall) white words vanish, so they turn ink (2026-12-24)


def type_grad(a, role):
    """The ramp for an effect's big type, ribbon or beam: --scheme (white, the default, or house) and --red (blush,
    light, bright, deep, wine; default TYPE_RED) for its red parts. The white Frame Escape stage keeps the whole H's
    red (a light red or a white word on white doesn't read)."""
    if role == "word" and getattr(a, "pale", False):
        return INK_GRAD
    m = SCHEMES[getattr(a, "scheme", None) or TYPE_SCHEME][role]
    return RED_SHADES[getattr(a, "red", None) or TYPE_RED] if m == "red" else m


def behind_frame(frame_f, matte, face, t, a, W, H, cache):
    """Word behind the head (owner, 2026-11-27: a hook that grabs attention): one huge Bebas word (default: white to ice at
    70 %; --color red or sky) on the real background, behind the speaker, landing with the 04 Slam (2.5x to 1x, motion blur clearing,
    expo-out, no overshoot). The person stays in front through the matte; the background is never replaced."""
    k = envelope(t, a.s, a.e)
    if k <= 0:
        return frame_f
    word, w0, prev = seq_now(a, t, a.s)
    if word is None:
        return frame_f
    if ("sprite", word) not in cache:
        layer, alpha = escape_word(word, face, W, H, 0.62 * H, {"red": ORANGE_GRAD, "sky": SKY_GRAD, "white": WHITE_GRAD, "ink": INK_GRAD}.get(a.color) or type_grad(a, "word"), 0.92,
                                   getattr(a, "font", None))
        ys, xs = np.nonzero(alpha > 0.002)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        cache[("sprite", word)] = (np.dstack([layer[y0:y1, x0:x1], alpha[y0:y1, x0:x1]]), (x0 + x1) / 2, (y0 + y1) / 2)
    spr, cx, cy = cache[("sprite", word)]
    if getattr(a, "reveal", None) == "type":                  # R28 "congratulations": types on in place with a cursor
        return typed_behind(frame_f, matte, spr, cx, cy, word, t, w0, k, a, W, H, cache)
    first = w0 <= a.s + 1e-6
    p = min(max((t - w0) / (0.32 if first else 0.22), 0.0), 1.0)
    p = 1 - (1 - p) ** 5                                      # expo-out: settles exactly at 1
    sc = (2.5 - 1.5 * p) if first else (1.35 - 0.35 * p)        # later words land smaller and faster (R26: 0.1-0.3 s)
    op = min(1.0, max((t - w0) / ((0.32 if first else 0.22) * 0.55), 0.0)) * (k if t > a.s + IN_S else 1.0)
    h, w = spr.shape[:2]
    sw, sh = max(1, int(w * sc)), max(1, int(h * sc))
    big = cv2.resize(spr, (sw, sh), interpolation=cv2.INTER_LINEAR)
    blur = 14 * (1 - p) * W / 1080
    if blur > 0.6:
        big = cv2.GaussianBlur(big, (0, 0), blur)
    X0, Y0 = int(cx - sw / 2), int(cy - sh / 2)
    if getattr(a, "glass", None):                             # Glass Type (owner, 2026-12-10): the letters are glass
        out = frame_f.copy()
        glass_layer(out, big[..., 3] * op, a.glass, X0, Y0)
    else:
        canvas = np.zeros((H, W, 4), np.float32)
        xa, ya, xb, yb = max(0, X0), max(0, Y0), min(W, X0 + sw), min(H, Y0 + sh)
        if xb > xa and yb > ya:
            canvas[ya:yb, xa:xb] = big[ya - Y0:yb - Y0, xa - X0:xb - X0]
        al = canvas[..., 3:4] * op * type_opacity(a)
        out = frame_f * (1 - al) + canvas[..., :3] * al
    m = matte[..., None]
    return out * (1 - m) + frame_f * m                       # the speaker in front of the word


TYPE_S = 0.035                                               # a letter every 0.035 s (R28: 15 letters in about 0.5 s)


def typed_behind(frame_f, matte, spr, cx, cy, word, t, w0, k, a, W, H, cache):
    """Typed Word Behind (behind --reveal type; R28 "congratulations", 2026-12-10): the big word types on behind the
    head a letter at a time, a Logo Red cursor bar riding its edge, which blinks twice and goes. No slam, no blur."""
    from PIL import ImageFont
    if ("cuts", word) not in cache:                           # each letter's right edge, as a share of the word's advance
        ff, keep_case = word_face(getattr(a, "font", None))
        f = ImageFont.truetype(str(ff), 200)
        up = word if keep_case else word.upper(); total = f.getlength(up)
        cache[("cuts", word)] = [f.getlength(up[:i + 1]) / total for i in range(len(up))]
    cuts = cache[("cuts", word)]
    n = int((t - w0) / TYPE_S) + 1 if t >= w0 else 0
    if n <= 0:
        return frame_f
    h, w = spr.shape[:2]
    edge = int(w * (cuts[min(n, len(cuts)) - 1] if n < len(cuts) else 1.0))
    canvas = np.zeros((H, W, 4), np.float32)
    X0, Y0 = int(cx - w / 2), int(cy - h / 2)
    vis = spr[:, :edge]
    xa, ya, xb, yb = max(0, X0), max(0, Y0), min(W, X0 + edge), min(H, Y0 + h)
    if xb > xa and yb > ya:
        canvas[ya:yb, xa:xb] = vis[ya - Y0:yb - Y0, xa - X0:xb - X0]
    base = frame_f
    if getattr(a, "glass", None):                             # Glass Type: the typed letters are glass
        base = frame_f.copy()
        glass_layer(base, canvas[..., 3] * k, a.glass)
        canvas[..., 3] = 0
    canvas[..., 3] *= type_opacity(a)                         # the word a little see-through; the cursor stays solid
    done = w0 + len(cuts) * TYPE_S
    if t < done or (t - done) < 0.5 and int((t - done) / 0.125) % 2 == 0:   # the cursor: at the edge, then blinks twice
        cw, gap = max(3, int(0.011 * W)), int(0.012 * W)
        x0c, x1c = min(W - 1, X0 + edge + gap), min(W, X0 + edge + gap + cw)
        y0c, y1c = max(0, int(Y0 + 0.06 * h)), min(H, int(Y0 + 0.94 * h))
        if x1c > x0c and y1c > y0c:
            canvas[y0c:y1c, x0c:x1c, :3] = np.array([211, 2, 4], np.float32) / 255
            canvas[y0c:y1c, x0c:x1c, 3] = 1.0
    al = canvas[..., 3:4] * k
    out = base * (1 - al) + canvas[..., :3] * al
    m = matte[..., None]
    return out * (1 - m) + frame_f * m


def parse_seq(txt):
    """--seq "AI@0.4|AD FILMS@2.3|CINEMATIC@4.4": words behind the head, each from its time (seconds in the video)."""
    out = []
    for part in (txt or "").split("|"):
        if part.strip():
            w, _, at = part.rpartition("@")
            out.append((w.strip(), float(at)))
    return sorted(out, key=lambda x: x[1])


def seq_now(a, t, default_at):
    """(the word on screen, when it landed, the word before it) for --seq; one word for --word."""
    seq = getattr(a, "seq_list", None)
    if not seq:
        return (a.word, default_at, None) if getattr(a, "word", None) else (None, None, None)
    cur = [x for x in seq if x[1] <= t]
    if not cur:
        return None, None, None
    i = len(cur) - 1
    return cur[-1][0], cur[-1][1], seq[i - 1][0] if i > 0 else None


FONT_FILES = {"house": "NHDisplay-Bold.otf", "bebas": "BebasNeue-Regular.ttf", "anton": "Anton-Regular.ttf",           # the big word's face (--font)
              "serif": "InstrumentSerif-Regular.ttf", "serif-italic": "InstrumentSerif-Italic.ttf"}


def word_face(font):
    """(font file, keep the case as written) for --font: the serifs keep "Viral"-style case, the sans are capitals.
    The default is the house face, Inter Display with its letters close (owner, 2026-12-24: one font in every effect)."""
    return HERE.parent / "assets" / "fonts" / FONT_FILES.get(font or "house", FONT_FILES["house"]), font in ("serif", "serif-italic")


def escape_word(word, face, W, H, top_t, stops=None, width=0.84, font=None, over=False):
    """The frame break's word: Bebas Neue capitals in the Logo Red gradient, as wide as the stage allows, sitting
    just above the frame so the head that breaks out of the frame covers its lower part (owner, 2026-11-27).
    font="anton": the heavier condensed face of R29's BRANDS / SLAPS / DON'T, the same height at the same width with
    a thicker stroke that survives the head covering it (an option per video, type check 2026-12-10).
    font="serif" / "serif-italic": Instrument Serif, the case as written, about R28's "Viral" (cap 0.15H)."""
    from PIL import Image, ImageFont
    bebas, keep_case = word_face(font)
    word = word if keep_case else word.upper()
    size = int((0.22 if keep_case else 0.36) * H)
    font = ImageFont.truetype(str(bebas), size)
    while size > 40 and font.getbbox(word)[2] - font.getbbox(word)[0] > width * W:
        size = int(size * 0.94); font = ImageFont.truetype(str(bebas), size)
    l, tp, r, b = font.getbbox(word)
    head_top = (face["chin"] - 1.55 * face["fh"]) * H             # the top of the head (turban included), roughly
    cy = max(0.13 * H + (b - tp) / 2, head_top + 0.18 * face["fh"] * H)   # the head covers the lower part of the word
    if over:          # over=True (Spotlight Beam in Frame Down, 2026-12-14): the word sits over the head, the turban
        cy = max(0.13 * H + (b - tp) / 2, head_top - (b - tp) / 2 + 0.06 * face["fh"] * H)   # just touching its foot
    cy = min(cy, top_t - (b - tp) / 2 - 0.02 * H)                   # and the word stays above the frame
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im = text_grad(im, (W / 2, cy), word, font, anchor="mm", stops=stops or ORANGE_GRAD)
    arr = np.asarray(im).astype(np.float32) / 255
    return arr[..., :3], arr[..., 3]


def escape_frame(frame_f, matte, face, t, a, W, H, stage_cache):
    k = envelope(t, a.s, a.e)
    if k <= 0:
        return frame_f
    fh = face["fh"] * H
    top_t = min(face["chin"] * H + a.top * fh, 0.62 * H)
    tgt = (0.08 * W, top_t, 0.92 * W, 0.86 * H)
    x0, y0, x1, y1 = (full + (g - full) * k for g, full in zip(tgt, (0, 0, W, H)))   # full frame → the card
    rad = 44 * W / 1080 * k
    border = 16 * W / 1080 * k
    if a.stage == "blur":
        small = cv2.resize(frame_f, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        stage = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6 * W / 1080), (W, H)) * 0.35 + 0.65 * ICE   # same look at 4K
    else:
        if "ice" not in stage_cache:
            g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            stage_cache["ice"] = WHITE * (1 - g) + ICE * g
        stage = stage_cache["ice"]
    out = stage.copy()
    word, w0, prev = seq_now(a, t, a.word_at if a.word_at is not None else a.s + 0.6)
    if word and t >= w0:                               # a big word on the stage, behind the frame and the head
        if ("word", word) not in stage_cache:          # (--seq: a new word on each spoken phrase, R26 2026-12-10)
            stage_cache[("word", word)] = escape_word(word, face, W, H, top_t, SKY_GRAD if a.color == "sky" else type_grad(a, "stage"),
                                                      font=getattr(a, "font", None))
        layer, alpha = stage_cache[("word", word)]
        seqd = bool(getattr(a, "seq_list", None))
        q = min(max((t - w0) / (0.22 if seqd else 0.35), 0.0), 1.0)
        wk = ease_out(q) * k
        if seqd and q < 1:                             # R26: the word slides in from the right, a short streak behind it
            sh_ = int((1 - ease_out(q)) * 0.12 * W)
            layer, alpha = np.roll(layer, sh_, axis=1), np.roll(alpha, sh_, axis=1)
            if sh_ > 2:
                alpha = cv2.blur(alpha, (max(1, sh_ // 2), 1))
        if wk > 0:
            wk = wk * type_opacity(a)                     # a little see-through (owner, 2026-12-10)
            out = out * (1 - alpha[..., None] * wk) + layer * alpha[..., None] * wk
    sh = rounded_mask(W, H, x0, y0 + 22 * k, x1, y1 + 22 * k, rad + border)
    sh = cv2.GaussianBlur(sh, (0, 0), 28 * W / 1080)
    out = out * (1 - 0.22 * k * sh[..., None]) + INK * 0.22 * k * sh[..., None]
    plate = rounded_mask(W, H, x0 - border, y0 - border, x1 + border, y1 + border, rad + border)
    out = out * (1 - plate[..., None]) + WHITE * plate[..., None]
    inside = rounded_mask(W, H, x0, y0, x1, y1, rad)
    out = out * (1 - inside[..., None]) + frame_f * inside[..., None]
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    allowed = ((yy < y0 + 0.02 * H) & (xx > x0 - 0.05 * W) & (xx < x1 + 0.05 * W)).astype(np.float32)
    # the head in front of the rim. Not weighted by (1 - inside): on the card's anti-aliased top row that let the white
    # rim through and drew a 1 px light line across the forehead (2026-12-03); inside the card it is the same picture.
    pop = matte * allowed
    pop = cv2.GaussianBlur(pop, (3, 3), 0)[..., None]
    return out * (1 - pop) + frame_f * pop


FRAME_DOWN_OK = ("behind", "bignum", "spotlight", "dust", "colorpop", "ribbon", "iconpop", "outline", "across", "panel")
FD_IN = 0.35                                               # Frame Down: the move takes 0.35 s each way, outside --at


def clean_plate(video, info, fm, s, e, W, H):
    """Frame Down's room without the speaker (owner, 2026-12-10: "frame down ... increase the background size for more
    coverage"): the median of the room where the speaker isn't, over up to 40 frames from 4 s before to 4 s after the
    effect (half size; a patch counts only when it was seen in 15 % of them, so a turban edge seen once can't leave a
    ghost). What the speaker never uncovers is filled from the room around it at 1/16 size, so it comes back as a smooth
    wash of the wall's own colour; then a soft lens blur over the whole plate reads as depth of field."""
    s2, e2 = max(0.0, s - 4.0), min(info["dur"], e + 4.0)
    n_win = max(1, int((e2 - s2) * info["fps"]))
    step = max(1, n_win // 40)
    w2, h2 = W // 2, H // 2
    r = max(3, int(7 * W / 1080)) | 1
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    stack = []
    for i, (k, t, fr) in enumerate(frames(video, info, s2, e2)):
        if i % step:
            continue
        m = cv2.resize(fm(k), (w2, h2), interpolation=cv2.INTER_AREA)
        bg = cv2.dilate((m > 0.03).astype(np.uint8), ker) == 0
        sm = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_AREA).astype(np.float16)
        sm[~bg] = np.nan
        stack.append(sm)
    st = np.stack(stack)
    seen = np.isfinite(st[..., 0]).sum(0)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            plate = np.nanmedian(st.astype(np.float32), axis=0)
    del st
    ok = seen >= max(2, int(0.15 * len(stack)))
    plate = np.where(ok[..., None], np.nan_to_num(plate), 0).astype(np.float32)
    hole = (~ok).astype(np.uint8)
    if hole.any():
        q = (max(8, W // 16), max(8, H // 16))
        small = cv2.resize(np.clip(plate, 0, 255).astype(np.uint8), q, interpolation=cv2.INTER_AREA)
        okq = cv2.resize(ok.astype(np.float32), q, interpolation=cv2.INTER_AREA)
        hq = (okq < 0.98).astype(np.uint8) * 255                 # a cell counts only when it is fully seen
        fill = cv2.inpaint(small, hq, 5, cv2.INPAINT_TELEA)
        fill = cv2.GaussianBlur(fill, (0, 0), 1.5)
        fill = cv2.resize(fill, (w2, h2), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        hm = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 8 * W / 1080)
        hm = np.maximum(hm, hole.astype(np.float32))[..., None]
        plate = plate * (1 - hm) + fill * hm
    plate = cv2.resize(plate, (W, H), interpolation=cv2.INTER_CUBIC) / 255
    plate = cv2.GaussianBlur(plate, (0, 0), 2.5 * W / 1080)
    y = np.clip((np.arange(H, dtype=np.float32) / H - 0.5) / 0.5, 0, 1)
    floor = 1 - 0.85 * y * y * (3 - 2 * y)                   # the lower room falls to a studio-dark floor, where the
    return np.clip(plate * floor[:, None, None], 0, 1).astype(np.float32)   # body's cut-off sides melt in


_FD_EDGE = {}


def frame_down(f, matte, face, sc, ax, W, H, plate):
    """The speaker scaled to sc about (ax, H), the bottom of the frame, over the clean plate; the matte and the face
    move with them, so the effect lays out around the smaller speaker."""
    M = np.float32([[sc, 0, (1 - sc) * ax], [0, sc, (1 - sc) * H]])
    person = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if (W, H) not in _FD_EDGE:                             # the old frame's side edges fade out (the bottom stays)
        x = np.arange(W, dtype=np.float32)
        r = np.clip(np.minimum(x, W - 1 - x) / (0.09 * W), 0, 1)
        _FD_EDGE[(W, H)] = np.broadcast_to((r * r * (3 - 2 * r))[None, :], (H, W)).astype(np.float32)
    mt = cv2.warpAffine(matte * _FD_EDGE[(W, H)], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out = plate * (1 - mt[..., None]) + person * mt[..., None]
    fc = dict(face)
    fc["cx"] = (face["cx"] * W * sc + (1 - sc) * ax) / W
    for kk in ("top", "chin"):
        if kk in face:
            fc[kk] = (face[kk] * H * sc + (1 - sc) * H) / H
    for kk in ("fh", "fw"):
        if kk in face:
            fc[kk] = face[kk] * sc
    return out, mt, fc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    import fx_pack
    ap.add_argument("effect", choices=["orbit", "escape", "behind", *fx_pack.EFFECTS])
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--at", required=True, metavar="START-END")
    ap.add_argument("--matte", default=None, help="head | wall | a matte video (white = person)")
    ap.add_argument("--spheres", type=int, default=8); ap.add_argument("--accent", type=int, default=1)
    ap.add_argument("--words", default=None, help="comma-separated words for glass chips instead of spheres")
    ap.add_argument("--radius", type=float, default=1.8); ap.add_argument("--speed", type=float, default=30)
    ap.add_argument("--tilt", type=float, default=0.0); ap.add_argument("--no-ring", action="store_true")
    ap.add_argument("--no-hands", action="store_true", help="orbit: don't let detected hands pass in front")
    ap.add_argument("--stage", choices=["ice", "blur"], default="ice")
    ap.add_argument("--top", type=float, default=0.35,
                    help="escape: the frame's top edge, in face heights below the chin; -0.6 puts it at eye level, so the "
                         "head breaks out over the edge (the frame break)")
    ap.add_argument("--word", help="escape: one big word (Bebas, Logo Red) on the stage behind the head, e.g. HEALTH; textbody: the key word drawn in Logo Red")
    ap.add_argument("--bars", type=float, default=None, help="radio: the ink bars' height, a fraction of the frame (0.09)")
    ap.add_argument("--word-sfx", default="thud", help="escape: the word's sound from the sfx.py kit (thud; drum or drums, owner 2026-12-06)")
    ap.add_argument("--images", default=None, help="frames: the owner's photos, comma separated (2-6 for grid)")
    ap.add_argument("--layout", choices=["grid", "strip"], default="grid", help="frames: grid = R25's white frames around the "
                    "head; strip = R26's film strip at shoulder height")
    ap.add_argument("--seq", default=None, help="escape, behind: a sequence of words behind the head, each from its time in "
                    "the video, e.g. \"AI@2.0|AD FILMS@3.3|CINEMATIC@4.6\" (R26, 2026-12-10); replaces --word")
    ap.add_argument("--word-at", type=float, default=None, help="escape: when the word appears (default: 0.6 s into the effect); scatter: when the second word lands")
    ap.add_argument("--color", choices=["white", "red", "sky", "ink"], default=None,
                    help="behind: the word's colour; sky = Sky Type (R26's sky-blue diagonal grade, also for escape's --word); "
                         "bignum: white, sky or ink (ink to deep red, for a light room only)")
    ap.add_argument("--text", help="sticky: the sticker's words; textbody: the spoken words that fill the outline"); ap.add_argument("--badge", help="sticky: a short number or tag in a red badge")
    ap.add_argument("--items", help="pullback: the editor's side list, comma separated, numbered 01, 02... (default: an edit checklist)")
    ap.add_argument("--list-title", help="pullback: the side list's heading (default CHECKLIST; e.g. \"IN THIS REEL\")")
    ap.add_argument("--anchor", choices=["chest", "head", "hand"], default="chest", help="sticky: what it sticks to")
    ap.add_argument("--mode", choices=["sweep", "line"], default="sweep",
                    help="wipe: sweep (one light bar) or line (R18's attention style: a moving divider with a glass handle)")
    ap.add_argument("--before", help="wipe: the same take before the edit"); ap.add_argument("--bg", help="bgswap: a clip, an image, stage, ink (the ink studio) or blur")
    ap.add_argument("--tone", choices=["bw", "highkey"], help="colorpop: bw (the room black and white, default) or highkey (washed light)")
    ap.add_argument("--shape", choices=["ribbon", "band"], help="ribbon: ribbon (an S curve + Sticker Outline, default) or band (a diagonal band)")
    ap.add_argument("--source", help="bignum: the source line under the number, e.g. \"Source: ISSN position stand, 2017\"")
    ap.add_argument("--frame", choices=["down"], help="Frame Down (big numbers and words): the speaker scales down toward the "
                    "bottom over a clean plate of the room, so the number or word has room; 0.35 s before --at and back after it")
    ap.add_argument("--scale", type=float, default=0.72, help="Frame Down: the speaker's size (0.6-0.9; default 0.72)")
    ap.add_argument("--stroke", action="store_true", help="bignum: the number as an outline only (Outline Number, our own variant)")
    ap.add_argument("--reveal", choices=["slam", "type"], default=None,
                    help="behind: slam (default, lands big to small) or type (R28: types on with a Logo Red cursor)")
    ap.add_argument("--scheme", choices=list(SCHEMES), default=None,
                    help="the big type, ribbon and beam colours (default white: white words and beams, the --red shade "
                         "on numbers, key words and ribbons, at 70 %%; owner 2026-12-10). house = before (white words, "
                         "Logo Red the rest)")
    ap.add_argument("--red", choices=list(RED_SHADES), default=None,
                    help="the shade of red for the numbers, key words and ribbons (default: the recommended one for the "
                         "room, light (the H's lit top) on a red or dark room, deep (the whole H) on a light room; "
                         "blush paler, bright, wine = the H's shaded foot)")
    ap.add_argument("--opacity", type=float, default=None,
                    help="the big word, number, ribbon or beam's opacity, 0.2-1 (default 0.7: a little see-through, "
                         "owner 2026-12-10; 1 = solid). Units, sources, labels and captions stay solid")
    ap.add_argument("--glass", choices=["clear", "red"], default=None,
                    help="Glass Type (owner, 2026-12-10): the big word, number, ribbon or beam made of Liquid Glass; clear "
                         "(the house glass) or red (Logo Red tinted glass). behind, bignum, across, spotlight, ribbon, dust")
    ap.add_argument("--font", choices=["bebas", "anton", "serif", "serif-italic"], default=None,
                    help="behind, escape, spotlight: the big word's face; bebas (default), anton (heavier, R29's BRANDS) or "
                         "serif / serif-italic (Instrument Serif, the case as written, R28's Viral); panel: the big line (serif); "
                         "bignum: serif or serif-italic sets the number in Instrument Serif (R29's filled serif \"5\")")
    ap.add_argument("--icons", help="iconpop: one icon per word: check, heart, drop, moon, bolt, dumbbell, leaf, clock")
    a = ap.parse_args()
    try:
        a.s, a.e = (float(x) for x in a.at.split("-"))
    except ValueError:
        sys.exit(f"--at {a.at!r}: write it as START-END in seconds, e.g. 3.0-6.0")
    info = probe(a.video)
    if not 0 <= a.s < a.e <= info["dur"] + 0.05:
        sys.exit(f"--at {a.at}: must sit inside the video (0–{info['dur']:.2f} s), start before end.")
    if a.e - a.s < IN_S + OUT_S + 0.5:
        sys.exit(f"--at {a.at}: give the effect at least {IN_S + OUT_S + 0.5:.2f} s (in, hold, out).")
    if not 0 <= a.tilt <= 85:
        sys.exit("--tilt must be 0 to 85 degrees.")
    if a.opacity is not None and not 0.2 <= a.opacity <= 1:
        sys.exit("--opacity: 0.2 to 1 (default 0.7; 1 = solid).")
    matte_src = a.matte or ("head" if a.effect in ("orbit", "scatter", "iconpop", "dust", "across") else None)
    a.seq_list = parse_seq(a.seq) if getattr(a, "seq", None) else []
    if a.seq_list and not all(a.s <= at < a.e for _, at in a.seq_list):
        sys.exit(f"--seq: every word's time must sit inside --at {a.at}")
    if a.frame and a.effect not in FRAME_DOWN_OK:
        sys.exit(f"--frame down works with {', '.join(FRAME_DOWN_OK)} (the escape has its own frame).")
    if a.frame and not 0.6 <= a.scale <= 0.9:
        sys.exit("--scale: 0.6 to 0.9.")
    if a.effect in ("behind", "escape") and a.word and any(ch.isdigit() for ch in a.word):
        print("note: a number needs a unit and a source on screen (rule 9): bignum carries both (--text, --source); "
              "add --frame down for room round the head")
    if a.effect == "behind" and not (a.word or a.seq_list):
        sys.exit("behind needs --word (one short word, e.g. SALARY) or --seq.")
    if (a.effect in ("escape", "bgswap", "behind", "frames", "outline", "textbody", *R28_MATTE) or a.frame) and matte_src in (None, "head"):
        sys.exit(f"The {a.effect} needs a real outline of the speaker: --matte wall (plain wall behind them) "
                 "or --matte FILE (a cut-out or matte video from ghost-editor, CapCut or Runway).")
    needs_matte = a.effect in ("orbit", "escape", "scatter", "bgswap", "behind", "frames", "outline", "textbody", "iconpop", "dust", "across", *R28_MATTE)

    import person_matte as pm
    W, H = info["w"], info["h"]
    faces = pm.FaceSeries(a.video)
    key = pm.WallKey(W, H) if matte_src == "wall" else None
    fm = pm.FileMatte(matte_src, W, H, info["frames"]) if matte_src not in (None, "head", "wall") else None

    sprites = []
    if a.effect == "orbit":
        fh_px = float(np.median(faces.v["fh"])) * H
        if a.words:
            words = [w.strip() for w in a.words.split(",") if w.strip()]
            if not 2 <= len(words) <= 6:
                sys.exit("--words: give 2 to 6 words (one short word or two per chip).")
            sprites = [chip(w, 0.46 * fh_px) for w in words]
        else:
            if not 3 <= a.spheres <= 12:
                sys.exit("--spheres: 3 to 12.")
            d = 0.42 * fh_px
            white, orange = sphere(d), sphere(d, accent=True)
            step = max(1, a.spheres // max(a.accent, 1)) if a.accent else 0
            sprites = [orange if a.accent and i % step == step // 2 and i // step < a.accent else white for i in range(a.spheres)]

    import motion_track
    tracker = motion_track.MotionTracker(info["fps"])     # head at the full frame rate, and the hands
    steady = None
    if a.effect in ("escape", "behind", "scatter", *STEADY):   # the frame and the words hold still: the median face in the window
        tt = np.asarray(faces.t, dtype=float); sel = (tt >= a.s - 0.5) & (tt <= a.e + 0.5)
        if not sel.any():
            sel = np.ones(len(tt), bool)
        fh = faces.v["fh"]
        sel &= fh >= 0.75 * fh[sel].max()                  # a print on a shirt can pass for a small face: keep the speaker's
        steady = {kk: float(np.median(v[sel])) for kk, v in faces.v.items()}
    if (a.effect in RED_AUTO and a.red is None and a.color is None and not a.glass
            and (a.scheme or TYPE_SCHEME) == "white"):
        a.red = room_red(a.video, a.s, a.e)               # the recommended shade for this room (owner, 2026-12-10)
        print(f"red: {a.red} (the recommended shade for this room; --red to choose another)")
    a.pale = False
    if a.effect in ("behind", "across", "dust", "scatter", "iconpop") and a.color is None and not a.glass:
        lum = room_lum(a.video, a.s, a.e)
        a.pale = lum is not None and lum > ROOM_PALE
        if a.pale:
            print("words: ink (white vanishes on this pale wall; --color white keeps white)")
    pack = None
    if a.effect in fx_pack.EFFECTS:
        fh_px = (steady["fh"] if steady else float(np.median(faces.v["fh"]))) * H
        cls = fx_pack.EFFECTS[a.effect]
        pack = cls(a, W, H, fh_px, info) if a.effect in fx_pack.NEEDS_INFO else cls(a, W, H, fh_px)
    stage_cache, wall_q, tracked = {}, None, 0
    plate, fd_s, fd_e, fd_ax, fd_first, steady_fd = None, a.s, a.e, W / 2, True, None
    if a.frame:                                              # Frame Down: the room without the speaker, and the anchor
        if fm is None:
            sys.exit("--frame down needs a matte video (--matte FILE): the plain-wall key can't rebuild the room.")
        fd_s, fd_e = max(0.0, a.s - FD_IN), min(info["dur"], a.e + FD_IN)
        plate = clean_plate(a.video, info, pm.FileMatte(matte_src, W, H, info["frames"]), a.s, a.e, W, H)
        tt = np.asarray(faces.t, dtype=float); sel = (tt >= a.s) & (tt <= a.e)
        fd_ax = float(np.median(faces.v["cx"][sel] if sel.any() else faces.v["cx"])) * W
    with Writer(a.out, info, a.video) as wr:
        for k, t, frame in frames(a.video, info, raw=True):   # frames outside the window go through exactly
            head, hands, hand_mask = tracker.update(frame)
            if not fd_s <= t <= fd_e:
                wr.write(frame); continue
            if a.frame and not a.s <= t <= a.e:              # Frame Down moving in or out, the effect not yet on
                fk = ease_out(min(1.0, (t - fd_s) / FD_IN)) if t < a.s else 1 - ease_in(min(1.0, (t - a.e) / FD_IN))
                fr, _, _ = frame_down(frame.astype(np.float32) / 255, fm(k), faces.at(t), 1 - (1 - a.scale) * fk, fd_ax, W, H, plate)
                wr.write(np.clip(fr * 255 + 0.5, 0, 255).astype(np.uint8)); continue
            face = head or faces.at(t)
            if steady is not None and abs(face["cx"] - steady["cx"]) > 0.6 * steady["fw"] or steady is not None and abs(face["top"] - steady["top"]) > 0.6 * steady["fh"]:
                face = steady                               # the tracker jumped to something else (a print, a hand): stay on the face
            tracked += head is not None
            if key is not None and key.bg is None:
                wall_q = key.fit(frame, face)
            matte = (key(frame, face) if key else fm(k) if fm else pm.head_matte(face, W, H)) if needs_matte else None
            if a.effect in ("orbit", "scatter") and matte_src == "head" and hand_mask is not None and not a.no_hands:
                hm = cv2.GaussianBlur(cv2.resize(hand_mask, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 3 * W / 1080)
                matte = np.maximum(matte, hm)                   # hands pass in front of the spheres
            f = frame.astype(np.float32) / 255
            if a.frame:                                          # Frame Down: held at --scale for the whole effect
                if fd_first and steady is not None:              # lay the effect out for the smaller speaker
                    _, _, steady_fd = frame_down(f, matte, steady, a.scale, fd_ax, W, H, plate)
                fd_first = False
                f, matte, face = frame_down(f, matte, face, a.scale, fd_ax, W, H, plate)
            if pack is not None:
                st_ = steady_fd if a.frame and steady_fd is not None else steady
                res = pack(f, matte, st_ if a.effect in ("scatter", *STEADY) else face, t, hands=hands)
            elif a.effect == "orbit":
                res = orbit_frame(f, matte, face, t, a, sprites, W, H)
            else:
                res = (behind_frame if a.effect == "behind" else escape_frame)(f, matte, (steady_fd if a.frame and steady_fd is not None else steady) or face, t, a, W, H, stage_cache)
            wr.write(np.clip(res * 255 + 0.5, 0, 255).astype(np.uint8))
    if wall_q is not None and wall_q > 12:
        print(f"note: the wall isn't very plain (ΔE {wall_q:.0f}); check the outline, or use a matte file")
    n_win = max(1, int((a.e - a.s) * info["fps"]))
    if tracked < 0.8 * n_win:
        print(f"note: the head was tracked in {tracked / n_win:.0%} of the effect's frames; the rest use the slower face track")
    sound = {"sticky": ("pop", 0.12, 0), "wipe": ("swish", 0.8, -2), "behind": ("thud", 0.18, 0),
             "frames": ("shutter", 0.04, -2) if getattr(a, "layout", "grid") == "grid" else ("whoosh", 0.05, -3),
             "outline": ("pop", 0.06, -2), "textbody": ("swish", 0.02, -3),
             "colorpop": ("thud", 0.02, -5), "spotlight": ("swish", 0.1, -3), "ribbon": ("swish", 0.12, -3),
             "bignum": ("impact", 0.04, -2), "dust": ("pop", 0.02, -6), "panel": ("whoosh", 0.02, -4),
             "across": ("tap", 0.14, -4)}.get(a.effect, ("whoosh", 0.25, -3))
    if a.effect == "behind" and getattr(a, "reveal", None) == "type":
        sound = ("type", 0.02, -3)                           # typing, not a slam
    cues = [] if a.effect == "radio" else [{"t": round(a.s + sound[1], 3), "sfx": sound[0], "gain": sound[2], "what": f"{a.effect} in"}]
    if a.frame:                                              # Frame Down: a soft move out, and back
        cues += [{"t": round(fd_s + 0.12, 3), "sfx": "whoosh", "gain": -7, "what": "frame down"},
                 {"t": round(a.e + 0.12, 3), "sfx": "whoosh", "gain": -9, "what": "frame back"}]
    if a.effect == "silhouette":                            # the flash, on its cut: no move sound before it
        cues = [{"t": round(pack.t0, 3), "sfx": "whoosh", "gain": -3, "what": "silhouette flash"}]
    if a.effect == "dust":                                   # the word crumbles: the fizz of a tablet dissolving
        cues.append({"t": round(pack.td, 3), "sfx": "fizz", "gain": 2, "what": f"dust {a.word}"})
    if a.effect == "spotlight" and a.word:
        cues.append({"t": round(a.s + 0.4, 3), "sfx": "thud", "gain": -2, "what": f"word {a.word}"})
    if a.effect == "bignum":
        cues.append({"t": round(a.s + 0.4, 3), "sfx": "type", "gain": -4, "what": f"unit {a.text}"})
    if a.effect == "across":                                 # each word on a tap, the key word on a thud
        cues = [{"t": round(t0 + 0.02, 3), "sfx": "thud" if i == len(pack.times) - 1 else "tap",
                 "gain": -2 if i == len(pack.times) - 1 else -4, "what": f"word {i + 1}"} for i, t0 in enumerate(pack.times)]
    if a.effect == "panel":                                  # typing on each pair; a whoosh when the panel slides across
        cues.append({"t": round(a.s + 0.25, 3), "sfx": "type", "gain": -4, "what": "panel words"})
        if pack.t2 is not None:
            cues += [{"t": round(pack.t2, 3), "sfx": "whoosh", "gain": -5, "what": "panel across"},
                     {"t": round(pack.t2 + 0.2, 3), "sfx": "type", "gain": -4, "what": "panel words 2"}]
    if a.effect == "iconpop":
        cues = [{"t": round(a.s + 0.15 + pack.st * i + 0.22, 3), "sfx": "pop", "gain": -2 - i, "what": f"icon {i + 1}"}
                for i in range(len(pack.icons))]
    if a.effect == "scatter" and a.word_at is not None:    # the second word lands on its own spoken word
        cues.append({"t": round(a.word_at, 3), "sfx": "thud", "gain": -4, "what": "scatter second word"})
    for i, (w_, at_) in enumerate(a.seq_list if a.effect in ("escape", "behind") else []):   # each word of a --seq lands on a hit
        if a.effect == "behind" and i == 0 and at_ <= a.s + 1e-6:
            continue                                        # the effect's own thud already covers it
        cues.append({"t": round(at_ + (0.12 if a.effect == "escape" else 0.1), 3), "sfx": a.word_sfx, "gain": -2 if i == 0 else -5,
                     "what": f"word {w_}"})
    if a.effect == "escape" and a.word and not a.seq_list:   # the word behind the head lands with a soft thud
        cues.append({"t": round((a.word_at if a.word_at is not None else a.s + 0.6) + 0.12, 3), "sfx": a.word_sfx,
                     **({"gain": -2} if a.word_sfx == "thud" else {}), "what": f"word {a.word}"})
    Path(str(Path(a.out).with_suffix("")) + ".sfx.json").write_text(json.dumps(cues, indent=2))
    print(f"wrote {a.out} ({a.effect} {a.s:.2f}-{a.e:.2f} s, matte: {matte_src}); SFX cue → {Path(a.out).with_suffix('')}.sfx.json")


if __name__ == "__main__":
    main()
