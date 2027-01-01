#!/usr/bin/env python3
"""Headroom (2027-01-01): room above the head for a Step Ladder or a card, without a cut-out or a patched wall.

The whole picture slides down and only the clean wall above the head is stretched to fill the top, so nothing behind the
speaker is invented. It eases in and out; outside the window the frames are untouched. Good on a plain, blurred or
vertically ribbed wall; not on one with shelves, pictures or writing above the head (they would look stretched).

    python3 headroom.py take.mp4 out.mp4 --at 12.0-30.5 --down 240 --wall 430   # px on a 1920-high frame
    python3 headroom.py frame.png out.png --down 240 --wall 430                 # one still

--wall = the lowest line that is still clean wall: a little above the top of the head. --down = how far to slide.
"""
import argparse, subprocess, sys
import cv2, numpy as np

def warp(f, d, wall):
    h, w = f.shape[:2]
    if d < 0.01: return f
    y = np.arange(h, dtype=np.float32); src = np.where(y < wall + d, y * wall / (wall + d), y - d).astype(np.float32)
    return cv2.remap(f, np.broadcast_to(np.arange(w, dtype=np.float32), (h, w)).copy(), np.repeat(src[:, None], w, 1), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--at", metavar="START-END")
    ap.add_argument("--down", type=float, default=240); ap.add_argument("--wall", type=float, default=430); ap.add_argument("--ease", type=float, default=0.45)
    a = ap.parse_args()
    if not (0 < a.down <= 500 and a.wall >= 100): ap.error("--down is 1-500 px and --wall at least 100 px")
    if a.src.lower().endswith((".png", ".jpg", ".jpeg")):
        f = cv2.imread(a.src)
        if f is None: ap.error(f"cannot read {a.src}")
        k = f.shape[0] / 1920; cv2.imwrite(a.out, warp(f, a.down * k, a.wall * k)); return
    try: s, e = map(float, a.at.split("-")); assert e - s > 2 * a.ease
    except Exception: ap.error(f"a video needs --at START-END, at least {2 * a.ease:.1f} s long")
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip().split(",")
    if len(p) < 3: ap.error(f"cannot read {a.src}")
    w, h = int(p[0]), int(p[1]); n, q = p[2].split("/"); fps = int(n) / int(q); k = h / 1920
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-map", "0:v:0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-fps_mode", "passthrough", "-"], stdout=subprocess.PIPE)
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", p[2], "-i", "-", "-i", a.src, "-map", "0:v", "-map", "1:a?", "-c:a", "copy",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "4", "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
    ease = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1.0, max(0.0, x)))
    i = 0
    while True:
        b = r.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        t = i / fps; u = min(ease((t - s) / a.ease), ease((e - t) / a.ease))
        o.stdin.write(warp(np.frombuffer(b, np.uint8).reshape(h, w, 3), a.down * k * u, a.wall * k).tobytes()); i += 1
    o.stdin.close(); r.wait()
    if o.wait() or r.returncode: sys.exit("headroom.py: ffmpeg failed")
    print(f"{a.out}: {i} frames, the picture slides {a.down:.0f} px down from {s} to {e} s")
if __name__ == "__main__": main()
