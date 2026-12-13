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
    c = sub.add_parser("crop")
    c.add_argument("cover"); c.add_argument("--frame-dir", default="cover"); c.add_argument("--out", required=True)
    c.add_argument("--margin", type=int, default=100); c.add_argument("--y0", type=int)
    a = ap.parse_args()
    {"frame": cmd_frame, "render": cmd_render, "crop": cmd_crop}[a.cmd](a)


if __name__ == "__main__":
    main()
