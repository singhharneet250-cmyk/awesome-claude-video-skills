#!/usr/bin/env python3
"""The fonts a video can use (owner, 2026-12-11: "Make it flexible for different fonts use").

The registry is assets/fonts/fonts.json: every font is free for business use (SIL OFL 1.1) and either bundled in
assets/fonts or, for Inter and Inter Display, on the system. This module reads it and measures each face so a caption
or a card in another font keeps the house sizes:

  scale    multiply the Inter size (captions 62 px) by this so the letters look as big as Inter's (cap height and
           x-height averaged, clamped 0.75-1.6); Anton and Poppins come out smaller or bigger than Inter at one fs
  char_w   average width of a caption character per px of fs (Inter Bold 0.56), for the caption fitter
  em       libass draws a font so its win ascent + descent fill fs; the em is fs * em (Inter 2048/2478 = 0.826)
  cap_top  where the capitals start below the top of a libass line, per px of fs (Inter 0.24)
  bottom   from the baseline to the bottom of a libass line, per px of fs, as captions.py places it (Inter 0.24)

  python3 scripts/fonts.py            # the list, with each font's measures
  python3 scripts/fonts.py poppins    # one font
"""
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
FONTS = SKILL / "assets" / "fonts"
REGISTRY = FONTS / "fonts.json"
SAMPLE = "Protein di galti 25 g creatine roz lena hai Sahi tarike naal"   # Roman Punjabi, like the owner's captions
INTER = {"scale": 1.0, "char_w": 0.56, "em": 2048 / 2478, "cap_top": 0.24, "bottom": 0.24}


@lru_cache(None)
def registry():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def keys():
    return list(registry()["fonts"])


def get(key=None):
    """The registry entry for KEY (default: the registry's default, Inter), with its key added."""
    key = key or registry()["default"]
    fonts = registry()["fonts"]
    if key not in fonts:
        sys.exit(f"unknown font {key!r}: use one of {', '.join(fonts)} (assets/fonts/fonts.json)")
    return {"key": key, **fonts[key]}


def file_of(spec):
    """The font file for a measure spec: 'system:Family:style' asks fontconfig, else a file in assets/fonts."""
    if spec.startswith("system:"):
        _, fam, style = spec.split(":")
        try:
            f = subprocess.run(["fc-match", "-f", "%{file}", f"{fam}:{style}"], capture_output=True, text=True).stdout.strip()
        except OSError:
            return None
        return f if f and fam.replace(" ", "").lower() in Path(f).name.replace("-", "").lower() else None
    f = FONTS / spec
    return str(f) if f.exists() else None


@lru_cache(None)
def metrics(key=None):
    """{scale, char_w, em, cap_top, file} for KEY; Inter's own numbers when the file can't be read."""
    F = get(key)
    path = file_of(F["measure"])
    if F["key"] == "inter" or not path:
        return {**INTER, "file": path}
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen

    def raw(p):
        t = TTFont(p, lazy=True)
        upm, os2, gs, cmap = t["head"].unitsPerEm, t["OS/2"], t.getGlyphSet(), t.getBestCmap()
        def top(ch):
            pen = BoundsPen(gs); gs[cmap[ord(ch)]].draw(pen)
            return pen.bounds[3] if pen.bounds else 0
        win = os2.usWinAscent + os2.usWinDescent
        em = upm / win
        cap, xh = top("H") / upm, top("x") / upm
        hmtx = t["hmtx"]
        adv = sum(hmtx[cmap[ord(c)]][0] for c in SAMPLE if ord(c) in cmap) / len(SAMPLE) / upm
        return {"em": em, "visual": (cap + xh) / 2 * em, "adv": adv * em,
                "cap_gap": (os2.usWinAscent - top("H")) / win, "desc": os2.usWinDescent / win}

    mine, inter = raw(path), raw(file_of(get("inter")["measure"]) or path)
    scale = min(1.6, max(0.75, inter["visual"] / mine["visual"]))
    return {"scale": round(scale, 3),
            "char_w": round(INTER["char_w"] * mine["adv"] / inter["adv"], 3),
            "em": mine["em"],
            "cap_top": round(INTER["cap_top"] + mine["cap_gap"] - inter["cap_gap"], 3),
            "bottom": round(INTER["bottom"] + mine["desc"] - inter["desc"], 3),
            "file": path}


def caption_fs(key=None, base=62):
    """The caption size in this font that looks like Inter at BASE px."""
    return round(base * metrics(key)["scale"])


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__); return
    for k in sys.argv[1:] or keys():
        F, m = get(k), metrics(k)
        print(f"{k:17} {F['name']:18} {F['kind']:7} caption {caption_fs(k):3} px  char_w {m['char_w']:.3f}  "
              f"cards {'yes' if F['cards'] else 'Inter':5}  {'ok' if m['file'] else 'FILE MISSING'}  {F['note']}")


if __name__ == "__main__":
    main()
