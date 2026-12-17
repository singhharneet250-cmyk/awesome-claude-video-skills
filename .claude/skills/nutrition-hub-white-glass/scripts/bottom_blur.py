#!/usr/bin/env python3
"""
Bottom blur band (R6 style): the lower part of the frame melts into a progressive blur and a
soft fade, so captions and cards above it stand out and desk clutter disappears.

    python3 bottom_blur.py in.mp4 out.mp4                       # dark fade (footage, R6 look)
    python3 bottom_blur.py in.mp4 out.mp4 --tone light          # fade to porcelain white (white-stage pieces)
    python3 bottom_blur.py in.mp4 out.mp4 --start 0.64 --full 0.76 --sigma 26 --fade 0.85

Measured on R6 (1080x1920 equivalent): sharp down to about 62% of the height, a soft ramp to
fully blurred by about 70–76%, then darkening toward the bottom edge (about 85% at 100%).
Defaults reproduce that. Run it BEFORE burning captions, so the words stay sharp.

  --start  where the blur begins (share of frame height)          default 0.64
  --full   where the blur reaches full strength                    default 0.76
  --sigma  blur strength at full (gaussian sigma, in px at 1080 wide)   default 26
  --fade   fade opacity at the bottom edge (0 = no fade)           default 0.85
  --tone   dark (fade to #0B1118) or light (fade to #FFFFFF)       default dark
  --plan   only when needed: fade the band in for the windows captions.py --plan-out wrote
  --when   extra windows, e.g. while an animation sits in the bottom band: 3.0-5.5,12-14
  --layer  write only the band as a ProRes 4444 layer with alpha (out.mov), to lay over the same footage in an editor:
           composited over the input it gives exactly the blurred output (premiere.py, 2026-12-14)
Needs ffmpeg, numpy and OpenCV. Audio is copied unchanged. The band is computed in floating point and dithered once
to 8 bits, so the blurred dark gradients stay smooth (no contour rings; 2026-12-12).
"""
import argparse
import os
import subprocess
import sys

import numpy as np


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    try:
        w, h = (int(v) for v in out.split(",")[:2])
        return w, h
    except ValueError:
        sys.exit(f"Could not read the video size of {path}. Is it a video file?")


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        sys.exit(f"Could not read the duration of {path}. Is it a video file?")


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)          # smoothstep: no visible edge where the ramp starts or ends



def envelope(windows):
    """The band's strength over time: 0 outside the windows, a 0.3 s ramp in at each window start and out at its end
    (the same ten 0.03 s steps the old sendcmd schedule used). None = on for the whole video."""
    if windows is None:
        return lambda t: 1.0
    cmds = [(0.0, 0.0)]
    for s0, s1 in sorted(windows):
        cmds += [(s0 + k * 0.03, (k + 1) / 10) for k in range(10)]
        cmds += [(max(s0 + 0.3, s1 - 0.3) + k * 0.03, 1 - (k + 1) / 10) for k in range(10)]
    cmds.sort(key=lambda c: c[0])
    ts = np.array([c[0] for c in cmds]); vs = np.array([c[1] for c in cmds])
    return lambda t: float(vs[max(0, np.searchsorted(ts, t + 1e-6, "right") - 1)])


def band(a, w, h, windows, blur_alpha, fade_alpha, tone, sigma):
    """The band, computed in floating point straight on the Y, Cb and Cr planes and dithered once back to 8 bits
    (2026-12-12). The old ffmpeg graph blurred, converted to RGB, blended and faded in 8 bits, and those round trips
    stepped the smooth dark gradients into visible contour rings (banding) in the blurred hoodie and hands. Blur and
    blends are linear, so doing them in Y'CbCr matches the RGB result; rows the band doesn't touch pass through exactly."""
    import cv2
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", a.input], capture_output=True, text=True).stdout.strip() or "30/1"
    n, d = (float(v) for v in (rate.split("/") + ["1"])[:2]); fps = n / (d or 1)
    dur = f"{duration(a.input):.3f}"
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import encode
    mx = encode.matrix(a.input)                             # the input's own matrix (untagged = BT.601, the pipeline's)
    ty, tcb, tcr = encode.ycbcr(*tone, mx)                  # the fade tone in that matrix, limited range
    cw, ch = w // 2, h // 2
    yc = (np.arange(ch, dtype=np.float32) + .5) / ch
    planes = []                                             # (rows, cols, blur alpha, fade alpha, sigma, tone, first row)
    for rows, cols, ba, fa, sg, tv in ((h, w, blur_alpha, fade_alpha, sigma, ty),
                                       (ch, cw, np.interp(yc, (np.arange(h) + .5) / h, blur_alpha), np.interp(yc, (np.arange(h) + .5) / h, fade_alpha), sigma / 2, tcb),
                                       (ch, cw, np.interp(yc, (np.arange(h) + .5) / h, blur_alpha), np.interp(yc, (np.arange(h) + .5) / h, fade_alpha), sigma / 2, tcr)):
        live = np.nonzero((ba > 0) | (fa > 0))[0]
        first = int(live[0]) if len(live) else rows
        r0 = max(0, first - int(np.ceil(4 * sg)))           # context above the band for the blur
        planes.append((rows, cols, ba.astype(np.float32)[:, None], fa.astype(np.float32)[:, None], sg, tv, first, r0))
    env = envelope(windows)
    rng = np.random.default_rng(12)
    fsz = w * h * 3 // 2
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", a.input, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                           stdout=subprocess.PIPE)
    layer = getattr(a, "layer", False)
    if layer:      # the band alone: colour L and alpha A per row, so that L over the input = the blurred frame (A = 1-(1-blur)(1-fade))
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "yuva420p", "-s", f"{w}x{h}",
                                "-r", rate, "-i", "-", "-t", dur, "-c:v", "prores_ks", "-profile:v", "4444", "-qscale:v", "4", "-pix_fmt", "yuva444p10le",
                                "-vendor", "apl0", *encode.color_tags(mx), "-an", a.output], stdin=subprocess.PIPE)
        blank = np.concatenate([np.full(w * h, 16, np.uint8), np.full(cw * ch * 2, 128, np.uint8), np.zeros(w * h, np.uint8)])
    else:
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
                                "-r", rate, "-i", "-", "-i", a.input, "-map", "0:v", "-map", "1:a?", "-t", dur,
                                "-c:v", "libx264", "-crf", str(a.crf), "-preset", "veryfast" if os.environ.get("NH_PREVIEW") == "1" else "fast",
                                "-pix_fmt", "yuv420p", *encode.color_tags(mx), "-c:a", "copy", "-movflags", "+faststart", a.output],
                               stdin=subprocess.PIPE)
    k = 0
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        e = env(k / fps); k += 1
        if e <= 0:
            enc.stdin.write(blank.tobytes() if layer else buf); continue
        fr = np.frombuffer(buf, np.uint8).copy()
        if layer:
            fr = np.concatenate([fr, np.zeros(w * h, np.uint8)])
        off = 0
        for rows, cols, ba, fa, sg, tv, first, r0 in planes:
            pl = fr[off:off + rows * cols].reshape(rows, cols); off += rows * cols
            if first >= rows:
                continue
            x = pl[r0:].astype(np.float32)
            xb = cv2.GaussianBlur(x, (0, 0), sg, borderType=cv2.BORDER_REFLECT)
            al, fl = ba[r0:] * e, fa[r0:] * e
            if layer:
                A = 1 - (1 - al) * (1 - fl)
                y = ((xb * al * (1 - fl) + tv * fl) / np.maximum(A, 1e-6))[first - r0:]
                pl[:first] = 128 if rows != h else 16
                if rows == h:                                   # the alpha plane, full size, after the three colour planes
                    fr[off - rows * cols + w * h * 3 // 2:][:w * h].reshape(h, w)[first:] = \
                        np.clip(np.round(A[first - r0:] * 255), 0, 255).astype(np.uint8)
            else:
                y = x + (xb - x) * al
                y = y + (tv - y) * fl
                y = y[first - r0:]
            noise = rng.random(y.shape, dtype=np.float32) - rng.random(y.shape, dtype=np.float32)   # TPDF dither, 1 LSB
            pl[first:] = np.clip(np.floor(y + noise + 0.5), 0, 255).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); dec.stdout.close()
    if enc.wait() != 0 or dec.wait() not in (0, None):
        sys.exit("ffmpeg failed; see the message above.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--start", type=float, default=0.64)
    ap.add_argument("--full", type=float, default=0.76)
    ap.add_argument("--sigma", type=float, default=26.0)
    ap.add_argument("--fade", type=float, default=0.85)
    ap.add_argument("--fade-start", type=float, default=0.72, help="where the fade begins (default 0.72)")
    ap.add_argument("--tone", choices=["dark", "light"], default="dark")
    ap.add_argument("--auto", action="store_true",
                    help="start the band just under where captions go for the person in this video (scripts/person_track.py); --start/--full are then ignored")
    ap.add_argument("--plan", metavar="PLAN.json",
                    help="blur ONLY when needed: the band fades in for the time windows in this plan (written by captions.py --plan-out)")
    ap.add_argument("--when", metavar="A-B,C-D",
                    help="extra windows in seconds when the band is on, e.g. for animations in the bottom band: 3.0-5.5,12-14")
    ap.add_argument("--crf", type=int, default=4)  # encode.WORK_CRF
    ap.add_argument("--layer", action="store_true", help="write only the band as a ProRes 4444 layer with alpha (output .mov)")
    a = ap.parse_args()
    if not (0 < a.start < a.full <= 1):
        sys.exit("--start must be below --full, both between 0 and 1 (shares of the frame height).")
    if not (0 <= a.fade <= 1):
        sys.exit("--fade must be between 0 and 1.")
    w, h = probe(a.input)
    windows = None                       # None = band on for the whole video
    if a.plan or a.when:
        windows = []
        if a.plan:
            import json
            try:
                plan = json.load(open(a.plan, encoding="utf-8"))
            except (OSError, ValueError) as e:
                sys.exit(f"Could not read the plan {a.plan}: {e}")
            windows += [tuple(wi) for wi in plan.get("windows", [])]
            if plan.get("band_top"):
                a.start = float(plan["band_top"]); a.full = min(a.start + 0.10, 0.98)
                a.fade_start = min(max(a.fade_start, a.start + 0.05), 0.95)
        if a.when:
            try:
                windows += [tuple(float(v) for v in part.split("-")) for part in a.when.split(",") if part.strip()]
            except ValueError:
                sys.exit("--when must look like 3.0-5.5,12-14 (seconds).")
        if not windows:
            print("no window needs the blur band: copying the video unchanged")
            r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", a.input, "-c", "copy", a.output])
            sys.exit(r.returncode)
    if a.auto:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from person_track import track
        r = track(a.input)
        if r["person"]:
            a.start, a.full = r["layout"]["blur_start"], r["layout"]["blur_full"]
            a.fade_start = min(max(a.fade_start, a.start + 0.06), 0.95)
            print(f"auto: person found; band from {a.start:.0%} to {a.full:.0%}")
        else:
            print("auto: no person found, so the band uses the default heights")
    sigma = a.sigma * w / 1080
    y = (np.arange(h, dtype=np.float32) + .5) / h
    blur_alpha = smooth((y - a.start) / (a.full - a.start))
    fade_alpha = a.fade * smooth((y - a.fade_start) / (1 - a.fade_start)) ** 1.2
    tone = (11, 17, 24) if a.tone == "dark" else (255, 255, 255)

    band(a, w, h, windows, blur_alpha, fade_alpha, tone, sigma)
    when = "the whole video" if windows is None else ", ".join(f"{s0:.1f}–{s1:.1f} s" for s0, s1 in sorted(windows))
    print(f"bottom blur → {a.output}  (blur {a.start:.0%}→{a.full:.0%}, sigma {sigma:.0f}px, {a.tone} fade {a.fade:.0%} from {a.fade_start:.0%}; on during {when})")


if __name__ == "__main__":
    main()
