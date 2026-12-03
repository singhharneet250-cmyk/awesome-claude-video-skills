#!/usr/bin/env python3
"""
Background Drama (owner, 2026-12-03: "make background more dramatic and intense", then "use medium settings for
background"): the room behind the speaker goes deeper and richer while the person keeps the studio grade. The real
background stays: it is graded, never removed or replaced (SKILL.md decision 2).

  medium  the room 22% darker, contrast x1.15, colour x1.12, a soft falloff to the edges (30%)   (owner's pick)
  strong  38% darker, contrast x1.30, colour x1.22, a little crushed black, falloff 45%
  max     52% darker, contrast x1.45, colour x1.30, deeper black, falloff 60% (the edges near black)

The falloff is centred on the person (the matte's middle, steadied over about 0.3 s) at 42% of the height. Where the
matte is soft the room's grade wins (alpha cubed, then a 1.2 px blur), so no light ring of the old room shows round
the person and no dark line cuts into them (both were checked on 4x crops of the turban and shoulders).

    python3 person_cutout.py graded.mp4 /tmp/x.mp4 --no-grade --matte-out matte.mp4   # the matte (white = person)
    python3 bg_drama.py graded.mp4 matte.mp4 out.mp4 --level medium
    python3 bg_drama.py graded.mp4 matte.mp4 --preview still.png --at 5               # one frame: before | after

timeline.py does both from "bg_grade": "medium" (the matte is made once and kept in timeline_work/, or given with
"bg_matte"). Run it on the graded take, before b-roll, effects and overlays. The audio is copied unchanged.
Needs numpy, OpenCV and ffmpeg.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

try:
    import cv2
except ImportError:
    sys.exit("bg_drama.py needs OpenCV: pip install opencv-python-headless==4.10.0.84")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import encode  # noqa: E402

LEVELS = {
    "medium": dict(exp=0.78, con=1.15, sat=1.12, gam=1.00, vig=0.30),
    "strong": dict(exp=0.62, con=1.30, sat=1.22, gam=1.08, vig=0.45),
    "max":    dict(exp=0.48, con=1.45, sat=1.30, gam=1.15, vig=0.60),
}
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def probe(path):
    p = encode.probe(str(path))
    return p["w"], p["h"]


def reader(path, W, H, gray=False, start=None, count=None):
    pix, ch = ("gray", 1) if gray else ("rgb24", 3)
    cmd = ["ffmpeg", "-v", "error", *(["-ss", str(start)] if start is not None else []), "-i", str(path),
           *(["-frames:v", str(count)] if count else []), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", pix, "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    size = W * H * ch
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        f = np.frombuffer(b, np.uint8)
        yield f.reshape(H, W) if gray else f.reshape(H, W, 3)
    p.stdout.close(); p.wait()


class Drama:
    def __init__(self, W, H, level):
        self.p, self.W, self.H = LEVELS[level], W, H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.dy2 = ((yy - 0.42 * H) / (0.55 * H)) ** 2
        self.xx = xx
        self.cx = None

    def __call__(self, frame, matte):
        p = self.p
        a = matte.astype(np.float32) / 255
        xs = np.nonzero(a[::8, ::8] > 0.5)[1]
        cx = xs.mean() * 8 if len(xs) else self.W / 2
        self.cx = cx if self.cx is None else self.cx + 0.1 * (cx - self.cx)      # steady: no wobbling falloff
        x = frame.astype(np.float32) / 255
        y = np.clip((x - 0.42) * p["con"] + 0.42, 0, 1)
        if p["gam"] != 1:
            y = y ** p["gam"]
        y *= p["exp"]
        lum = y @ LUMA
        y = np.clip(lum[..., None] + (y - lum[..., None]) * p["sat"], 0, 1)
        r = np.sqrt(((self.xx - self.cx) / (0.62 * self.W)) ** 2 + self.dy2)
        y *= (1 - p["vig"] * np.clip((r - 0.35) / 0.85, 0, 1) ** 1.6)[..., None]
        m = cv2.GaussianBlur(a ** 3, (0, 0), 1.2)[..., None]
        return (np.clip(x * m + y * (1 - m), 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("matte"); ap.add_argument("out", nargs="?")
    ap.add_argument("--level", choices=list(LEVELS), default="medium")
    ap.add_argument("--preview", help="write one frame (before | after) and stop")
    ap.add_argument("--at", type=float, default=0.0)
    a = ap.parse_args()
    if not a.out and not a.preview:
        sys.exit("Give an output video, or --preview frame.png")
    W, H = probe(a.video)
    fx = Drama(W, H, a.level)
    if a.preview:
        f = next(reader(a.video, W, H, start=a.at, count=1))
        m = next(reader(a.matte, W, H, gray=True, start=a.at, count=1))
        cv2.imwrite(a.preview, cv2.cvtColor(np.concatenate([f, fx(f, m)], 1), cv2.COLOR_RGB2BGR))
        print(f"preview → {a.preview} (before | after, {a.level})")
        return
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", str(a.video)], capture_output=True, text=True).stdout.strip() or "30"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(rate),
                            "-i", "-", "-i", str(a.video), "-map", "0:v", "-map", "1:a?", *encode.WORK, "-c:a", "copy",
                            a.out], stdin=subprocess.PIPE)
    n, last = 0, None
    mats = reader(a.matte, W, H, gray=True)
    for f in reader(a.video, W, H):
        m = next(mats, None)
        if m is None:                       # a matte a frame short: hold its last frame
            if last is None:
                sys.exit("bg_drama.py: the matte has no frames")
            m = last
        last = m
        enc.stdin.write(fx(f, m).tobytes())
        n += 1
        if n % 60 == 0:
            print(f"\r{n} frames", end="", flush=True)
    enc.stdin.close(); enc.wait()
    if enc.returncode:
        sys.exit("bg_drama.py: the encode failed")
    print(f"\rwrote {a.out} ({n} frames, {a.level})")


if __name__ == "__main__":
    main()
