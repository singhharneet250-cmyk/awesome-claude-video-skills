#!/usr/bin/env python3
"""bg_glass.py: real ribbed-glass rooms with living light (2026-12-28; owner: "Make the glass more realistic").

  python3 bg_glass.py daylight --out room.mp4 --t 6 [--push .05]     (a clip on its own: b-roll, a card's room, a transition)
  python3 bg_glass.py shelf --still room.png --at 2
  behind the speaker:  bg_camera.py take.mov --bg glass:daylight (or glass:glow, glass:wave, glass:spikes) ... --look none

The glass is ray traced: a 3D ribbed pane with a real scene behind it (glass_scene.py, Blender), rendered once for each light.
Light adds up, so mixing those plates moves the light behind the glass like daylight passing, with no new 3D render.
  daylight   pale glass, a low red and amber band, a dark floor: calm, behind a speaker (words above the head go ink)
  shelf      plain tubs on a shelf at night, no labels: busier, for hooks, b-roll and products
Dark rooms whose light takes its colour from the clothes (2026-12-29; owner: "according to the clothing colour", "background glass reflection"):
  glow       black glass, one light rising from below
  spikes     black glass, light broken into points by fine wavy ribs
  wave       black glass, two slanted lights, one cream
  glass:glow:contrast (default) = the colour opposite the turban, so the head stands out; glass:glow:match = the turban's own colour;
  glass:glow:#1E78FF[:#0A3FC0] = a colour by hand. On its own: bg_glass.py wave --colour "#00A0A0"
Live light (2026-12-29; owner: "more attention grabbing and live"), dark rooms: bg_camera.py --live 1 [--live-colour #8A3CFF] [--hits 5.4,45.9] = a beam
crosses the ribs, the colour travels to a second one, and the light swells on the big words; the picture stays sharp and never flashes.
Three rooms from the owner's glass references (2027-01-02; their light is white, coloured here; --colour sets the key light, twice for the other):
  reed       fine uneven reeds smear a warm room into streaks: a window top left, two rows of lamps (copper by default)
  hammered   black hammered glass, soft grey light from the top left
  fade       wide round flutes, white above fading to black below, the light line curving on the right
New plates: scripts/bpy.sh glass_scene.py SCENE-LIGHT.exr 48 100 LIGHT SCENE for each light, then bg_glass.py pack EXR_DIR PLATES_DIR.
The plates live in the private reels repo, Backgrounds/Real-Glass/ (--plates FOLDER for another place)."""
import argparse, json, os, subprocess, sys
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")          # pack reads the EXR plates
from pathlib import Path
import cv2
import numpy as np

PLATES = Path(os.environ.get("NH_GLASS_PLATES", "/home/user/nutrition-hub-reels/Backgrounds/Real-Glass"))          # NH_GLASS_PLATES: another folder
# up: how far the plate moves up behind a speaker, so the colour band sits at the shoulders; key: the speaker's exposure, left-to-right light
SCENES = {"daylight": dict(up=300, gain=1.04, key=(.90, .24)), "shelf": dict(up=150, gain=1.2, key=(.72, .30)),
          "glow": dict(up=330, gain=1.0, key=(.90, .08), rim=.34), "spikes": dict(up=170, gain=1.0, key=(.88, -.12), rim=.34), "wave": dict(up=0, gain=1.0, key=(.90, -.10), rim=.34),
          "reed": dict(up=0, gain=1.0, key=(.86, .16), rim=.20, curve=1.25), "hammered": dict(up=0, gain=.8, key=(.88, .10), rim=.30, curve=2.0),
          "fade": dict(up=0, gain=1.35, key=(.92, .14), rim=.12, curve=1.6)}          # gain and curve matched to the owner's pictures (Lab L 1 %, 50 %, 99 %; 2027-01-02)
TINT = {"reed": {"window": "#F3F5F7", "lamps": "#E8914A", "lamps2": "#E8914A", "glow": "#B4512C"},          # measured on the owner's references (2027-01-02)
        "hammered": {"main": "#E2E2E2", "main2": "#E2E2E2", "accent": "#E2E2E2"}, "fade": {"main": "#F4F4F4", "main2": "#F4F4F4"}}
DARK = ("glow", "spikes", "wave")
SKIN = "#B07850"          # a brown face under the key light
SHADE = {"wave": .36}          # the light falls off behind the big words over the head: red and orange need a darker wall (2026-12-29: 1.6:1 before)
CONTRAST = ((20, "#00A3A3"), (50, "#1E78FF"), (75, "#3D5BFF"), (170, "#E0862E"), (265, "#E58A32"), (320, "#22A06B"), (361, "#00A3A3"))          # the turban's hue up to here -> the light


def tone(a):          # linear light to picture values, highlights rolled off
    a = a * (1 + a / 9) / (1 + a * .75) * 1.25
    return np.clip(a, 0, 1) ** (1 / 2.2)


def hexrgb(h):
    h = h.lstrip("#")
    if len(h) != 6 or any(x not in "0123456789abcdefABCDEF" for x in h):
        sys.exit(f"a colour is written #RRGGBB, or match or contrast, not {h!r}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clothes(F, M):
    """(turban, garment) as #RRGGBB from one frame (BGR 0-1) and its matte: the top and the bottom of the person"""
    ys = np.where((M > .9).sum(1) > 40)[0]
    if not len(ys):
        return "#808080", "#808080"
    a, b = ys[0], ys[-1]; hx = lambda c: "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in c[::-1])
    part = lambda y0, y1: np.median(F[y0:y1][M[y0:y1] > .95].reshape(-1, 3), 0)
    return hx(part(a + 20, a + max(60, int(.12 * (b - a))))), hx(part(a + int(.62 * (b - a)), b))


def light_colours(turban, garment, mode="contrast"):
    """the two lights behind dark glass for these clothes. A grey or black turban counts as no colour: the garment's is used, else blue"""
    import colorsys
    pick = next((c for c in (turban, garment) if colorsys.rgb_to_hsv(*[v / 255 for v in hexrgb(c)])[1] > .35), None)
    if not pick:
        return "#1E78FF", "#D8C8A0"
    h, sat, v = colorsys.rgb_to_hsv(*[x / 255 for x in hexrgb(pick)]); lab = lambda c: cv2.cvtColor(np.float32([[hexrgb(c)]]) / 255, cv2.COLOR_RGB2LAB)[0, 0]
    if mode == "match":
        return "#%02X%02X%02X" % tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h, max(.72, min(.95, sat * 1.05)), max(.82, v))), "#E6D3B8"
    c = next(c for top, c in CONTRAST if h * 360 < top)
    if np.linalg.norm(lab(c) - lab(SKIN)) < 60:          # the opposite of a blue, teal or green turban is amber, and amber sits on the face's own colour (2026-12-29)
        far = [(np.linalg.norm(lab(x) - lab(pick)), x) for x in ("#00A3A3", "#1E78FF", "#7A4DFF")]
        turn = lambda x: abs((colorsys.rgb_to_hsv(*[q / 255 for q in hexrgb(x)])[0] - h + .5) % 1 - .5) * 360
        c = next((x for d, x in far if d > 50 and turn(x) > 38), max(far)[1])          # the first cool light that stands clear of the turban
    return c, "#D8C8A0"


class Glass:
    def __init__(self, scene="daylight", size=(1080, 1920), behind=True, move=1.0, plates=PLATES, blur=None, colours=None, side=None, live=0.0, hits=(), third=None):
        blur = blur or (.6 if scene in DARK or scene in TINT else 2.6)          # the dark rooms stay sharp (owner, 2026-12-29: "Don't blur the background")
        if scene not in SCENES:
            sys.exit(f"glass scene: one of {', '.join(SCENES)}")
        plates = Path(plates); info = plates / "plates.json"
        if not info.exists():
            sys.exit(f"no glass plates in {plates}: attach the private reels repo, or make them with glass_scene.py")
        self.W, self.H = size; self.move = move; self.scene = scene; self.k = SCENES[scene]; self.p = {}
        up = self.k["up"] if behind else 0
        own = "left" if self.k["key"][1] >= 0 else "right"; flip = side in ("left", "right") and side != own          # the room's light from the same side as the light on the speaker (light_read.py)
        if flip:
            self.k = {**self.k, "key": (self.k["key"][0], -self.k["key"][1])}
        r = 5; v, u = np.mgrid[-r:r + 1, -r:r + 1]; disc = np.clip((blur if behind else .6) + .5 - np.hypot(u, v), 0, 1).astype(np.float32)
        for name, top in json.loads(info.read_text())[scene].items():
            a = cv2.imread(str(plates / f"{scene}-{name}.png")); a = (a.astype(np.float32) / 255) ** 2.2 * top
            a = a[:, ::-1].copy() if flip else a
            s = self.W / a.shape[1] * 1.06
            a = cv2.warpAffine(a, np.float32([[s, 0, -.03 * self.W], [0, s, -up]]), size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            self.p[name] = np.maximum(cv2.filter2D(a, -1, disc / disc.sum(), borderType=cv2.BORDER_REFLECT), 0) * (self.k["gain"] if behind or scene in TINT else 1)          # the reference rooms: matched levels on their own too
        if scene in DARK:          # the plates are white light: give each its colour
            c = [np.float32([(x / 255) ** 2.2 for x in hexrgb(h)[::-1]]) for h in (colours or ("#1E78FF", "#D8C8A0"))]; k = {"glow": (1.25, .5), "spikes": (1.3, .2), "wave": (1.1, .9)}[scene]
            if scene == "glow":
                c[1] = c[0] * .6          # one colour only
            self.p = {n: p * (c[n == "accent"] * k[n == "accent"]) for n, p in self.p.items()}
        if scene in TINT:          # white-light plates: the reference's colours, or --colour for the key light (lamps / main) and a second for the other
            tint = dict(TINT[scene]); groups = (("lamps", "lamps2"), ("glow",)) if scene == "reed" else (("main", "main2"), ("accent",))
            for i, names in enumerate(groups):
                if colours and len(colours) > i and colours[i]:
                    tint.update({n: colours[i] for n in names})
            neutral = np.float32([1, .955, 1])          # the rendered glass greens white light a little (Lab a -3.3 on fade): taken out, decision 38
            self.p = {n: p * neutral * np.float32([(x / 255) ** 2.2 for x in hexrgb(tint.get(n, "#FFFFFF"))[::-1]]) for n, p in self.p.items()}
        self.live = live if scene in DARK else 0; self.hits = sorted(hits); self.third = None          # owner, 2026-12-29: "more attention grabbing and live"
        if self.live and third:
            c3 = np.float32([(x / 255) ** 2.2 for x in hexrgb(third)[::-1]]); self.third = c3 * (c[0].sum() / max(c3.sum(), 1e-3)) ** .6 / np.maximum(c[0], .02)
        self.dir = 1 if (side or own) == "left" else -1
        self.dark = scene in DARK; self.rim = self.k.get("rim", .10)
        self.grain = np.random.default_rng(1).normal(0, .008, (self.H, self.W, 1)).astype(np.float32)          # still grain: no bands, small files
        yy, self.x = np.mgrid[0:self.H, 0:self.W].astype(np.float32); self.x = self.x[..., None] / self.W * 2 - 1

    def weights(self, t):
        """each light's strength at t: the window slides across, the lamp breathes, a cloud passes now and then"""
        q = self.move; s = .5 + .5 * np.sin(.62 * t - .9); s = .5 + (s - .5) * min(1, .55 * q); sky = 1 + .05 * q * np.sin(.47 * t + .6)
        if self.scene == "reed":          # the lamps drift, the copper row breathes
            return {"window": .32 * sky, "lamps": (1 - s) * 1.1, "lamps2": s * 1.1, "glow": 1 + .15 * q * np.sin(.7 * t + 1), "front": .6}
        if self.dark or self.scene in TINT:
            return {"main": (1 - s) * sky, "main2": s * sky, "accent": 1 + .18 * q * np.sin(.7 * t + 1), "front": .5}
        return {"window": (1 - s) * sky * 1.25, "window2": s * sky * .9, "lamp": 1 + .16 * q * np.sin(.9 * t + 1.2), "low": 1 + .12 * q * np.sin(.7 * t),
                "strip": 1 + .10 * q * np.sin(.55 * t + 2), "front": 1 + .35 * q * np.sin(.62 * t - .9)}

    def pulse(self, t):
        """a big word lands: the light swells in 3 frames and settles over 0.8 s"""
        return max([min((t - h) / .1, 1) * np.exp(-max(0, t - h - .1) / .28) for h in self.hits if 0 <= t - h < 1.6] or [0.0])

    def hush(self, t):
        """above --live 1: the room holds its breath, 0.45 s of dimming before a big word, so the burst on it reads (dramatic; owner, 2026-12-29)"""
        k = min(1, max(0, self.live - 1) * 2)
        return 1 - .5 * k * max([np.sin(min(1, (t - h + .45) / .37) * np.pi / 2) ** 2 * min(1, (h - t) / .08) for h in self.hits if h > .5 and 0 < h - t < .45] or [0.0])

    def alive(self, o, t):
        """the light itself moves: a beam crosses the ribs every 4.5 s, each rib showing it the wrong way round as a real lens does,
        a second one drifts back, the colour travels to the third one, and every hit makes it swell"""
        if not hasattr(self, "ribx"):
            pitch = 39.0; x = np.arange(self.W, dtype=np.float32); mid = (np.floor(x / pitch) + .5) * pitch
            self.ribx = (mid - 2.4 * (x - mid)) / self.W          # inside a rib the picture is flipped and wider
        x = self.ribx if self.dir > 0 else 1 - self.ribx; L, pu, w = min(self.live, 1.2), self.pulse(t), self.live; yy = np.arange(self.H, dtype=np.float32)[:, None] / self.H
        a = (t / (4.5 / max(1, w ** .8))) % 1 * 1.9 - .45; b = 1.35 - ((t + 1.7) / 7) % 1 * 1.7
        beam = 1.5 * np.exp(-((x + .22 * (yy - .5) - a) / .12) ** 2) + .7 * np.exp(-((x - .3 * (yy - .5) - b) / .2) ** 2)
        o = o * ((1 + L * (.18 + beam) + 1.1 * w * pu) * self.hush(t))[..., None]
        if self.third is not None:
            m = np.clip(.5 + .62 * np.sin(5.2 * x - 1.15 * t + 1.2 * yy) + (.35 + .5 * max(0, w - 1)) * pu, 0, 1)[..., None]; o = o * (1 + (self.third - 1) * m)
        return o

    def room(self, t, s=1.0, dx=0.0, anchor=(540, 800)):
        w = self.weights(t); o = sum(p * np.float32(w[n]) for n, p in self.p.items() if not (self.live and n == "accent"))
        if self.live:
            o = self.alive(o, t) + self.p["accent"] * np.float32(w["accent"]) if "accent" in self.p else self.alive(o, t)
        if s != 1 or dx:
            cx, cy = anchor; o = cv2.warpAffine(o, np.float32([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy]]), (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if self.scene in SHADE:
            k = np.clip((np.arange(self.H, dtype=np.float32) / self.H - .33) / .24, 0, 1); o = o * (SHADE[self.scene] + (1 - SHADE[self.scene]) * k * k * (3 - 2 * k))[:, None, None]
        if self.scene in TINT:          # the reference rooms keep a real black (about Lab L 3, the owner's pictures: 2), never crushed to 0 (decision 38)
            return np.clip(.03 + .97 * np.clip(tone(o), 0, 1) ** self.k.get("curve", 1) + self.grain, 0, 1)
        return np.clip(tone(o) + self.grain, 0, 1)

    def speaker(self, F, t):
        """the same window on the speaker: from the left, a little cool; its strength follows the room"""
        e, side = self.k["key"]
        if self.dark or self.scene in TINT:          # a dark room (or one of the reference rooms): a little less light, a touch more on the side the glow comes from
            return np.clip(np.clip(F, 0, 1) ** 2.2 * e * (1 - side * self.x), 0, 1) ** (1 / 2.2)
        w = self.weights(t); left = w["window"] / (w["window"] + w["window2"])
        f = np.clip(F, 0, 1) ** 2.2 * e * (1 + side * (.7 + .6 * left) * np.clip(.1 - self.x, -1, 1))
        return np.clip(f * (1 + (np.float32([1.05, 1, .965]) - 1) * np.clip(.5 - self.x, 0, 1) * .8), 0, 1) ** (1 / 2.2)

    def front(self, out, t, al=None):
        return out


def pack(src, dst):
    """glass_scene.py's EXR plates (SCENE-LIGHT.exr) -> 8-bit PNG plates + plates.json, which keeps each plate's brightest value so light adds up right"""
    src, dst = Path(src), Path(dst); dst.mkdir(parents=True, exist_ok=True); info = dst / "plates.json"; meta = json.loads(info.read_text()) if info.exists() else {}
    files = sorted(src.glob("*.exr"))
    for f in files:
        scene, name = f.stem.split("-", 1); a = cv2.imread(str(f), cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32)
        top = float(max(np.percentile(a, 99.95), 1e-4)); meta.setdefault(scene, {})[name] = round(top, 5)
        cv2.imwrite(str(dst / f"{scene}-{name}.png"), (np.clip(a / top, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8))
    info.write_text(json.dumps(meta, indent=1)); print("packed", len(files), "plates into", dst)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "pack":
        return pack(*sys.argv[2:4])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", choices=SCENES); ap.add_argument("--plates", default=PLATES); ap.add_argument("--move", type=float, default=1.6, help="how far the light travels (behind a speaker it is 1)")
    ap.add_argument("--colour", action="append", help="dark scenes: the light as #RRGGBB; twice for the second light")
    ap.add_argument("--push", type=float, default=.05, help="how much the camera moves in over the clip"); ap.add_argument("--out"); ap.add_argument("--t", type=float, default=6)
    ap.add_argument("--still"); ap.add_argument("--at", type=float, default=2); a = ap.parse_args(); g = Glass(a.scene, behind=False, move=a.move, plates=a.plates, colours=((a.colour + ["#D8C8A0"])[:2] if a.colour and a.scene in DARK else a.colour))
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
