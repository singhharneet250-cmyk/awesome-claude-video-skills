#!/usr/bin/env python3
"""Person Colour: colour correction of the speaker only; the background stays as it is (owner, 2026-12-29: "Also colour
correction of the person"). It brings back what a background change washes out: the skin's own warmth, a neutral white collar
and some contrast. It restores the camera's colours; it never lightens the skin or recolours the clothes.

  python3 person_color.py take.mov --matte take-matte.mp4 --out graded.mov [--strength 1] [--ss 9 --t 2]
  python3 person_color.py take.mov --matte take-matte.mp4 --still 2 --out still.png

--strength 1 natural (default), 1.6 rich (the owner's pick for the protein reel, 2026-12-29). --warm shifts the white balance (Lab b*, default 3.5: a bluish collar gets closer to white).
Check: skin hue 45-55 degrees in Lab (red to yellow), collar b* nearer 0, no lighter than the original."""
import argparse, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, cv2


def cube(path, k=1.0, warm=3.5, n=33):
    g = np.linspace(0, 1, n, dtype=np.float32); b, gr, r = np.meshgrid(g, g, g, indexing="ij")
    lab = cv2.cvtColor(np.stack([b, gr, r], -1).reshape(-1, 1, 3), cv2.COLOR_BGR2LAB).reshape(-1, 3)
    L, A, B = lab.T.copy(); C, H = np.hypot(A, B), np.degrees(np.arctan2(B, A))
    mid = np.clip(L / 25, 0, 1) * np.clip((100 - L) / 20, 0, 1)                                  # leave black and white alone
    skin = np.exp(-((H - 55) / 32) ** 2) * np.clip((C - 3) / 6, 0, 1) * np.clip((38 - C) / 12, 0, 1) * mid   # skin hues, not the red clothes
    neutral = np.clip((22 - C) / 14, 0, 1) * mid
    B += k * warm * neutral * (1 - .55 * skin); A += k * 2.6 * skin; A += k * .6 * neutral * (1 - skin)
    A *= 1 + .10 * k * skin; B *= 1 + .10 * k * skin
    L = L - k * 3.0 * np.exp(-((L - 42) / 22) ** 2) + k * 2.0 * np.exp(-((L - 80) / 12) ** 2)    # a soft S: depth in the mids, clean whites
    out = np.clip(cv2.cvtColor(np.stack([L, A, B], -1).astype(np.float32).reshape(-1, 1, 3), cv2.COLOR_LAB2BGR).reshape(-1, 3), 0, 1)
    Path(path).write_text(f"LUT_3D_SIZE {n}\n" + "\n".join(f"{p[2]:.6f} {p[1]:.6f} {p[0]:.6f}" for p in out) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take"); ap.add_argument("--matte", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--strength", type=float, default=1.0); ap.add_argument("--warm", type=float, default=3.5)
    ap.add_argument("--still", type=float); ap.add_argument("--ss", type=float); ap.add_argument("--t", type=float)
    a = ap.parse_args()
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", a.take],
                         capture_output=True, text=True).stdout.strip().strip(",")        # frames are counted, not timed: a joined take's uneven stamps doubled 2 frames
    with tempfile.TemporaryDirectory() as td:
        lut = Path(td) / "p.cube"; cube(lut, a.strength, a.warm)
        at = a.still if a.still is not None else a.ss; cut = (["-ss", f"{max(0, at - .003):.4f}"] if at else []) + (["-t", f"{a.t}"] if a.t else [])
        fc = (f"[0:v]setpts=N/({fps})/TB,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrp10le,split[o][p];[p]lut3d={lut}:interp=tetrahedral[g];[1:v]setpts=N/({fps})/TB,scale=in_range=tv:out_range=pc,format=gray10le,format=gbrp10le[m];"
              "[o][g][m]maskedmerge" + ("[v]" if a.still is not None else ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"))
        enc = ["-frames:v", "1", "-update", "1"] if a.still is not None else ["-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "fast", "-crf", "8", "-g", "30",
               "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", *cut, "-i", a.take, *cut, "-i", a.matte, "-filter_complex", fc, "-map", "[v]", "-r", fps, *enc, a.out])
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
