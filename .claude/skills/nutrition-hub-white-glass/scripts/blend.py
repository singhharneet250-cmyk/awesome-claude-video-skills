#!/usr/bin/env python3
"""
blend.py: blend modes on footage (R32, the owner's "blend modes" reference reel, 2026-12-18).

The four modes the reference teaches, made into tools. Every blend is done in RGB (gbrp), never on YUV planes, so
screen and multiply keep true colours:

  Difference  a white word inverts what is behind it (dark room -> light word, light wall -> dark word); a hook look.
  Overlay     a word takes the light and texture of the surface it sits on, so it looks part of the scene.
  Screen      drops a BLACK background: light leaks, sparks, smoke, a dark UI card, a black-background graphic.
  Multiply    drops a WHITE background: a scanned label, a handwritten note, a printed report, a white-paper graphic.

Subcommands
  words    One word at a time, big, from a words.json (the reference's caption style), in a blend mode that can change
           mid-reel (the reference runs Difference for the hook, then Normal):
             blend.py words take.mp4 take.words.json --out out.mp4 --modes 0:difference,4.8:normal
                      [--from 0 --to 6] [--y 0.50] [--size 190] [--track -0.10] [--case lower|keep|upper]
                      [--font "Inter Display"] [--bold 1] [--behind matte.mp4] [--hold 0.6]
           --behind puts the person in front of the words (Word Behind + blend). Sizes are ours to set (owner,
           2026-12-18: "We can fix the size accordingly our requirements"); --size is the font size on 1080x1920.
  key      An element over footage with its black (screen) or white (multiply) background dropped:
             blend.py key base.mp4 element.(mp4|mov|png|jpg) --mode screen|multiply --out out.mp4
                      [--x 0.5 --y 0.6] (centre, 0-1) [--w 0.7] (width, share of frame) [--at 0 --dur 3] [--fade 0.25]
                      [--opacity 1]
  surface  Words lying on a plane in the shot (floor, wall, table, a phone screen), in perspective, in Overlay (or any
           mode), one word after another; --matte keeps the person in front:
             blend.py surface base.mp4 --quad "x,y x,y x,y x,y" (TL TR BR BL corners in frame pixels)
                      --words "you,can,make" --times 0,0.3,0.6 [--end 1.2] --out out.mp4
                      [--mode overlay] [--opacity 0.9] [--font "Inter Display"] [--matte matte.mp4]
  behind   Blend Behind as a timeline step (2026-12-19, owner: "Also use blend behind"): the spoken words one at a time,
           just above the head with their foot tucked behind it (baseline = head top + --tuck x-heights), the person in
           front; only the window's frames are touched, the rest pass through exactly, at the house step quality:
             blend.py behind take.mp4 out.mp4 --words take.words.json --at 26.1-27.2 --matte matte.mp4
                      [--mode auto] [--key 1 --key-colour "#FC2B16"] [--only 1] [--hold 0.6] [--size 0 --fit 0.86]
                      [--tuck 0.25 | --base 0.24] [--track -0.06] [--font "Inter Display"] [--case lower]
           --mode auto (default; owner, 2026-12-19: "Use flexible setting") measures every mode on the real frames
           (colour difference, ΔE, of the letters against the wall) and takes the one that lifts the word most:
           Difference on dark or light walls, Overlay on mid-tone walls (the pre-workout reel's tan wall: red Overlay
           ΔE 82, Difference 22). timeline.py runs it as "effect": "blend-behind".
           --spec windows.json runs several windows in one pass at one size (owner, 2026-12-19: "Use blend behind
           (each word behind the head) with same blend behind colour scheme"): a JSON list such as
             [{"at": "4.3-5.68", "only": "1", "hold": 2}, {"at": "26.1-27.2", "only": "1", "hold": 0.6}]
           each window takes only, key, key_colour, mode, hold, tuck, base, case and opacity (the command line's are the
           defaults); size, fit, track and font are shared, so every word behind the head is the same size. A word never
           starts before its window. timeline.py gathers every "blend-behind" of a reel into one such pass.
  pixelin  A card builds in from pixel blocks (0.4 s in the reference): mosaic blocks appear and refine to sharp.
             blend.py pixelin card.(mov|png) --out card_px.mov [--dur 0.4] [--block 56] [--hold 3] [--seed 7]

Read reference/style-references.md (R32) and reference/effect-names.md before using these in a reel; each is offered
per video and applied only on the owner's OK (decision 29).
"""
import argparse, json, math, os, random, shutil, subprocess, sys, tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONTS = os.path.join(SKILL, "assets", "fonts")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd[:6])} ...")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate:format=duration", "-of", "json", path])
    j = json.loads(r.stdout)
    s = j["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(n) / float(d), float(j["format"].get("duration", 0) or 0)


def enc(out):
    """Working quality: lossless-ish intermediate for .mov, high-quality H.264 for .mp4 (final export is encode.py)."""
    if out.endswith(".mov"):
        return ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
    sys.path.insert(0, HERE)            # the house step quality (CRF 4, or the preview's CRF 16), not CRF 10 (2026-12-19)
    import encode
    return [*encode.WORK, "-c:a", "copy"]


def font_file(name, bold=True):
    """A font file for PIL: the bundled assets/fonts first, then fontconfig."""
    for f in sorted(os.listdir(FONTS)):
        low = f.lower().replace("-", "").replace(" ", "")
        if low.startswith(name.lower().replace(" ", "")) and f.endswith((".ttf", ".otf")):
            if not bold or "bold" in low or "variable" in low or "regular" in low:
                return os.path.join(FONTS, f)
    style = ":style=Bold" if bold else ""
    r = subprocess.run(["fc-match", "-f", "%{file}", name + style], capture_output=True, text=True)
    return r.stdout.strip()


# ---------------------------------------------------------------- words
def ass_time(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def load_words(path):
    j = json.load(open(path))
    ws = j if isinstance(j, list) else (j.get("words") or [w for s in j.get("segments", []) for w in s.get("words", [])])
    out = []
    for w in ws:
        txt = (w.get("word") or w.get("text") or "").strip()
        if txt:
            out.append({"w": txt, "s": float(w["start"]), "e": float(w.get("end", w["start"] + 0.3))})
    return out


def words_ass(words, W, H, size, track, y, font, bold, case, hold):
    clean = lambda s: s.strip(" ,.!?;:\"'“”‘’")
    lines = [f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n",
             "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
             "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
             "Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: W,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,{-1 if bold else 0},0,0,0,100,100,"
             f"{track * size:.1f},0,1,0,0,5,40,40,0,1\n",
             "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for i, w in enumerate(words):
        txt = clean(w["w"])
        if not txt:
            continue
        txt = txt.lower() if case == "lower" else txt.upper() if case == "upper" else txt
        nxt = words[i + 1]["s"] if i + 1 < len(words) else w["e"] + hold
        end = min(nxt, max(w["e"], w["s"] + 0.12) + hold)
        lines.append(f"Dialogue: 0,{ass_time(w['s'])},{ass_time(end)},W,,0,0,0,,{{\\an5\\pos({W // 2},{int(y * H)})}}{txt}")
    return "\n".join(lines) + "\n"


def cmd_words(a):
    W, H, fps, dur = probe(a.video)
    words = [w for w in load_words(a.words) if a.frm <= w["s"] < (a.to if a.to else 1e9)]
    modes = []
    for part in a.modes.split(","):
        t, m = part.split(":")
        modes.append((float(t), m.strip().lower()))
    modes.sort()
    td = tempfile.mkdtemp(prefix="blend_")
    fdir = FONTS
    graph, last = [], "[0:v]"
    graph.append(f"{last}format=gbrp[base]")
    cur = "[base]"
    n = 0
    for k, (t0, mode) in enumerate(modes):
        t1 = modes[k + 1][0] if k + 1 < len(modes) else 1e9
        ws = [w for w in words if t0 <= w["s"] < t1]
        if not ws:
            continue
        ass = os.path.join(td, f"w{k}.ass")
        open(ass, "w").write(words_ass(ws, W, H, a.size, a.track, a.y, a.font, a.bold, a.case, a.hold))
        esc = ass.replace(":", "\\:")
        if mode == "normal":
            graph.append(f"{cur}format=yuv444p,ass='{esc}':fontsdir='{fdir}',format=gbrp[n{n}]")
        else:
            bg = {"difference": "black", "exclusion": "black", "screen": "black", "lighten": "black",
                  "overlay": "0x808080", "softlight": "0x808080", "hardlight": "0x808080",
                  "multiply": "white", "darken": "white"}.get(mode, "black")
            graph.append(f"color=c={bg}:s={W}x{H}:r={fps}:d={dur:.3f},format=yuv444p,"
                         f"ass='{esc}':fontsdir='{fdir}',format=gbrp[l{n}]")
            en = f"between(t,{t0},{min(t1, dur + 1)})"
            graph.append(f"{cur}[l{n}]blend=all_mode={mode}:all_opacity={a.opacity}:enable='{en}'[n{n}]")
        cur = f"[n{n}]"
        n += 1
    if a.behind:
        graph.append(f"[0:v]format=gbrp[orig];[1:v]format=gray,scale={W}:{H}[m]")
        graph.append(f"{cur}[orig][m]maskedmerge[outg]")
        cur = "[outg]"
    graph.append(f"{cur}format=yuv420p[out]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.video]
    if a.behind:
        cmd += ["-i", a.behind]
    cmd += ["-filter_complex", ";".join(graph), "-map", "[out]", "-map", "0:a?"] + enc(a.out) + [a.out]
    run(cmd)
    shutil.rmtree(td, ignore_errors=True)
    print(f"words: {len(words)} words, modes {modes} -> {a.out}")


# ---------------------------------------------------------------- behind (Blend Behind as a timeline step)
def blend_px(base, col, a, mode):
    """One word layer (colour col, coverage a) blended onto base, all float RGB 0-1. Difference and exclusion use the
    layer as drawn on black (like ffmpeg's blend over a black layer); the others mix the blended colour in by coverage."""
    c = np.asarray(col, np.float32)
    if mode == "difference":
        return np.abs(base - c * a[..., None])
    if mode == "exclusion":
        L = c * a[..., None]
        return base + L - 2 * base * L
    if mode == "overlay":
        o = np.where(base < 0.5, 2 * base * c, 1 - 2 * (1 - base) * (1 - c))
    elif mode == "softlight":
        o = np.where(c < 0.5, base - (1 - 2 * c) * base * (1 - base), base + (2 * c - 1) * (np.sqrt(base) - base))
    elif mode == "screen":
        o = 1 - (1 - base) * (1 - c)
    elif mode == "multiply":
        o = base * c
    else:                                                    # normal
        o = np.broadcast_to(c, base.shape)
    return base + (o - base) * a[..., None]


AUTO_MODES = ("overlay", "difference", "exclusion", "softlight")      # in order of preference when two score the same


def lab(rgb):
    """sRGB 0-1 -> CIE Lab (D65), for how far a blended word stands off the wall."""
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def grab_rgb(video, t, W, H):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255 if len(raw) == W * H * 3 else None


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def cmd_behind(a):
    """Blend Behind (effect-names.md): big words one at a time, in a blend mode, just above the speaker's head with
    their foot tucked behind it, the person in front (owner, 2026-12-19: "Also use blend behind"; the words-behind
    rule of the same day: "Behind the head just above the head (bottom just landed behind the head)"). Only the
    windows' frames are touched: every other frame goes through bit-exact (fx.frames raw, fx.Writer), at WORK quality.
    --spec windows.json draws several windows in one pass, every word at one size (owner, 2026-12-19: "Use blend behind
    (each word behind the head) with same blend behind colour scheme"); each window may set its own only, key, mode,
    hold, tuck, base, case and key_colour."""
    sys.path.insert(0, HERE)
    import fx, person_matte as pm
    from types import SimpleNamespace
    from PIL import Image, ImageDraw, ImageFont
    info = fx.probe(a.video)
    W, H, fps = info["w"], info["h"], info["fps"]
    base = {k: getattr(a, k) for k in ("only", "key", "key_colour", "mode", "hold", "tuck", "base", "case", "opacity")}
    items = json.load(open(a.spec)) if a.spec else [{"at": a.at}]
    if not items or not all(it.get("at") for it in items):
        sys.exit("behind: give --at S-E or a --spec list of windows, each with \"at\"")
    wins = [SimpleNamespace(**(base | {k.replace("-", "_"): v for k, v in it.items()})) for it in items]
    words_all = load_words(a.words)
    clean = lambda t: t.strip(" ,.!?;:\"'“”‘’")
    for o in wins:
        o.s, o.e = (float(x) for x in str(o.at).split("-"))
        ws = [w for w in words_all if o.s - 0.02 <= w["s"] < o.e]
        if not ws:
            sys.exit(f"behind: no words start in {o.at}")
        ws = [dict(w, i=i) for i, w in enumerate(ws)]
        o.keys = {int(k) - 1 for k in str(o.key or "").split(",") if k.strip()}   # 1-based, over the window's words
        if o.only:                                           # show only these words (1-based), e.g. "1": one word held
            keep = {int(k) - 1 for k in str(o.only).split(",")}   # over the whole phrase (owner: "Use proprietary")
            ws = [w for w in ws if w["i"] in keep]
        for i, w in enumerate(ws):                           # each word holds to the next one, the last to the window end
            nxt = ws[i + 1]["s"] if i + 1 < len(ws) else o.e
            w["end"] = min(nxt, o.e) if i + 1 < len(ws) else min(o.e, max(w["e"], w["s"] + 0.12) + float(o.hold))
            t = clean(w["w"])
            w["t"] = t.lower() if o.case == "lower" else t.upper() if o.case == "upper" else t
        o.ws = ws
    fpath = font_file(a.font, True)
    if "Display" in a.font and "Display" not in os.path.basename(fpath):
        r = subprocess.run(["fc-match", "-f", "%{file}", f"{a.font}:style=Bold"], capture_output=True, text=True)
        fpath = r.stdout.strip() or fpath
    def width(word, size):
        f = ImageFont.truetype(fpath, size)
        adv = sum(f.getlength(word[i:i + 2]) - f.getlength(word[i + 1:i + 2]) for i in range(len(word)))
        return adv + a.track * size * (len(word) - 1)
    size = a.size or 400                                     # one size for every word: the longest fits a.fit of the width
    every = [w["t"] for o in wins for w in o.ws]
    while size > 40 and max(width(t, size) for t in every) > a.fit * W:
        size -= 4
    fnt = ImageFont.truetype(fpath, size)
    xh = -fnt.getbbox("x", anchor="ls")[1]                   # x-height in px (above the baseline)
    fm = pm.FileMatte(a.matte, W, H, info["frames"])
    layers = []
    for o in wins:
        if o.base is not None:
            o.base_y = float(o.base) * H
        else:                                                # the head top over the window (steady: the median)
            tops = []
            for t in np.linspace(o.s, o.e - 0.04, 6):
                m = fm(int(round(t * fps)))
                rows = np.where((m > 0.5).sum(1) > 8)[0]
                if len(rows):
                    tops.append(rows[0])
            if not tops:
                sys.exit(f"behind: no person in the matte over {o.at}; give \"base\"")
            o.base_y = float(np.median(tops)) + float(o.tuck) * xh    # baseline = head top + tuck x the x-height
        key_col = hexrgb(o.key_colour)
        o.layers = []
        for w in o.ws:
            img = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(img)
            x = (W - width(w["t"], size)) / 2
            for j, ch in enumerate(w["t"]):                  # tracked by hand, kerning kept from each pair's advance
                d.text((x, o.base_y), ch, font=fnt, fill=255, anchor="ls")
                x += fnt.getlength(w["t"][j:j + 2]) - fnt.getlength(w["t"][j + 1:j + 2]) + a.track * size
            al = np.asarray(img, np.float32) / 255 * float(o.opacity)
            top, bot = max(0, int(o.base_y - size * 1.1)), min(H, int(o.base_y + size * 0.4))
            col = key_col if w["i"] in o.keys else (1.0, 1.0, 1.0)
            o.layers.append([max(w["s"], o.s), w["end"], al[top:bot], top, bot, col, o.mode])
        if o.mode == "auto":     # flexible (owner, 2026-12-19: "Use flexible setting"): the mode that lifts the word most
            score = {md: [] for md in AUTO_MODES}    # off this wall, as colour difference (ΔE) on the real frames
            for s0, e0, al, top, bot, col, _ in o.layers:
                t = (s0 + e0) / 2
                img = grab_rgb(a.video, t, W, H)
                if img is None:
                    continue
                band, mm = img[top:bot], fm(int(round(t * fps)))[top:bot]
                mask = (al > 0.5) & (mm < 0.5)          # the letters' own pixels that show (not behind the person)
                if mask.sum() < 50:
                    continue
                L0 = lab(band[mask])
                for md in AUTO_MODES:
                    score[md].append(float(np.linalg.norm(lab(blend_px(band, col, al, md)[mask]) - L0, axis=-1).mean()))
            avg = {md: (sum(v) / len(v) if v else 0.0) for md, v in score.items()}
            o.mode = max(AUTO_MODES, key=lambda md: (round(avg[md]), -AUTO_MODES.index(md))) if any(avg.values()) else "overlay"
            print(f"  {o.at} mode auto: " + ", ".join(f"{md} ΔE {v:.0f}" for md, v in sorted(avg.items(), key=lambda kv: -kv[1]))
                  + f" -> {o.mode}")
            for L in o.layers:
                L[6] = o.mode
        for w in o.ws:
            print(f"  {w['t']!r} {w['s']:.2f}-{w['end']:.2f} s, {o.mode}, "
                  f"{'key colour ' + o.key_colour if w['i'] in o.keys else 'white'}, baseline y {o.base_y:.0f}")
        layers += o.layers
    print(f"behind: {len(layers)} words in {len(wins)} window(s), size {size}px (x-height {xh}px)")
    with fx.Writer(a.out, info, a.video) as wr:
        for k, t, fr in fx.frames(a.video, info, raw=True):
            live = [L for L in layers if L[0] - 1e-6 <= t < L[1]]
            if not live:
                wr.write(fr)
                continue
            img = fr.astype(np.float32) / 255
            out = img.copy()
            m = fm(k)
            for _, _, al, top, bot, col, mode in live:
                band = blend_px(out[top:bot], col, al, mode)
                mm = m[top:bot, :, None]
                out[top:bot] = band * (1 - mm) + img[top:bot] * mm      # the person stays in front
            wr.write(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8))
    print(f"wrote {a.out}")


# ---------------------------------------------------------------- key
def cmd_key(a):
    W, H, fps, dur = probe(a.base)
    is_still = a.element.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    ew = int(a.w * W) // 2 * 2
    bg = "black" if a.mode in ("screen", "lighten", "difference", "addition") else "white"
    x = f"{a.x * W:.0f}-w/2"; y = f"{a.y * H:.0f}-h/2"
    t0, t1 = a.at, min(a.at + a.dur, dur)
    if a.mode not in ("screen", "multiply", "lighten", "darken"):
        raise SystemExit("key --mode: screen | multiply | lighten | darken")
    # the fade is done on the layer itself, toward the mode's neutral colour (black for screen, white for multiply),
    # so the built-in blend runs at full speed (an all_expr blend is about 50x slower)
    fd = max(a.fade, 1 / fps)
    inp = ["-loop", "1", "-t", f"{dur:.3f}", "-i", a.element] if is_still else ["-itsoffset", str(t0), "-i", a.element]
    graph = (f"[1:v]scale={ew}:-2:flags=lanczos,format=rgb24[e];"
             f"color=c={bg}:s={W}x{H}:r={fps}:d={dur:.3f},format=rgb24[c];"
             f"[c][e]overlay=x='{x}':y='{y}':eof_action=pass:format=rgb,"
             f"fade=in:st={t0}:d={fd}:color={bg},fade=out:st={t1 - fd:.3f}:d={fd}:color={bg},format=gbrp[lay];"
             f"[0:v]format=gbrp[b];[b][lay]blend=all_mode={a.mode}:all_opacity={a.opacity}:"
             f"enable='between(t,{t0},{t1})',format=yuv420p[out]")
    run(["ffmpeg", "-v", "error", "-y", "-i", a.base] + inp +
        ["-filter_complex", graph, "-map", "[out]", "-map", "0:a?", "-t", f"{dur:.3f}"] + enc(a.out) + [a.out])
    print(f"key: {a.mode} {os.path.basename(a.element)} at {t0}-{t1}s -> {a.out}")


# ---------------------------------------------------------------- surface
def text_plane(word, font_path, color=(255, 255, 255), bg=(128, 128, 128), size=400, track=-0.06):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(font_path, size)
    try:
        axes = f.get_variation_axes()
        f.set_variation_by_axes([700 if "eight" in str(ax.get("name", "")) else ax.get("default", 100) for ax in axes])
    except Exception:
        pass
    widths = [f.getlength(c) for c in word]
    tw = sum(widths) + track * size * (len(word) - 1)
    asc, desc = f.getmetrics()
    img = Image.new("RGB", (int(tw + size * 0.4), int((asc + desc) * 1.1)), bg)
    d = ImageDraw.Draw(img)
    x = size * 0.2
    for c, w in zip(word, widths):
        d.text((x, size * 0.05), c, font=f, fill=color)
        x += w + track * size
    return img


def cmd_surface(a):
    import numpy as np, cv2
    from PIL import Image
    W, H, fps, dur = probe(a.base)
    quad = np.float32([[float(v) for v in p.split(",")] for p in a.quad.split()])
    words = [w.strip() for w in a.words.split(",")]
    times = [float(t) for t in a.times.split(",")] if a.times else [a.at + i * 0.35 for i in range(len(words))]
    end = a.end if a.end else times[-1] + 0.6
    bg = {"overlay": (128, 128, 128), "softlight": (128, 128, 128), "hardlight": (128, 128, 128),
          "multiply": (255, 255, 255)}.get(a.mode, (0, 0, 0))
    fp = font_file(a.font, True)
    td = tempfile.mkdtemp(prefix="surf_")
    lst = []
    for i, w in enumerate(words):
        im = text_plane(w.lower() if a.case == "lower" else w, fp, bg=bg)
        src = np.float32([[0, 0], [im.width, 0], [im.width, im.height], [0, im.height]])
        M = cv2.getPerspectiveTransform(src, quad)
        lay = cv2.warpPerspective(np.asarray(im), M, (W, H), flags=cv2.INTER_CUBIC,
                                  borderMode=cv2.BORDER_CONSTANT, borderValue=bg)
        p = os.path.join(td, f"w{i}.png")
        Image.fromarray(lay).save(p)
        t1 = times[i + 1] if i + 1 < len(times) else end
        lst.append((p, t1 - times[i]))
    blank = os.path.join(td, "blank.png")
    Image.new("RGB", (W, H), bg).save(blank)
    with open(os.path.join(td, "list.txt"), "w") as fh:
        seq = [(blank, times[0])] + lst + [(blank, max(0.04, dur - end))]
        for p, d in seq:
            fh.write(f"file '{p}'\nduration {max(d, 1 / fps):.4f}\n")
        fh.write(f"file '{seq[-1][0]}'\n")
    graph = (f"[1:v]fps={fps},format=gbrp,setsar=1[l];[0:v]format=gbrp[b];"
             f"[b][l]blend=all_mode={a.mode}:all_opacity={a.opacity}:shortest=1[x]")
    cur = "[x]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.base, "-f", "concat", "-safe", "0", "-i", os.path.join(td, "list.txt")]
    if a.matte:
        cmd += ["-i", a.matte]
        graph += f";[0:v]format=gbrp[o];[2:v]format=gray,scale={W}:{H}[m];{cur}[o][m]maskedmerge[y]"
        cur = "[y]"
    graph += f";{cur}format=yuv420p[out]"
    run(cmd + ["-filter_complex", graph, "-map", "[out]", "-map", "0:a?"] + enc(a.out) + [a.out])
    shutil.rmtree(td, ignore_errors=True)
    print(f"surface: {words} on {a.quad} ({a.mode}) -> {a.out}")


# ---------------------------------------------------------------- pixelin
def cmd_pixelin(a):
    import numpy as np
    is_still = a.card.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    if is_still:
        from PIL import Image
        im = np.asarray(Image.open(a.card).convert("RGBA"))
        H, W = im.shape[:2]; fps = a.fps; total = int(round((a.dur + a.hold) * fps))
        frames = (im for _ in range(total))
    else:
        W, H, fps, _ = probe(a.card)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.card, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                             stdout=subprocess.PIPE)
        def gen():
            n = W * H * 4
            while True:
                b = p.stdout.read(n)
                if len(b) < n:
                    return
                yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
        frames = gen()
    rng = random.Random(a.seed)
    B = a.block
    gw, gh = math.ceil(W / B), math.ceil(H / B)
    # each coarse cell gets a reveal time: cells near the start point first (the reference grows from a small block)
    cx, cy = a.ox * gw, a.oy * gh
    dmax = math.hypot(max(cx, gw - cx), max(cy, gh - cy))
    thr = np.array([[0.75 * math.hypot(i - cx, j - cy) / dmax + 0.25 * rng.random() for i in range(gw)]
                    for j in range(gh)], np.float32)
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-"] + enc(a.out) + [a.out], stdin=subprocess.PIPE)
    nin = int(round(a.dur * fps))
    for k, fr in enumerate(frames):
        if k < nin:
            pr = (k + 1) / (nin + 1)
            vis = np.kron((thr <= pr * 1.35).astype(np.float32), np.ones((B, B), np.float32))[:H, :W]
            blk = max(1, int(round(B * (1 - pr) ** 1.6)))
            f = fr.astype(np.float32)
            a_ = f[..., 3:4] / 255.0
            pm = np.concatenate([f[..., :3] * a_, f[..., 3:4]], 2)
            hh, ww = math.ceil(H / blk) * blk, math.ceil(W / blk) * blk
            pad = np.zeros((hh, ww, 4), np.float32); pad[:H, :W] = pm
            sm = pad.reshape(hh // blk, blk, ww // blk, blk, 4).mean((1, 3))
            mo = np.repeat(np.repeat(sm, blk, 0), blk, 1)[:H, :W]
            al = mo[..., 3:4] * vis[..., None]
            rgb = np.where(mo[..., 3:4] > 0, mo[..., :3] / np.maximum(mo[..., 3:4] / 255.0, 1e-6), 0)
            fr = np.concatenate([np.clip(rgb, 0, 255), np.clip(al, 0, 255)], 2).astype(np.uint8)
        out.stdin.write(np.ascontiguousarray(fr).tobytes())
    out.stdin.close(); out.wait()
    print(f"pixelin: {a.dur}s mosaic build-in, block {B}px -> {a.out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    w = sp.add_parser("words"); w.add_argument("video"); w.add_argument("words"); w.add_argument("--out", required=True)
    w.add_argument("--modes", default="0:difference"); w.add_argument("--from", dest="frm", type=float, default=0)
    w.add_argument("--to", type=float, default=0); w.add_argument("--y", type=float, default=0.50)
    w.add_argument("--size", type=int, default=190); w.add_argument("--track", type=float, default=-0.10)
    w.add_argument("--case", default="lower"); w.add_argument("--font", default="Inter Display")
    w.add_argument("--bold", type=int, default=1); w.add_argument("--behind"); w.add_argument("--hold", type=float, default=0.6)
    w.add_argument("--opacity", type=float, default=1.0)
    b = sp.add_parser("behind"); b.add_argument("video"); b.add_argument("out")
    b.add_argument("--words", required=True); b.add_argument("--at", help="S-E: the window, take time")
    b.add_argument("--spec", help="a JSON list of windows, [{\"at\": \"4.3-5.68\", \"only\": \"1\"}, ...]: all in one pass, one size")
    b.add_argument("--matte", required=True)
    b.add_argument("--mode", default="auto", help="auto (the mode that lifts the word most off the wall), overlay, difference, exclusion, softlight, screen, multiply, normal")
    b.add_argument("--key", help="which words (1-based, comma list) take the key colour"); b.add_argument("--key-colour", default="#D30204")
    b.add_argument("--only", help="show only these words (1-based)")
    b.add_argument("--size", type=int, default=0, help="font size in px (0 = the longest word fits --fit of the width)")
    b.add_argument("--fit", type=float, default=0.86); b.add_argument("--track", type=float, default=-0.06)
    b.add_argument("--tuck", type=float, default=0.25, help="how far the baseline sits below the head top, in x-heights")
    b.add_argument("--base", type=float, default=None, help="the baseline, a share of the height (default: from the head top)")
    b.add_argument("--case", default="lower"); b.add_argument("--font", default="Inter Display")
    b.add_argument("--hold", type=float, default=0.3); b.add_argument("--opacity", type=float, default=1.0)
    k = sp.add_parser("key"); k.add_argument("base"); k.add_argument("element"); k.add_argument("--out", required=True)
    k.add_argument("--mode", default="screen"); k.add_argument("--x", type=float, default=0.5)
    k.add_argument("--y", type=float, default=0.6); k.add_argument("--w", type=float, default=0.7)
    k.add_argument("--at", type=float, default=0); k.add_argument("--dur", type=float, default=3)
    k.add_argument("--fade", type=float, default=0.25); k.add_argument("--opacity", type=float, default=1.0)
    s = sp.add_parser("surface"); s.add_argument("base"); s.add_argument("--quad", required=True)
    s.add_argument("--words", required=True); s.add_argument("--times", default="")
    s.add_argument("--at", type=float, default=0); s.add_argument("--end", type=float, default=0)
    s.add_argument("--mode", default="overlay"); s.add_argument("--opacity", type=float, default=0.9)
    s.add_argument("--font", default="Inter Display"); s.add_argument("--case", default="lower")
    s.add_argument("--matte"); s.add_argument("--out", required=True)
    p = sp.add_parser("pixelin"); p.add_argument("card"); p.add_argument("--out", required=True)
    p.add_argument("--dur", type=float, default=0.4); p.add_argument("--block", type=int, default=56)
    p.add_argument("--hold", type=float, default=3); p.add_argument("--fps", type=float, default=30)
    p.add_argument("--seed", type=int, default=7); p.add_argument("--ox", type=float, default=0.5)
    p.add_argument("--oy", type=float, default=0.8)
    a = ap.parse_args()
    {"words": cmd_words, "behind": cmd_behind, "key": cmd_key, "surface": cmd_surface, "pixelin": cmd_pixelin}[a.cmd](a)


if __name__ == "__main__":
    main()
