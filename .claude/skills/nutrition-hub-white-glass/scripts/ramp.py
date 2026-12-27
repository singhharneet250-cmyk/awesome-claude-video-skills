#!/usr/bin/env python3
"""Speed ramp for b-roll (R43, 2026-12-27: "speed ramps with a reason"): the clip rushes to the moment that matters, slows on
it, then leaves. The speed changes smoothly and fast parts get real motion blur (source frames averaged, 180 degree shutter).

    python3 ramp.py scoop.mov out.mp4 --hit 1.8                    # 3x up to 1.8 s, 0.5x on the hit, 1.5x out
    python3 ramp.py scoop.mov out.mp4 --points 0:1,1:4,1.6:0.5,2.4:1     # your own curve: source second : speed

Only for b-roll without speech: the clip's sound is dropped, so a talking take must never go through it. Slow parts need
a high frame rate: 0.5x is clean from 60 fps; from 30 fps it would stutter, so the tool stops at the source's own limit.
Use it with a reason (a scoop landing, a lid opening), once or twice a reel, with a whoosh into the hit (sfx "whoosh").
"""
import argparse
import json
import subprocess
import sys

import numpy as np


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,avg_frame_rate,color_transfer:stream_side_data=rotation:format=duration", "-of", "json", p], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"cannot read {p}: {r.stderr.strip()[:200]}")
    d = json.loads(r.stdout); s = d["streams"][0]; n, q = s["avg_frame_rate"].split("/"); W, H = s["width"], s["height"]
    if s.get("color_transfer") in ("arib-std-b67", "smpte2084"):
        sys.exit("this clip is HDR: convert it to normal colour (BT.709) first, or the ramp comes out grey")
    if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in s.get("side_data_list", [])):
        W, H = H, W
    return W, H, float(n) / float(q), float(d["format"]["duration"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip"); ap.add_argument("out"); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--hit", type=float); g.add_argument("--points"); ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args(); W, H, fps, dur = probe(a.clip)
    if dur > 20:
        sys.exit(f"{dur:.0f} s is long for a ramp: cut the clip to the moment first (20 s or less)")
    if a.points:
        try:
            pts = [tuple(float(v) for v in p.split(":")) for p in a.points.split(",")]; assert all(len(p) == 2 for p in pts)
        except (ValueError, AssertionError):
            sys.exit("--points is source second:speed, as in 0:1,1:4,1.6:0.5")
    else:
        h = a.hit
        if not .3 <= h <= dur - .3:
            sys.exit(f"--hit must be between 0.3 and {dur - .3:.1f} s")
        pts = [(0, 1.5), (h * .35, 3), (max(h - .25, h * .6), 3), (h, .5), (min(h + .35, dur), .5), (min(h + .7, dur), 1.5)]
    pts = sorted(pts); lim = a.fps / fps
    if any(v <= 0 or v > 8 for _, v in pts):
        sys.exit("a speed is over 0 and up to 8")
    if min(v for _, v in pts) < lim - .01:
        print(f"note: the source is {fps:.0f} fps, so the slowest clean speed is {lim:.2f}x (asked {min(v for _, v in pts)}x)")
        pts = [(t, max(v, lim)) for t, v in pts]
    ts = np.linspace(0, dur, max(int(dur * 240), 2)); x = np.interp(ts, [p[0] for p in pts], [p[1] for p in pts])
    k = np.hanning(49); k /= k.sum(); x = np.convolve(np.pad(x, 24, mode="edge"), k, "valid")      # the corners rounded: about 0.1 s of ease
    clock = np.concatenate([[0], np.cumsum((1 / x[1:] + 1 / x[:-1]) / 2 * np.diff(ts))])
    n = int(clock[-1] * a.fps); src = np.interp(np.arange(n) / a.fps, clock, ts); sp = np.interp(src, ts, x)
    rd = subprocess.Popen(["ffmpeg", "-v", "quiet", "-i", a.clip, "-an", "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-", "-vf",
                           "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "fast", "-crf", "6", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                           "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
    buf, last = {}, -1
    def get(i):
        nonlocal last
        while last < i:
            raw = rd.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                break
            last += 1; buf[last] = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        return buf[min(max(i, min(buf)), last)]
    for t, v in zip(src, sp):
        i0 = min(int(round(t * fps)), int(dur * fps) - 1); m = max(1, int(round(v / a.fps * fps * .5)))                     # half a frame of shutter, in source frames
        for j in [j for j in buf if j < i0 - 1]:
            if len(buf) > 1:
                del buf[j]
        f = get(i0) if m == 1 else np.mean([get(i0 + q).astype(np.float32) for q in range(m)], 0)
        wr.stdin.write(np.clip(f + (.5 if m > 1 else 0), 0, 255).astype(np.uint8).tobytes())
    wr.stdin.close(); rd.stdout.close(); rd.terminate()
    if wr.wait():
        sys.exit("ffmpeg could not write the clip")
    hit = f", the hit lands at {np.interp(a.hit, ts, clock):.2f} s (put the whoosh there)" if a.hit else ""
    print(f"wrote {a.out}: {dur:.2f} s became {n / a.fps:.2f} s, {x.min():.2f}x to {x.max():.2f}x{hit}")


if __name__ == "__main__":
    main()
