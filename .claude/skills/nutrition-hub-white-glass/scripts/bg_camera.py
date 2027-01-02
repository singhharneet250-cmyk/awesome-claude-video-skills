#!/usr/bin/env python3
"""bg_camera.py: a new background behind the speaker, one grade over the whole picture, and a 3D camera (2026-12-22).

  python3 bg_camera.py take.mov --bg room.jpg --out body_D.mov --matte-out matte_D.mp4 \\
          [--cuts 3.27,8.93] [--camera push|none] [--strength 1] [--blur 13] [--look bright|cinematic|none] [--crop zoom,x,y]
          [--bg second.jpg --rooms 1,1,2,2,1] [--ss 0 --t 5]

The owner's ask: "Which on suitable for the background", "also grade the overall video too", "3d camera effects".
The speaker (cut out by rvm_matte.py, or --matte FILE) and the background are two layers at two depths. On each shot the camera
pushes in or pulls back slowly: the speaker grows faster than the room and the room slides the other way, as with a real
lens on a slider. Shots alternate, so every cut changes direction. The matte is moved with the speaker and written out:
use it (and the new take, "grade": false) in edit.json, so words behind the head and the free-space checks stay right.
Realistic ("Make background realistic in video"): a real photo, blurred as a lens does it (discs of light, not a haze), a
soft shadow on the wall, and the room's light and colour on the speaker's outline.
Look: "bright" (default) = clean, light, for a light room (owner: "Use light background"); "cinematic" = a soft S-curve, cool shadows, warm highlights, skin and turban kept, a light vignette.
Alive (2026-12-25, owner: "Make background seems alive for transition as well as side affects"): --alive with one wide photo
and one --crop per place on it: swaying leaves and lamps, drifting light and dust; the camera pans along the wall where the
--rooms number changes (bg_alive.py has the details; --lamps "x,y;x,y" = the bulbs, shares of the photo).
Glass (2026-12-28): --bg glass:daylight (behind a speaker) or glass:shelf (busier), or a dark one
whose light follows the clothes, glass:glow, glass:spikes, glass:wave; the reference rooms glass:reed, glass:hammered, glass:fade (2027-01-02, :#RRGGBB for the key light) (:contrast, :match or :#RRGGBB, then :left or :right = the side the light comes from, light_read.py) = a real ribbed-glass room with living light, bg_glass.py;
its window also lights the speaker from the left. Use --look none with it: the room is already graded.
Use a background only when the owner asks for that video (standing decision 2), and one they may use for business."""
import argparse, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np

W, H = 1080, 1920
GRADE = "eq=brightness=0.02:contrast=0.96:saturation=0.92,colorbalance=rh=-0.01:bh=0.015"   # timeline.py's studio grade
LOOKS = {"cinematic": dict(con=.42, sat=1.06, sh=(-.012, .002, .022), hi=(.03, .012, -.02), ex=1.12, vig=.22),
         "bright": dict(con=.30, sat=1.05, sh=(0, .001, .005), hi=(.012, .008, -.002), ex=1.10, vig=.06)}
LIFT = {"bright": .95, "cinematic": 1.04}              # the speaker's exposure in that room (a gamma: under 1 is lighter)
ANCHOR = (540, 800)                                    # the face: it stays put while the picture grows


def look(a, con, sat, sh, hi, ex, vig=0, skin=.6):
    luma = lambda x: (x @ np.float32([.2126, .7152, .0722]))[..., None]
    o = np.clip(a * ex, 0, 1); y = luma(o)
    o = o * ((1 - con) + con * (y * y * (3 - 2 * y) / np.maximum(y, 1e-3)))
    y = luma(o); o = o + (1 - y) ** 2 * np.float32(sh) + y ** 1.5 * np.float32(hi)
    y = luma(o); h = cv2.cvtColor(np.clip(a, 0, 1), cv2.COLOR_RGB2HSV)
    sk = np.exp(-((h[..., 0] - 22) / 14) ** 2) * np.clip(h[..., 1] * 2 - .3, 0, 1) * (1 - np.clip((h[..., 1] - .72) / .12, 0, 1))
    return np.clip(y + (o - y) * (1 + (sat - 1) * (1 - skin * sk)[..., None]), 0, 1)


def cube(path, kind, n=65):
    r = np.linspace(0, 1, n, dtype=np.float32)
    b, g, rr = np.meshgrid(r, r, r, indexing="ij")
    o = look(np.stack([rr, g, b], -1).reshape(n * n, n, 3), **LOOKS[kind]).reshape(-1, 3)
    path.write_text(f"LUT_3D_SIZE {n}\n" + "\n".join("%.6f %.6f %.6f" % tuple(x) for x in o))


def camera(t, shots, k):
    """(speaker scale, speaker x, room scale, room x) at t."""
    i = next((j for j, (a, b) in enumerate(shots) if a <= t < b), len(shots) - 1)
    a, b = shots[i]
    p = min(1, max(0, (t - a) / max(.1, b - a)))
    p = .65 * p + .35 * (p * p * (3 - 2 * p))          # moves from the first frame and never stops dead
    if i % 2:
        p = 1 - p
    side = 1 if i % 4 < 2 else -1
    s = 1 + k * (.028 + .062 * p)
    return s, side * k * 13 * (2 * p - 1), 1 + k * (.075 + .022 * p), -side * k * 30 * (2 * p - 1)


def warp(img, s, dx, dy=0):
    cx, cy = ANCHOR
    M = np.float32([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def room(path, crop, gain, blur):
    """(the blurred room, its colour over the frame, its light for the outline)"""
    bg = cv2.imread(path)
    if bg is None:
        sys.exit(f"cannot read {path}")
    z, cx, cy = map(float, crop.split(","))
    s = z * max(W / bg.shape[1], H / bg.shape[0])
    bg = cv2.resize(bg, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    x = int(np.clip(cx * bg.shape[1] - W / 2, 0, bg.shape[1] - W)); y = int(np.clip(cy * bg.shape[0] - H / 2, 0, bg.shape[0] - H))
    r = int(blur); v, u = np.mgrid[-r:r + 1, -r:r + 1]
    disc = np.clip(blur + .5 - np.hypot(u, v), 0, 1).astype(np.float32)
    bg = (bg[y:y + H, x:x + W].astype(np.float32) / 255) ** 2.2          # a lens blurs light, not pixel values
    bg = np.clip(cv2.filter2D(bg, -1, disc / disc.sum(), borderType=cv2.BORDER_REFLECT) * gain, 0, 1) ** (1 / 2.2)
    small = cv2.resize(bg, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    amb = cv2.GaussianBlur(small, (0, 0), 25); amb = cv2.resize(1 + .3 * (amb / amb.mean(-1, keepdims=True) - 1), (W, H))   # the room's colour
    glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (W, H))
    return bg, amb, glow


def solid_head(M):
    """the matte (0-1) with every closed hole in the head filled: a cloth under the turban or a glint on the face can drop out of the
    cut-out and let the room flicker through (2026-12-29, the winter take: 103 frames). Gaps lower down, by the arms, stay open."""
    rows = np.where((M > .9).sum(1) > 40)[0]
    if not len(rows):
        return M
    end = rows[0] + int(.35 * (rows[-1] - rows[0])); n, lab, st, _ = cv2.connectedComponentsWithStats((M < .97).astype(np.uint8), connectivity=8)
    ids = [k for k in range(1, n) if st[k, 0] > 0 and st[k, 1] > rows[0] and st[k, 0] + st[k, 2] < M.shape[1] and st[k, 1] + st[k, 3] < end]
    if not ids:
        return M
    return np.maximum(M, cv2.dilate(np.isin(lab, ids).astype(np.float32), np.ones((5, 5))))


def see_through(F, M):
    """the matte with small gaps in the clothes opened: a hood or collar loop where the old wall shows inside the cut-out (2026-12-29).
    A gap = a small patch below the head, in the colour of the old wall beside it, that the matte itself is unsure of."""
    h, w = M.shape; rows = np.where((M > .9).sum(1) > 40)[0]
    if not len(rows):
        return M
    top = rows[0] + int(.35 * (rows[-1] - rows[0])); out = (M < .04).astype(np.float32); s = (w // 8, h // 8); f = np.clip(F, 0, 1).astype(np.float32)
    q = cv2.GaussianBlur(cv2.resize(out, s, interpolation=cv2.INTER_AREA), (0, 0), 7)
    B = cv2.GaussianBlur(cv2.resize(f * out[..., None], s, interpolation=cv2.INTER_AREA), (0, 0), 7) / np.maximum(q, 1e-4)[..., None]
    L = cv2.cvtColor(f, cv2.COLOR_RGB2LAB); d = np.linalg.norm(L - cv2.cvtColor(cv2.resize(B, (w, h)), cv2.COLOR_RGB2LAB), axis=2) / 26
    px = L[::12, ::12][out[::12, ::12] > 0]          # the old wall has more than one colour (stripes, panels): its seven main ones count too
    if len(px) > 50:
        cv2.setRNGSeed(3); C = cv2.kmeans(px, 7, None, (3, 15, .5), 1, cv2.KMEANS_PP_CENTERS)[2]
        d = np.minimum(d, np.min([np.linalg.norm(L - c, axis=2) for c in C], 0) / 16)
    near = cv2.dilate(out, np.ones((71, 71))) > 0; like = ((d < 1) & near & (M > .3)).astype(np.uint8); like[:top] = 0
    close = cv2.dilate(out, np.ones((61, 61))) > 0; n, lab, st, _ = cv2.connectedComponentsWithStats(like, connectivity=8); low = cv2.erode(M, np.ones((5, 5)))
    ids = []
    for k in range(1, n):
        if not 30 < st[k, 4] < 6000:
            continue
        x, y, bw, bh = st[k, :4]; box = np.s_[max(0, y - 24):y + bh + 24, max(0, x - 24):x + bw + 24]; c = lab[box] == k; m = M[box]
        if x == 0 or x + bw == w or y + bh == h or st[k, 4] < .3 * bw * bh or not cv2.erode(np.pad(c.astype(np.uint8), 3), np.ones((3, 3))).any():          # a speck on the outline or the frame's edge
            continue
        need = 35 if (low[box][c] < .99).mean() >= .35 else 60 if close[box][c].mean() > .5 else 1e9          # the matte is sure of it: only a loud patch by the outline
        ring = (cv2.dilate(c.astype(np.uint8), np.ones((35, 35))) > 0) & ~(cv2.dilate(c.astype(np.uint8), np.ones((9, 9))) > 0) & (m > .97)
        if ring.sum() > 50 and np.linalg.norm(np.median(L[box][c], 0) - np.median(L[box][ring], 0)) > need:          # it stands out from the clothes round it
            ids.append(k)
    if not ids:
        return M
    g = cv2.GaussianBlur(cv2.dilate(np.isin(lab, ids).astype(np.float32), np.ones((5, 5))), (0, 0), 1.2)
    return M * (1 - np.clip(g, 0, 1))


def clothes_of(a):
    """the turban's and the garment's colour, from the first frame used"""
    import bg_glass
    rd = lambda p, pix, n: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a.ss + .1}", "-i", p, "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", pix, "-"],
                                                        capture_output=True).stdout, np.uint8).reshape(H, W, n).astype(np.float32) / 255
    F = rd(a.take, "bgr24", 3)
    if a.matte:
        return bg_glass.clothes(F, rd(a.matte, "gray", 1)[..., 0])
    import rvm_matte
    return bg_glass.clothes(F, rvm_matte.Matte()((F * 255).astype(np.uint8), cut=True)[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take"); ap.add_argument("--matte", help="a matte made elsewhere (default: rvm_matte.py)"); ap.add_argument("--bg", required=True, action="append", help="the room; give it again for a second room, with its own --crop and --gain")
    ap.add_argument("--out", required=True); ap.add_argument("--matte-out", required=True)
    ap.add_argument("--cuts", default=""); ap.add_argument("--camera", choices=["push", "none"], default="push")
    ap.add_argument("--strength", type=float, default=1.0); ap.add_argument("--blur", type=float, default=13.0, help="lens blur radius in pixels")
    ap.add_argument("--rooms", default="", help="which --bg each shot uses, e.g. 1,1,2,2,1 (default: the first)")
    ap.add_argument("--crop", action="append", help="zoom,x,y: which part of the photo is behind the speaker")
    ap.add_argument("--down", type=float, default=0, help="move the speaker down this many pixels: room for words above the head")
    ap.add_argument("--gain", type=float, action="append", help="the room's light, e.g. 1.05"); ap.add_argument("--shadow", type=float, default=.26)
    ap.add_argument("--look", choices=[*LOOKS, "none"], default="bright")
    ap.add_argument("--alive", type=float, nargs="?", const=1.0, default=0, help="the living room (bg_alive.py): one --bg, a --crop for each place; a number = how much (1)")
    ap.add_argument("--live", type=float, nargs="?", const=1.0, default=0, help="a dark glass room: the light travels through the ribs; a number = how much (1); above 1 the room also dims for a breath before each hit, 1.5 = dramatic")
    ap.add_argument("--live-colour", help="--live: a second colour the light travels to, #RRGGBB"); ap.add_argument("--hits", default="", help="--live: seconds where the light swells (the big words), e.g. 1.1,5.4")
    ap.add_argument("--lamps", default="", help="alive: the bulbs in the photo, \"x,y;x,y\" as shares of its size")
    ap.add_argument("--correct", default="", help="ffmpeg filters on the speaker before the look, for a take shot too bright or too yellow (2026-12-25), "
                    "e.g. \"curves=all='0/0 .5/.4 1/.8'\"; the room keeps its own light")
    ap.add_argument("--ss", type=float, default=0.0); ap.add_argument("--t", type=float)
    a = ap.parse_args()
    for p in (a.take, a.matte):
        if p and not Path(p).is_file():
            ap.error(f"file not found: {p}")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,r_frame_rate:format=duration", "-of", "default=nw=1:nk=1", a.take],
                        capture_output=True, text=True).stdout.split()
    if (int(pr[0]), int(pr[1])) != (W, H):
        sys.exit(f"{a.take} is {pr[0]}x{pr[1]}: 1080x1920 needed")
    n, d = map(int, pr[2].split("/")); fps, dur = n / d, float(pr[3])
    c = [0.0] + sorted(float(x) for x in a.cuts.split(",") if x.strip()) + [dur]
    shots = list(zip(c, c[1:])); k = 0 if a.camera == "none" else a.strength
    if not 0 <= k <= 1.4:
        sys.exit("--strength: 0 to 1.4")
    crops, gains = a.crop or [], a.gain or []
    glass = None
    if a.bg[0].startswith("glass:") and (a.t or dur - a.ss) > 8:   # decision 39: glass rooms go behind hooks, b-roll and products
        print(f"WARN: a glass room behind the speaker for {(a.t or dur - a.ss):.0f} s. The signature set keeps glass rooms to hooks, "
              "b-roll and products (about 2-6 s; --ss and --t): over a whole reel the cut-out edge round the turban and hair shows. "
              "Go on only when the owner asked for this room for the whole reel.")
    if a.bg[0].startswith("glass:"):          # a real ribbed-glass room, bg_glass.py
        import bg_glass
        if len(a.bg) > 1 or a.alive:
            sys.exit("--bg glass: one room, without --alive")
        g = a.bg[0].split(":")[1:]; col = None; side = g.pop() if g[-1] in ("left", "right") else None
        if side and g[0] not in bg_glass.DARK:
            sys.exit(f"--bg glass: a side ({side}) goes with a dark room: {', '.join(bg_glass.DARK)}")
        if g[0] in bg_glass.DARK:
            col = g[1:3] if g[1:] and g[1].startswith("#") else None
            if col is None:
                if g[1:] and g[1] not in ("match", "contrast"):
                    sys.exit("--bg glass: the light is match, contrast or #RRGGBB")
                turban, coat = clothes_of(a); col = bg_glass.light_colours(turban, coat, g[1] if g[1:] else "contrast"); print(f"clothes: turban {turban}, garment {coat}; light {col[0]}, {col[1]}")
            col = (list(col) + ["#D8C8A0"])[:2]
        elif g[0] in getattr(bg_glass, "TINT", {}):          # the reference rooms (2027-01-02): glass:reed, glass:reed:#RRGGBB[:#RRGGBB]
            col = [x for x in g[1:3] if x.startswith("#")] or None
        if (a.live or a.live_colour or a.hits) and g[0] not in bg_glass.DARK:
            sys.exit(f"--live goes with a dark glass room: {', '.join(bg_glass.DARK)}")
        glass = bg_glass.Glass(g[0], colours=col, side=side, live=a.live, hits=[float(x) for x in a.hits.split(",") if x.strip()], third=a.live_colour); a.blur = 1
        still = tempfile.NamedTemporaryFile(suffix=".png"); cv2.imwrite(still.name, (glass.room(0) * 255).astype(np.uint8)); a.bg = [still.name]
    sets = [room(p, crops[j] if j < len(crops) else "1,.5,.5", gains[j] if j < len(gains) else 1.0, a.blur) for j, p in enumerate(a.bg * max(1, len(crops)) if a.alive else a.bg)]
    pick = [int(x) - 1 for x in a.rooms.split(",") if x.strip()] or [0] * len(shots)
    if len(pick) != len(shots) or not all(0 <= x < len(sets) for x in pick):
        sys.exit(f"--rooms: one number for each of the {len(shots)} shots, 1 to {len(sets)}")
    alive = None
    if a.alive:
        import bg_alive
        if len(a.bg) != 1 or not crops:
            sys.exit("--alive: one --bg (a wide photo) and at least one --crop")
        alive = bg_alive.Alive(a.bg[0], [tuple(map(float, c.split(","))) for c in crops], gains[0] if gains else 1.0, a.blur, (W, H), shots, pick,
                               [tuple(map(float, x.split(","))) for x in a.lamps.split(";") if x.strip()], a.alive)
    alive = alive or glass; lift = LIFT.get(a.look, 1.0)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - LOOKS.get(a.look, LOOKS["bright"])["vig"] * np.clip(((xx / W - .5) / .75) ** 2 + ((yy / H - .42) / .72) ** 2, 0, 1)
    k0 = round(a.ss * fps); a.ss = k0 / fps          # on a frame, and ask a tenth of a frame early: 9.1667 gave the picture frame 275 and the cut-out 276; half a frame early rounds the other way (2026-12-29)
    cut = (["-ss", f"{(k0 - .1) / fps:.5f}"] if k0 else []) + (["-t", f"{round(a.t * fps) / fps:.5f}"] if a.t else [])
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); cube(td / "look.cube", a.look if a.look != "none" else "bright"); cv2.imwrite(str(td / "vig.png"), (np.repeat(v[..., None], 3, 2) * 65535).astype(np.uint16))
        rd = lambda p, vf, pix: subprocess.Popen(["ffmpeg", "-v", "error", *cut, "-i", p, "-vf", vf, "-f", "rawvideo", "-pix_fmt", pix, "-"],
                                                 stdout=subprocess.PIPE, bufsize=10 ** 8)
        f = rd(a.take, GRADE + ("," + a.correct if a.correct else ""), "bgr24"); m = rd(a.matte, f"scale={W}:{H}", "gray") if a.matte else None
        if not a.matte:
            import rvm_matte
            cutout, was = rvm_matte.Matte(), -1
        vf = (f"[0:v]format=gbrp12,lut3d={td}/look.cube:interp=tetrahedral[d];[2:v]format=gbrp12[v];[d][v]blend=all_mode=multiply,"
              if a.look != "none" else "[0:v]format=gbrp12,") + "noise=alls=1:allf=t,setsar=1,format=yuv420p[o]"   # a hair of grain: no bands
        raw = lambda pix: ["-f", "rawvideo", "-pix_fmt", pix, "-s", f"{W}x{H}", "-r", f"{n}/{d}", "-i", "-"]
        tag = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
        o = subprocess.Popen(["ffmpeg", "-y", "-v", "error", *raw("bgr48le"), *cut, "-i", a.take, "-loop", "1", "-r", f"{n}/{d}", "-i", str(td / "vig.png"),
                              "-filter_complex", vf, "-map", "[o]", "-map", "1:a?", "-c:v", "libx264", "-preset", "fast", "-crf", "8", *tag,
                              "-c:a", "copy", "-shortest", a.out], stdin=subprocess.PIPE)
        q = subprocess.Popen(["ffmpeg", "-y", "-v", "error", *raw("gray"), "-c:v", "libx264", "-preset", "fast", "-crf", "8", "-pix_fmt", "yuv420p", a.matte_out],
                             stdin=subprocess.PIPE)

        def frame(i, F, M):
            M = solid_head(M)
            if glass:
                M = see_through(F, M)
            bg, amb, glow = sets[pick[max(0, sum(a.ss + i / fps >= x - 0.5 / fps for x, _ in shots) - 1)]]
            sc, dx, bs, bx = camera(a.ss + i / fps, shots, k)
            if k or a.down:
                F, M = warp(F, sc, dx, a.down), warp(M, sc, dx, a.down)
            e = np.clip(M, 0, 1)
            if glass:          # a tighter edge: against pale glass the old room shows as a line round the coat
                e = np.clip((cv2.GaussianBlur(cv2.erode(e, np.ones((5, 5))), (0, 0), .8) - .10) / .86, 0, 1)
            B = alive.room(a.ss + i / fps, bs, bx, ANCHOR) if alive else warp(bg, bs, bx) if k else bg
            q = cv2.GaussianBlur(cv2.resize(e, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7.5)
            q = cv2.warpAffine(q, np.float32([[1, 0, 2.5], [0, 1, 3]]), (W // 8, H // 8), borderMode=cv2.BORDER_REPLICATE)
            B = B * (1 - a.shadow * cv2.resize(q, (W, H))[..., None] * np.float32([.93, .97, 1]))     # a soft shadow on the wall
            w = cv2.GaussianBlur(np.clip(e - cv2.erode(e, np.ones((13, 13))), 0, 1), (0, 0), 5)[..., None] * (glass.rim if glass else .26)
            F = glass.speaker(F, a.ss + i / fps) if glass else np.clip(F, 0, 1) ** lift * amb
            glow = glow * (1 + .5 * glass.live * glass.pulse(a.ss + i / fps)) if glass else glow
            F = F * (1 - w) + glow * w                                                                # the room's light on the outline
            out = B * (1 - e[..., None]) + F * e[..., None]
            if alive:
                out = alive.front(out, a.ss + i / fps, e)
            return (np.clip(out, 0, 1) * 65535).astype(np.uint16).tobytes(), (np.clip(M, 0, 1) * 255 + .5).astype(np.uint8).tobytes()

        cv2.setNumThreads(1); i = 0
        with ThreadPoolExecutor(4) as ex:
            while True:
                jobs = []
                for _ in range(8):
                    fb = f.stdout.read(W * H * 3); mb = m.stdout.read(W * H) if m else None
                    if len(fb) < W * H * 3 or (m and len(mb) < W * H):
                        break
                    F = np.frombuffer(fb, np.uint8).reshape(H, W, 3)
                    if m:
                        M = cv2.GaussianBlur(cv2.erode(np.frombuffer(mb, np.uint8).reshape(H, W), np.ones((3, 3))), (0, 0), 1)
                        F, M = F.astype(np.float32) / 255, M.astype(np.float32) / 255
                    else:
                        sh = sum(a.ss + i / fps >= x - 0.5 / fps for x, _ in shots)
                        F, M = cutout(F, cut=sh != was); was = sh
                    jobs.append(ex.submit(frame, i, F, M)); i += 1
                for j in jobs:
                    x, y = j.result(); o.stdin.write(x); q.stdin.write(y)
                if len(jobs) < 8:
                    break
        for p in (o, q):
            p.stdin.close()
            if p.wait():
                sys.exit("ffmpeg failed")
        f.stdout.close()
    print(f"wrote {a.out} and {a.matte_out}: {i} frames, {len(shots)} shots, camera {a.camera} {k:g}")


if __name__ == "__main__":
    main()
