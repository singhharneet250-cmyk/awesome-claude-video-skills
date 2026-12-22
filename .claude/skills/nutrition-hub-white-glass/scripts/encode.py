#!/usr/bin/env python3
"""
Maximum-quality output (owner, 2026-11-26: "output quality must be in high quality"; 2026-11-27: "export size should
be as maximum as possible for better output"). One place for every encode:

  WORK   steps in between (timeline stages, effects, glass, cut-outs): x264 CRF 4, so a reel that passes through
         eight steps still ends above the old delivery quality
  FINAL  the delivered file (owner, 2026-12-17: "MAKE REEL COMPACT IN SIZE TO IT TAKE LESS TIME WITHOUT EFFECTING THE
         HIGH QUAILTY", picked CRF 14 from a whole-reel test): ONE file, x264 High, 8-bit 4:2:0, CRF 14, preset slow,
         level 5.1, BT.709 tags, AAC 320 kbit/s 48 kHz, faststart. Measured on the 48.7 s R31 test reel against the
         CRF 2 master: 78 MB against 342 MB, SSIM 0.994, PSNR 49.7 dB (45+ can't be told apart; worst frame SSIM 0.988),
         encode 90 s against 210 s, and no visible difference at 2x on text, a food chart, a fork and the turban;
         CRF 12 was 110 MB (51.1 dB, 134 s), CRF 16 56 MB (48.6 dB, worst 0.986, fine grain starts to go). About
         13 Mbit/s: above what Instagram keeps (it re-encodes to a few Mbit/s) and YouTube's 8 Mbit/s for 1080p30.
         It replaced the CRF 2 master + CRF 12 copy pair (2026-11-27 to 2026-12-17). No CRF 2 file is made any more
         (owner, 2026-12-17: "DONOT MAKE CRF 2"). The lossless finished film stays in timeline_work/09_music.mov.
         Measured 2026-11-27 on 8 s samples: the owner's camera clip 27 Mbit/s (was 9.9 at CRF 14) and PSNR 58.7 dB
         against the source (was 50.9); the graphics-heavy Vitamin D reel about 9 Mbit/s (was 3.4).
         CRF 0 (true lossless) is not used: it switches to the High 4:4:4 Predictive profile that phones, Instagram
         and WhatsApp can't play.
  scale  enlarging uses Lanczos plus a light unsharp; anything below 1080x1920 is flagged (send the original
         camera file, not a WhatsApp copy: WhatsApp shrinks video to about 576x1024 at 1.3 Mbit/s)

  LIGHT  a CRF 12 copy, on request (it went with every CRF 2 master from 2026-12-03 to 2026-12-17).

    python3 encode.py deliver in.mp4 out.mp4      # any file -> the FINAL delivery encode, CRF 14 (audio copied if AAC 256k+)
    python3 encode.py light in.mp4 out.mp4        # a CRF 12 copy, on request
    python3 encode.py preview in.mp4 out.mp4      # a small 720x1280 preview for checking an edit (never for posting)
    python3 encode.py check take.mp4               # resolution, bitrate and whether it will be enlarged

Instagram, YouTube and TikTok re-encode every upload; a bigger, cleaner master gives them the best start, but the
biggest gain is still the original camera file. For a platform size cap (WhatsApp 16 MB) use the halfsize skill on
the delivered file, never on the master.
"""
import json
import os
import re
import subprocess
import sys

# A keyframe every second, closed GOPs, no B-frames: a step file can be cut and joined on any whole second without
# encoding it again, so an effect redraws only its own seconds (timeline.py windowed(); owner, 2026-12-22: "Improve
# skills to increase rendering speed and accuracy")
CUTTABLE = ["-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-bf", "0", "-flags", "+cgop"]
WORK = ["-c:v", "libx264", "-crf", "4", "-preset", "fast", "-pix_fmt", "yuv420p", *CUTTABLE]
WORK_CRF = 4
FINAL_CRF = 14
FINAL = ["-c:v", "libx264", "-crf", str(FINAL_CRF), "-preset", "slow", "-profile:v", "high", "-level:v", "5.1",
         "-pix_fmt", "yuv420p", "-maxrate", "100M", "-bufsize", "200M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-movflags", "+faststart"]
AUDIO = ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"]
LIGHT_CRF = 12
LIGHT = list(FINAL)
LIGHT[LIGHT.index("-crf") + 1] = str(LIGHT_CRF)
UPSCALE_SHARPEN = "unsharp=5:5:0.45:5:5:0"

# PREVIEW (owner, 2026-12-03: "FIRST SHOW ME LOW QUALITY FINAL VIDEO"): timeline.py render --preview sets NH_PREVIEW=1,
# so every step encodes fast (CRF 16, veryfast) and the reel comes out small (720x1280, CRF 28) for checking the edit.
# Never a delivery file: the final render is the CRF 14 delivery file.
PREVIEW_WORK = ["-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", *CUTTABLE]
PREVIEW_OUT = ["-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-crf", "28", "-preset", "medium", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", "-ar", "48000"]
if os.environ.get("NH_PREVIEW") == "1":
    WORK, WORK_CRF = PREVIEW_WORK, 16


KR_KB = {"bt601": (0.299, 0.114), "bt709": (0.2126, 0.0722)}


def ycbcr(r, g, b, matrix="bt601"):
    """R'G'B' (0-255; numbers or float arrays) -> limited-range Y', Cb, Cr, unrounded."""
    kr, kb = KR_KB[matrix]
    y = kr * r + (1 - kr - kb) * g + kb * b
    return 16 + 219 * y / 255, 128 + 112 * (b - y) / (1 - kb) / 255, 128 + 112 * (r - y) / (1 - kr) / 255


def yuv420(rgb, matrix="bt601"):
    """An RGB uint8 frame -> yuv420p bytes in the file's matrix (matrix(); BT.601 when untagged, as every untagged step
    of the pipeline writes), limited range, rounded, chroma from 2x2 means. Replaces ffmpeg's default rgb24 ->
    yuv420p, which rounds down: about one level darker on every pass (2026-12-12). Width and height must be even."""
    import numpy as np
    f = np.asarray(rgb, np.float32)
    H, W = f.shape[:2]
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    q = lambda v: np.clip(np.rint(v), 0, 255).astype(np.uint8)
    y = q(ycbcr(r, g, b, matrix)[0])
    _, u, v = ycbcr(*(c.reshape(H // 2, 2, W // 2, 2).mean((1, 3)) for c in (r, g, b)), matrix)
    return y.tobytes() + q(u).tobytes() + q(v).tobytes()


def color_tags(matrix):
    """Encoder tags that keep a step's output in its input's matrix: BT.709 is tagged, BT.601 stays untagged (the
    pipeline's convention, which deliver() converts to BT.709)."""
    return ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"] if matrix == "bt709" else []


# swscale flags for every rgb decode: accurate rounding, so a decode -> encode round trip keeps its levels; the decode
# reads the file's own matrix tag (untagged = BT.601), and the writers encode back in that matrix (color_tags)
RGB_SCALE = "flags=bicubic+accurate_rnd+full_chroma_int"


def preview(src, out):
    """src -> the small preview copy (720x1280, CRF 28, AAC 128k)."""
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(src), *PREVIEW_OUT, str(out)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    return out


def scale(w, h, src_w=None, src_h=None):
    """The fill-and-crop scale to w x h, Lanczos, with a light sharpen when it enlarges."""
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    if src_w and src_h and max(w / src_w, h / src_h) > 1.05:
        vf += "," + UPSCALE_SHARPEN
    return vf


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,bit_rate",
                        "-show_entries", "format=bit_rate,duration", "-of", "json", str(path)], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = j.get("format", {})
    return {"w": int(v.get("width", 0)), "h": int(v.get("height", 0)), "vcodec": v.get("codec_name"),
            "vbr": int(v.get("bit_rate") or fmt.get("bit_rate") or 0), "acodec": a.get("codec_name"),
            "abr": int(a.get("bit_rate") or 0),
            "dur": float(fmt.get("duration", 0) or 0)}


def x264_crf(path):
    """The CRF x264 wrote into the file's settings note (None when it isn't an x264 CRF encode)."""
    try:
        with open(path, "rb") as f:
            head = f.read(4_000_000)
    except OSError:
        return None
    m = re.search(rb"x264 - core .{0,2000}? crf=([0-9.]+)", head, re.S)
    return float(m.group(1)) if m else None


def source_note(path, w=1080, h=1920):
    """None when the source is big enough; otherwise a plain sentence for the owner."""
    p = probe(path)
    if not p["w"]:
        return None
    k = max(w / p["w"], h / p["h"]) if p["w"] < p["h"] else max(w / p["h"], h / p["w"])
    if k <= 1.05:
        return None
    return (f"source is {p['w']}x{p['h']} at {p['vbr'] / 1e6:.1f} Mbit/s, enlarged {k:.1f}x: for full detail send the "
            f"original camera file (in WhatsApp, attach it as a Document, or share it by Google Drive)")


def matrix(src):
    """The Y'CbCr matrix a file's pixels were made with: its tag, or BT.601 when untagged (swscale's default, which every
    untagged step of the pipeline wrote with)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space",
                        "-of", "csv=p=0", str(src)], capture_output=True, text=True)
    cs = (r.stdout.strip().split(",") or [""])[0]
    return "bt709" if cs == "bt709" else "bt601"


# BT.601-coded pixels (the render's untagged steps) to BT.709, the matrix the delivery files are tagged with (2026-12-12);
# also the Premiere package and the iPhone kit (2026-12-15): Premiere reads HD video as Rec.709 whatever the tag
TO709 = "colorspace=all=bt709:ispace=bt470bg:iprimaries=bt709:itrc=bt709:irange=tv:range=tv:dither=fsb"
TAGS709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def deliver(src, out, settings=None):
    """src (any) -> out with the FINAL settings; AAC audio at 256k or more is copied, anything else re-encoded at 320k.
    A BT.601-coded source (untagged: the render's steps) is converted to BT.709 first, so the bt709 tag is true and
    phones show the colours as rendered (2026-12-12: before, Logo Red came out orange-red and skin warmer)."""
    a = probe(src)
    audio = ["-c:a", "copy"] if a["acodec"] == "aac" and a["abr"] >= 250_000 else AUDIO
    vf = ["-vf", f"{TO709}:format=yuv420p"] if matrix(src) == "bt601" else []
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(src), "-map", "0:v", "-map", "0:a?", *vf,
                        *(settings or FINAL), *audio, str(out)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])
    return out


def light(src, out):
    """src -> a CRF 12 copy, on request."""
    return deliver(src, out, LIGHT)


def light_name(out):
    """reel.mp4 -> reel-CRF12.mp4, next to it."""
    from pathlib import Path
    p = Path(out)
    return p.with_name(p.stem + "-CRF12" + p.suffix)


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] not in ("deliver", "light", "preview", "check"):
        sys.exit(__doc__)
    if sys.argv[1] == "check":
        p = probe(sys.argv[2])
        print(f"{p['w']}x{p['h']} {p['vcodec']} {p['vbr'] / 1e6:.1f} Mbit/s, audio {p['acodec']}, {p['dur']:.1f} s")
        print(source_note(sys.argv[2]) or "big enough for 1080x1920: no enlarging")
        return
    if len(sys.argv) != 4:
        sys.exit("encode.py deliver|light|preview in.mp4 out.mp4")
    {"light": light, "preview": preview}.get(sys.argv[1], deliver)(sys.argv[2], sys.argv[3])
    p = probe(sys.argv[3])
    print(f"wrote {sys.argv[3]}: {p['w']}x{p['h']}, {p['vbr'] / 1e6:.1f} Mbit/s")


if __name__ == "__main__":
    main()
