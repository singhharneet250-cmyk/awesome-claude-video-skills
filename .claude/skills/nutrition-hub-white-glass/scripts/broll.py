#!/usr/bin/env python3
"""
B-roll cutaways over a talking head (A-roll). The voice keeps running; only the picture cuts
away to the b-roll and back (SKILL.md section 4 F, reference/footage-editing.md §2b).

    # at set times: START-END=FILE, optionally @IN (where to start inside the b-roll file)
    python3 broll.py graded.mp4 out.mp4 --at 3.2-5.0=broll/shelf-pan-01.mp4 --at 9-11.4=broll/scoop-01.mp4@2.5

    # when a word is spoken: the b-roll starts on that word (word timings from Whisper etc.)
    python3 broll.py graded.mp4 out.mp4 --words words.json --map label=broll/label-closeup-01.mp4 --map scoop=broll/scoop-01.mp4

    # a spec file: [{"start", "end", "file", "in", "speed", "x", "y", "grade", "transition",
    #              "layout": "split", "share", "face", "seam", "nat", "j", "l", "flick",
    #              "need": a shot to ask the owner for, skipped until uploaded (decision 23)}, ...]
    python3 broll.py graded.mp4 out.mp4 --spec broll.json

Options:
  --transition cut|white|soft|focus|flashin|leak|stripes
                                cut (default); white = 0.4 s dip to porcelain white into the b-roll
                                and back (R5); soft = 0.25 s dissolve; focus = R26 Focus Pull.
                                R26 options, only on the owner's pick (§5 bans flashes and light leaks by
                                default): flashin = the new shot opens over-exposed and settles in 0.24 s;
                                leak = a soft colour flare sweeps across the cut (0.5 s; "leak_color":
                                red | sky | ice). A spec entry can set its own.
                                R27 option (owner's pick per video, decision 24): stripes = Stripe Wipe,
                                diagonal Logo Red and porcelain stripes sweep in, scroll over the cut and
                                part again (0.68 s; "stripe_color": red | ink).
  --room take|ink               Glass UI room (2026-12-13, owner: "use glass ui like background for papercut
                                animations and transitions as well as b rolls"; timeline.py sets it under
                                "style": "glass-ui"): a cut-out still sits on the speaker's room at the cut,
                                blurred and dimmed (take; ink = the dark ink studio), on a clear glass card;
                                the white dip becomes a room dip (the picture melts into the blurred room and
                                back); the Stripe Wipe's porcelain bands turn clear over a blurred copy; split
                                and stack seams are clear glass (white 45 %). "room": "stage" on an entry keeps
                                the porcelain and ice mist for that cut.
  --len 2.2                     keyword mode: shot length in seconds (cut back at the nearest pause)
  --lead 0.1                    keyword mode: start this long before the word
  --hold-start 1.5              keep the face on screen for the hook (no b-roll before this)
  --plan-out plan.json          write the final placements; --dry-run prints them without rendering

Each b-roll is filled to the A-roll's frame (scale and centre-crop; "x"/"y" 0-1 move the crop),
conformed to its frame rate, given the same soft studio grade as the footage, and converted into the A-roll's
colour matrix (BT.601 for an untagged take, BT.709 for a tagged one; 2026-12-13). Stills
(.png .jpg .webp) get a slow 4% push-in; a cut-out PNG with transparency sits on an ice-mist
stage instead of being cropped. Stills are NOT graded, so label colours stay accurate; set
"grade": false for label close-up videos too. "speed": 0.5 plays a 60 fps clip in slow motion.
HDR phone clips (HLG/PQ) are tone-mapped to SDR.

Split Stack (R25, 2026-12-10): a spec entry with "layout": "split" shows the example on top and the
speaker below instead of cutting away, so the face stays on screen while the example plays.
"share": 0.5 is the example's part of the height (0.35-0.65), "face": 0.33 is the eye line of the speaker in
the A-roll (0-1 of the height; the lower panel is cropped from the A-roll around it,
the same size, never zoomed), and "seam": 4 draws a porcelain-white seam that many px tall (0 = none).
A split may run up to 8 s, may sit in the hook, and doesn't count as a cutaway for the face-gap and
share rules. It always cuts in and out (no dip). Put captions and bare words on the seam or in the
lower panel beside the head, never over the example.

Flicks (R25's 1-frame shots; owner, 2026-12-10 "add these skills"): "flick": true lets a shot run from one frame to
1 s, close to other shots, for a quick montage. At most 3 flicks start in any 1 s (the photosensitivity limit of
3 flashes a second, WCAG 2.3.1); one more is refused. Flicks always cut, and sfx.py --broll gives each a shutter click.

Rules it enforces (SKILL.md §4 F): shots 1-4 s, at least 1 s of face between shots, no b-roll
in the hook, b-roll at most about 45% of the runtime (warning). Audio is copied unchanged.
Needs ffmpeg with zscale (for HDR clips only).
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

GRADE = "eq=brightness=0.02:contrast=0.96:saturation=0.92,colorbalance=rh=-0.01:bh=0.015"
LOWKEY = ("curves=master='0/0 0.10/0.04 0.30/0.22 0.60/0.62 0.85/0.90 1/1',eq=saturation=0.82,"   # R26 low-key (timeline.py)
          "colorbalance=rm=0.012:bm=-0.010:rh=-0.006:bh=0.008")
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
CSPACE = {"bt601": "bt470bg", "bt709": "bt709"}
ACC = "flags=bicubic+accurate_rnd+full_chroma_int"


def to_matrix(a, b):
    """Y'CbCr from matrix a to matrix b, primaries and transfer kept (2026-12-13), or '' when they match. A b-roll
    ends in the A-roll's matrix: an untagged A-roll is BT.601, a tagged phone clip BT.709, so pasting a clip's bytes
    as they are shifts its colours (Logo Red 211 -> 193)."""
    return "" if a == b else (f"colorspace=space={CSPACE[b]}:ispace={CSPACE[a]}:primaries=bt709:iprimaries=bt709:"
                              f"trc=bt709:itrc=bt709:range=tv:irange=tv:format=yuv420p:dither=fsb")
ICE_MIST = "0xEAF0F6"
MIN_SHOT, MAX_SHOT, MIN_GAP = 1.0, 4.0, 1.0
WHITE_DIP, SOFT_DIP = 0.4, 0.25
PUSH = 0.04          # stills: 4% slow push over the shot (not a zoom punch, §5)
MAX_SHARE = 0.45
SPLIT_MAX = 8.0      # a split keeps the face on screen, so it may hold longer
PORCELAIN = "0xFBFBFA"
FOCUS_PULL = 0.5     # R26 Focus Pull: the frame defocuses into the cut and sharpens out of it, over this many seconds
FLASH_IN = 0.24      # R26 Flash In (measured: the new shot opens over-exposed and settles in 4-6 frames at 25 fps)
LEAK = 0.5           # R26 Light Leak (measured 26.44 s: a blue flare crosses the cut in about 0.5 s)
LEAK_COLORS = {"red": (252, 96, 64), "sky": (90, 180, 231), "ice": (214, 232, 246)}   # brand: Logo Red highlight, Sky Type, ice
STRIPES = 0.68       # R27 Stripe Wipe (measured: the stripes cover, scroll and part in about 0.7 s): full cover 0.28-0.40 s
STRIPE_SETS = {"red": ((252, 43, 22), (148, 1, 2)), "ink": ((58, 72, 90), (24, 31, 41))}   # top-to-bottom ramps; porcelain between
# Glass UI room (owner, 2026-12-13: "after this also use glass ui like background for papercut animations and transitions
# as well as b rolls"): with --room, whatever was porcelain or ice mist in a cut becomes the speaker's own room, blurred and
# dimmed as timeline.py's beat room, with clear glass on it. A spec entry with "room": "stage" keeps the porcelain.
ROOM_VF = "scale=iw/4:ih/4,gblur=sigma=14,scale=iw*4:ih*4:flags=bicubic,eq=brightness=-0.10:saturation=0.85"
ROOM_DIP_VF = "gblur=sigma=30,eq=brightness=-0.10:saturation=0.85"   # the room dip: the picture melts into the room
ROOM_SEAM = "white@0.45"                                            # a clear glass seam in place of the porcelain one
STRIPE_GLASS = (0.86, 0.22)       # glass Stripe Wipe: the red bands' and the clear bands' opacity over a blurred copy
ROOM = None                       # "take" | "ink", set by --room


def is_split(c):
    return c.get("layout") == "split"


def is_flick(c):
    return bool(c.get("flick"))


def is_stack(c):
    """R26 Triple Stack: 2-3 clips one above the other for the shot's length (an event montage)."""
    return c.get("layout") == "stack"


def split_geom(c, W, H):
    """Heights of the example panel and the speaker panel, and the crop top inside the A-roll."""
    share = min(0.65, max(0.35, float(c.get("share", 0.5))))
    top = round(H * share / 2) * 2
    low = H - top
    face = min(0.9, max(0.1, float(c.get("face", 0.33))))
    y0 = round(min(H - low, max(0, face * H - 0.30 * low)))   # the face sits about 30% down the lower panel
    return top, low, y0


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path, need_video=True):
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,width,height,r_frame_rate,color_transfer,color_space,pix_fmt:format=duration",
             "-of", "json", str(path)])
    try:
        info = json.loads(r.stdout)
    except json.JSONDecodeError:
        sys.exit(f"Could not read {path}. Is it a video or image file?")
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    if v is None and need_video:
        sys.exit(f"{path} has no picture.")
    num, _, den = (v.get("r_frame_rate") or "30/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    dur = info.get("format", {}).get("duration")
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": fps, "rate": v.get("r_frame_rate") or "30/1",
            "dur": float(dur) if dur not in (None, "N/A") else None,
            "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"),
            "matrix": "bt709" if v.get("color_space") == "bt709" else "bt601",   # untagged = BT.601, as ffmpeg reads it
            "alpha": Path(path).suffix.lower() in IMAGE_EXT and has_alpha(path),
            "audio": any(s.get("codec_type") == "audio" for s in streams)}


def has_alpha(path):
    """True for a cut-out still: some pixels are see-through."""
    from PIL import Image
    with Image.open(path) as im:
        if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
            return im.convert("RGBA").getchannel("A").getextrema()[0] < 250
    return False


def parse_at(text):
    m = re.fullmatch(r"\s*([\d.]+)\s*-\s*([\d.]+)\s*=\s*(.+?)(?:@([\d.]+))?\s*", text)
    if not m:
        sys.exit(f"--at {text!r}: write it as START-END=FILE or START-END=FILE@IN, e.g. 3.2-5.0=shelf.mp4@1.5")
    s, e, f, i = m.groups()
    return {"start": float(s), "end": float(e), "file": f, "in": float(i or 0)}


def norm(word):
    w = re.sub(r"[^\w%]+", "", word.lower().replace("’", "'").split("'")[0])
    return w


def keyword_cuts(words, mapping, length, lead):
    """One cut per spoken occurrence of a mapped word, in order; each file is used once."""
    queues = {k: list(v) for k, v in mapping.items()}
    cuts = []
    for n, w in enumerate(words):
        t = norm(w["text"])
        key = next((k for k in queues if queues[k] and (t == k or t in (k + "s", k + "es"))), None)
        if key is None:
            continue
        start = max(0.0, w["start"] - lead)
        # cut back at a pause between words, as close as possible to start + length
        target, best = start + length, None
        for a, b in zip(words[n:], words[n + 1:]):
            gap_mid = (a["end"] + b["start"]) / 2
            if gap_mid - start < MIN_SHOT * 1.5:
                continue
            if gap_mid - start > MAX_SHOT:
                break
            score = abs(gap_mid - target) - 0.6 * min(b["start"] - a["end"], 0.5)   # prefer real pauses
            if best is None or score < best[0]:
                best = (score, gap_mid)
        end = best[1] if best else start + length
        cuts.append({"start": round(start, 3), "end": round(end, 3), "file": queues[key].pop(0), "in": 0.0,
                     "why": f"'{w['text']}' at {w['start']:.2f} s"})
    return cuts


def plan(cuts, dur, hold_start, strict):
    """Apply the timing rules. Explicit cuts that break a hard rule stop the run; keyword cuts are skipped."""
    out, notes = [], []

    def bad(msg):
        if strict:
            sys.exit(msg)
        notes.append("skipped: " + msg)

    for c in sorted(cuts, key=lambda c: c["start"]):
        label = f"{c['start']:.2f}-{c['end']:.2f} {Path(c['file']).name}"
        if c["end"] <= c["start"]:
            bad(f"{label}: the end must come after the start."); continue
        split = is_split(c)
        if c["start"] < hold_start and not split:
            if c["end"] - hold_start >= MIN_SHOT:
                notes.append(f"{label}: moved the start to {hold_start:.2f} s, so the hook shows the face")
                c["start"] = hold_start
            else:
                bad(f"{label}: falls in the hook (first {hold_start:g} s), which keeps the face on screen."); continue
        if c["end"] > dur:
            notes.append(f"{label}: trimmed to the end of the video ({dur:.2f} s)")
            c["end"] = dur
        flick = is_flick(c)
        if flick:
            if c["end"] - c["start"] < 1 / 60:
                bad(f"{label}: a flick needs at least one frame."); continue
            if c["end"] - c["start"] > 1.0:
                notes.append(f"{label}: a flick longer than 1 s; drop \"flick\" and use a normal shot")
            near = [o for o in out if is_flick(o) and c["start"] - 1.0 < o["start"] <= c["start"]]
            if len(near) >= 3:
                bad(f"{label}: a 4th flick within 1 s; at most 3 a second (photosensitivity, WCAG 2.3.1)."); continue
        elif c["end"] - c["start"] < MIN_SHOT:
            bad(f"{label}: shorter than {MIN_SHOT:g} s, too short to read."); continue
        if c["end"] - c["start"] > (SPLIT_MAX if split else MAX_SHOT):
            notes.append(f"{label}: longer than {SPLIT_MAX if split else MAX_SHOT:g} s; split it or go back to the face sooner")
        if out and c["start"] < out[-1]["end"]:
            bad(f"{label}: overlaps the previous b-roll (ends {out[-1]['end']:.2f} s)."); continue
        if out and not split and not is_split(out[-1]) and not flick and not is_flick(out[-1]) and c["start"] < out[-1]["end"] + MIN_GAP:
            bad(f"{label}: starts {c['start'] - out[-1]['end']:.2f} s after the previous b-roll; "
                f"leave at least {MIN_GAP:g} s of face between shots."); continue
        out.append(c)
    share = sum(c["end"] - c["start"] for c in out if not is_split(c)) / dur if dur else 0
    if share > MAX_SHARE:
        notes.append(f"b-roll covers {share:.0%} of the video; keep it under about {MAX_SHARE:.0%} so the speaker still leads")
    return out, notes


def room_on(c):
    return bool(ROOM) and c.get("room") != "stage"


def room_card(aroll, at, W, H, still, path):
    """The Glass UI room under a cut-out still: the A-roll's frame at the cut, blurred and dimmed (the ink studio with
    --room ink), with a clear glass card (white 10 %, a gloss at the top, a 2 px rim, no shadow) sized round the product."""
    from PIL import Image, ImageDraw, ImageFilter
    if ROOM == "ink":
        y = Image.linear_gradient("L").resize((W, H))
        bg = Image.merge("RGB", [y.point(lambda v, a=a, b=b: round(a + (b - a) * v / 255)) for a, b in ((27, 14), (35, 19), (45, 25))])
    else:
        frame = Path(path).with_suffix(".frame.png")
        r = run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{at:.3f}", "-i", str(aroll), "-frames:v", "1",
                 "-vf", f"scale={W}:{H},{ROOM_VF}", str(frame)])
        if r.returncode:
            sys.exit("ffmpeg failed while taking the room frame:\n" + r.stderr[-800:])
        bg = Image.open(frame).convert("RGB")
    with Image.open(still) as im:
        sc = min(W * 0.78 / im.width, H * 0.62 / im.height)
        pw, ph = im.width * sc, im.height * sc
    pad = W * 0.07
    cw, ch = min(W - 96, pw + 2 * pad), min(H * 0.74, ph + 2 * pad)
    S = 2                                                   # drawn at 2x for smooth corners
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    x0, y0 = (W - cw) / 2 * S, (H - ch) / 2 * S
    box, rad = [x0, y0, x0 + cw * S, y0 + ch * S], 46 * S
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, rad, fill=(255, 255, 255, 26))
    gloss = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gloss)
    for i in range(int(ch * S * 0.42)):                      # the top gloss, white 18 % fading out
        gd.line([(x0, y0 + i), (x0 + cw * S, y0 + i)], fill=(255, 255, 255, round(46 * (1 - i / (ch * S * 0.42)) ** 2)))
    m = Image.new("L", lay.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, rad, fill=255)
    lay.alpha_composite(Image.composite(gloss, Image.new("RGBA", lay.size, (0, 0, 0, 0)), m))
    d.rounded_rectangle(box, rad, outline=(255, 255, 255, 110), width=2 * S)
    d.arc([box[0] + 2 * S, box[1] + 2 * S, box[0] + 2 * rad, box[1] + 2 * rad], 185, 265, fill=(255, 255, 255, 190), width=2 * S)
    d.line([(box[0] + rad, box[1] + 2 * S), (box[2] - rad, box[1] + 2 * S)], fill=(255, 255, 255, 180), width=2 * S)
    lay = lay.resize((W, H), Image.LANCZOS)
    under = bg.filter(ImageFilter.GaussianBlur(10))          # the card frosts the room a little more under it
    bg.paste(under, (0, 0), m.resize((W, H), Image.LANCZOS))
    bg = bg.convert("RGBA")
    bg.alpha_composite(lay)
    bg.convert("RGB").save(path)
    return path


def broll_chain(k, c, src, W, H, fps, transition, src_fps, dst="bt601", bg=None):
    """Filter chain for input k: fill W x H, conform, grade, shift to its start time, in the A-roll's matrix dst.
    bg: the input holding the Glass UI room card for a cut-out still (--room), in place of the ice-mist stage."""
    d = c["end"] - c["start"]
    speed = float(c.get("speed", 1.0))
    x, y = float(c.get("x", 0.5)), float(c.get("y", 0.5))
    still = Path(c["file"]).suffix.lower() in IMAGE_EXT
    grade = c.get("grade", not still)
    f = []
    cur = "bt601" if still else src.get("matrix", "bt601")   # a still turns into Y'CbCr by ffmpeg's default, BT.601
    if src["hdr"] and not still:
        f.append(TONEMAP + ",format=yuv420p")                # zscale writes BT.709 Y'CbCr
        cur = "bt709"
    if still:
        if src["alpha"]:   # cut-out: contain it on an ice-mist stage (the Glass UI room with --room) instead of cropping it
            stage = (f"[{bg}:v]scale={W}:{H},fps={fps},setsar=1[s{k}];" if bg is not None
                     else f"color=c={ICE_MIST}:s={W}x{H}:r={fps}:d={d + 1}[s{k}];")
            f.append(f"scale={round(W * 0.78)}:{round(H * 0.62)}:force_original_aspect_ratio=decrease:flags=lanczos,format=rgba[p{k}];"
                     + stage + f"[s{k}][p{k}]overlay=(main_w-overlay_w)/2:(main_h-overlay_h)/2:shortest=1")
        else:
            f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{x}:(ih-{H})*{y}")
        # slow push-in with sub-pixel sampling (zoompan rounds to whole pixels and judders)
        z = f"(2*(1+{PUSH}*on/{max(2, round(d * src_fps))}))"
        f.append(f"perspective=x0='W/2-W/{z}':y0='H/2-H/{z}':x1='W/2+W/{z}':y1='H/2-H/{z}':"
                 f"x2='W/2-W/{z}':y2='H/2+H/{z}':x3='W/2+W/{z}':y3='H/2+H/{z}':interpolation=cubic:eval=frame")
    else:
        f.append(f"setpts=(PTS-STARTPTS)/{speed}")
        f.append(f"fps={fps}")
        f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{x}:(ih-{H})*{y}")
    graded = grade and not (still and grade in ("lowkey", "glow", "glow-clean"))
    if graded:                               # the grades go through RGB and come back BT.601, so they start in BT.601
        f.append(to_matrix(cur, "bt601"))
        cur = "bt601"
    if grade == "lowkey" and not still:     # a still keeps its label colours even in a low-key reel
        f.append(LOWKEY)
    elif grade in ("glow", "glow-clean") and not still:     # the take's Soft Glow (timeline.py glow_vf), labels per input
        from timeline import glow_vf
        f.append(glow_vf(grade, c.get("glow", 0.45), tag=f"g{k}"))
    elif grade and grade not in ("lowkey", "glow", "glow-clean"):
        f.append(GRADE)
    f.append(to_matrix(cur, dst))
    f = [x for x in f if x]
    f.append(f"setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS")
    if transition == "soft":
        x_ = min(SOFT_DIP, d / 4)
        f.append(f"format=yuva420p,fade=t=in:st=0:d={x_}:alpha=1,fade=t=out:st={d - x_:.3f}:d={x_}:alpha=1")
    else:
        f.append("format=yuv420p")
    f.append(f"setpts=PTS+{c['start']:.3f}/TB")
    return f"[{k}:v]" + ",".join(f) + f"[b{k}]"


def stripe_clip(W, H, fps, col, path, glass=False):
    """Stripe Wipe (R27): diagonal stripes, one band in the colour ramp and one porcelain, sweep in from the top left
    (0.16 s per point, staggered 0.12 s across the frame), cover the whole frame from 0.28 to 0.40 s while they scroll,
    then part the same way. Anti-aliased edges; written once as an RGBA clip (qtrle) for every cut in that colour.
    glass (--room): the porcelain bands become clear white and both bands see-through (STRIPE_GLASS); build() lays a
    blurred copy of the cut under them, so they read as glass."""
    import numpy as np
    (r1, g1, b1), (r2, g2, b2) = STRIPE_SETS[col]
    P = max(24.0, round(W * 0.085))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    u, fy = x + y, (y / H)[..., None]
    lag = 0.12 * u / (W + H)
    red = np.array([r1, g1, b1], np.float32) + np.array([r2 - r1, g2 - g1, b2 - b1], np.float32) * fy
    por = np.array([251, 251, 250], np.float32) + np.array([-19, -13, -6], np.float32) * fy
    ease = lambda v: 1 - (1 - np.clip(v, 0, 1)) ** 2
    n = int(np.ceil(STRIPES * fps)) + 1
    cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", f"{fps:.5f}",
           "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        T = i / fps
        w = P * (ease((T - lag) / 0.16) - ease((T - 0.40 - lag) / 0.16))
        m = np.mod(u + W * 0.9 * T, 2 * P)
        a = np.mod(m + P, 2 * P) - P                      # position from the start of the coloured band, -P..P
        b = m - P                                         # position from the start of the porcelain band
        on = np.clip(w, 0, 1)
        cr = np.clip(np.minimum(a, w - a) / 1.4142 + 0.5, 0, 1) * on
        cp = np.clip(np.minimum(b, w - b) / 1.4142 + 0.5, 0, 1) * on
        if glass:
            cr, cp = cr * STRIPE_GLASS[0], cp * STRIPE_GLASS[1]
        al = np.clip(cr + cp, 0, 1)
        rgb = (cr[..., None] * red + cp[..., None] * (255.0 if glass else por)) / np.maximum(al, 1e-4)[..., None]
        frame = np.dstack([np.clip(rgb, 0, 255), al[..., None] * 255]).astype(np.uint8)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait():
        sys.exit("ffmpeg failed while drawing the Stripe Wipe")


def build(aroll, out, cuts, default_transition, crf):
    A = probe(aroll)
    W, H, fps = A["w"] - A["w"] % 2, A["h"] - A["h"] % 2, A["rate"]   # exact rate, e.g. 30000/1001
    inputs = ["-i", str(aroll)]
    graph = [f"[0:v]fps={fps},format=yuv420p,setsar=1[v0]"]
    last, dips, pulls, flashes, leaks, stripes = "v0", [], [], [], [], []
    n_in = 0
    tmpd = tempfile.TemporaryDirectory(prefix="broll_")
    tmp = tmpd.name

    def add_input(c, f):
        nonlocal n_in
        d = c["end"] - c["start"]
        if Path(f).suffix.lower() in IMAGE_EXT:
            inputs.extend(["-loop", "1", "-framerate", str(fps), "-t", f"{d + 0.5:.3f}", "-i", f])
        else:
            inputs.extend(["-ss", f"{c.get('in', 0):.3f}", "-t", f"{d * float(c.get('speed', 1.0)) + 0.5:.3f}", "-i", f])
        n_in += 1
        return n_in

    for k, c in enumerate(cuts, start=1):
        src = c["_probe"]
        t = "cut" if is_flick(c) else c.get("transition", default_transition)
        on = f"enable='between(t,{c['start']:.3f},{c['end'] - 0.001:.3f})'"
        if is_stack(c):   # Triple Stack (R26): 2-3 panels, porcelain seams between them
            files, seam = c["files"], int(c.get("seam", 4))
            hs = [round(H / len(files) / 2) * 2 for _ in files]
            hs[-1] = H - sum(hs[:-1])
            names = []
            for j, (f, h) in enumerate(zip(files, hs)):
                i = add_input(c, f)
                sub = dict(c, file=f, x=c.get("x", 0.5), y=c.get("y", 0.5))
                graph.append(broll_chain(i, sub, c["_probes"][j], W, h, fps, "cut", A["fps"], A["matrix"]).replace(f"[b{i}]", f"[p{k}_{j}]"))
                names.append(f"[p{k}_{j}]")
            boxes = "".join(f",drawbox=x=0:y={sum(hs[:j + 1]) - seam // 2}:w={W}:h={seam}:color={ROOM_SEAM if room_on(c) else PORCELAIN}:t=fill"
                            for j in range(len(files) - 1)) if seam > 0 else ""
            graph.append("".join(names) + f"vstack=inputs={len(files)}{boxes}[b{k}]")
            graph.append(f"[{last}][b{k}]overlay=0:0:eof_action=pass:{on}[v{k}]")
            last = f"v{k}"
            if t == "white":
                dips += [(c["start"], room_on(c)), (c["end"], room_on(c))]
            elif t == "focus":
                pulls += [c["start"], c["end"]]
            elif t == "flashin":
                flashes += [c["start"], c["end"]]
            elif t == "leak":
                leaks += [(c["start"], c.get("leak_color", "red")), (c["end"], c.get("leak_color", "red"))]
            elif t == "stripes":
                stripes += [(c["start"], c.get("stripe_color", "red"), room_on(c)), (c["end"], c.get("stripe_color", "red"), room_on(c))]
            continue
        i = add_input(c, c["file"])
        if is_split(c):   # Split Stack: the example on top, the speaker (cropped around the face) below
            top, low, y0 = split_geom(c, W, H)
            graph.append(broll_chain(i, c, src, W, top, fps, "cut", A["fps"], A["matrix"]).replace(f"[b{i}]", f"[b{k}]"))
            graph.append(f"[{last}]split[sa{k}][sb{k}];[sb{k}]crop={W}:{low}:0:{y0}[sl{k}];"
                         f"[sa{k}][sl{k}]overlay=0:{top}:{on}[sm{k}];"
                         f"[sm{k}][b{k}]overlay=0:0:eof_action=pass:{on}[sn{k}]")
            seam = int(c.get("seam", 4))
            graph.append(f"[sn{k}]drawbox=x=0:y={top - seam // 2}:w={W}:h={seam}:color={ROOM_SEAM if room_on(c) else PORCELAIN}:t=fill:{on}[v{k}]"
                         if seam > 0 else f"[sn{k}]null[v{k}]")
        else:
            bg = None
            if room_on(c) and src["alpha"] and Path(c["file"]).suffix.lower() in IMAGE_EXT:
                card = room_card(aroll, c["start"], W, H, c["file"], str(Path(tmp) / f"room_{k}.png"))
                inputs.extend(["-loop", "1", "-framerate", str(fps), "-t", f"{c['end'] - c['start'] + 0.5:.3f}", "-i", card])
                n_in += 1
                bg = n_in
            graph.append(broll_chain(i, c, src, W, H, fps, "cut" if t in ("focus", "flashin", "leak", "stripes") else t, A["fps"], A["matrix"], bg).replace(f"[b{i}]", f"[b{k}]"))
            graph.append(f"[{last}][b{k}]overlay=0:0:eof_action=pass:{on}[v{k}]")
        last = f"v{k}"
        if t == "white" and not is_split(c):
            dips += [(c["start"], room_on(c)), (c["end"], room_on(c))]
        elif t == "focus":
            pulls += [c["start"], c["end"]]
        elif t == "flashin":
            flashes += [c["start"], c["end"]]
        elif t == "leak":
            leaks += [(c["start"], c.get("leak_color", "red")), (c["end"], c.get("leak_color", "red"))]
        elif t == "stripes":
            stripes += [(c["start"], c.get("stripe_color", "red"), room_on(c)), (c["end"], c.get("stripe_color", "red"), room_on(c))]
    flashes = [x for i, x in enumerate(sorted(flashes)) if i == 0 or x - sorted(flashes)[i - 1] >= 0.34]   # WCAG 2.3.1: under 3 a second
    for j, at in enumerate(flashes):   # Flash In (R26): the incoming picture opens over-exposed and settles
        graph.append(f"[{last}]split[xa{j}][xb{j}];[xb{j}]trim=start={at:.3f}:end={at + FLASH_IN:.3f},setpts=PTS-STARTPTS,"
                     f"eq=brightness=0.42:contrast=0.62:saturation=0.55,format=yuva420p,fade=t=out:st=0:d={FLASH_IN}:alpha=1,"
                     f"setpts=PTS+{at:.3f}/TB[xf{j}]")
        graph.append(f"[xa{j}][xf{j}]overlay=0:0:eof_action=pass:enable='between(t,{at:.3f},{at + FLASH_IN:.3f})'[xo{j}]")
        last = f"xo{j}"
    for j, (at, col) in enumerate(leaks):   # Light Leak (R26): a soft flare sweeps left to right across the cut, screened on
        r, g, b = LEAK_COLORS.get(col, LEAK_COLORS["red"])
        s0, lw, lh = max(0.0, at - LEAK / 2), W // 4, H // 4
        env = f"sin(PI*T/{LEAK})"
        blob = f"exp(-(pow(X-W*(-0.35+1.7*T/{LEAK}),2)/(2*pow(0.42*W,2))+pow(Y-0.38*H,2)/(2*pow(0.55*H,2))))"
        core = f"exp(-(pow(X-W*(-0.35+1.7*T/{LEAK}),2)/(2*pow(0.13*W,2))+pow(Y-0.36*H,2)/(2*pow(0.26*H,2))))"
        graph.append(f"color=c=black:s={lw}x{lh}:r={fps}:d={LEAK},format=rgb24,"
                     f"geq=r='min(255,{env}*({r}*{blob}+185*{core}))':g='min(255,{env}*({g}*{blob}+185*{core}))':"
                     f"b='min(255,{env}*({b}*{blob}+185*{core}))',scale={W}:{H}:flags=bicubic,format=gbrp,setpts=PTS+{s0:.3f}/TB[lk{j}]")
        graph.append(f"[{last}]split[la{j}][lb{j}];[lb{j}]trim=start={s0:.3f}:end={s0 + LEAK:.3f},setpts=PTS-STARTPTS,"
                     f"scale=in_color_matrix={A['matrix']}:in_range=tv:{ACC},format=gbrp,"
                     f"setpts=PTS+{s0:.3f}/TB[lc{j}];[lc{j}][lk{j}]blend=all_mode=screen,"
                     f"scale=out_color_matrix={A['matrix']}:out_range=tv:{ACC},format=yuv420p[ld{j}];"
                     f"[la{j}][ld{j}]overlay=0:0:eof_action=pass:enable='between(t,{s0:.3f},{s0 + LEAK:.3f})'[lo{j}]")
        last = f"lo{j}"
    made = {}
    for j, (at, col, glass) in enumerate(stripes):   # Stripe Wipe (R27): drawn once per colour, laid over each cut
        col = col if col in STRIPE_SETS else "red"
        key = col + ("-glass" if glass else "")
        if key not in made:
            made[key] = str(Path(tmp) / f"stripes_{key}.mov")
            stripe_clip(W, H, A["fps"], col, made[key], glass)
        s0 = max(0.0, at - STRIPES / 2)
        inputs.extend(["-i", made[key]])
        n_in += 1
        en = f"enable='between(t,{s0:.3f},{s0 + STRIPES:.3f})'"
        graph.append(f"[{n_in}:v]scale=out_color_matrix={A['matrix']}:out_range=tv:{ACC},format=yuva420p,setpts=PTS+{s0:.3f}/TB"
                     + (f",split[sw{j}][sm{j}]" if glass else f"[sw{j}]"))
        if glass:   # glass bands: a blurred, dimmed copy of the cut under every band (coverage = the band alpha, scaled up)
            graph.append(f"[sm{j}]alphaextract,lut=c0='min(255,val*{1 / STRIPE_GLASS[1]:.2f})'[sk{j}];"
                         f"[{last}]split[sa{j}][sb{j}];[sb{j}]trim=start={s0:.3f}:end={s0 + STRIPES:.3f},setpts=PTS-STARTPTS,"
                         f"{ROOM_DIP_VF},setpts=PTS+{s0:.3f}/TB[sc{j}];[sc{j}][sk{j}]alphamerge[sg{j}];"
                         f"[sa{j}][sg{j}]overlay=0:0:eof_action=pass:{en}[sq{j}]")
            last = f"sq{j}"
        graph.append(f"[{last}][sw{j}]overlay=0:0:eof_action=pass:{en}[so{j}]")
        last = f"so{j}"
    for j, at in enumerate(pulls):   # Focus Pull (R26): a blurred copy of the cut fades in and out, peaking on the cut
        h = FOCUS_PULL / 2
        s = max(0.0, at - h)
        graph.append(f"[{last}]split[fa{j}][fb{j}];[fb{j}]trim=start={s:.3f}:end={at + h:.3f},setpts=PTS-STARTPTS,"
                     f"gblur=sigma=26,format=yuva420p,fade=t=in:st=0:d={h}:alpha=1,fade=t=out:st={h}:d={h}:alpha=1,"
                     f"setpts=PTS+{s:.3f}/TB[fp{j}]")
        graph.append(f"[fa{j}][fp{j}]overlay=0:0:eof_action=pass:enable='between(t,{s:.3f},{at + h:.3f})'[fo{j}]")
        last = f"fo{j}"
    for j, (at, room) in enumerate(dips):   # dip to porcelain white (to the blurred room with --room), peaking on the cut
        h = WHITE_DIP / 2
        s = max(0.0, at - h)
        if room:
            graph.append(f"[{last}]split[da{j}][db{j}];[db{j}]trim=start={s:.3f}:end={at + h:.3f},setpts=PTS-STARTPTS,"
                         f"{ROOM_DIP_VF},format=yuva420p,fade=t=in:st=0:d={h}:alpha=1,fade=t=out:st={h}:d={h}:alpha=1,"
                         f"setpts=PTS+{s:.3f}/TB[w{j}]")
            graph.append(f"[da{j}][w{j}]overlay=0:0:eof_action=pass:enable='between(t,{s:.3f},{at + h:.3f})'[d{j}]")
            last = f"d{j}"
            continue
        graph.append(f"color=c=white:s={W}x{H}:r={fps}:d={WHITE_DIP},format=yuva420p,"
                     f"fade=t=in:st=0:d={h}:alpha=1,fade=t=out:st={h}:d={h}:alpha=1,"
                     f"setpts=PTS+{s:.3f}/TB[w{j}]")
        graph.append(f"[{last}][w{j}]overlay=0:0:eof_action=pass:enable='between(t,{s:.3f},{at + h:.3f})'[d{j}]")
        last = f"d{j}"
    cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error", *inputs, "-filter_complex", ";".join(graph),
           "-map", f"[{last}]", "-map", "0:a?", "-c:v", "libx264", "-crf", str(crf), "-preset", "fast",
           "-pix_fmt", "yuv420p", *(["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
                                     if A["matrix"] == "bt709" else []),
           "-r", str(fps), "-c:a", "copy", "-t", f"{A['dur']:.3f}", "-movflags", "+faststart", str(out)]
    r = run(cmd)
    tmpd.cleanup()
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-2000:])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("aroll"); ap.add_argument("out")
    ap.add_argument("--at", action="append", default=[], metavar="START-END=FILE[@IN]")
    ap.add_argument("--spec")
    ap.add_argument("--words"); ap.add_argument("--map", action="append", default=[], metavar="WORD=FILE")
    ap.add_argument("--len", type=float, default=2.2); ap.add_argument("--lead", type=float, default=0.1)
    ap.add_argument("--transition", choices=["cut", "white", "flash", "soft", "focus", "flashin", "leak", "stripes"], default="cut")
    ap.add_argument("--hold-start", type=float, default=1.5)
    ap.add_argument("--crf", type=int, default=4, help="4 = the WORK quality (encode.py deliver makes the final)")
    ap.add_argument("--plan-out"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--room", choices=["take", "ink"], help="Glass UI room: cut-out stills on the blurred room with a glass card, "
                    "room dips for the white dips, a glass Stripe Wipe and clear seams (timeline.py sets it under \"style\": \"glass-ui\")")
    a = ap.parse_args()
    global ROOM
    ROOM = a.room
    transition = "white" if a.transition == "flash" else a.transition

    A = probe(a.aroll)
    if not A["dur"]:
        sys.exit(f"Could not read the length of {a.aroll}.")
    cuts = [parse_at(t) for t in a.at]
    if a.spec:
        try:
            spec = json.loads(Path(a.spec).read_text())
        except (OSError, json.JSONDecodeError) as e:
            sys.exit(f"Could not read the spec {a.spec}: {e}")
        spec = spec.get("cuts", spec) if isinstance(spec, dict) else spec
        for n, c in enumerate(spec, 1):
            if is_stack(c):   # Triple Stack: "files" holds 2-3 clips; the first stands in as "file" for the checks
                if not 2 <= len(c.get("files") or []) <= 3:
                    sys.exit(f"Spec entry {n}: a stack takes \"files\" with 2 or 3 clips: {c}")
                c["file"] = c["files"][0]
            if c.get("need") and not c.get("file"):   # a shot to ask the owner for (decision 23): not in the cut yet
                print(f"Upload needed: {c.get('start')}-{c.get('end')} s {c['need']} (skipped until the owner sends it)")
                continue
            if not all(k in c for k in ("start", "end", "file")):
                sys.exit(f"Spec entry {n} needs start, end and file: {c}")
            if c.get("transition") == "flash":
                c["transition"] = "white"
            cuts.append(dict(c))
    if a.map:
        if not a.words:
            sys.exit("--map needs --words (word timings), so it knows when each word is spoken.")
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from captions import load_words
        words, from_srt = load_words(Path(a.words))
        if from_srt:
            print("note: .srt timings are estimated per word, so check that each b-roll lands on its word")
        mapping = {}
        for m in a.map:
            key, sep, f = m.partition("=")
            if not sep or not key.strip() or not f.strip():
                sys.exit(f"--map {m!r}: write it as WORD=FILE, e.g. label=broll/label-closeup-01.mp4")
            mapping.setdefault(norm(key), []).append(f.strip())
        found = keyword_cuts(words, mapping, a.len, a.lead)
        unused = [f"{k} ({len(v)} file{'s' if len(v) > 1 else ''})" for k, v in mapping.items()
                  if len(v) > sum(1 for c in found if c["file"] in v)]
        if unused:
            print("not spoken (or spoken fewer times than files given): " + ", ".join(unused))
        cuts += found
    if not cuts:
        sys.exit("No b-roll to place. Give --at, --spec, or --words with --map.")
    for c in cuts:
        if Path(c["file"]).suffix.lower() in (".heic", ".heif"):
            sys.exit(f"{c['file']}: convert HEIC photos to JPG or PNG first.")
        c["_probe"] = probe(c["file"])
        if is_stack(c):
            c["_probes"] = [probe(f) for f in c["files"]]
    notes = []
    for c in cuts:   # the b-roll file must be long enough after its in-point
        src, still = c["_probe"], Path(c["file"]).suffix.lower() in IMAGE_EXT
        if not still and src["dur"]:
            avail = (src["dur"] - c.get("in", 0)) / float(c.get("speed", 1.0))
            if avail < c["end"] - c["start"]:
                if avail < MIN_SHOT:
                    sys.exit(f"{c['file']}: only {avail:.2f} s left after the in-point {c.get('in', 0):g} s.")
                notes.append(f"{Path(c['file']).name}: only {avail:.2f} s available, shot ends at {c['start'] + avail:.2f} s")
                c["end"] = round(c["start"] + avail, 3)
    explicit = [c for c in cuts if "why" not in c]
    keyword = [c for c in cuts if "why" in c]
    placed, more = plan(explicit + keyword, A["dur"], a.hold_start, strict=bool(explicit) and not keyword)
    notes += more
    for c in placed:
        if c["_probe"]["hdr"]:
            notes.append(f"{Path(c['file']).name}: HDR clip, tone-mapped to SDR (film with HDR video off next time)")
    for n in notes:
        print("note: " + n)
    print(f"{len(placed)} b-roll shot{'s' if len(placed) != 1 else ''} over {Path(a.aroll).name} ({A['dur']:.2f} s):")
    for c in placed:
        t = ("split, cut" if is_split(c) else "flick, cut" if is_flick(c) else
             f"stack of {len(c['files'])}, " + c.get("transition", transition) if is_stack(c) else c.get("transition", transition))
        extra = f", in {c.get('in', 0):g} s" if c.get("in") else ""
        extra += f", speed {c['speed']}" if c.get("speed", 1) != 1 else ""
        print(f"  {c['start']:6.2f}-{c['end']:6.2f}  {Path(c['file']).name}  ({t}{extra}){'  ' + c['why'] if 'why' in c else ''}")
    if a.plan_out:
        Path(a.plan_out).write_text(json.dumps([{k: v for k, v in c.items() if not k.startswith("_")} for c in placed], indent=2))
    if a.dry_run or not placed:
        return
    build(a.aroll, a.out, placed, transition, a.crf)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
