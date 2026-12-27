#!/usr/bin/env python3
"""rvm_matte.py: the cut-out that follows movement (2026-12-22, owner: "Improve background removal skills for better
performance as well as results"). Robust Video Matting, ResNet50 (Lin et al. 2021; GPL-3.0, free for business use, the
model is downloaded from the authors' own GitHub release and never bundled here). It remembers the frames before, so
edges don't shimmer, and it also returns the person's own edge colours, so the old wall leaves no brown rim.

  python3 rvm_matte.py take.mov matte.mp4        # the matte as a grey video (white = person)

Measured on the pre-workout take (1080x1920, 4 cores): 0.2 s a frame; no brown fringe on the hood and turban, which
MODNet + BiRefNet left. For furniture that sticks to the person, use person_cutout.py's --guide instead."""
import hashlib, subprocess, sys, urllib.request
from pathlib import Path
import numpy as np

URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx"
SHA = "25db300fcb6ee27f941a1b52c97856e8d1f13c7f35817f81a612f89af0e8a85c"
CACHE = Path.home() / ".cache" / "nh-models" / "rvm_resnet50_fp32.onnx"


def model():
    if not CACHE.is_file():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE.with_suffix(".part")
        try:
            urllib.request.urlretrieve(URL, tmp)
        except OSError as e:
            sys.exit(f"Could not download the cut-out model from github.com ({e}).")
        tmp.rename(CACHE)
    if hashlib.sha256(CACHE.read_bytes()).hexdigest() != SHA:
        CACHE.unlink()
        sys.exit("The cut-out model's file is not the expected one; it was removed. Run again.")
    return str(CACHE)


class Matte:
    def __init__(self, ratio=0.25, threads=4):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = threads
        self.s = ort.InferenceSession(model(), so, providers=["CPUExecutionProvider"])
        self.ratio = np.float32([ratio]); self.r = None

    def __call__(self, bgr, cut=False):
        """uint8 bgr -> (float bgr with clean edges, alpha), both 0-1; cut=True forgets the shot before."""
        x = bgr[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
        warm = self.r is None or cut
        if warm:
            self.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4
        for _ in range(4 if warm else 1):               # the first frame is looked at a few times: the memory starts full
            fg, a, *self.r = self.s.run(None, {"src": x, **{f"r{i + 1}i": v for i, v in enumerate(self.r)}, "downsample_ratio": self.ratio})
        a, fg = a[0, 0], fg[0].transpose(1, 2, 0)[..., ::-1]
        w = np.clip((a - .9) / .1, 0, 1)[..., None]       # the camera's own pixels inside, the cleaned colour on the edge
        return bgr.astype(np.float32) / 255 * w + fg * (1 - w), a


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__); return
    if len(sys.argv) != 3 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", sys.argv[1]], capture_output=True, text=True).stdout.strip().split(",")
    W, H = int(p[0]), int(p[1]); m = Matte(min(1, 512 / min(W, H) * .53)); n = 0
    i = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    o = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", p[2], "-i", "-",
                          "-c:v", "libx264", "-preset", "fast", "-crf", "8", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
    while len(b := i.stdout.read(W * H * 3)) == W * H * 3:
        o.stdin.write((m(np.frombuffer(b, np.uint8).reshape(H, W, 3))[1] * 255 + .5).astype(np.uint8).tobytes()); n += 1
    o.stdin.close()
    if o.wait() or not n:
        sys.exit("ffmpeg failed")
    print(f"wrote {sys.argv[2]}: {n} frames")


if __name__ == "__main__":
    main()
