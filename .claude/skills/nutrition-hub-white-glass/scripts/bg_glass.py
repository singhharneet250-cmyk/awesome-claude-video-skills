#!/usr/bin/env python3
"""bg_glass.py: real ribbed-glass rooms with living light (2026-12-28; owner: "Make the glass more realistic").

  python3 bg_glass.py daylight --out room.mp4 --t 6 [--push .05]     (a clip on its own: b-roll, a card's room, a transition)
  python3 bg_glass.py shelf --still room.png --at 2
  behind the speaker:  bg_camera.py take.mov --bg glass:daylight ... --look none

The glass is ray traced: a 3D ribbed pane with a real scene behind it (glass_scene.py, Blender), rendered once for each light.
Light adds up, so mixing those plates moves the light behind the glass like daylight passing, with no new 3D render.
  daylight   pale glass, a low red and amber band, a dark floor: calm, behind a speaker (words above the head go ink)
  shelf      plain tubs on a shelf at night, no labels: busier, for hooks, b-roll and products
The plates live in the private reels repo, Backgrounds/Real-Glass/ (--plates FOLDER for another place)."""
import argparse, json, subprocess, sys
from pathlib import Path
import cv2
import numpy as np

PLATES = Path("/home/user/nutrition-hub-reels/Backgrounds/Real-Glass")
# up: how far the plate moves up behind a speaker, so the colour band sits at the shoulders; key: the speaker's exposure, left-to-right light
SCENES = {"daylight": dict(up=300, gain=1.04, key=(.90, .24)), "shelf": dict(up=150, gain=1.2, key=(.72, .30))}


def tone(a):          # linear light to picture values, highlights rolled off
    a = a * (1 + a / 9) / (1 + a * .75) * 1.25
    return np.clip(a, 0, 1) ** (1 / 2.2)


class Glass:
    def __init__(self, scene="daylight", size=(1080, 1920), behind=True, move=1.0, plates=PLATES, blur=2.6):
        if scene not in SCENES:
            sys.exit(f"glass scene: one of {', '.join(SCENES)}")
        plates = Path(plates); info = plates / "plates.json"
        if not info.exists():
            sys.exit(f"no glass plates in {plates}: attach the private reels repo, or make them with glass_scene.py")
        self.W, self.H = size; self.move = move; self.k = SCENES[scene]; self.p = {}
        up = self.k["up"] if behind else 0
        r = 5; v, u = np.mgrid[-r:r + 1, -r:r + 1]; disc = np.clip((blur if behind else .6) + .5 - np.hypot(u, v), 0, 1).astype(np.float32)
        for name, top in json.loads(info.read_text())[scene].items():
            a = cv2.imread(str(plates / f"{scene}-{name}.png")); a = (a.astype(np.float32) / 255) ** 2.2 * top
            s = self.W / a.shape[1] * 1.06
            a = cv2.warpAffine(a, np.float32([[s, 0, -.03 * self.W], [0, s, -up]]), size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            self.p[name] = np.maximum(cv2.filter2D(a, -1, disc / disc.sum(), borderType=cv2.BORDER_REFLECT), 0) * (self.k["gain"] if behind else 1)
        self.grain = np.random.default_rng(1).normal(0, .008, (self.H, self.W, 1)).astype(np.float32)          # still grain: no bands, small files
        yy, self.x = np.mgrid[0:self.H, 0:self.W].astype(np.float32); self.x = self.x[..., None] / self.W * 2 - 1

    def weights(self, t):
        """each light's strength at t: the window slides across, the lamp breathes, a cloud passes now and then"""
        q = self.move; s = .5 + .5 * np.sin(.62 * t - .9); s = .5 + (s - .5) * min(1, .55 * q); sky = 1 + .05 * q * np.sin(.47 * t + .6)
        return {"window": (1 - s) * sky * 1.25, "window2": s * sky * .9, "lamp": 1 + .16 * q * np.sin(.9 * t + 1.2), "low": 1 + .12 * q * np.sin(.7 * t),
                "strip": 1 + .10 * q * np.sin(.55 * t + 2), "front": 1 + .35 * q * np.sin(.62 * t - .9)}

    def room(self, t, s=1.0, dx=0.0, anchor=(540, 800)):
        w = self.weights(t); o = sum(p * np.float32(w[n]) for n, p in self.p.items())
        if s != 1 or dx:
            cx, cy = anchor; o = cv2.warpAffine(o, np.float32([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy]]), (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return np.clip(tone(o) + self.grain, 0, 1)

    def speaker(self, F, t):
        """the same window on the speaker: from the left, a little cool; its strength follows the room"""
        w = self.weights(t); left = w["window"] / (w["window"] + w["window2"]); e, side = self.k["key"]
        f = np.clip(F, 0, 1) ** 2.2 * e * (1 + side * (.7 + .6 * left) * np.clip(.1 - self.x, -1, 1))
        return np.clip(f * (1 + (np.float32([1.05, 1, .965]) - 1) * np.clip(.5 - self.x, 0, 1) * .8), 0, 1) ** (1 / 2.2)

    def front(self, out, t, al=None):
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", choices=SCENES); ap.add_argument("--plates", default=PLATES); ap.add_argument("--move", type=float, default=1.6, help="how far the light travels (behind a speaker it is 1)")
    ap.add_argument("--push", type=float, default=.05, help="how much the camera moves in over the clip"); ap.add_argument("--out"); ap.add_argument("--t", type=float, default=6)
    ap.add_argument("--still"); ap.add_argument("--at", type=float, default=2); a = ap.parse_args(); g = Glass(a.scene, behind=False, move=a.move, plates=a.plates)
    if a.still:
        cv2.imwrite(a.still, (g.room(a.at) * 255 + .5).astype(np.uint8)); print("wrote", a.still)
    if a.out:
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264",
                              "-preset", "fast", "-crf", "14", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
        n = round(a.t * 30)
        for i in range(n):
            p.stdin.write((g.room(i / 30, 1 + a.push * i / n) * 255 + .5).astype(np.uint8).tobytes())
        p.stdin.close()
        if p.wait():
            sys.exit("ffmpeg failed")
        print("wrote", a.out)


if __name__ == "__main__":
    main()
