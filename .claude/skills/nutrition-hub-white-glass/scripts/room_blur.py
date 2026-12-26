#!/usr/bin/env python3
"""
Room Blur (owner, 2026-12-24: "Use blur background for ui cards and b rolls"): while a UI card is up, the real room behind
the speaker goes soft and the speaker stays sharp, so the card reads first. The room is only blurred, never replaced.

    python3 room_blur.py video take.mp4 out.mp4 --matte matte.mp4 --when 3.2-6.5,10-13.4 [--sigma 20]
    python3 room_blur.py still take.mp4 room.jpg --at 4.2 [--matte matte.mp4]      # the empty blurred room for a b-roll page

The matte is a grey video, white = person (rvm_matte.py or person_cutout.py). The room is blurred without the person's own
pixels, so no halo of skin or clothes glows round them; for the still their place is filled from the room around them.
timeline.py runs both ("room_blur" in edit.json). Needs numpy, OpenCV and ffmpeg.
"""
import argparse, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import encode  # noqa: E402
from bg_drama import probe, reader  # noqa: E402

FADE = 0.35      # s: the room softens just before the card lands and sharpens as it leaves
Q = 4            # the blur is worked out at a quarter size: the same look, much faster


def grain(shape, seed=0, levels=1.6):
    """A hair of grain, under 2 of 255 levels: a soft blurred wall saved in 8 bits shows contour lines without it (2026-12-26)."""
    r = np.random.default_rng(seed)
    return ((r.random(shape[:2] + (1,), np.float32) + r.random(shape[:2] + (1,), np.float32) - 1) * levels / 255).astype(np.float32)


def soft_room(f, a, sigma):
    """The room alone, blurred: each pixel is the mean of the room around it, the person left out. f 0-1 rgb, a 0-1."""
    h, w = a.shape
    s = cv2.resize(f, (w // Q, h // Q), interpolation=cv2.INTER_AREA)
    k = 1 - cv2.dilate(cv2.resize(a, (w // Q, h // Q), interpolation=cv2.INTER_AREA), np.ones((5, 5), np.uint8))
    k = np.clip(k, 0, 1) ** 2
    out, need = np.zeros_like(s), np.ones(k.shape, np.float32)
    for m in (1, 3, 8, 20):                              # wider and wider, until the person's place is filled too
        sg = sigma / Q * m; r = max(1, int(sg / 6)); size = (max(4, k.shape[1] // r), max(4, k.shape[0] // r))
        n = cv2.GaussianBlur(cv2.resize(s * k[..., None], size, interpolation=cv2.INTER_AREA), (0, 0), sg / r)
        d = cv2.GaussianBlur(cv2.resize(k, size, interpolation=cv2.INTER_AREA), (0, 0), sg / r)
        n, d = (cv2.resize(v, (k.shape[1], k.shape[0]), interpolation=cv2.INTER_CUBIC) for v in (n, d))
        t = need * np.clip(d / 0.35, 0, 1) if m < 20 else need
        out += (n / np.maximum(d, 1e-3)[..., None]) * t[..., None]; need = need - t
    return cv2.resize(np.clip(out, 0, 1), (w, h), interpolation=cv2.INTER_CUBIC)


def tone(r, how):
    """The room set for the words on it, whatever the take: "dark" for white words (its brightest parts come down to where
    white reads at about 9:1 and the light red at about 3:1), "light" for ink words (its darkest parts come up until ink reads at 4.5:1 or more)."""
    y = r @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    if how == "dark":
        return r * min(0.9, 0.28 / max(0.05, float(np.percentile(y, 97)))) * np.array([0.97, 1.0, 1.04], np.float32)
    lo = float(np.percentile(y, 3)); v = float(np.clip((0.66 - lo) / max(0.05, 0.98 - lo), 0.12, 0.9))
    return r * (1 - v) + 0.98 * v


def amount(t, spans):
    ease = lambda x: x * x * (3 - 2 * x)
    return max((ease(float(np.clip(min((t - a) / FADE + 1, (b - t) / FADE), 0, 1))) for a, b in spans), default=0.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["video", "still"]); ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--matte"); ap.add_argument("--when", default=""); ap.add_argument("--at", type=float, default=0.0)
    ap.add_argument("--sigma", type=float, default=20.0, help="blur on a 1080-wide frame (default 20)")
    ap.add_argument("--tone", choices=["dark", "light"], help="still: set the room for white words (dark) or ink words (light)")
    a = ap.parse_args()
    if a.what == "still":
        W, H = 1080, 1920
        f = next(reader(a.video, W, H, start=a.at, count=1)).astype(np.float32) / 255
        m = next(reader(a.matte, W, H, gray=True, start=a.at, count=1), None) if a.matte else None
        al = np.zeros((H, W), np.float32) if m is None else m.astype(np.float32) / 255
        r = cv2.GaussianBlur(soft_room(f, al, 1.3 * a.sigma), (0, 0), 0.5 * a.sigma)
        r = tone(r, a.tone) if a.tone else r
        r = np.clip(r + grain(r.shape), 0, 1)
        cv2.imwrite(a.out, (r[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 98])
        return
    if not a.matte:
        sys.exit("room_blur.py video needs --matte (the person stays sharp).")
    spans = [tuple(map(float, w.split("-"))) for w in a.when.split(",") if w]
    W, H = probe(a.video); sigma = a.sigma * W / 1080
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-i", a.video, "-map", "0:v", "-map", "1:a?", *encode.WORK, "-c:a", "copy", a.out], stdin=subprocess.PIPE)
    mats, last, n = reader(a.matte, W, H, gray=True), None, 0
    for f in reader(a.video, W, H):
        m = next(mats, None); last = last if m is None else m       # a matte a frame short: hold its last frame
        if last is None:
            sys.exit("room_blur.py: the matte has no frames")
        k = amount(n / 30, spans); n += 1
        if k > 0.004:
            x, al = f.astype(np.float32) / 255, last.astype(np.float32) / 255
            keep = cv2.GaussianBlur(al, (0, 0), 0.8)[..., None]
            y = x * keep + soft_room(x, al, max(1.5, sigma * k)) * (1 - keep)
            y = x + (y + grain(x.shape, n) * (1 - keep) - x) * min(1.0, k * 4)
            f = (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
    if enc.wait():
        sys.exit("room_blur.py: the encode failed")
    print(f"wrote {a.out} ({n} frames, blurred {a.when})")


if __name__ == "__main__":
    main()
