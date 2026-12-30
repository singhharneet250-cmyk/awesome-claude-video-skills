#!/usr/bin/env python3
"""
The reel cover at full resolution (owner, 2026-12-03: "images for final output, also for cover images"): the
cover frame rebuilt at 4K (2160x3840) from the camera original, not grabbed from the 1080 reel. Three steps:

  1. frame    find the camera-original frame behind a moment of the take and rebuild it at 4K with the reel's own
              look: the studio grade and the edit's colour correction, Background Drama, the frame escape (the head
              breaking out of the card) and the bottom blur band. Writes, into --out:
                frame4k.png    the picture without words (2160x3840)
                front4k.png    the head in front of the words (RGBA), for words behind the head
                check1080.png  the same chain at 1080, to compare with the reel's frame
                frame.json     where it came from (clip, frame, match), the card top and the face box
     python3 cover_frame.py frame --edit edit.json --at 18.67 --pieces piece_starts.json --src-dir src --out cover
     python3 cover_frame.py frame --edit edit.json --at 18.67 --source src/IMG_0523.mov --out cover   (search one clip)
     python3 cover_frame.py frame --edit edit.json --at 18.67 --source src/IMG_0523.mov --source-frame 4 --out cover
       --matte matte.mp4      the take's person matte (default: the edit's bg_matte)
       --escape -0.6          the card top, in face heights above the chin (default); --no-escape keeps the full
                              frame (front4k is then the whole person); --stage blur|ice behind the card
       --no-drama, --no-band  leave out Background Drama or the bottom blur band

  2. render   the cover from templates/cover-9x16.html at 2160x3840, plus its 1080 copy. The params file holds the
              template's query (lead, punch, punch_style, slam, slam_tone, pair ...); bg and front default to the
              frame step's files.
     python3 cover_frame.py render cover.json --frame-dir cover --out Reel-Cover-4K.png

  3. crop     the 4:5 carousel slide 1 (2160x2700) from a 4K cover, with the words and the head inside and at least
              --margin px (100) above and below. If they don't fit, it says by how much: re-render the cover
              tighter for the slide (punch y lower, slam_y higher, a smaller slam_px) and crop that.
     python3 cover_frame.py crop Reel-Cover-4K.png --frame-dir cover --out Instagram-Carousel-1.png

How the frame is found: with a piece map (the take's cut list: clip, src_in, start, speed) the clip and the frame
are worked out, then checked against the take's own frame within ±8 frames; with --source only, that clip is
searched end to end; with neither, every clip in --src-dir is. The match is the lowest difference of the two
pictures (both small and grey, each normalised), so a different exposure or grade doesn't matter.
"""
import argparse
import json
import re
import subprocess
import sys
import types
import urllib.parse as u
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import bg_drama  # noqa: E402
import fx  # noqa: E402
import person_matte as pm  # noqa: E402
from person_cutout import guided  # noqa: E402
from timeline import GRADE, TONEMAP  # noqa: E402

FPS = 30
SW, SH = 135, 240                                   # the search size (1080x1920 / 8)
VIDEO_EXT = (".mov", ".mp4", ".m4v", ".MOV", ".MP4", ".M4V")


def die(msg):
    sys.exit(f"cover_frame.py: {msg}")


def info(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,color_transfer:stream_side_data=rotation", "-of", "json",
                        str(path)], capture_output=True, text=True)
    s = (json.loads(r.stdout or "{}").get("streams") or [{}])[0]
    n, d = (s.get("r_frame_rate") or "30/1").split("/")
    return {"fps": float(n) / float(d or 1), "hdr": s.get("color_transfer") in ("arib-std-b67", "smpte2084"),
            "w": int(s.get("width", 0)), "h": int(s.get("height", 0))}


def frames_small(path, start=None, count=None, pre=""):
    """Every frame of a clip, 135x240 grey (the take's 9:16 fill-crop), as float arrays. pre: a crop applied first."""
    cmd = ["ffmpeg", "-v", "error", *(["-ss", f"{start:.4f}"] if start else []), "-i", str(path),
           *(["-frames:v", str(count)] if count else []),
           "-vf", f"{pre + ',' if pre else ''}scale={SW}:{SH}:force_original_aspect_ratio=increase:flags=area,crop={SW}:{SH},format=gray",
           "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (SW * SH)
    return np.frombuffer(raw[: n * SW * SH], np.uint8).reshape(n, SH, SW).astype(np.float32)


def norm(g):
    g = cv2.GaussianBlur(g, (0, 0), 1.0)
    return (g - g.mean()) / (g.std() + 1e-6)


def grab(path, n, W, H, vf="", gray=False, pre=""):
    """Frame n of a video at W x H, 16 bits per channel, as floats 0-1. pre: a crop applied first (the piece's)."""
    pix = "gray16le" if gray else "rgb48le"
    cmd = ["ffmpeg", "-v", "error", "-sws_flags", "lanczos+accurate_rnd+full_chroma_int+full_chroma_inp", "-i", str(path),
           "-vf", f"select=eq(n\\,{n}){',' + pre if pre else ''}{vf},scale={W}:{H}:force_original_aspect_ratio=increase:"
                  f"flags=lanczos+accurate_rnd+full_chroma_int,crop={W}:{H}",
           "-vframes", "1", "-f", "rawvideo", "-pix_fmt", pix, "-"]
    b = subprocess.run(cmd, capture_output=True).stdout
    if len(b) != W * H * (1 if gray else 3) * 2:
        die(f"could not read frame {n} of {path}")
    a = np.frombuffer(b, "<u2").astype(np.float32) / 65535
    return a.reshape(H, W) if gray else a.reshape(H, W, 3)


def find_source(a, take, n_take):
    """(clip, frame, difference, runner-up difference) for the take's frame n_take."""
    tf = frames_small(take, None, n_take + 1)                # from the start: exact frame numbers
    if len(tf) <= n_take:
        die(f"the take has {len(tf)} frames; --at {a.at} is frame {n_take}")
    want = norm(tf[n_take])
    cands = []                                       # (clip, first frame index, frames)
    if a.source:
        clip = Path(a.source)
        if a.source_frame is not None:
            return clip, a.source_frame, None, None
        cands.append((clip, 0, frames_small(clip, pre=a.crop or "")))
    elif a.pieces:
        pm_ = json.load(open(a.pieces))
        speed = float(pm_.get("speed", 1.0))
        pieces = sorted(pm_["pieces"], key=lambda p: p["start"])
        p = [q for q in pieces if q["start"] <= a.at + 1e-6][-1]
        clip = next((Path(a.src_dir) / (p["clip"] + x) for x in VIDEO_EXT if (Path(a.src_dir) / (p["clip"] + x)).is_file()), None)
        if clip is None:
            die(f"the piece map names {p['clip']}, which isn't in {a.src_dir}")
        fps = info(clip)["fps"]
        est = round((p.get("src_in", 0) + (a.at - p["start"]) * speed) * fps)
        lo = max(0, est - 8)
        if p.get("crop") and not a.crop:             # a close piece is a crop of the camera frame (2026-12-12)
            a.crop = crop_filter(p["crop"])
            print(f"piece crop: {a.crop}")
        cands.append((clip, lo, frames_small(clip, None, lo + 17, pre=a.crop or "")[lo:]))
        print(f"piece map: {p['clip']} from {p.get('src_in', 0)} s at x{speed}, so about frame {est}")
    else:
        if not a.src_dir:
            die("give --pieces with --src-dir, --source, or --src-dir to search every clip")
        for clip in sorted(q for q in Path(a.src_dir).iterdir() if q.suffix in VIDEO_EXT):
            cands.append((clip, 0, frames_small(clip, pre=a.crop or "")))
    scores = []
    for clip, lo, fr in cands:
        for i, g in enumerate(fr):
            scores.append((float(np.abs(norm(g) - want).mean()), clip, lo + i))
    if not scores:
        die("no frames could be read from the camera clips")
    scores.sort(key=lambda s: s[0])
    best = scores[0]
    other = next((s for s in scores[1:] if s[1] != best[1] or abs(s[2] - best[2]) > 2), None)
    return best[1], best[2], best[0], other[0] if other else None


def drama(x, a, W, H, cx, level):
    """bg_drama.Drama for one frame at any size (its edge blur scaled with the width)."""
    p = bg_drama.LEVELS[level]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    y = np.clip((x - 0.42) * p["con"] + 0.42, 0, 1)
    if p["gam"] != 1:
        y = y ** p["gam"]
    y = y * p["exp"]
    lum = y @ bg_drama.LUMA
    y = np.clip(lum[..., None] + (y - lum[..., None]) * p["sat"], 0, 1)
    r = np.sqrt(((xx - cx) / (0.62 * W)) ** 2 + ((yy - 0.42 * H) / (0.55 * H)) ** 2)
    y *= (1 - p["vig"] * np.clip((r - 0.35) / 0.85, 0, 1) ** 1.6)[..., None]
    m = cv2.GaussianBlur(a ** 3, (0, 0), 1.2 * W / 1080)[..., None]
    return np.clip(x * m + y * (1 - m), 0, 1)


def band(x, W, H):
    """bottom_blur.py's defaults (blur 64% → 76%, sigma 26 at 1080 wide, dark fade to 85% from 72%), fully on."""
    sm = lambda v: (lambda c: c * c * (3 - 2 * c))(np.clip(v, 0, 1))
    y = (np.arange(H, dtype=np.float32) + .5) / H
    ba = sm((y - 0.64) / (0.76 - 0.64))[:, None, None]
    fa = (0.85 * sm((y - 0.72) / (1 - 0.72)) ** 1.2)[:, None, None]
    bl = cv2.GaussianBlur(x, (0, 0), 26 * W / 1080)
    x = x * (1 - ba) + bl * ba
    return x * (1 - fa) + np.array([11, 17, 24], np.float32) / 255 * fa


def up(m, W, H, guide):
    """The 1080 matte at W x H, snapped to the big frame's own edges (person_cutout.py's guided filter)."""
    if m.shape == (H, W):
        return m
    a = np.clip(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
    g = cv2.cvtColor(guide, cv2.COLOR_RGB2GRAY)
    a = np.clip(guided(g, a, max(2, W // 180), 1e-4), 0, 1)
    return np.where(a < 0.02, 0, np.where(a > 0.98, 1, a)).astype(np.float32)


def save(x, path, mode="RGB"):
    Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8), mode).save(path)


def crop_filter(c):
    """'w:h:x:y' or 'crop=w:h:x:y' as an ffmpeg crop filter ('' for none)."""
    c = (c or "").strip()
    return c if not c or c.startswith("crop=") else "crop=" + c


def cmd_frame(a):
    a.crop = crop_filter(a.crop)
    e = json.load(open(a.edit)) if a.edit else {}
    base = Path(a.edit).resolve().parent if a.edit else Path.cwd()
    take = Path(a.take) if a.take else base / e.get("source", "")
    if not take.is_file():
        die(f"the take {take} isn't there (--take, or the edit's \"source\")")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    n_take = round(a.at * FPS)
    clip, n_src, diff, other = find_source(a, take, n_take)
    if diff is not None:
        sure = "clear" if other is None or other > 1.5 * diff else "close call: check check1080.png against the reel"
        print(f"camera frame: {clip.name} frame {n_src} (difference {diff:.3f}; next best {other if other is None else round(other, 3)}: {sure})")
    ci = info(clip)
    cw = re.match(r"(?:crop=)?(\d+):(\d+)", a.crop or "")
    if cw and max(int(cw[1]), int(cw[2])) < 3840:
        print(f"note: the piece's crop is {cw[1]}x{cw[2]}, so the 4K frame is enlarged {3840 / max(int(cw[1]), int(cw[2])):.2f}x.")
    elif max(ci["w"], ci["h"]) < 3840:
        print(f"note: {clip.name} is {ci['w']}x{ci['h']}, so the 4K frame is enlarged. Ask for the original camera file.")
    vf = "," + (TONEMAP.rstrip(",") + "," if ci["hdr"] else "") + "scale=out_range=tv:flags=lanczos,format=yuv420p" + \
         ("," + GRADE if e.get("grade", True) else "") + ("," + e["correct"] if e.get("correct") else "")
    level = None if a.no_drama else e.get("bg_grade")
    matte_p = Path(a.matte) if a.matte else (base / e["bg_matte"] if e.get("bg_matte") else None)
    m = grab(matte_p, n_take, 1080, 1920, gray=True) if matte_p and matte_p.is_file() else None
    if m is None and (level or not a.no_escape):
        die("the person matte is needed for Background Drama, the frame escape and the head in front: --matte matte.mp4")
    cx = None
    if level:                                        # Drama's falloff centre, steadied from the take's first frame (EMA 0.1)
        for i, g in enumerate(frames_small(matte_p, None, n_take + 1)):
            xs = np.nonzero(g > 127)[1]
            c = xs.mean() * 8 if len(xs) else 540
            cx = c if cx is None else cx + 0.1 * (c - cx)
    face, args, T = None, None, 0.8
    if True:                                         # the steady face: the escape's card, and pack.py's thumbnail crop
        faces = pm.FaceSeries(str(take))
        tt = np.asarray(faces.t, float)
        sel = (tt >= a.at - 0.4) & (tt <= a.at + 0.4)
        if not sel.any():
            sel = np.abs(tt - a.at) == np.abs(tt - a.at).min()
        fh = faces.v["fh"]; sel &= fh >= 0.75 * fh[sel].max()
        face = {k: float(np.median(v[sel])) for k, v in faces.v.items()}
        args = types.SimpleNamespace(s=0.0, e=1.6, top=a.escape, stage=a.stage, word=None, word_at=None)
    rec = {"take": str(take), "at": a.at, "take_frame": n_take, "clip": str(clip), "clip_frame": n_src, "crop": a.crop,
           "difference": diff, "drama": level, "escape": None if a.no_escape else a.escape,
           "face": {k: round(v, 4) for k, v in face.items()} if face else None}
    for W, H, name in ((1080, 1920, "check1080"), (2160, 3840, "frame4k")):
        f = grab(clip, n_src, W, H, vf=vf, pre=a.crop or "")
        am = up(m, W, H, f) if m is not None else None
        x = drama(f, am, W, H, cx * W / 1080, level) if level else f
        if not a.no_escape:
            x = fx.escape_frame(x, am, face, T, args, W, H, {})
        if not a.no_band:
            x = band(x, W, H)
        save(x, out / f"{name}.png")
        if W == 2160 and am is not None:
            keep = 1.0
            if not a.no_escape:
                k = fx.envelope(T, args.s, args.e)
                y0 = min(face["chin"] * H + args.top * face["fh"] * H, 0.62 * H) * k
                yy = np.arange(H, dtype=np.float32)[:, None]
                keep = np.clip((y0 + 0.02 * H - yy) / (0.01 * H), 0, 1)
                rec["card_top"] = round(y0 / H, 4)
            save(np.dstack([np.clip(x, 0, 1), am * keep]), out / "front4k.png", "RGBA")
        elif W == 2160 and a.no_escape:              # a smile frame picked with --source/--source-frame has no take matte
            # (2026-12-19, pre-workout label cover): the whole frame goes in, and `editorial` cuts the person out with
            # its own still matte (BiRefNet), as it does for every editorial cover
            save(np.dstack([np.clip(x, 0, 1), np.ones(x.shape[:2], np.float32)]), out / "front4k.png", "RGBA")
        print("wrote", out / f"{name}.png")
    if m is not None:
        cmp = (grab(take, n_take, 1080, 1920, vf=",format=yuv420p" + ("," + GRADE if e.get("grade", True) else "") +
                    ("," + e["correct"] if e.get("correct") else "")))
        mine = grab(clip, n_src, 1080, 1920, vf=vf, pre=a.crop or "")
        rec["check_vs_take"] = round(float(np.abs(cmp - mine).mean() * 255), 2)
        print(f"the 4K chain's source vs the take at 1080: mean difference {rec['check_vs_take']} of 255 (under 3 is the same picture)")
    json.dump(rec, open(out / "frame.json", "w"), indent=1)


def cmd_render(a):
    q = json.load(open(a.params))
    fd = Path(a.frame_dir).resolve() if a.frame_dir else None
    if fd:
        q.setdefault("bg", str(fd / "frame4k.png"))
        if (fd / "front4k.png").is_file():
            q.setdefault("front", str(fd / "front4k.png"))
    q = {k: str(v) for k, v in q.items() if v is not None}
    out = Path(a.out)
    r = subprocess.run(["node", str(HERE / "render.cjs"), f"{SKILL / 'templates/cover-9x16.html'}?{u.urlencode(q)}",
                        "--still", "0", "--size", "2160x3840", "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        die("the cover didn't render:\n" + r.stderr[-1200:])
    small = out.with_name(out.stem.replace("-4K", "") + "-1080.png") if "-4K" in out.stem else out.with_name(out.stem + "-1080.png")
    Image.open(out).convert("RGB").resize((1080, 1920), Image.LANCZOS).save(small)
    print("wrote", out, "(2160x3840) and", small, "(1080x1920)")


def still_matte(frame_png, out_png):
    """A clean 4K matte for one still (2026-12-17, the first editorial cover: the video matte kept a block of beige wall
    beside the beard): BiRefNet-lite (MIT, onnx-community/BiRefNet_lite-ONNX, the model person_cutout.py's guide uses)
    on the frame at 1024, then a guided filter on the 4K picture (radius 8 px) for the beard and the turban's edge."""
    import onnxruntime as ort
    from huggingface_hub import hf_hub_download
    f = cv2.cvtColor(cv2.imread(str(frame_png)), cv2.COLOR_BGR2RGB)
    so = ort.SessionOptions(); so.intra_op_num_threads = 4; so.enable_mem_pattern = False
    sess = ort.InferenceSession(hf_hub_download("onnx-community/BiRefNet_lite-ONNX", "onnx/model.onnx"), so,
                                providers=["CPUExecutionProvider"])
    mean, std = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)
    x = (cv2.resize(f, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 - mean) / std
    o = sess.run(None, {sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[-1][0, 0]
    a = cv2.resize((1 / (1 + np.exp(-o))).astype(np.float32), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC)
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    a = np.clip(guided(g, a, 8, 1e-4), 0, 1)
    cv2.imwrite(str(out_png), (a * 255 + 0.5).astype(np.uint8))
    return a


def person_layer(front, out, turban_w=0.244, head_x=0.79, head_top=0.406, fade=(0.80, 0.875), W=2160, H=3840, alpha=None):
    """The editorial cover's speaker: the whole-person cut-out (front4k.png from `frame --no-escape`), cleaned (the
    largest body only, the edge choked by 2 px so no room colour rims it on white), scaled so the turban (or head) is
    turban_w of the frame wide, its centre at head_x and its top at head_top (the reference covers' place), and faded
    into white over the fade rows. Writes a full-frame RGBA PNG for cover-editorial.html."""
    im = np.asarray(Image.open(front).convert("RGBA"), np.float32) / 255
    a = im[..., 3] if alpha is None else alpha
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8), 8)
    if n > 1:
        keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        a = a * cv2.dilate((lab == keep).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    # decontaminate the rim: the edge pixels carry the room's colour (a blue chair showed as a lilac fringe on white),
    # so they take the colour of the solid body just inside them
    solid = (a > 0.97).astype(np.float32)
    rim = (a > 0.01) & (a <= 0.97)
    num = cv2.GaussianBlur(im[..., :3] * solid[..., None], (0, 0), 9)
    den = cv2.GaussianBlur(solid, (0, 0), 9)[..., None]
    inner = num / np.maximum(den, 1e-4)
    im = im.copy()
    im[..., :3][rim & (den[..., 0] > 0.02)] = inner[rim & (den[..., 0] > 0.02)]
    # room colour that the matte kept as solid along the outline: blue-violet pixels (hue 200-300°) within 70 px of
    # the edge take the colour from further inside (no skin, turban or sweater hue sits in that range)
    hsv = cv2.cvtColor((im[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    near = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5) < 70
    # mid-to-bright only: a dark beard's hue is noise, and catching it painted the jaw beige (first editorial cover)
    blue = near & (a > 0.01) & (hsv[..., 0] >= 100) & (hsv[..., 0] <= 150) & (hsv[..., 1] > 35) & (hsv[..., 2] > 110)
    # only when the room itself is blue near the outline: a purple side light on the cheek is real light (2026-12-29)
    beside = (a < 0.02) & (cv2.distanceTransform((a <= 0.5).astype(np.uint8), cv2.DIST_L2, 5) < 160); wall = beside & (hsv[..., 0] >= 100) & (hsv[..., 0] <= 150) & (hsv[..., 1] > 35)
    if blue.any() and (alpha is None or wall.sum() > .08 * max(beside.sum(), 1)):
        deep = (cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5) > 90).astype(np.float32)
        far = cv2.GaussianBlur(im[..., :3] * deep[..., None], (0, 0), 30) / np.maximum(cv2.GaussianBlur(deep, (0, 0), 30), 1e-4)[..., None]
        im[..., :3][blue] = far[blue]
    rows = np.nonzero((a > 0.5).sum(1) > 0)[0]
    top = int(rows.min())
    band = a[top:top + int(0.12 * a.shape[0])] > 0.5
    widths = band.sum(1)
    r = int(np.argmax(widths)); xs = np.nonzero(band[r])[0]
    tw, cx = widths[r], (xs.min() + xs.max()) / 2
    k = turban_w * W / tw
    sw, sh = int(round(im.shape[1] * k)), int(round(im.shape[0] * k))
    rgb = cv2.resize(im[..., :3], (sw, sh), interpolation=cv2.INTER_AREA)
    al = cv2.resize(a, (sw, sh), interpolation=cv2.INTER_AREA)
    ox, oy = int(round(head_x * W - cx * k)), int(round(head_top * H - top * k))
    canvas = np.zeros((H, W, 4), np.float32)
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + sw), min(H, oy + sh)
    canvas[y0:y1, x0:x1, :3] = rgb[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    canvas[y0:y1, x0:x1, 3] = al[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    yy = np.arange(H, dtype=np.float32)[:, None] / H
    f = np.clip((fade[1] - yy) / (fade[1] - fade[0]), 0, 1)
    canvas[..., 3] *= f * f * (3 - 2 * f)
    Image.fromarray((canvas * 255 + 0.5).astype(np.uint8), "RGBA").save(out)
    return {"scale": round(k, 3), "turban_px": int(tw)}


def body_rows(lay):
    """Per row of the 1080x1920 frame, the speaker's left and right edge (alpha over 0.5), or None."""
    al = cv2.resize(np.asarray(Image.open(lay))[..., 3], (1080, 1920), interpolation=cv2.INTER_AREA) > 127
    out = []
    for row in al:
        xs = np.nonzero(row)[0]
        out.append((xs.min() / 1080, xs.max() / 1080) if len(xs) else None)
    return out


def auto_boxes(q, lay):
    """Depth Scatter placed from the picture (owner's markup, 2026-12-17: the 3 in the open space, separate, and the
    word on the chest): "back_box": "auto" fits the big word into the free space left of the speaker over the
    back_band rows (default 0.49-0.84 H) with a 4.5 % gap to the body; "front_box": "auto" fits the chest word across
    the body over the front_band rows (default 0.638-0.705 H), 3.5 % in from its left edge and clear of the frame edge."""
    rows = body_rows(lay)
    if q.get("back_box") == "auto":
        y0, y1 = (float(v) for v in q.pop("back_band", (0.49, 0.84)))
        lefts = [r[0] for r in rows[int(y0 * 1920):int(y1 * 1920)] if r]
        x1 = (min(lefts) if lefts else 0.96) - 0.045
        if x1 - 0.04 < 0.15:
            print("back word: under 15 % of the width is free beside the speaker; set back_box by hand")
            q.pop("back_box")
        else:
            q["back_box"] = f"0.04,{y0},{x1:.4f},{y1}"
    if q.get("front_box") == "auto":
        y0, y1 = (float(v) for v in q.pop("front_band", (0.638, 0.705)))
        span = [r for r in rows[int(y0 * 1920):int(y1 * 1920)] if r]
        if span:
            x0 = max(r[0] for r in span) + 0.035
            x1 = min(min(r[1] for r in span), 1.0) - 0.035
            q["front_box"] = f"{x0:.4f},{y0},{x1:.4f},{y1}"
        else:
            q.pop("front_box")


def cmd_check(a):
    """Cover QA (owner, 2026-12-17: "ALSO ADD MORE SUPPORTING TOOLS TO IMPROVE OVERALL QUALITY"). On an editorial cover
    it re-renders the words alone and checks, writing a marked-up check image beside the cover:
      - every word inside Instagram's 3:4 grid crop (0.125-0.875 H) and 3 % from the sides
      - no word over the face; each word fully on the body (the chest word) or clear of it by 2 % (Depth Scatter)
      - contrast of each word against what is around it, 3:1 or more
      - the face: a smile, both eyes open, sharp (decision 32)
      - the cut-out's rim: no room colour (blue-violet or wall beige) left along the outline"""
    fd = Path(a.frame_dir).resolve()
    q = json.load(open(fd / "editorial_last.json"))
    cover = cv2.imread(a.cover)
    c1 = cv2.resize(cover, (1080, 1920), interpolation=cv2.INTER_AREA)
    tmp = fd / "_words.png"
    r = subprocess.run(["node", str(HERE / "render.cjs"),
                        f"{SKILL / 'templates/cover-editorial.html'}?{u.urlencode(dict(q, layers='words'))}",
                        "--still", "0", "--size", "1080x1920", "--out", str(tmp)], capture_output=True, text=True)
    if r.returncode:
        die("the words layer didn't render:\n" + r.stderr[-800:])
    w = cv2.imread(str(tmp)).astype(np.int16)
    words = (np.abs(w - np.array([255, 0, 255])).sum(2) > 60).astype(np.uint8)
    body = cv2.resize(np.asarray(Image.open(q["person"]))[..., 3], (1080, 1920), interpolation=cv2.INTER_AREA) > 127
    res, marks = [], c1.copy()
    def say(ok, msg):
        res.append(("PASS" if ok else "WARN") + "  " + msg)
    ys, xs = np.nonzero(words)
    say(ys.min() >= 0.125 * 1920 + 8 and ys.max() <= 0.875 * 1920 - 8,
        f"words inside the 3:4 grid crop (rows {ys.min() / 1920:.3f}-{ys.max() / 1920:.3f} H)")
    say(xs.min() >= 0.03 * 1080 and xs.max() <= 0.97 * 1080, f"words 3 % from the sides ({xs.min() / 1080:.3f}-{xs.max() / 1080:.3f} W)")
    g = cv2.cvtColor(c1, cv2.COLOR_BGR2GRAY)
    D = cv2.data.haarcascades
    fs = cv2.CascadeClassifier(D + "haarcascade_frontalface_default.xml").detectMultiScale(g, 1.1, 6, minSize=(80, 80))
    if len(fs):
        x, y, fw, fh = max(fs, key=lambda t: t[2] * t[3])
        cv2.rectangle(marks, (x, y), (x + fw, y + fh), (0, 200, 255), 3)
        say(words[y:y + fh, x:x + fw].sum() == 0, "no word over the face")
        _, _, wts = cv2.CascadeClassifier(D + "haarcascade_smile.xml").detectMultiScale3(
            g[y + fh // 2:y + fh, x:x + fw], 1.1, 20, minSize=(fw // 4, fh // 8), outputRejectLevels=True)
        sm = float(max(wts)) if len(wts) else 0.0
        eyes = len(cv2.CascadeClassifier(D + "haarcascade_eye.xml").detectMultiScale(g[y:y + fh // 2, x:x + fw], 1.1, 8))
        say(sm >= 3.0 and eyes >= 2, f"a smile with both eyes open (smile {sm:.1f}, eyes {eyes})")
        k = cover.shape[1] / 1080
        face4 = cv2.cvtColor(cover[int(y * k):int((y + fh) * k), int(x * k):int((x + fw) * k)], cv2.COLOR_BGR2GRAY)
        sharp = cv2.Laplacian(face4, cv2.CV_64F).var()
        say(sharp >= 40, f"the face is sharp (Laplacian variance {sharp:.0f}, 40 or more)")
    else:
        say(False, "no face found on the cover")
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(words, np.ones((25, 25), np.uint8)), 8)
    lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lum = lambda bgr: float((lin(bgr / 255.0) * [0.0722, 0.7152, 0.2126]).sum())
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if bw * bh < 900 or bh < 40:                 # specks and the thin rule of the series line
            continue
        m = (lab == i) & (words > 0)
        on = (m & body).sum() / max(m.sum(), 1)
        ring = cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
        a_, b_ = lum(np.median(c1[cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0], 0)), lum(np.median(c1[ring], 0))
        con = (max(a_, b_) + 0.05) / (min(a_, b_) + 0.05)
        if 0.02 < on < 0.9:
            gap_ok = False; how = f"{on:.0%} on the body: half on, half off"
        elif on <= 0.02:
            dist = cv2.distanceTransform((~body).astype(np.uint8), cv2.DIST_L2, 5)
            gap = float(dist[m].min()) / 1080
            gap_ok = gap >= 0.02 or bh < 120          # small words (the series line) may sit near the body
            how = f"clear of the body by {gap:.3f} W"
        else:
            gap_ok, how = True, "on the body"
        ok = gap_ok and con >= 3
        cv2.rectangle(marks, (x, y), (x + bw, y + bh), (60, 200, 60) if ok else (40, 40, 230), 3)
        say(ok, f"word at ({x / 1080:.2f}, {y / 1920:.2f}) {bw}x{bh}px: {how}, contrast {con:.1f}:1")
    rim = np.asarray(Image.open(q["person"]).convert("RGBA"))
    ra = rim[..., 3]
    band = (ra > 50) & (ra < 220)
    if band.sum():
        hsv = cv2.cvtColor(np.ascontiguousarray(rim[..., :3]), cv2.COLOR_RGB2HSV)[band]
        bad = ((hsv[:, 0] >= 100) & (hsv[:, 0] <= 150) & (hsv[:, 1] > 35) & (hsv[:, 2] > 110)).mean()
        say(bad < 0.01, f"cut-out rim free of room colour ({bad:.2%} blue-violet)")
    for gy in (0.125, 0.875):
        cv2.line(marks, (0, int(gy * 1920)), (1080, int(gy * 1920)), (255, 160, 0), 2)
    out = Path(a.cover).with_name(Path(a.cover).stem + "-check.jpg")
    cv2.imwrite(str(out), marks, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("\n".join(res)); print("wrote", out)
    tmp.unlink(missing_ok=True)


THREE = (("A", None, "the reel key"), ("B", "#D30204", "Logo Red"), ("C", "#FEEC03", "Highlighter yellow"))


def cmd_editorial(a):
    """One editorial cover, or with --three the three to choose from (owner, 2026-12-17: "ALWAYS SUGGEST ALL THE THREE
    TYPE FOR FUTURE WORK TOO"): A the reel's auto key (params "hl"), B Logo Red, C the reference's highlighter yellow
    (its big number in ink), each at 4K, and one labelled sheet beside them."""
    if a.three:
        base, outs = json.load(open(a.params)), []
        out = Path(a.out)
        for k, hl, name in THREE:
            q = dict(base, hl=hl or base.get("hl", "#4EE2F4"))
            if k == "C" and q.get("back_tone", "accent") == "accent":
                q["back_tone"] = "ink"
            pj = out.with_name(f"{out.stem}-{k}.json"); json.dump(q, open(pj, "w"))
            o = out.with_name(f"{out.stem.replace('-4K', '')}-{k}-4K.png")
            cmd_editorial(types.SimpleNamespace(params=str(pj), frame_dir=a.frame_dir, out=str(o), three=False))
            outs.append((o, f"{k}  {name}"))
        tiles = [cv2.resize(cv2.imread(str(o)), (540, 960)) for o, _ in outs]
        sheet = np.full((1040, 1660, 3), 255, np.uint8)
        for i, (t, (_, label)) in enumerate(zip(tiles, outs)):
            sheet[:960, i * 560:i * 560 + 540] = t
            cv2.putText(sheet, label, (i * 560 + 8, 1010), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (30, 30, 30), 2, cv2.LINE_AA)
        sp = out.with_name(f"{out.stem.replace('-4K', '')}-Samples.jpg")
        cv2.imwrite(str(sp), sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
        print("wrote", sp, "- show it and ask A, B or C")
        return
    q = json.load(open(a.params))
    fd = Path(a.frame_dir).resolve()
    front = fd / "front4k.png"
    if not front.is_file():
        die("no front4k.png: run `frame ... --no-escape` first (the editorial cover needs the whole person)")
    lay = fd / "person_editorial.png"
    alpha = None
    if q.pop("matte", "birefnet") == "birefnet":          # the clean still matte; "video" keeps the take's matte
        mp = fd / "matte_birefnet.png"
        alpha = (cv2.imread(str(mp), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255 if mp.is_file()
                 else still_matte(fd / "frame4k.png", mp))
    info = person_layer(front, lay, float(q.pop("turban_w", 0.244)), float(q.pop("head_x", 0.79)),
                        float(q.pop("head_top", 0.406)), tuple(float(v) for v in q.pop("fade", (0.80, 0.875))),
                        alpha=alpha)
    q.setdefault("person", str(lay))
    auto_boxes(q, lay)
    q = {k: str(v) for k, v in q.items() if v is not None}
    json.dump(q, open(fd / "editorial_last.json", "w"), indent=1)        # what `check` re-renders
    out = Path(a.out)
    r = subprocess.run(["node", str(HERE / "render.cjs"), f"{SKILL / 'templates/cover-editorial.html'}?{u.urlencode(q)}",
                        "--still", "0", "--size", "2160x3840", "--out", str(out)], capture_output=True, text=True)
    if r.returncode:
        die("the cover didn't render:\n" + r.stderr[-1200:])
    small = out.with_name(out.stem.replace("-4K", "") + "-1080.png") if "-4K" in out.stem else out.with_name(out.stem + "-1080.png")
    Image.open(out).convert("RGB").resize((1080, 1920), Image.LANCZOS).save(small)
    print("wrote", out, "(2160x3840) and", small, "(1080x1920); person", info)


PANEL3 = (("A", "#D30204", "Logo Red (the approved cover)"), ("B", "#0B5FD0", "Blue"), ("C", "#E85A00", "Orange"))


def cmd_panel(a):
    """The panel cover (owner, 2026-12-26: "This is the reference image . That last time we approved to choose"): white
    side with the words, a slanted cracked colour panel, the smiling speaker large at the bottom, measured on the
    owner's approved cover (templates/cover-panel.html). Params: l1, chip, big, l3, list, card, rows, val, icon, hl;
    turban_w, head_x and head_top move the speaker. --three renders the three panel colours and one labelled sheet."""
    base = json.load(open(a.params)); fd = Path(a.frame_dir).resolve(); out = Path(a.out)
    if not (fd / "frame4k.png").is_file():
        die("no frame4k.png: run `frame ... --no-escape` first")
    mp = fd / "matte_birefnet.png"
    alpha = cv2.imread(str(mp), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255 if mp.is_file() else still_matte(fd / "frame4k.png", mp)
    lay = fd / "person_panel.png"
    info = person_layer(fd / "front4k.png", lay, float(base.pop("turban_w", 0.41)), float(base.pop("head_x", 0.666)),
                        float(base.pop("head_top", 0.495)), (1.01, 1.02), alpha=alpha)
    base["person"] = str(lay); shots = []
    for k, hl, name in (PANEL3 if a.three else ((None, base.get("hl", "#D30204"), ""),)):
        q = {x: str(v) for x, v in dict(base, hl=hl).items() if v is not None}
        o = out.with_name(f"{out.stem.replace('-4K', '')}-{k}-4K.png") if k else out
        r = subprocess.run(["node", str(HERE / "render.cjs"), f"{SKILL / 'templates/cover-panel.html'}?{u.urlencode(q)}",
                            "--still", "0", "--size", "2160x3840", "--out", str(o)], capture_output=True, text=True)
        if r.returncode:
            die("the cover didn't render:\n" + r.stderr[-1200:])
        shots.append((o, f"{k}  {name}")); print("wrote", o, "(2160x3840); person", info)
    if a.three:
        sheet = np.full((1040, 1660, 3), 255, np.uint8)
        for i, (o, label) in enumerate(shots):
            sheet[:960, i * 560:i * 560 + 540] = cv2.resize(cv2.imread(str(o)), (540, 960), interpolation=cv2.INTER_AREA)
            cv2.putText(sheet, label, (i * 560 + 8, 1010), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (30, 30, 30), 2, cv2.LINE_AA)
        sp = out.with_name(f"{out.stem.replace('-4K', '')}-Samples.jpg")
        cv2.imwrite(str(sp), sheet, [cv2.IMWRITE_JPEG_QUALITY, 92]); print("wrote", sp, "- show it and ask A, B or C")


def cmd_smiles(a):
    """The cover's face (owner, 2026-12-17: "ALWAYS USE POSITIVE SMILE FACE FOR COVER"): every clip scanned every 3rd
    frame for a frontal face with a smile (OpenCV's Haar smile detector, its strongest weight in the lower half of the
    face) and both eyes open; the best, at least 20 frames apart, go on a numbered contact sheet to pick from by eye.
    Then `frame --source <clip> --source-frame <n>` builds the 4K cover frame from it."""
    D = cv2.data.haarcascades
    face, smile, eye = (cv2.CascadeClassifier(D + f) for f in ("haarcascade_frontalface_default.xml",
                                                               "haarcascade_smile.xml", "haarcascade_eye.xml"))
    res = []
    for p in a.clips:
        c = cv2.VideoCapture(p); n = 0
        while c.grab():
            if n % 3 == 0:
                ok, f = c.retrieve()
                g = cv2.cvtColor(cv2.resize(f, (540, int(540 * f.shape[0] / f.shape[1]))), cv2.COLOR_BGR2GRAY)
                fs = face.detectMultiScale(g, 1.1, 6, minSize=(120, 120))
                if len(fs):
                    x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
                    _, _, wts = smile.detectMultiScale3(g[y + h // 2:y + h, x:x + w], 1.1, 20, minSize=(w // 4, h // 8),
                                                        outputRejectLevels=True)
                    e = len(eye.detectMultiScale(g[y:y + h // 2, x:x + w], 1.1, 8, minSize=(w // 8, w // 8)))
                    res.append((e >= 2, float(max(wts)) if len(wts) else 0.0, p, n, (x, y, w, h)))
            n += 1
    res.sort(key=lambda r: (-r[0], -r[1]))
    pick = []
    for r in res:
        if all(not (r[2] == q[2] and abs(r[3] - q[3]) < 20) for q in pick):
            pick.append(r)
        if len(pick) == a.n:
            break
    tiles = []
    for i, (eyes, sc, p, n, (x, y, w, h)) in enumerate(pick):
        c = cv2.VideoCapture(p); c.set(cv2.CAP_PROP_POS_FRAMES, n); ok, f = c.read()
        k = f.shape[1] / 540; cx, cy = (x + w / 2) * k, (y + h / 2) * k; half = 1.6 * w * k
        y0, x0 = int(max(0, cy - half)), int(max(0, cx - half * 0.75))
        t = cv2.resize(f[y0:int(cy + half * 1.2), x0:int(cx + half * 0.75)], (320, 440))
        cv2.putText(t, f"{i + 1} {Path(p).stem} f{n}", (6, 428), 0, 0.6, (0, 255, 255), 2)
        tiles.append(t)
        print(f"{i + 1:2d}  {p}  frame {n}  smile {sc:.2f}  eyes {'open' if eyes else '?'}")
    while len(tiles) % 6:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(a.out, np.vstack([np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]))
    print("wrote", a.out, "- pick a warm, open smile with the eyes on the lens")


def text_rows(cover, frame):
    """The rows the words cover: where the cover differs from the bare frame."""
    d = np.abs(cover - frame).max(2) > 0.12
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    rows = np.nonzero(d.sum(1) > 6)[0]
    return (int(rows.min()), int(rows.max())) if len(rows) else None


def cmd_crop(a):
    cover = np.asarray(Image.open(a.cover).convert("RGB"), np.float32) / 255
    H, W = cover.shape[:2]
    oh = round(W * 5 / 4)
    if H <= oh:
        die(f"{a.cover} is {W}x{H}: already 4:5 or wider")
    fd = Path(a.frame_dir)
    frame = np.asarray(Image.open(fd / "frame4k.png").convert("RGB"), np.float32) / 255
    if frame.shape != cover.shape:
        frame = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
    tr = text_rows(cover, frame)
    if tr is None:
        die("no words found on the cover (is --frame-dir the frame it was rendered on?)")
    top, bot = tr
    if (fd / "front4k.png").is_file():                # the head must be in the slide too
        al = np.asarray(Image.open(fd / "front4k.png"), np.float32)[..., 3] / 255
        if al.shape != (H, W):
            al = cv2.resize(al, (W, H))
        hr = np.nonzero((al > 0.5).sum(1) > W * 0.01)[0]
        if len(hr):
            top = min(top, int(hr.min()))
    span = bot - top + 1
    room = oh - span
    if a.y0 is not None:
        y0 = a.y0
    else:
        y0 = int(round(top - room / 2))
        y0 = max(0, min(H - oh, y0))
    m_top, m_bot = top - y0, y0 + oh - 1 - bot
    print(f"words{' and head' if top < tr[0] else ''}: rows {top}-{bot} ({span} px); the 4:5 slide is {oh} px tall; "
          f"crop at y {y0}: {m_top} px above, {m_bot} px below")
    if min(m_top, m_bot) < a.margin:
        need = 2 * a.margin - room
        die(f"FAIL: the words need {need} px less height to sit {a.margin} px inside the 4:5 slide. Re-render the "
            f"cover tighter for the slide (punch y lower, slam_y higher, a smaller slam_px) and crop that.")
    Image.fromarray((cover[y0:y0 + oh] * 255 + 0.5).astype(np.uint8)).save(a.out)
    print("wrote", a.out, f"({W}x{oh})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("frame")
    f.add_argument("--edit"); f.add_argument("--take"); f.add_argument("--at", type=float, required=True)
    f.add_argument("--pieces"); f.add_argument("--src-dir", default="src")
    f.add_argument("--crop", help="the take's crop of the camera frame (crop=w:h:x:y); a piece map's \"crop\" is used by itself")
    f.add_argument("--source"); f.add_argument("--source-frame", type=int)
    f.add_argument("--matte"); f.add_argument("--escape", type=float, default=-0.6)
    f.add_argument("--no-escape", action="store_true"); f.add_argument("--stage", choices=("blur", "ice"), default="blur")
    f.add_argument("--no-drama", action="store_true"); f.add_argument("--no-band", action="store_true")
    f.add_argument("--out", default="cover")
    r = sub.add_parser("render")
    r.add_argument("params"); r.add_argument("--frame-dir", default="cover"); r.add_argument("--out", required=True)
    ck = sub.add_parser("check")
    ck.add_argument("cover"); ck.add_argument("--frame-dir", default="cover")
    sm = sub.add_parser("smiles")
    sm.add_argument("clips", nargs="+"); sm.add_argument("--out", default="smiles.jpg"); sm.add_argument("--n", type=int, default=12)
    e = sub.add_parser("editorial")
    e.add_argument("params"); e.add_argument("--frame-dir", default="cover"); e.add_argument("--out", required=True)
    e.add_argument("--three", action="store_true", help="the three colour samples (A reel key, B Logo Red, C yellow)")
    pn = sub.add_parser("panel")
    pn.add_argument("params"); pn.add_argument("--frame-dir", default="cover"); pn.add_argument("--out", required=True)
    pn.add_argument("--three", action="store_true", help="the three panel colours (A Logo Red, B blue, C orange)")
    c = sub.add_parser("crop")
    c.add_argument("cover"); c.add_argument("--frame-dir", default="cover"); c.add_argument("--out", required=True)
    c.add_argument("--margin", type=int, default=100); c.add_argument("--y0", type=int)
    a = ap.parse_args()
    {"frame": cmd_frame, "render": cmd_render, "smiles": cmd_smiles, "editorial": cmd_editorial, "panel": cmd_panel, "check": cmd_check, "crop": cmd_crop}[a.cmd](a)


if __name__ == "__main__":
    main()
