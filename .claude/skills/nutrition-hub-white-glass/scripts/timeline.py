#!/usr/bin/env python3
"""
One timeline for the whole edit (SKILL.md §9). An edit.json lists every track; this script checks it
against the White Glass rules, draws it like an editor's timeline, and renders the reel in the right
order with the tested scripts.

    python3 timeline.py plan edit.json             # the whole plan in one go: rules + drawing, beat chart, Director's
                                                   #   report, look sheet (--stills: preview + a still per beat) and
                                                   #   edit.plan.md with the questions for the owner
    python3 timeline.py check edit.json            # rules + edit.timeline.png (add --motion for gesture moments)
    python3 timeline.py edit edit.json --motion    # edit.editor.html: drag and trim the edit before the final render;
                                                   #   only timing and content change, the style is locked
    python3 timeline.py styles edit.json           # the style sheet: Glass UI and House Liquid Glass on this video's frame;
                                                   #   ask the owner which one, set "style", then render (decision 25)
    python3 timeline.py direct edit.json           # the Director's report: attention score and timestamped fixes
    python3 timeline.py render edit.json           # build the reel: grade → b-roll → effects → moves → blur → overlays
                                                   #   → captions → end card → SFX → qa.py
    python3 timeline.py music edit.json            # only the music and the delivery again, from the rendered mix
                                                   #   (timeline_work/08_mixed.mp4): no picture re-render; --out to try it
    python3 timeline.py export edit.json           # edit.otio + edit.srt: open the edit as a real timeline in
                                                   #   DaVinci Resolve (File > Import > Timeline), Premiere or Kdenlive
    python3 timeline.py export edit.json --to premiere   # <out>-Premiere/: an Adobe Premiere Pro project (Final Cut 7
                                                   #   XML, every layer on its own track with alpha, captions, LUT;
                                                   #   premiere.py; owner, 2026-12-14: "Add adobe premiere")
    python3 timeline.py export edit.json --to iphone     # <out>-iPhone/: the kit for Premiere on iPhone, which can't open
                                                   #   the XML: the reel without captions, voice/music/SFX, a
                                                   #   see-through test card, .srt, font (owner, 2026-12-15)

edit.json (paths are relative to the file; every track is optional):
{
  "source": "take.mp4",                    the speaker's take (any size; reframed to 1080x1920, 30 fps)
  "out": "final.mp4",
  "grade": true,                           the soft studio grade (footage-editing.md §2); "lowkey", or a Soft Glow:
                                           "glow" (warm) or "glow-clean" (neutral), "glow": 0.45 its strength
  "correct": "curves=...,colorbalance=...", a colour correction for this take, after the grade (exposure, black point,
                                           a colour cast such as a red wall's spill on the skin); shown on a still first
  "bg_grade": "medium",                    Background Drama: the room deeper and richer, the person untouched
                                           (medium | strong | max, bg_drama.py); "bg_matte": "matte.mp4" to reuse a
                                           person matte, otherwise it is made once in timeline_work/ (about 20 min)
  "words": "words.json",                   word timings, for captions and b-roll on words
  "broll":    [{"start": 3.2, "end": 5.0, "file": "broll/shelf-pan-01.mp4", "transition": "white"},
               {"start": 8.0, "end": 11.2, "template": "motion-kit.html?scene=wheel&pick=Creatine"},   a motion-kit beat
               {"start": 14, "end": 17, "need": "the store's protein-day event, crowd at the counter"}],   footage to
                                           ask the owner for (decision 23): a WARN and the first plan question; the
                                           speaker stays on screen there, and the final render waits for the upload
  "effects":  [{"effect": "orbit", "start": 6, "end": 9.5, "words": "Whey,Creatine"},
               {"effect": "escape", "start": 1, "end": 4, "matte": "wall"}],
               {"effect": "pro-stack", "start": 0.25, "end": 3.3, "lines": "NAHI|GROW?", "key": 2, "kicker": "...", "pull": 1},
                                           the R31 pro pack over footage (fx_pro.py, 2026-12-17): pro-stack, pro-bgsplit,
                                           pro-bgcard, pro-inset, pro-circle, pro-neon, pro-headline, pro-sweep and pro-xray
                                           ("at": the join for a sweep or an x-ray); "matte": a matte video, or left out to
                                           make one; "theme" (reference by default) and "accent" per effect
               {"effect": "blend-behind", "start": 26.1, "end": 27.2, "only": "1", "key": "1", "hold": 0.6},
                                           Blend Behind (blend.py behind, 2026-12-19): the spoken words, one at a time,
                                           just above the head with their foot tucked behind it, the person in front;
                                           "mode": "auto" (default: the mode that lifts the word most off the wall) or
                                           overlay, difference ...; "key": which words take the accent; "only": the words
                                           to show (one word held over the phrase); timings from <take>.words.json;
                                           a reel may use it for every word behind the head: all its windows render
                                           in one pass at one size (blend.py behind --spec; owner, 2026-12-19)
  "accent": "auto",                        the key colour of the R31 pieces, the pro-kit cards and the caption key words:
                                           a hex, or "auto" = picked from the take (fx_pro.py palette: no clash with the room,
                                           the clothes or the skin, 3:1 on the dimmed room), skipping the last two reels'
                                           keys (palette-history.json in the reels repo; owner 2026-12-17: "Auto adjust the
                                           colour scheme too", "To give fresh looks")
  "moves":    [{"move": "whip", "at": 6.236, "dir": "left"},                      Whip Slide on a cut (slide.py)
               {"move": "aside", "start": 25.25, "end": 28.65, "words": [{"text": "Weight|training", "at": 25.4}]}],
                                           Slide Aside and Back: the speaker slides over, one big word, then back
  "overlays": [{"template": "chat-takeover.html?bottom=560", "start": 10}],   "glass": "flat" keeps the old opaque panels; "glass_strength": 0-1 (0 opaque, 0.9 clear default, 1 clear); "glass_lens": 0.12 default, 0.35 = a magnifier
  An overlay that shares the screen with another one on purpose takes "stack": true (a WARN to check on the stills, not a FAIL).
  "captions": {"position": "auto", "keywords": ["protein"], "blur": true},   "max_words": 3 by default with auto
                                           with "style": "glass-ui" the captions go Glass UI (captions.py --style glass):
                                           "lead": "sans" (default) | "serif" | "none", "type_on": false to stop the typing;
                                           "d3": true = 3D captions (each swings in from a 3D turn, rests facing the
                                           speaker; owner, 2026-12-12);
                                           "font": a key from assets/fonts/fonts.json for the captions only
  "font": "inter-display",                 the font for this video's cards and captions (owner, 2026-12-11: "Make it
                                           flexible for different fonts use"): inter (default), inter-display, poppins,
                                           outfit, plus-jakarta, montserrat; anton, bebas and instrument-serif are for
                                           captions only (the cards keep Inter). `timeline.py fonts edit.json` shows them
  "sfx":      [{"t": 4.9, "sfx": "thud"}],
  "music":    {"mood": "drama", "under": 14},   the original score (score.py) mixed under the voice before the delivery
                                           encode (owner, 2026-12-03: the creatine master first came out without it).
                                           "under" dB below the voice (11 energy, 14 drama, 18 calm); "mood": "energy" is
                                           the bright driving beat (owner, 2026-12-12: "To make video more energetic");
                                           "cuts", "intro", "ending" in
                                           seconds, or left out: taken from the edit (whips, b-roll, overlays, lockups;
                                           the ending at the CTA); "file": "track.wav" mixes a cleared track instead
  "endcard":  {"template": "reel-9x16.html", "from": 8.15},
  "motion_blur": 4,                        sub-frames per frame for rendered graphics (render.cjs --blur); 1 = off
  "continues": true,                       this edit is a middle part of a longer reel: the 1.5 s hook rule is skipped
  "style": "glass-ui"                      asked before every render (decision 25, 2026-12-11): "glass-ui" (glass-ui.html
                                           scenes, white words, icon tiles, Glitch Cut and Light Wipe) or "house" (the
                                           Liquid Glass cards, ink words, rose-to-ice tint); render stops until it is set.
                                           Under glass-ui every other card takes the Glass UI skin and the b-roll beats
                                           sit in the speaker's blurred room
  "world": "night-collage"                 the reel's own look (director.py, 2026-12-22): light-room, night-collage, real-room,
                                           glass-lab, paper-story, pro-editor, night-grid, white-studio, ui-flow or clean-cards; the Director's report picks one
                                           the last reels didn't use, and a fresh piece for each spoken line
  "room_blur": "broll"                     the default since 2026-12-29 ("Don't blur the background", "blur background for b rolls only"):
                                           the room behind the speaker stays sharp, only b-roll pages sit on it blurred.
                                           true = the look before that (2026-12-24): soft behind the speaker while a UI card is up (the
                                           speaker stays sharp; needs the matte, made once), and behind every b-roll page.
                                           false = off, a number = blur size (20); "room_blur": false on one card, "room": "stage" on one beat
  "glass_border": 1                        the glass's edge lines (rim line, far edge, edge glow): 0 = glass without a border (2027-01-02)
  "glass_smoke": 0.55                      Glass UI's smoked glass (2026-12-22): 0 clear, 0.35 light, 0.55 medium (default);
                                           one card can take its own "glass_smoke", and "glass_wisps" for drifting smoke
  "room_tone": "light"                     Paper Cut beats on the light blurred room, for a reel with a light wall (2026-12-25);
                                           "dark" (default) or per beat, e.g. "dark" on a night scene
  "beat_room": "ink"                       Glass UI room for the b-roll beats, transitions and cut-out stills: "take"
                                           (default, the speaker's room blurred) or "ink" (the dark ink studio); "room"
                                           on one entry, "stage" = white (2026-12-13: Paper Cut gets ?bg=room, broll.py --room)
  "look": "aura-red"                       glass cards and captions: liquid (default), aura-rose or aura-red; ask the owner
  "type": "sky"                            Sky Type (R26): display words in Bebas with R26's sky-blue diagonal grade, in every
                                           template and behind the head (owner, 2026-12-10); leave out for the brand type
                                           with `timeline.py looks edit.json` before the final render
}
Commands: check (rules + timeline drawing), beats (the beat chart to show the owner before every render), looks (the
three-look sheet), edit (drag-and-trim editor), render, export (.otio for Resolve).
Rules checked: no b-roll in the 1.5 s hook; b-roll shots 1-4 s with 1 s of face between; effects need
the speaker (not over b-roll), at least 1.55 s, each kind once; moves sit on the speaker, a whip on a cut, a slide
aside inside one take with its words; overlays don't overlap; everything
inside the take; and a rhythm note when the picture doesn't change for more than 6 s (no b-roll, effect,
overlay or beat). Needs everything the individual scripts need, plus Pillow (and opentimelineio for export).
"""
import argparse
import numpy as np
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SK = HERE.parent
PY = sys.executable
sys.path.insert(0, str(HERE))
import encode  # noqa: E402  (high-quality encodes: WORK between steps, FINAL for delivery)
GRADE = "eq=brightness=0.02:contrast=0.96:saturation=0.92,colorbalance=rh=-0.01:bh=0.015"
# R26 low-key (measured 2026-12-10 on the R26 reel: deep blacks, clean neutral highlights, contrast p90-p10 225 of 255,
# saturation about half of R25's, mids a touch warm): an option, "grade": "lowkey". It suits a bright, evenly lit take;
# a dark take (median luma under 30) only gets darker, so check() warns there.
LOWKEY = ("curves=master='0/0 0.10/0.04 0.30/0.22 0.60/0.62 0.85/0.90 1/1',eq=saturation=0.82,"
          "colorbalance=rm=0.012:bm=-0.010:rh=-0.006:bh=0.008")
# Soft Glow grades (owner, 2026-12-12: "colour grading video with little soft glow"): a soft film curve (blacks lifted a
# touch, highlights eased), then a little highlight glow: a desaturated copy keeps only the bright parts (turban folds,
# white lines, prints, catchlights), is blurred and screened back at 0.45, like a light diffusion filter. Only the
# footage: the glass, words and paper scenes are laid on after it, so no glow ever touches type (§2, decision 3).
# "glow" is warm (cool shadows, warm highlights, for a warm room and skin); "glow-clean" is neutral and a little misty.
# "glow": 0.3-0.7 in edit.json sets the strength.
GLOW_COLOUR = {
    "glow": "eq=brightness=0.01:contrast=0.97:saturation=0.94,colorbalance=rs=-0.015:bs=0.025:rh=0.015:bh=-0.01",
    "glow-clean": "eq=brightness=0.012:contrast=0.97:saturation=0.9,colorbalance=rs=-0.01:bs=0.02:rm=-0.012:bm=0.008:rh=-0.005:bh=0.01",
}
FILM_CURVE = "curves=master='0/0.025 0.25/0.235 0.75/0.76 1/0.985'"


def glow_vf(kind, strength=0.45, tag="g"):
    """The Soft Glow grade as one -vf filtergraph (one input, one output); tag keeps labels unique in a bigger graph."""
    a, b, c, d = (f"[{tag}{x}]" for x in "abcd")
    return (f"{GLOW_COLOUR[kind]},{FILM_CURVE},split=2{a}{b};{b}hue=s=0.3,format=gbrp,"
            f"curves=all='0/0 0.55/0.04 0.85/0.5 1/1',gblur=sigma=30{c};{a}format=gbrp{d};"
            f"{d}{c}blend=all_mode=screen:all_opacity={float(strength):.2f}")


TR_SOUND = {"white": "swish", "flash": "swish", "soft": "whoosh", "focus": "whoosh", "flashin": "impact", "leak": "whoosh", "stripes": "swish"}


def grade_vf(e):
    """The take's grade: the soft studio grade (default), the R26 low-key option, a Soft Glow, or none ("grade": false)."""
    g = e.get("grade", True)
    if g in GLOW_COLOUR:
        return glow_vf(g, e.get("glow", 0.45))
    return LOWKEY if g == "lowkey" else (GRADE if g else "")
TONEMAP = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
HOOK, MIN_SHOT, MAX_SHOT, MIN_GAP, FX_MIN = 1.5, 1.0, 4.0, 1.0, 1.55
EFFECTS = ("orbit", "escape", "behind", "sticky", "wipe", "pullback", "scatter", "bgswap", "radio",   # fx.py (§4 G, H, K)
           "frames", "outline", "textbody",                                                      # R25, R27 options
           "colorpop", "spotlight", "ribbon", "silhouette", "dust", "bignum", "iconpop",           # R28/R29 options (2026-12-10)
           "across", "panel")
NEEDS_MATTE = ("escape", "bgswap", "behind", "frames", "outline", "textbody", "colorpop", "spotlight", "ribbon", "silhouette", "bignum", "panel")
# The R31 pro editor pack over footage (fx_pro.py, 2026-12-17): "effect": "pro-stack" and so on, the reference look by
# default ("theme"), the key colour from "accent" (a hex, or "auto" in edit.json: picked from the take, fresh per video)
PRO = ("pro-stack", "pro-bgsplit", "pro-bgcard", "pro-inset", "pro-circle", "pro-neon", "pro-headline", "pro-sweep", "pro-xray",
       # R33 (2026-12-20): Colour Stack, Stat Card, Line Doodle, Pointer Arrow, Zoom Blur Cut, Streak Whip
       "pro-colorstack", "pro-statcard", "pro-doodle", "pro-pointer", "pro-zoomcut", "pro-streak", "pro-burn", "pro-cardstage", "pro-rise",
       "pro-iconpeek", "pro-iconword",                          # Glass Icons with no card (glass_icons.py, 2027-01-01)
       "pro-topicscene", "pro-bwscene")                          # the depth covers, moving (depth_scene.py, 2027-01-01)
PRO_MATTE = ("pro-stack", "pro-bgsplit", "pro-bgcard", "pro-colorstack", "pro-rise", "pro-topicscene", "pro-bwscene", "pro-iconpeek")
DEPTH = ("pro-topicscene", "pro-bwscene")
PRO_ON_BROLL = ("pro-headline", "pro-sweep", "pro-xray", "pro-zoomcut", "pro-streak", "pro-burn")   # on a cutaway, or on the join into one
PRO_SHORT = ("pro-neon", "pro-sweep", "pro-xray", "pro-zoomcut", "pro-streak", "pro-burn", "pro-rise")         # a few frames: not held to FX_MIN
PRO_AT = ("sweep", "xray", "zoomcut", "streak", "burn")                # these take "at": the cut's time
PRO_TYPE = ("pro-colorstack", "pro-statcard", "pro-pointer", "pro-iconword")     # type and callouts on a phrase: short, and used often
PRO_KEYS = ("lines", "kicker", "key", "outline", "width", "top", "bottom", "opacity", "dim", "enter", "pull", "text", "y",
            "frames", "glow", "dir", "dur", "block", "after", "clip", "clip_in", "split", "labels", "tag", "place", "w",
            "card_y", "card_aspect", "tags", "d", "left", "right", "slant", "font", "theme", "accent", "icons", "label_at", "label_y", "front", "front_top", "front_h", "blend",
            # R33 (2026-12-20)
            "times", "anchor", "tuck", "overlap", "keyh", "texture", "shadow", "drift", "exit", "drain", "colors", "white_opacity", "finish", "value",
            "from", "unit", "label", "row", "source", "decimals", "card_colour", "color", "shape", "stroke", "scale", "side",
            "span", "from_pt", "to", "x", "fan", "wall", "lead", "chip", "objects", "bar")
PRO_FLAGS = ("light", "follow", "behind", "small")
# Blend Behind (blend.py behind, 2026-12-19, owner: "Also use blend behind"): big words one at a time in a blend mode,
# just above the head with their foot tucked behind it, the person in front; a few words, so not held to FX_MIN
BLEND = ("blend-behind",)
BLEND_KEYS = ("mode", "key", "key_colour", "only", "size", "fit", "track", "tuck", "base", "case", "font", "hold", "opacity")
RHYTHM_GAP = 6.0     # measured: the references change the picture every 1-2.5 s (motion pieces), 4-6 s (talking heads)
MOVES = {"whip": "Whip Slide", "aside": "Slide Aside and Back",    # slide.py (owner's OK, 2026-12-03)
         "glitch": "Glitch Cut", "flash": "Light Wipe"}             # R30 Glass UI style (owner, 2026-12-11)
CUT_MOVES = {"whip": (6, -0.1, "swish"), "glitch": (8, 0.0, "glitch"), "flash": (5, -0.12, "swish")}   # frames, sound offset, sound
SIG = json.loads((Path(__file__).resolve().parent.parent / "assets" / "signature.json").read_text(encoding="utf-8"))   # the signature set, decision 39


def move_info(m):
    """What a footage move adds: its span, its new pictures, its sounds (as slide.py cues them) and its words on screen."""
    if m.get("move") in CUT_MOVES:
        f0, off, snd = CUT_MOVES[m["move"]]
        at, n = float(m["at"]), int(m.get("frames", f0)) / 30
        return {"name": MOVES[m["move"]], "span": (at - n / 2, at + n / 2), "pics": [at], "sounds": [(at + off, snd)],
                "words": [], "label": MOVES[m["move"]] + (f" ({m.get('dir', 'left')})" if m["move"] == "whip" else "")}
    s, en, dur = float(m["start"]), float(m["end"]), float(m.get("dur", 0.4))
    ws = sorted(m.get("words", []), key=lambda w: float(w["at"]))
    text = " / ".join(str(w["text"]).replace("|", " ").upper() for w in ws)
    return {"name": MOVES["aside"], "span": (s, en), "pics": [s] + [float(w["at"]) for w in ws] + [en - dur],
            "sounds": [(s, "whoosh"), (en - dur, "whoosh")] + [(float(w["at"]), "tick") for w in ws[1:]],
            "words": [(float(ws[0]["at"]), en - dur / 2)] if ws else [], "label": MOVES["aside"] + (f": {text}" if text else "")}


def bname(b):
    """A b-roll's display name: the file, or the motion-kit scene it renders."""
    if b.get("template"):
        page, _, q = b["template"].partition("?")
        scene = dict(x.split("=", 1) for x in q.split("&") if "=" in x).get("scene")
        return page.replace(".html", "") + (f":{scene}" if scene else "")
    return Path(b["file"]).name


def die(msg):
    sys.exit(msg)


def cached(out, what):
    """True when a rendered graphic is already there: media() names each one by everything that made it (the page and
    its settings, the template, shared styles and scripts, looks, renderer, font, motion blur and supersampling), so
    the same name is the same picture (2026-12-17: every render drew every overlay again, the slowest part)."""
    p = Path(out)
    if p.is_file() and p.stat().st_size > 0:
        print(f"→ {what} (cached)")
        return True
    return False


def draw_graphic(out, args, what):
    """Render a graphic once, whole or not at all: it is drawn under a "part-" name and renamed when finished, so a render
    stopped half-way never leaves a broken file that the next one picks up as cached (2026-12-22)."""
    out = Path(out)
    if cached(out, what):
        return out
    part = out.with_name("part-" + out.name)
    run([*CJS(), args[0], "--out", part, *args[1:]], what)
    side = part.with_suffix(".sfx.json")
    if side.is_file():
        side.replace(out.with_suffix(".sfx.json"))
    part.replace(out)
    return out


def windowed(cur, nxt, t0, t1, make, what, mattes=(), pad=0.2):
    """Run a step on its own seconds only and copy the rest untouched (owner, 2026-12-22: "Improve skills to increase
    rendering speed and accuracy"): before, a 1 s effect decoded and encoded the whole film again, which is slow and
    costs a generation of quality everywhere. cur is split at the keyframes around t0-t1 (encode.WORK puts one on every
    second), make(clip, out, shift, mattes) returns the step's command for the clip, and the three parts are joined without encoding.
    The joined file must have exactly the frames cur has, else the step runs on the whole film as before.
    Returns the shift in seconds to add to the times the step wrote (its sounds, its word boxes)."""
    cur, nxt = Path(cur), Path(nxt)
    d = nxt.with_name("win-" + nxt.stem)
    sh = lambda c: subprocess.run([str(x) for x in c], capture_output=True, text=True)
    count = lambda f: int(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets",
                              "-of", "csv=p=0", f]).stdout.strip().strip(",") or 0)
    def whole():
        shutil.rmtree(d, ignore_errors=True)
        run(make(cur, nxt, 0.0, list(mattes)), what + " (whole film)")
        return 0.0
    st = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,has_b_frames,r_frame_rate", "-of", "json", cur])
    try:
        v = json.loads(st.stdout)["streams"][0]
    except (ValueError, KeyError, IndexError):
        return whole()
    flags = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=flags", "-of", "csv=p=0", cur]).stdout.split()
    N, keys = len(flags), [i for i, f in enumerate(flags) if f.startswith("K")]
    if v["codec_name"] != "h264" or v["has_b_frames"] or v["r_frame_rate"] != "30/1" or not keys:
        return whole()
    n0 = max([k for k in keys if k <= max(0, (t0 - pad) * 30)], default=0)
    n1 = min([k for k in keys if k >= (t1 + pad) * 30], default=N)
    if n1 - n0 > 0.7 * N:                                  # hardly shorter: the plain pass is simpler
        return whole()
    shutil.rmtree(d, ignore_errors=True); d.mkdir()
    a, n = n0 / 30, n1 - n0
    # a bare h264 stream has rounded times (0.033333 s); a frame would be skipped or doubled later without exact ones
    exact = ["-bsf:v", "setts=pts=N:dts=N:duration=1:time_base=1/30", "-video_track_timescale", "15360"]
    cuts = [str(k) for k in (n0, n1) if 0 < k < N]
    ok = sh(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", cur, "-map", "0:v:0", "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "segment",
             "-segment_frames", ",".join(cuts), "-segment_format", "h264", d / "p%d.h264"]).returncode == 0
    parts = sorted(d.glob("p*.h264"))
    if not ok or len(parts) != len(cuts) + 1:
        return whole()
    mid = 1 if n0 else 0
    clip = d / "clip.mp4"
    ok = sh(["ffmpeg", "-y", "-v", "error", "-nostdin", "-framerate", "30", "-i", parts[mid], "-c", "copy", *exact, clip]).returncode == 0
    if not ok or count(clip) != n:
        return whole()
    ms = []
    for i, m in enumerate(mattes):                          # half a frame early: the seek then lands on frame n0 exactly
        c = d / f"matte{i}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{max(0.0, a - 0.5 / 30):.4f}", "-i", m, "-frames:v", str(n), "-an",
             "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", c], "the matte for those seconds")
        ms.append(c)
    out = d / nxt.name
    run(make(clip, out, a, ms), f"{what} (only {a:.0f}-{n1 / 30:.0f} s redrawn)")
    if sh(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", out, "-map", "0:v:0", "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "h264", parts[mid]]).returncode:
        return whole()
    join = d / "join.h264"
    with open(join, "wb") as fh:
        for q in parts:
            with open(q, "rb") as part:
                shutil.copyfileobj(part, fh, 1 << 20)
    ok = sh(["ffmpeg", "-y", "-v", "error", "-nostdin", "-framerate", "30", "-i", join, "-i", cur, "-map", "0:v", "-map", "1:a?", "-c", "copy",
             *exact, "-movflags", "+faststart", nxt]).returncode == 0
    ts = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", nxt]).stdout.replace(",", " ").split()
    if not ok or ts != [str(i * 512) for i in range(N)]:      # every frame there, each on its exact 1/30 s
        print("   the joined file lost a frame: redoing the step on the whole film")
        return whole()
    for ext in (".sfx.json", ".boxes.json"):
        if out.with_suffix(ext).is_file():
            shutil.copy(out.with_suffix(ext), nxt.with_suffix(ext))
    shutil.rmtree(d, ignore_errors=True)
    return a


def run(cmd, what):
    print(f"→ {what}")
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        die(f"{what} failed:\n{(r.stdout + r.stderr)[-2500:]}")
    return r.stdout


def probe(path):
    if not Path(path).is_file():
        die(f"File not found: {path}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,color_transfer:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True)
    try:
        info = json.loads(r.stdout)
        dur = float(info["format"]["duration"])
    except (json.JSONDecodeError, KeyError, ValueError):
        die(f"Could not read {path}. Is it a video file?")
    st = info.get("streams", [])
    return {"dur": dur, "audio": any(s.get("codec_type") == "audio" for s in st),
            "hdr": any(s.get("color_transfer") in ("arib-std-b67", "smpte2084") for s in st)}


def page_duration(template):
    """Read window.__duration from a template page (headless), so overlays and the end card can be checked."""
    page, _, query = template.partition("?")
    path = SK / "templates" / page
    if not path.is_file():
        die(f"Template not found: templates/{page}")
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});"
          "const p=await b.newPage({viewport:{width:1080,height:1920}});"
          f"await p.goto('file://{path}{'?' + query if query else ''}');"
          "await p.waitForFunction(()=>window.__duration,null,{timeout:20000}).catch(()=>{});"
          "console.log(await p.evaluate(()=>window.__duration||0));await b.close();})();")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True).stdout.strip().splitlines()
    try:
        return float(out[-1])
    except (IndexError, ValueError):
        die(f"Could not read the length of templates/{page}.")


def load(path):
    path = Path(path).resolve()
    try:
        e = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as err:
        die(f"Could not read {path}: {err}")
    if "source" not in e:
        die("edit.json needs a \"source\": the speaker's take.")
    base = path.parent
    e["_base"], e["_path"] = base, path
    e["_src"] = (base / e["source"]).resolve()
    if "preset" not in e:                       # the signature set for new reels from 2027-01-02 (decision 39); a reel rendered before
        e["preset"] = "none" if (base / "timeline_work" / "09_music.mov").is_file() else "signature"      # keeps its own look on a patch
    if e["preset"] == "signature":              # its recipe fills what edit.json leaves out; anything set by hand wins
        for k, v in SIG["edit"].items():
            e.setdefault(k, v)
    if "scheme" not in e:                       # R33 is the default from 2026-12-20 (decision 37), but a reel rendered
        rec, done = base / "timeline_work" / "scheme.txt", base / "timeline_work" / "09_music.mov"   # before keeps its look
        e["scheme"] = rec.read_text().strip() if rec.is_file() else "house" if done.is_file() else "r33"   # on a patch
    if "glass_smoke" not in e:                  # medium smoke is the Glass UI default from 2026-12-22, but a reel rendered before
        rec, done = base / "timeline_work" / "smoke.txt", base / "timeline_work" / "09_music.mov"     # stays clear on a patch
        e["glass_smoke"] = float(rec.read_text()) if rec.is_file() else 0.0 if done.is_file() else 0.55
    GLASS_UI["smoke"] = float(e["glass_smoke"])
    GLASS_UI["border"] = float(e.get("glass_border", 1.0))   # 0 = real glass without its edge lines (2027-01-02)
    if "room_blur" not in e:                    # on by default from 2026-12-24; a reel rendered before keeps its sharp room on a patch
        rec, done = base / "timeline_work" / "room_blur.txt", base / "timeline_work" / "09_music.mov"
        e["room_blur"] = json.loads(rec.read_text()) if rec.is_file() else False if done.is_file() else "broll"
    # "need": a shot this video asks for that isn't here yet, such as an event, a place or an activity (decision 23,
    # owner 2026-12-10: "ask me to upload the relevant videos"). It stays out of the cut until the owner uploads it.
    e["_needs"] = [b for b in e.get("broll", []) if b.get("need") and not b.get("file") and not b.get("template")]
    e["broll"] = [b for b in e.get("broll", []) if b not in e["_needs"]]
    for b in e.get("broll", []):
        if b.get("layout") == "stack":          # Triple Stack (R26): "files" holds 2-3 clips, the first stands in as "file"
            if not 2 <= len(b.get("files") or []) <= 3:
                die(f"b-roll at {b.get('start')} s: a stack takes \"files\" with 2 or 3 clips.")
            b["files"] = [str((base / f).resolve()) for f in b["files"]]
            b["file"] = b["files"][0]
        if b.get("template"):
            b["_file"] = None                   # rendered by timeline.py render / export
        elif b.get("file"):
            b["_file"] = str((base / b["file"]).resolve())
        else:
            die(f"b-roll at {b.get('start')} s needs a \"file\" or a \"template\" (a motion-kit beat).")
    if e.get("words"):
        e["_words"] = (base / e["words"]).resolve()
    autos = [f for f in e.get("effects", []) if str(f.get("effect", "")).startswith("pro-") and f.get("colors", e.get("colors")) == "auto"]
    if autos:                           # "colors": "auto" (owner, 2026-12-22): on the edit or on one effect; read from
        import fx_pro                   # the take once, so every word in the reel gets the same red and blue
        e["_roles"] = fx_pro.auto_roles(e["_src"])
        for f in autos:
            f["colors"] = ",".join(f"{k}={v}" for k, v in e["_roles"]["colors"].items())
    if e.get("accent") == "auto":       # owner, 2026-12-17: "Auto adjust the colour scheme too", "To give fresh looks"
        import fx_pro
        hist, reel = fx_pro.palette_history(), Path(e.get("out", "final.mp4")).stem
        own = [x for x in hist if x.get("reel") == reel]
        if own:                         # a re-render or patch of this reel keeps the colour it was delivered in
            e["_accent"], e["_accent_name"] = own[-1]["accent"], own[-1].get("name", "")
        else:                           # a fresh look: skip the last two other reels' keys
            recent = [x["accent"] for x in hist if x.get("reel") != reel][-2:]
            pick = fx_pro.auto_palette(e["_src"], recent)
            e["_accent"], e["_accent_name"], e["_accent_table"] = pick["accent"], pick["name"], pick["table"]
    elif e.get("accent"):
        e["_accent"], e["_accent_name"] = e["accent"], e["accent"]
    if e.get("_accent"):                # the R31 UI pieces take the same key colour
        from urllib.parse import quote
        for item in e.get("overlays", []) + [b for b in e.get("broll", []) if b.get("template")]:
            if item["template"].startswith("pro-kit.html") and "accent=" not in item["template"]:
                item["template"] += ("&" if "?" in item["template"] else "?") + "accent=" + quote(e["_accent"])
    global CARD_FONT
    if "font" not in e:     # the house face, fonts.json "default": Inter Display since 2026-12-14 (it replaced Inter);
        import fonts        # the R33 scheme (default since 2026-12-20, owner: "Typography style with same style"): Outfit
        e["font"] = fonts.registry().get("default", "inter")   # one font everywhere since 2026-12-24 (Inter Display, close)
    keys = [k for k in (e.get("font"), (e.get("captions") or {}).get("font")) if k]
    if keys:
        import fonts
        F = {k: fonts.get(k) for k in keys}             # an unknown key stops here, naming the ones there are
        k = e.get("font")
        CARD_FONT = k if k and k != "inter" and F[k]["cards"] else None
    if e.get("type") == "sky":      # Sky Type (R26, owner 2026-12-10): every template's display words, and the words
        def sky(u):                 # behind the head and in a Frame Escape, take R26's sky-blue grade and Bebas face
            return u if "type=" in u else u + ("&" if "?" in u else "?") + "type=sky"
        for item in e.get("overlays", []) + [b for b in e.get("broll", []) if b.get("template")] + \
                [x for x in (e.get("endcard"), e.get("hook")) if isinstance(x, dict) and x.get("template")]:
            item["template"] = sky(item["template"])
        for f in e.get("effects", []):
            if f.get("effect") in ("behind", "escape", "panel") and not f.get("color"):
                f["color"] = "sky"
        for m in e.get("moves", []):            # the Slide Aside word too (2026-12-14)
            if m.get("move") == "aside" and not m.get("color"):
                m["color"] = "sky"
    return e


def check(e, motion=False):
    info = probe(e["_src"])
    D = info["dur"]
    issues = []

    def bad(level, msg):
        issues.append((level, msg))

    if e.get("look", "liquid") not in LOOKS:
        bad("FAIL", f"look \"{e.get('look')}\": use one of {', '.join(LOOKS)} (timeline.py looks edit.json shows them)")
    if e.get("scheme", "r33") not in ("r33", "house"):
        bad("FAIL", f"scheme \"{e.get('scheme')}\": \"r33\" (default since 2026-12-20, decision 37) or \"house\" (the earlier look)")
    if e.get("font") and e["font"] != "inter" and not CARD_FONT:
        bad("WARN", f"font \"{e['font']}\" is for captions only: the cards stay in Inter (fonts.json)")
    if cap_font(e):
        import fonts
        if fonts.get(cap_font(e))["kind"] == "serif":
            bad("WARN", f"caption font \"{cap_font(e)}\" is a serif: it sets aside 'no serif words in captions' "
                        "(decision 6), so only on the owner's pick")
    for b in e.get("_needs", []):
        bad("WARN", f"b-roll {b['start']:.2f}-{b['end']:.2f}: needs footage from the owner: {b['need']} (ask them to "
                    f"upload it; until then the speaker stays on screen; decision 23)")
    for b in e.get("broll", []):
        if b.get("transition") in ("flashin", "leak"):
            bad("WARN", f"b-roll {b['start']:.2f}: {'Flash In' if b['transition'] == 'flashin' else 'Light Leak'} is an R26 option that "
                        "sets aside §5's no-flash / no-light-leak default: keep it only on the owner's pick")
    if e.get("grade") == "lowkey" and Path(e.get("_src", "")).is_file():
        try:
            import numpy as np
            sp_ = encode.probe(e["_src"])
            lum = [np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{sp_['dur'] * k:.2f}", "-i", e["_src"], "-frames:v", "1",
                                                 "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout,
                                  np.uint8).mean() for k in (0.25, 0.5, 0.75)]
            if lum and min(lum) < 30:
                bad("WARN", f"grade lowkey on a dark take (median luma {min(lum):.0f} of 255): the R26 low-key grade only darkens it; "
                            "keep the soft studio grade, or light the take brighter")
        except Exception:
            pass
    br = sorted(e.get("broll", []), key=lambda b: b["start"])
    for i, b in enumerate(br):
        tag = f"b-roll {b['start']:.2f}-{b['end']:.2f} ({bname(b)})"
        if b.get("template"):
            b["_dur"] = page_duration(b["template"])
            if b["end"] - b["start"] > b["_dur"] + 0.05:
                bad("WARN", f"{tag}: the beat lasts {b['_dur']:.2f} s, so its last frame holds; shorten the slot or add &hold=")
        elif not all(Path(f).is_file() for f in b.get("files") or [b["_file"]]):
            bad("FAIL", f"{tag}: file not found" + (" (one of the stack's files)" if b.get("files") else ""))
        split = b.get("layout") == "split"   # Split Stack (R25): the face stays on screen below the example
        if b["start"] < HOOK and not e.get("continues") and not split:   # "continues": true = a middle part of a longer reel (no hook here)
            bad("FAIL", f"{tag}: inside the {HOOK:g} s hook, which shows the speaker")
        top = 8.0 if split else MAX_SHOT
        flick = bool(b.get("flick"))          # R25 flicks: one frame to 1 s, at most 3 a second (WCAG 2.3.1)
        if flick:
            if sum(1 for o in br[:i] if o.get("flick") and b["start"] - 1.0 < o["start"] <= b["start"]) >= 3:
                bad("FAIL", f"{tag}: a 4th flick within 1 s (at most 3 a second, photosensitivity)")
        elif not MIN_SHOT <= b["end"] - b["start"] <= top:
            bad("WARN" if b["end"] - b["start"] > top else "FAIL", f"{tag}: {b['end'] - b['start']:.2f} s (shots are 1-{top:g} s)")
        if b["end"] > D:
            bad("FAIL", f"{tag}: ends after the take ({D:.2f} s)")
        if i and b["start"] - br[i - 1]["end"] < (0 if split or flick or br[i - 1].get("layout") == "split" or br[i - 1].get("flick") else MIN_GAP):
            bad("FAIL", f"{tag}: less than {MIN_GAP:g} s of the speaker after the previous shot")
    share = sum(b["end"] - b["start"] for b in br if b.get("layout") != "split") / D if D else 0
    if share > 0.45:
        bad("WARN", f"b-roll covers {share:.0%} of the take (keep it under about 45%)")
    seen = {}
    for f in e.get("effects", []):
        tag = f"{f.get('effect')} {f['start']:.2f}-{f['end']:.2f}"
        if f.get("effect") not in EFFECTS + PRO + BLEND:
            bad("FAIL", f"{tag}: effect must be one of {', '.join(EFFECTS + PRO + BLEND)}")
        if (f.get("effect") not in PRO_SHORT + BLEND + PRO_TYPE and f["end"] - f["start"] < FX_MIN) or f["end"] > D or f["start"] < 0:
            bad("FAIL", f"{tag}: needs at least {FX_MIN} s inside the take")
        if f.get("effect") not in PRO_ON_BROLL and any(b["start"] < f["end"] and f["start"] < b["end"] for b in br):
            bad("FAIL", f"{tag}: overlaps b-roll; effects follow the speaker, who isn't on screen then")
        if f.get("effect") in NEEDS_MATTE and f.get("matte") in (None, "head"):
            bad("FAIL", f"{tag}: needs \"matte\": \"wall\" or a cut-out / matte video")
        if f.get("effect") in BLEND:
            if not blend_words(e, f):
                bad("FAIL", f"{tag}: needs word timings: \"words\": a words.json (or <take>.words.json next to edit.json)")
            for c in caption_cues(e):     # the big words carry the line: a caption hands over to them (decision 6)
                if c[0] < f["end"] - 0.05 and f["start"] + 0.05 < c[1]:
                    bad("WARN", f"{tag}: caption {c[2]!r} ({c[0]:.2f}-{c[1]:.2f}) shows with the blend words; end it before them")
        if (f.get("effect") in PRO_MATTE + BLEND or f.get("effect") == "pro-inset" and f.get("behind")) and f.get("matte") in ("wall", "head"):
            bad("FAIL", f"{tag}: needs a matte video (\"matte\": a file, or leave it out to make one)")
        if f.get("effect") in ("pro-stack",) and not f.get("lines"):
            bad("FAIL", f"{tag}: Tall Stack needs \"lines\": \"LINE|LINE\"")
        if f.get("effect") == "pro-colorstack" and not f.get("lines"):
            bad("FAIL", f"{tag}: Colour Stack needs \"lines\": \"lead|key:red|...\" (text:colour:size:entry[:front])")
        if f.get("effect") == "pro-statcard" and (f.get("value") is None or not f.get("source")):
            bad("FAIL", f"{tag}: a Stat Card needs \"value\" and \"source\" (every number has a unit and a source, rule 9)")
        if f.get("effect") in ("pro-iconpeek", "pro-iconword"):
            lib = (HERE.parent / "assets/glass-icons.js").read_text(); ic = [x.split(":") for x in str(f.get("icons") or "").split("|") if x]
            if not 1 <= len(ic) <= (3 if f["effect"] == "pro-iconpeek" else 1) or any(not re.search(rf"^\s+{re.escape(w)}:\s+\{{", lib, re.M) for x in ic for w in x):
                bad("FAIL", f"{tag}: \"icons\" is name:colour from assets/glass-icons.js, such as tub:redblue (1 to 3 split by | from behind, one with a word)")
            if f["effect"] == "pro-iconword" and not f.get("text"):
                bad("FAIL", f"{tag}: needs \"text\" (the word beside the icon)")
        if f.get("effect") in DEPTH:
            first = f["start"] + float(str(f.get("times", "0")).split(",")[0])
            for c in caption_cues(e):             # its words are the caption
                if c[0] < f["end"] - 0.05 and first + 0.05 < c[1]:
                    bad("WARN", f"{tag}: caption {c[2]!r} ({c[0]:.2f}-{c[1]:.2f}) shows with the scene's own words; take it out")
            said = " ".join(str(f.get(k, "")) for k in ("lead", "text", "chip")).lower()
            if re.search(r"nakli|fake|duplicate", said) and any(not (HERE.parent / f"assets/props3d/{q}.png").is_file() for q in str(f.get("objects") or "scoop").split("|")):
                bad("FAIL", f"{tag}: a real brand beside \"nakli\" reads as calling that brand fake: use capsule, scoop or dumbbell")
        if f.get("effect") in ("pro-neon", "pro-headline", *DEPTH) and not f.get("text"):
            bad("FAIL", f"{tag}: needs \"text\"")
        if f.get("effect") in ("pro-inset", "pro-bgcard") and not f.get("clip"):
            bad("FAIL", f"{tag}: needs \"clip\" (the b-roll inside it)")
        if f.get("effect") in ("pro-sweep", "pro-xray") and not any(abs(b[k] - f.get("at", f["start"])) < 0.05 for b in br for k in ("start", "end")):
            bad("WARN", f"{tag}: a Pixel Sweep or X-ray Flash sits on a join: put \"at\" on a b-roll start or end")
        if f.get("effect") == "bignum" and not (f.get("word") and f.get("text")):
            bad("FAIL", f"{tag}: a big number needs \"word\" (the number) and \"text\" (its unit)")
        if f.get("effect") == "bignum" and not f.get("source"):
            bad("FAIL", f"{tag}: a big number needs \"source\" (rule 9: every number has a source)")
        if f.get("effect") == "dust" and not f.get("word"):
            bad("FAIL", f"{tag}: Dust Out needs \"word\"")
        if f.get("glass") is not None and (f.get("glass") not in ("clear", "red") or
                                           f.get("effect") not in ("behind", "bignum", "across", "spotlight", "ribbon", "dust")):
            bad("FAIL", f"{tag}: \"glass\" (Glass Type) is \"clear\" or \"red\", on behind, bignum, across, spotlight, ribbon or dust")
        if f.get("scheme") is not None and f.get("scheme") not in ("white", "house"):
            bad("FAIL", f"{tag}: \"scheme\" is white (default) or house")
        if f.get("red") is not None and f.get("red") not in ("blush", "light", "bright", "deep", "wine"):
            bad("FAIL", f"{tag}: \"red\" is blush, light, bright, deep or wine (default: picked for the room)")
        if f.get("opacity") is not None and not (isinstance(f["opacity"], (int, float)) and 0.2 <= f["opacity"] <= 1):
            bad("FAIL", f"{tag}: \"opacity\" is 0.2-1 (default 0.7, owner 2026-12-10; 1 = solid)")
        if f.get("effect") == "iconpop" and not 2 <= len([w for w in str(f.get("words", "")).split(",") if w.strip()]) <= 4:
            bad("FAIL", f"{tag}: Icon Pop needs 2-4 \"words\", e.g. \"Sleep,Water,Protein\"")
        if f.get("effect") == "across" and not 2 <= len([w for w in str(f.get("words", "")).split(",") if w.strip()]) <= 4:
            bad("FAIL", f"{tag}: Words Across needs 2-4 \"words\", e.g. \"THAT'S,A,MYTH\"")
        if f.get("effect") == "panel" and not all(len(p.split("|")) == 2 for p in str(f.get("text", "")).split(";") if p.strip()) or \
                f.get("effect") == "panel" and not f.get("text"):
            bad("FAIL", f"{tag}: Side Panel needs \"text\": \"small line|BIG LINE\" (one or two pairs, \";\" between)")
        if f.get("effect") == "sticky" and not f.get("text"):
            bad("FAIL", f"{tag}: a sticker needs \"text\"")
        if f.get("effect") == "scatter" and len([w for w in str(f.get("words", "")).split(",") if w.strip()]) != 2:
            bad("FAIL", f"{tag}: depth scatter needs two words, e.g. \"words\": \"Label,first\"")
        for key in ("bg", "before", "matte"):
            v = f.get(key)
            if v and v not in ("wall", "head", "stage", "blur") and not (e["_base"] / v).is_file():
                bad("FAIL", f"{tag}: {key} file not found: {v}")
        seen[f.get("effect")] = seen.get(f.get("effect"), 0) + 1
    for k, n in seen.items():
        if n > 1 and k not in BLEND + PRO_TYPE and not (k == "pro-burn" and n <= 3):   # Blend Behind and the Colour Stack are type styles: they may carry
                                                  # every phrase (2026-12-19, 2026-12-20); the Stat Card one per number
            bad("WARN", f"{k} is used {n} times; use each effect at most once per reel")
    ov = []
    for o in e.get("overlays", []):
        d = page_duration(o["template"])
        o["_dur"] = d
        ov.append((o["start"], o["start"] + d, o["template"]))
        if o.get("behind") and not (e["_base"] / o["behind"]).is_file():
            bad("FAIL", f"overlay {o['template'][:40]}: \"behind\" needs the person matte video (person_cutout.py --matte-out): {o['behind']} not found")
        if o["start"] + d > D + 0.05:
            bad("WARN", f"overlay {o['template']} runs to {o['start'] + d:.2f} s, past the take ({D:.2f} s); it is cut there")
    ov.sort()
    stacked = {o["template"] for o in e.get("overlays", []) if o.get("stack")}
    for a, b in zip(ov, ov[1:]):
        if b[0] < a[1]:   # "stack": true on an overlay meant to share the screen (Headline Wall under the chest while a caption runs)
            st = a[2] in stacked or b[2] in stacked
            bad("WARN" if st else "FAIL", f"overlays overlap{' (stacked on purpose: check on the stills that they never touch)' if st else ''}: "
                f"{a[2][:60]} until {a[1]:.2f} s and {b[2][:60]} from {b[0]:.2f} s")
    cuts, spans, mpics = [float(x) for x in e.get("cuts", [])], [], set()
    style, pages = e.get("style"), [Path(str(o.get("template", "")).split("?")[0]).name for o in e.get("overlays", [])]
    if style is None:
        bad("WARN", "ask the owner the style before the render (decision 25): Glass UI or House Liquid Glass, with the style "
                    "sheet (timeline.py styles); then set \"style\": \"glass-ui\" or \"house\"")
    elif style not in STYLES:
        bad("FAIL", f"\"style\": \"{style}\" is not a style: use \"glass-ui\" or \"house\"")
    elif style == "house" and ("glass-ui.html" in pages or any(m.get("move") in ("glitch", "flash") for m in e.get("moves", []))):
        bad("WARN", "House style picked: no glass-ui.html scenes, and no Glitch Cut or Light Wipe (§5) unless the owner asks")
    tricks = [m["move"] for m in e.get("moves", []) if "mv:" + str(m.get("move")) in SIG["tricks"]] + \
             [f["effect"] for f in e.get("effects", []) if "fx:" + str(f.get("effect")) in SIG["tricks"] or f.get("drain") is not None]
    if len(tricks) > SIG["trick_limit"]:          # attention tricks tire the viewer and cheapen a health message (decision 39)
        bad("FAIL" if e.get("preset") == "signature" else "WARN", f"{len(tricks)} attention tricks ({', '.join(tricks)}): at most "
            f"{SIG['trick_limit']} a reel (Glitch Cut, Light Wipe, Streak Whip, Zoom Blur Cut, Burn Change, Pixel Sweep, X-ray Flash, Colour Drain)")
    if e.get("preset") == "signature" and sum(1 for m in e.get("moves", []) if m.get("move") == "whip") > SIG["most"]["mv:whip"]:
        bad("WARN", f"more than {SIG['most']['mv:whip']} Whip Slides: the signature set keeps them for the 2 biggest topic changes")
    for kind, most in (("glitch", 2), ("flash", 1)):                # R30 used 2 Glitch Cuts and 1 Light Wipe in 56 s
        if sum(1 for m in e.get("moves", []) if m.get("move") == kind) > most:
            bad("WARN", f"more than {most} {MOVES[kind]}{'s' if most > 1 else ''} in one reel (Glass UI style, decision 25)")
    for m in e.get("moves", []):
        if m.get("move") not in MOVES or ("at" not in m if m.get("move") in CUT_MOVES else not {"start", "end"} <= set(m)):
            bad("FAIL", f"move {m}: use {{\"move\": \"whip\" (or \"glitch\", \"flash\"), \"at\": t}} or {{\"move\": \"aside\", \"start\": a, \"end\": b, \"words\": [...]}}")
            continue
        mi = move_info(m); a, b = mi["span"]; tag = f"{mi['name']} {a:.2f}-{b:.2f}"
        mpics |= set(mi["pics"])
        if a < 0 or b > D:
            bad("FAIL", f"{tag}: outside the take (0-{D:.2f} s)")
        if m["move"] in CUT_MOVES:
            if m["move"] == "whip" and not 4 <= int(m.get("frames", 6)) <= 8:
                bad("WARN", f"{tag}: a whip slide takes 4-8 frames (R3: 4-6)")
            if not cuts or min(abs(c - float(m["at"])) for c in cuts) > 0.1:
                bad("WARN", f"{tag}: a {mi['name'].lower()} belongs on a join between two takes (list it in \"cuts\"); here it moves one shot")
        else:
            dur, words = float(m.get("dur", 0.4)), m.get("words", [])
            if not words:
                bad("FAIL", f"{tag}: needs \"words\": [{{\"text\": \"Weight|training\", \"at\": t}}] (the open side is for one big word)")
            if b - a < 2 * dur + 0.8:
                bad("FAIL", f"{tag}: needs at least {2 * dur + 0.8:.1f} s (out, a word to read, back)")
            if not 0.25 <= float(m.get("shift", 0.32)) <= 0.45:
                bad("WARN", f"{tag}: shift {m.get('shift')} (0.25-0.45 keeps the face in the picture and room for the word)")
            for w in words:
                lines = [x for x in str(w.get("text", "")).split("|") if x.strip()]
                if not lines or len(lines) > 2 or max(len(x.strip()) for x in lines) > 14:
                    bad("FAIL", f"{tag}: \"{w.get('text')}\": one or two lines of at most 14 letters (\"|\" breaks the line)")
                if not a <= float(w.get("at", -1)) <= b - dur - 0.5:
                    bad("WARN", f"{tag}: the word \"{w.get('text')}\" at {w.get('at')} s should land between {a:.2f} and {b - dur - 0.5:.2f} s")
            for c in cuts:
                if a < c < b:
                    bad("FAIL", f"{tag}: crosses the join at {c:.2f} s; keep a slide aside inside one take")
            for c in (e.get("lockups") or {}).get("cues", []):
                if c["start"] < b and a < c["end"]:
                    bad("WARN", f"{tag}: the lockup \"{c.get('punch')}\" runs at the same time; one big word at a time")
        if any(x["start"] < b and a < x["end"] for x in br):
            bad("FAIL", f"{tag}: overlaps b-roll; the moves need the speaker on screen")
        if any(f["start"] < b and a < f["end"] for f in e.get("effects", [])):
            bad("FAIL", f"{tag}: overlaps an effect; give each its own time")
        for oa, ob, tpl in ov:
            if oa < b and a < ob and not whips_out(tpl, oa, a, b):
                bad("WARN", f"{tag}: the overlay {tpl.split('?')[0]} would stay still over the moving picture")
        spans.append((a, b, tag))
    spans.sort()
    for x, y in zip(spans, spans[1:]):
        if y[0] < x[1]:
            bad("FAIL", f"moves overlap: {x[2]} and {y[2]}")
    events = sorted({0.0, D} | {x for b in br for x in (b["start"], b["end"])} | {f["start"] for f in e.get("effects", [])}
                    | {x for a, b, _ in ov for x in (a, min(b, D))}
                    | {o["start"] + float(x) for o in e.get("overlays", []) for x in o.get("beats", [])}   # an element added = new picture
                    | {f["start"] + float(x) for f in e.get("effects", []) for x in f.get("beats", [])}   # moments inside an effect (2026-12-19)
                    | {f["start"] + float(x) for f in e.get("effects", []) if f.get("effect") == "pro-colorstack"
                       for x in str(f.get("times", "")).split(",") if x.strip()}     # each Colour Stack line landing (2026-12-20)
                    | {b["start"] + float(x) for b in br for x in b.get("beats", [])}   # moments inside a template beat (2026-12-12)
                    | {c[k] for c in (e.get("lockups") or {}).get("cues", []) for k in ("start", "fill") if k in c}   # caption swaps and fills
                    | {float(x) for x in e.get("cuts", [])}                     # the joins between clips (jump cuts)
                    | {x for x in mpics if 0 <= x <= D})                        # whips and slides
    for a, b in zip(events, events[1:]):
        if b - a > RHYTHM_GAP:
            bad("WARN", f"{b - a:.1f} s with no new picture ({a:.1f}-{b:.1f} s): add a b-roll, an effect, an overlay or a "
                        "motion-kit beat (the references change the picture every 1-2.5 s; a talking head every 4-6 s)")
    for s in e.get("sfx", []):
        if not 0 <= s["t"] < D:
            bad("FAIL", f"SFX {s.get('sfx')} at {s['t']} s is outside the take")
    for c in (e.get("lockups") or {}).get("cues", []):
        if not (0 <= c.get("start", -1) < c.get("end", -1) <= D + 0.05) or not c.get("punch"):
            bad("FAIL", f"lockup \"{c.get('lead', '')} / {c.get('punch', '')}\": needs a punch and start < end inside the take")
        elif not c["start"] <= c.get("fill", c["start"]) <= c["end"]:
            bad("WARN", f"lockup \"{c['punch']}\": its fill time is outside the caption")
        else:   # it fades out over 0.12 s after "end": gone before a b-roll or a whip, or it sits still over the change
            gone = c["end"] + 0.12
            for t, what in [(b["start"], f"the b-roll {bname(b)}") for b in br] + [(a, tag) for a, _, tag in spans]:
                if c["start"] < t < gone:
                    bad("WARN", f"lockup \"{c['punch']}\": still fading out ({c['end']:.2f}-{gone:.2f} s) when {what} starts "
                                f"at {t:.2f} s; end it by {t - 0.12:.2f} s")
    m = e.get("music")
    if m:
        if not isinstance(m, dict):
            bad("FAIL", 'music: an object, e.g. {"mood": "drama", "under": 14}')
        elif m.get("file") and not (e["_base"] / m["file"]).is_file():
            bad("FAIL", f"music file {m['file']} is missing")
        elif not m.get("file") and m.get("mood", "drama") not in ("calm", "drama", "energy", "acoustic", "acoustic-drama", "neon"):
            bad("FAIL", f"music mood \"{m.get('mood')}\": calm, drama, energy, acoustic, acoustic-drama or neon (score.py)")
        elif not 8 <= float(m.get("under", 14)) <= 26:
            bad("WARN", f"music {m.get('under')} dB under the voice: the house range is 11 (energy), 14 (drama) to 18-22 (calm)")
        if m.get("punches") is not None and not m.get("file"):
            pu = music_punches(e)
            if m["punches"] != "drums" and not isinstance(m["punches"], list):
                bad("FAIL", 'music punches: a list of seconds, or "drums" (every drum cue in "sfx")')
            for a, b in zip(pu, pu[1:]):
                if b - a < 2.5:
                    bad("WARN", f"music punches at {a:g} and {b:g} s are {b - a:.2f} s apart: keep 2.5 s or more, or the hits stop landing")
    if e.get("bg_grade") and e["bg_grade"] not in ("medium", "strong", "max"):
        bad("FAIL", f"bg_grade \"{e['bg_grade']}\": medium, strong or max")
    if e.get("bg_matte") and not (e["_base"] / e["bg_matte"]).is_file():
        bad("FAIL", f"bg_matte {e['bg_matte']} is missing (leave it out and the render makes one)")
    if e.get("captions") and not e.get("_words"):
        bad("FAIL", "captions need \"words\": word timings (Whisper, WhisperAI, or a timed transcript)")
    import preflight                                 # the mistakes that once reached the owner (2026-12-25)
    for lv, tx in preflight.problems(e):
        bad(lv, tx)
    if e.get("endcard"):
        e["endcard"]["_dur"] = page_duration(e["endcard"]["template"]) - float(e["endcard"].get("from", 0))
    moments = []
    if motion:
        r = subprocess.run([PY, HERE / "motion_track.py", e["_src"], "--json", e["_base"] / "motion.json"], capture_output=True, text=True)
        if r.returncode == 0:
            moments = json.loads((e["_base"] / "motion.json").read_text())["moments"]
    png = e["_path"].with_suffix(".timeline.png")
    draw(e, D, br, ov, moments, png)
    return D, info, issues, png


def draw(e, D, br, ov, moments, out):
    from PIL import Image, ImageDraw, ImageFont
    end = e.get("endcard", {}).get("_dur", 0)
    total = D + max(0, end - 0.4)
    W, left, right, row, top = 1800, 210, 40, 74, 92
    rows = ["Speaker", "B-roll", "Effects", "Overlays", "Captions", "SFX", "Moments"]
    H = top + row * len(rows) + 60
    im = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(im)

    def font(size, bold=False):
        for f in (("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf" if bold else "/usr/share/fonts/opentype/inter/Inter-Regular.otf"),
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            if Path(f).is_file():
                return ImageFont.truetype(f, size)
        return ImageFont.load_default()
    f12, f14, f18, f24 = font(13), font(15), font(18, True), font(26, True)
    X = lambda t: left + (W - left - right) * t / total
    ink, slate, mist, ice, orange = "#202B38", "#596879", "#8290A0", "#EAF0F6", "#D30204"
    d.text((24, 22), f"Edit timeline · {Path(e['source']).name} · {total:.1f} s", font=f24, fill=ink)
    for t in range(0, int(total) + 1):
        x = X(t)
        d.line((x, top - 10, x, H - 50), fill="#EEF2F6" if t % 5 else "#DCE3EA", width=1)
        if t % (1 if total <= 20 else 5) == 0:
            d.text((x - 6, H - 44), f"{t}s", font=f12, fill=mist)
    if not e.get("continues"):                                   # a middle part of a longer reel has no hook
        d.rectangle((X(0), top - 14, X(HOOK), top - 8), fill=orange)
        d.text((X(0) + 4, top - 34), "hook: speaker only", font=f12, fill=orange)

    def block(r, a, b, label, fill, fg=ink, outline=None):
        y = top + r * row
        d.rounded_rectangle((X(a), y + 10, max(X(b), X(a) + 4), y + row - 10), 10, fill=fill, outline=outline, width=2)
        if X(b) - X(a) > 40:
            d.text((X(a) + 8, y + row / 2 - 9), label, font=f14, fill=fg)
    for r, name in enumerate(rows):
        y = top + r * row
        d.line((24, y + row, W - right, y + row), fill="#F1F4F8")
        d.text((24, y + row / 2 - 11), name, font=f18, fill=ink)
    block(0, 0, D, Path(e["source"]).name, "#DCE3EA")
    if end:
        block(0, D - 0.4, total, "end card + logo", ice, outline=orange)
    for b in br:
        block(1, b["start"], b["end"], f"{bname(b)} · {b.get('transition', 'cut')}", ice, outline=orange if b.get("template") else "#C9D5E2")
    for f in e.get("effects", []):
        block(2, f["start"], f["end"], f"{f['effect']}" + (f" · {f['words']}" if f.get("words") else ""), orange, fg="#FFFFFF")
    for m in e.get("moves", []):
        if m.get("move") in MOVES:
            mi = move_info(m)
            block(2, *mi["span"], mi["label"], ink, fg="#FFFFFF")
    for a, b, tpl in ov:
        block(3, a, min(b, D), tpl.split("?")[0].replace(".html", ""), "#596879", fg="#FFFFFF")
    if e.get("_words") and Path(e["_words"]).is_file():
        sys.path.insert(0, str(HERE))
        from captions import load_words
        words, _ = load_words(Path(e["_words"]))
        y = top + 4 * row
        for w in words:
            if w["start"] < D:
                d.rectangle((X(w["start"]), y + 22, X(min(w["end"], D)), y + row - 22), fill="#C9D5E2")
        cap = e.get("captions", {})
        d.text((X(0) + 6, y + 4), f"captions · {cap.get('position', 'auto')}" + (" · blur band when needed" if cap.get("blur") else ""), font=f12, fill=slate)
    sfx_marks = [(s["t"], s["sfx"]) for s in e.get("sfx", [])] + \
                [(b["start"], TR_SOUND[b["transition"]]) for b in br if b.get("transition") in TR_SOUND] + \
                [(f["start"] + 0.25, "whoosh") for f in e.get("effects", []) if f["effect"] != "radio"] + \
                [s for m in e.get("moves", []) if m.get("move") in MOVES for s in move_info(m)["sounds"]]
    for t, name in sorted(sfx_marks):
        x, y = X(t), top + 5 * row + row / 2
        d.polygon([(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], fill=orange)
        d.text((x + 12, y - 8), name, font=f12, fill=slate)
    for k, m in enumerate(moments):
        x, y = X(m["t"]), top + 6 * row + row / 2 - 8
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ink if m["type"] == "gesture" else slate)
        d.text((x - 20, y + 8 + 14 * (k % 2)), m["type"].replace("_", " "), font=f12, fill=mist)   # alternate rows so labels don't collide
    im.save(out)


def clean(obj):
    """edit.json without this script's private keys (those starting with _)."""
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [clean(v) for v in obj]
    return obj


def editor(e, motion=False):
    """A drag-and-drop timeline page for this edit: only timing and content can change, the style can't."""
    import base64
    D, info, issues, png = check(e, motion)
    every = max(0.5, round(D / 40, 2))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(e["_src"]), "-vf", f"fps=1/{every},scale=54:96:force_original_aspect_ratio=increase,crop=54:96",
                          "-c:v", "mjpeg", "-q:v", "6", "-f", "image2pipe", "-"], capture_output=True).stdout
    thumbs = ["data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8" + part).decode() for part in raw.split(b"\xff\xd8")[1:]]
    words = []
    if e.get("_words") and Path(e["_words"]).is_file():
        sys.path.insert(0, str(HERE))
        from captions import load_words
        words = [{"text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in load_words(Path(e["_words"]))[0]]
    moments = json.loads((e["_base"] / "motion.json").read_text())["moments"] if motion and (e["_base"] / "motion.json").is_file() else []
    lib = sorted({str(p.relative_to(e["_base"])) for p in (e["_base"] / "broll").glob("*")
                  if p.suffix.lower() in (".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png", ".webp")} | {b["file"] for b in e.get("broll", []) if b.get("file")})
    sys.path.insert(0, str(HERE))
    from sfx import KIT
    data = {"name": Path(e["source"]).name, "D": round(D, 3), "endcard": round(e.get("endcard", {}).get("_dur", 0), 3),
            "edit": clean({k: v for k, v in e.items()}), "words": words, "moments": moments,
            "thumbs": {"every": every, "images": thumbs}, "library": lib,
            "overlayDur": {o["template"]: round(o["_dur"], 3) for o in e.get("overlays", [])}, "kit": list(KIT),
            "rules": {"hook": HOOK, "minShot": MIN_SHOT, "maxShot": MAX_SHOT, "minGap": MIN_GAP, "fxMin": FX_MIN, "maxShare": 0.45}}
    page = (SK / "templates" / "timeline-editor.html").read_text()
    out = e["_path"].with_suffix(".editor.html")
    out.write_text(page.replace("/*EDIT_DATA*/", json.dumps(data).replace("</", "<\\/")))
    return out, issues


def reframe(e, info, work):
    """The take at 1080x1920, 30 fps, with the soft studio grade (HDR tone-mapped): the base every track sits on."""
    cur = work / "01_graded.mp4"
    sp = encode.probe(e["_src"])
    vf = (TONEMAP if info["hdr"] else "") + encode.scale(1080, 1920, sp["w"], sp["h"]) + ",fps=30," + \
        (grade_vf(e) + "," if grade_vf(e) else "") + (e["correct"] + "," if e.get("correct") else "") + "setsar=1"
    run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", e["_src"], "-vf", vf, *encode.WORK,
         *(encode.AUDIO if info["audio"] else []), cur], "reframe and grade")
    if e.get("bg_grade"):
        bg_grade(e, cur, work)
    return cur


def bg_grade(e, cur, work):
    """Background Drama (owner, 2026-12-03, "use medium settings for background"): the room behind the speaker goes
    deeper and richer, the person keeps the studio grade. Done on the graded take, so b-roll, effects, glass and
    every still after it see the same room."""
    matte = e["_base"] / e["bg_matte"] if e.get("bg_matte") else work / f"person_matte_{Path(e['source']).stem}.mp4"
    if not matte.is_file():
        run([PY, HERE / "person_cutout.py", cur, work / "_cutout_unused.mp4", "--no-grade", "--matte-out", matte],
            "the person's matte for the background grade (about 20 minutes, once)")
    tmp = work / "01_graded_bg.mp4"
    run([PY, HERE / "bg_drama.py", cur, matte, tmp, "--level", e["bg_grade"]], f"Background Drama ({e['bg_grade']})")
    tmp.replace(cur)


def whips_out(tpl, start, a, b):
    """True when a 3D Camera Captions page whips its words out with the move (its "exit" lands inside the move)."""
    from urllib.parse import parse_qs, urlsplit
    if not tpl.startswith("camera-captions.html"):
        return False
    try:
        ex = json.loads(parse_qs(urlsplit(tpl).query)["data"][0]).get("exit") or {}
    except (KeyError, ValueError):
        return False
    return "at" in ex and a - 0.15 <= start + float(ex["at"]) <= b


def media(work, kind, key, ext, blur=()):
    """A rendered file named by what made it (template, settings, the card font), so an old render is never picked up
    by mistake."""
    key += f"@font={CARD_FONT}" if CARD_FONT else ""
    key += f"@ss={SS}" if SS != 1 else ""            # a preview-quality render is never picked up by a final one
    key += tpl_stamp(key)
    return work / f"{kind}-{hashlib.sha1((key + ' '.join(map(str, blur))).encode()).hexdigest()[:10]}{ext}"


_STAMPS = {}


def tpl_stamp(key):
    """The contents of the template a key names and of the shared brand.css, so an edited template is rendered afresh
    (2026-12-12: the 3D card fix and the end card's bigger call to action would have reused the old renders, which were
    named by the URL alone)."""
    page = key.split("?")[0].split("@")[0]
    if not page.endswith(".html"):
        return ""
    if page not in _STAMPS:
        h = hashlib.sha1()
        for f in (SK / "templates" / page, SK / "assets" / "brand.css", *sorted((SK / "assets").glob("*.js")),
                  *sorted((SK / "assets" / "looks").glob("*.css")), HERE / "render.cjs"):
            if f.is_file():                     # the page, the shared styles and scripts, the looks and the renderer
                h.update(f.read_bytes())
        _STAMPS[page] = "@tpl=" + h.hexdigest()[:10]
    return _STAMPS[page]


# Fonts (owner, 2026-12-11: "Make it flexible for different fonts use"): "font" in edit.json sets the cards and the
# captions, "captions": {"font"} the captions alone; the faces are in assets/fonts/fonts.json (scripts/fonts.py).
# CARD_FONT is the cards' font for this edit (None = Inter); every render.cjs call carries it.
CARD_FONT = None


SS = 1     # supersampling for render.cjs: 2 on a final render (decision 30: the high-quality UI), 1 on previews


def CJS():
    return ["node", HERE / "render.cjs", *(["--font", CARD_FONT] if CARD_FONT else []), *(["--ss", str(SS)] if SS > 1 else [])]


def cap_font(e):
    """The captions' font key for this edit (None = Inter)."""
    k = (e.get("captions") or {}).get("font", e.get("font"))
    return None if k in (None, "inter") else k


# Looks for the glass cards and captions (owner, 2026-11-28: "Use both the reference and ask which one to choose before
# final rendering"). Set "look" in edit.json after the owner picks one from `timeline.py looks edit.json`.
LOOKS = {"liquid": "Liquid Glass", "aura-rose": "Reference rose", "aura-red": "Red grading"}
STYLES = {"glass-ui": "Glass UI", "house": "House Liquid Glass"}   # asked before every render (owner, 2026-12-11, decision 25)


def look_css(look, style=None, template=""):
    """The CSS a glass card renders with: an aura look's, or under the Glass UI style the Glass UI skin, which turns every
    house card into the Glass UI look (owner, 2026-12-11: "Also make every previously glass house style into new glass
    ui"); glass-ui.html's own scenes need no skin."""
    if look and look != "liquid":
        return SK / "assets" / "looks" / f"{look}.css"
    if style == "glass-ui" and Path(str(template).split("?")[0]).name != "glass-ui.html":
        return SK / "assets" / "looks" / "glass-ui.css"
    return None


GLASS_UI = {"strength": 0.9, "tint": 0, "lens": 0.12, "smoke": 0.55, "border": 1.0}   # Glass UI (R30): the clear glass the owner picked
# (2026-12-11), smoked since 2026-12-22 ("Also make glass ui smoke", "Medium smoke"); load() takes a project's own "glass_smoke"


def glass_args(o, look, style=None):
    """glass.py options for an overlay: its own strength and lens, and clear glass under an aura look (the look's
    colour layer tints it, and its words are white). The Glass UI scenes (glass-ui.html, R30) have white words on
    clear glass: strength 0.9, no tint, no warm-to-cool gradient, the house lens 0.12 (owner, 2026-12-11, "I like top
    portion glass setting" on the 0.9 / 0.7 sheet; it replaced the 70 % glass, strength 0.7 with a 30 % white tint, set
    earlier the same day). Per overlay: "glass_strength", "glass_tint" (0.3 = the 70 % look), "glass_lens" (0.2 bends
    more), "glass_smoke" (0 = clear, 0.35 light, 0.55 medium, the default), "glass_wisps" (smoke drifting inside, 0-1),
    "glass_border" (1 = the rim line and edge glow, the default; 0 = no border; the reel's own "glass_border" sets every card)
    and "glass_white_words": true (a dark dimming layer behind white words over light footage)."""
    gui = Path(str(o.get("template", "")).split("?")[0]).name == "glass-ui.html" or (style == "glass-ui" and not look_css(look))
    strength = o.get("glass_strength", GLASS_UI["strength"] if gui else None)
    tint = o.get("glass_tint", GLASS_UI["tint"] if gui else None)
    smoke = float(o.get("glass_smoke", GLASS_UI["smoke"] if gui and not look_css(look) else 0))
    return [*(["--strength", str(strength)] if strength is not None else []),
            *(["--lens", str(o.get("glass_lens", GLASS_UI["lens"]))] if "glass_lens" in o or gui else []),
            *(["--tint", str(tint), "--grad", "0"] if tint is not None else ["--grad", "0", "--tint", "0"] if look_css(look) else []),
            *(["--smoke", str(smoke)] if smoke else []), *(["--wisps", str(o["glass_wisps"])] if smoke and o.get("glass_wisps") else []),
            *(["--white-words"] if o.get("glass_white_words") else []),
            *(["--border", str(bd)] if (bd := float(o.get("glass_border", GLASS_UI["border"]))) != 1 else [])]


def place_cues(e, src, work):
    """An .srt whose one-word captions keep a steady place (2026-12-25, they landed on paper pieces and hopped round the
    head): over a Paper Cut scene or a filmed cutaway {low}, just above the head {head} while a glass card is up. A cue's own tag wins;
    "captions": {"steady": false} leaves every place to the auto search."""
    cap = e.get("captions") or {}
    if e.get("scheme", "r33") != "r33" or cap.get("position", "auto") != "auto" or cap.get("steady") is False:
        return src
    low = [(b["start"], b["end"]) for b in e.get("broll", []) if str(b.get("template", "paper-cut")).startswith("paper-cut")]   # and filmed clips
    head = [(o["start"], o["end"]) for o in e.get("overlays", []) if str(o.get("template", "")).startswith("glass-ui")]
    head += [(f["start"], f["end"]) for f in e.get("effects", []) if f.get("effect") in ("pro-statcard", "pro-iconword")]     # number cards too (2026-12-29)
    sec = lambda t: sum(float(x.replace(",", ".")) * m for x, m in zip(t.split(":"), (3600, 60, 1)))
    blocks = []
    for bl in re.split(r"\n\s*\n", src.read_text(encoding="utf-8-sig").strip()):
        L = bl.split("\n")
        i = next((k for k, ln in enumerate(L) if "-->" in ln), None)
        if i is not None and len(L) > i + 1 and not L[i + 1].lstrip().startswith("{"):
            a, b = (sec(x.strip().split()[0]) for x in L[i].split("-->"))
            m = (a + b) / 2
            tag = "low" if any(s <= m < t for s, t in low) else "head" if any(min(b, t) - max(a, s) > .04 for s, t in head) else ""   # any touch of a card, not its middle: a word just before one landed on the turban (2026-12-29)
            if tag:
                L[i + 1] = f"{{{tag}}}{L[i + 1]}"
        blocks.append("\n".join(L))
    out = Path(work) / "_cap_words.srt"
    out.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    return out


def cap_words(e, work):
    """The words captions.py gets: the take's words without the ones a Colour Stack shows big while it shows them
    (decision 6: never repeat a word that is big on screen; hand over to it). An .srt is passed as it is."""
    src = Path(e["_words"])
    if src.suffix.lower() == ".srt":
        return place_cues(e, src, work)
    stacks = [f for f in e.get("effects", []) if f.get("effect") == "pro-colorstack" and f.get("lines")]
    stacks += [{**f, "lines": str(f["text"])} for f in e.get("effects", []) if f.get("effect") == "pro-iconword" and f.get("text")]
    scenes = [(f["start"] + float(str(f.get("times", "0")).split(",")[0]) - 0.05, float(f["end"])) for f in e.get("effects", []) if f.get("effect") in DEPTH]
    scenes += [(float(b["start"]) - 0.05, float(b["end"])) for b in e.get("broll", []) if "tub-steps.html" in str(b.get("template"))]   # the steps are the words (2027-01-01)
    if not (stacks or scenes) or src.suffix.lower() != ".json":
        return src
    norm = lambda t: re.sub(r"[^\w'-]", "", str(t).lower()).strip("-'")
    data = json.loads(src.read_text(encoding="utf-8-sig"))
    shown = [(float(f["start"]) - 0.05, float(f["end"]),
              {norm(w) for ln in f["lines"].split("|") for w in ln.split(":")[0].split()} - {""}) for f in stacks]
    def keep(w):
        t, st = norm(w.get("word") or w.get("text") or ""), w.get("start", w.get("startMs", 0) / 1000)
        return not any(a <= float(st) < b and t in toks for a, b, toks in shown) and not any(a <= float(st) < b for a, b in scenes)
    if isinstance(data, dict) and "segments" in data:
        for seg in data["segments"]:
            seg["words"] = [w for w in seg.get("words", []) if keep(w)]
    elif isinstance(data, dict) and "words" in data:
        data["words"] = [w for w in data["words"] if keep(w)]
    elif isinstance(data, list):
        data = [w for w in data if keep(w)]
    out = Path(work) / "_cap_words.json"
    out.write_text(json.dumps(data, ensure_ascii=False))
    return out


def caption_cmd(e, cur, ass, work, look=None):
    """The captions.py command for this edit (used by render and by looks)."""
    cap = e["captions"]
    cmd = [PY, HERE / "captions.py", cap_words(e, work), "--out", ass, "--match", cur, "--position", cap.get("position", "auto")]
    avoid = []                                  # captions never cover an overlay while it shows
    for o in e.get("overlays", []):
        box = overlay_box(o["template"], o["_dur"], work)
        if box:
            avoid.append(f"{o['start']:.2f}-{o['start'] + o['_dur']:.2f}:{box[0]},{box[1]},{box[2]},{box[3]}")
    # and never cover an effect's big word (2026-12-14: "vich ghatto-ghatt" sat on the 25–40 Big Number): the top band
    # each word effect fills on 1080x1920, measured on the post-workout reel with room to spare
    WORD_BAND = {"across": 360, "dust": 360, "bignum": 600, "escape": 560, "behind": 760,
                 "spotlight": 820}
    for f in e.get("effects", []):
        y1 = WORD_BAND.get(f.get("effect"))
        if y1 and (f.get("word") or f.get("words") or f.get("text")):
            avoid.append(f"{float(f['start']):.2f}-{float(f['end']):.2f}:0,0,1080,{y1}")
        if f.get("source"):                     # and its bare source line (y 1463-1489 on the 25–40 Big Number)
            avoid.append(f"{float(f['start']):.2f}-{float(f['end']):.2f}:0,1420,1080,1530")
        if f.get("effect") in ("pro-iconpeek", "pro-iconword"):
            bx = [b for b in e.get("_boxes", []) if abs(f["start"] + float((str(f.get("times") or "0.05" if f["effect"] == "pro-iconpeek" else f.get("times") or "0")).split(",")[0]) - b["t0"]) < .02]
            x = ",".join(map(str, bx[0]["box"])) if bx else "0,300,1080,780" if f["effect"] == "pro-iconpeek" else "0,1220,1080,1510"
            avoid.append(f"{float(f['start']):.2f}-{float(f['end']):.2f}:{x}")
        if f.get("effect") in DEPTH:              # a depth scene's words: the band under the chin
            on = float(f["start"]) + float((str(f.get("times", "0,0.5")).split(",") + ["0"])[:2][-1])      # from its key words: the last caption before them keeps its place
            avoid.append(f"{on:.2f}-{float(f['end']):.2f}:0,1060,1080,1560")
        if f.get("effect") == "pro-colorstack":   # and a Colour Stack's lines: their boxes from fx_pro.py once rendered,
            bx = [b for b in e.get("_boxes", []) if f["start"] - 1e-3 <= b["t0"] <= f["end"]]   # else the band above the head
            avoid += [f"{b['t0']:.2f}-{b['t1']:.2f}:{','.join(map(str, b['box']))}" for b in bx] or \
                     [f"{float(f['start']):.2f}-{float(f['end']):.2f}:0,0,1080,700"]
    if avoid and cap.get("position", "auto") == "auto":
        cmd += ["--avoid", ";".join(avoid)]
    r33 = e.get("scheme", "r33") == "r33"     # R33 captions (2026-12-20): one word at a time on hard cuts, white Outfit
    mw = cap.get("max_words", 1 if r33 else 3 if cap.get("position", "auto") == "auto" else None)   # Bold, at the chest
    if r33 and cap.get("position", "auto") == "auto" and not cap.get("prefer"):
        cmd += ["--prefer", "chest"]
    elif cap.get("prefer"):
        cmd += ["--prefer", cap["prefer"]]
    if mw:
        cmd += ["--max-words", str(mw)]
    if cap.get("keywords"):
        cmd += ["--keywords", ",".join(cap["keywords"])]
    if e.get("_accent") and not cap.get("accent"):   # auto colour (2026-12-17): the key words take the video's key colour
        cmd += ["--accent", e["_accent"]]
    elif cap.get("accent"):
        cmd += ["--accent", cap["accent"]]
    if cap.get("style"):                       # footage | strong | ink: e.g. "strong" for a darker halo on a red wall
        cmd += ["--style", cap["style"]]
    elif e.get("style") == "glass-ui" and (look or e.get("look", "liquid")) == "liquid" and not r33:
        cmd += ["--style", "glass"]            # Glass UI captions (decision 25, owner 2026-12-11 "make the captions match
                                               # Glass UI"): white, tight, typed in as spoken, light red key word; an aura
                                               # look keeps its own caption colours, as its cards keep their skin
    if "--style" in cmd and cmd[cmd.index("--style") + 1] == "glass":
        cmd += ["--lead", cap.get("lead", "sans")]   # the small lead line; "serif" = R30's own, "none" = off
    if "type_on" in cap:
        cmd += ["--type-on" if cap["type_on"] else "--no-type-on"]
    elif r33:
        cmd += ["--no-type-on"]                # R33: each word cuts in whole
    if cap.get("d3"):                          # 3D captions (owner, 2026-12-12: "Make used captions in 3d")
        cmd += ["--d3"]
    if cap.get("size") or r33:                 # bigger captions (owner, 2026-12-17: "Increase captions size"); R33's
        cmd += ["--size", str(cap.get("size") or 1.6)]   # one-word captions stand about 1.6x ours (108-120 px at 1080)
    if cap.get("depth"):                       # 3D depth on the words (owner, 2026-12-17: "add 3d effects for better visibility")
        cmd += ["--depth", str(cap["depth"])]
        if cap.get("outline"):                 # the thin outline is off since 2026-12-22 (owner)
            cmd += ["--outline"]
    if cap.get("chest_y"):
        cmd += ["--chest-y", str(cap["chest_y"])]
    if cap.get("track") is not None:
        cmd += [f"--track={cap['track']}"]
    if cap_font(e):
        cmd += ["--font", cap_font(e)]
    if cap.get("serif_words"):                 # serif accent words: NOT for the owner's videos (standing decision 6)
        cmd += ["--serif-words", ",".join(cap["serif_words"])]
    look = look or e.get("look", "liquid")
    if look != "liquid":
        cmd += ["--look", look]
    if cap.get("blur"):
        cmd += ["--plan-out", work / "caption_plan.json"]
    return cmd


def overlay_box(template, dur, work, alpha=12):
    """Where an overlay sits on screen: the union of its visible pixels in three stills (1080x1920), padded. alpha=40
    measures the card's body only, without the reference theme's soft shadow (5-12 % black, about 20 px under a card;
    2026-12-19)."""
    from PIL import Image
    box = None
    for k, f in enumerate((0.3, 0.6, 0.9)):
        png = media(work, "box", f"{template}@{f}", ".png")
        if not png.is_file():
            run([*CJS(), SK / "templates" / template, "--transparent", "--still", str(round(dur * f, 2)), "--out", png],
                f"measure where {template.split('?')[0]} sits")
        a = np.asarray(Image.open(png).convert("RGBA"))[..., 3]
        ys, xs = np.nonzero(a > alpha)
        if len(xs):
            b = (xs.min(), ys.min(), xs.max(), ys.max())
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    return box


def note_cards(work, template, **files):
    """timeline_work/overlays.json: the exact card files a render used, by template (2026-12-19). The render names
    them by the skill's current files (tpl_stamp), so after any skill update the reel check could no longer find a
    finished reel's cards and measured them by their whole-life box instead (a false "caption on a card" on the R31
    test reel). The reel check and patches read this list first."""
    p = Path(work) / "overlays.json"
    try:
        m = json.loads(p.read_text())
    except (OSError, ValueError):
        m = {}
    ent = m.setdefault(template, {})
    if files.get("glass") or files.get("mask"):     # a card is real glass or flat: drop the other kind's old files
        ent.pop("mov", None)
    if files.get("mov"):
        ent.pop("glass", None); ent.pop("mask", None)
    ent.update({k: Path(v).name for k, v in files.items() if v})
    p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")


def low_ok(template):
    """A card placed in the bottom blur band on purpose (`slot=blur`, owner 2026-12-03) may end under y 1500."""
    return "slot=blur" in template


def card_floor(e):
    """Decision 18 before the render (2026-12-19): every card over the talk ends by the floor, y 1500 (8 px of
    anti-aliasing allowed), measured on the card's own stills (overlay_box, cached), so a low card is caught in the
    plan, not by the reel check after the render. It reads the card's body (alpha > 40), as the reel check does: on
    the R31 test reel the question card's body ended at y 1490 and only the reference theme's soft shadow reached
    y 1511. Full-frame graphics and cards in the blur band (slot=blur) are left out."""
    work = e["_base"] / "timeline_work"
    work.mkdir(exist_ok=True)
    out = []
    for o in e.get("overlays", []):
        if low_ok(o["template"]) or "_dur" not in o:
            continue
        bx = overlay_box(o["template"], o["_dur"], work, alpha=40)     # the body, as the reel check reads it
        if bx and bx[3] > 1500 + 8 and not (bx[1] < 200 and bx[3] > 1800):
            out.append(("FAIL", f"overlay {o['template'].split('&')[0][:48]} at {o['start']:.2f} s ends at y {bx[3]}, "
                                f"under the card floor y 1500 (decision 18): raise it (y=, top=) or shrink it (scale=)"))
    return out


ROOM_VF = "scale=iw/4:ih/4,gblur=sigma=14,scale=iw*4:ih*4:flags=bicubic,eq=brightness=-0.10:saturation=0.85"
INK_ROOM = "radial-gradient(120% 80% at 50% 30%, #1B232D 0%, #0E1319 70%)"


def person_matte(e, work, make=False):
    """The speaker's matte for the whole take: the edit's own, one an effect names, or the cached one; make=True cuts it out
    once (rvm_matte.py, about 0.2 s a frame) when there is none."""
    named = [e.get("matte"), e.get("bg_matte"), *(f.get("matte") for f in e.get("effects", []))]
    for m in named:
        if m and m not in ("auto", "wall", "head", "stage", "blur") and (e["_base"] / m).is_file():
            return (e["_base"] / m).resolve()
    m = work / f"person_matte_{Path(e['source']).stem}.mp4"
    if not m.is_file() and make:
        part = m.with_name("part-" + m.name)
        src = work / "01_graded.mp4" if (work / "01_graded.mp4").is_file() else e["_src"]
        run([PY, HERE / "rvm_matte.py", src, part], "the speaker's matte for the blurred room (about 0.2 s a frame, once)")
        part.replace(m)
    return m if m.is_file() else None


def blur_size(e):
    v = e.get("room_blur", "broll")
    return 0.0 if v is False else 20.0 if v in (True, "broll") else float(v)


def card_spans(e):
    """When a UI card is up: the seconds the room behind the speaker is soft, close ones joined so it never pumps."""
    if e.get("_room") is not None:              # a patch window: the film's own spans, so the room stays soft across its edges
        return e["_room"]
    if e.get("room_blur", "broll") == "broll":      # b-roll only: the room behind the speaker stays sharp
        return []
    out = []
    for o in sorted(e.get("overlays", []), key=lambda o: o["start"]):
        if o.get("room_blur") is False or o.get("glass") == "none" or o["template"].startswith("canvas-kit"):
            continue
        a, b = float(o["start"]), float(o["start"]) + float(o["_dur"])
        if out and a - out[-1][1] < 1.0:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


def src_stamp(e):
    """The take's size and date for a saved room picture's name: a take saved again under the same name gets a new room
    (2026-12-29: the violet room stayed behind the scenes after the take went blue)."""
    st = Path(e["_src"]).stat()
    return f"{st.st_size}-{int(st.st_mtime)}"


def kit_room(e, b, work, tone="light"):
    """The blurred room (the speaker taken out) for a page: (key, jpg) or ("", None). tone "dark" sits under white words, "light"
    under ink ones; its brightness follows the take, so the words read in any room."""
    room = b.get("room", e.get("beat_room", "take"))
    if not blur_size(e) or room in ("stage", "ink"):
        return "", None
    t = round((float(b["start"]) + float(b["end"])) / 2, 2)
    key = f" @blur-room={room}@{t}@{tone}3" + (f"@{src_stamp(e)}" if room == "take" else "")
    jpg = media(work, "room", key, ".jpg")
    if not jpg.is_file():
        photo = room != "take"
        m = None if photo else person_matte(e, work)
        run([PY, HERE / "room_blur.py", "still", (e["_base"] / room).resolve() if photo else e["_src"], jpg, "--at", 0 if photo else t, "--tone", tone,
             *(["--matte", m] if m else [])], f"blurred room for {bname(b)}")
    return key, jpg


def light_paper(e, b):
    """A Paper Cut beat on the light room: "room_tone": "light" (2026-12-25, a dark room jarred between light shots)."""
    return b.get("room_tone", e.get("room_tone")) == "light" and str(b.get("template", "")).startswith("paper-cut") and blur_size(e)


def beat_room(e, b, work):
    """Under the Glass UI style a full-screen beat (a template in the b-roll track: motion kit, 3D UI and the rest) is
    drawn in the Glass UI room (owner, 2026-12-11: "Also for motion kits as well as in b rolls"): clear glass and white
    words over the speaker's own room, the take's frame at the beat blurred and dimmed, so the real background stays
    (decision 2). "beat_room": "ink" in edit.json (or "room" on one beat) uses the dark ink studio instead; "room":
    "stage" keeps that beat on the white stage, and a .jpg path uses that room photo, blurred (2026-12-22). Returns (cache key, CSS file), or ("", None) for the house stage."""
    room = b.get("room", e.get("beat_room", "take"))
    if str(b.get("template", "")).startswith(("canvas-kit", "flow-kit")):    # Canvas Story and the Flow Kit bring their own canvas (and its own "room" picture)
        # white words: the Flow Kit's Panel Stack, a Canvas Story with an ink or poster look
        T = str(b["template"])
        dark = "scene=panels" in T or T.startswith("canvas-kit") and bool(re.search(r'(%22|")(ink|poster)(%22|")', T))
        key, jpg = kit_room(e, b, work, "dark" if dark else "light")
        if not jpg:
            return "", None
        css, u = media(work, "room", key, ".css"), jpg.resolve().as_uri()
        css.write_text(f'''.room, .page {{ background: url("{u}") center / cover !important; }}
.dark {{ background: linear-gradient(160deg, rgba(110,10,8,.62), rgba(18,3,4,.72) 60%), url("{u}") center / cover !important; }}\n''')
        return key, css
    photo = str(room).lower().endswith((".jpg", ".jpeg", ".png"))   # a room photo without the speaker, blurred the same way
    if room == "stage":
        return "", None
    if e.get("style") != "glass-ui" or look_css(e.get("look", "liquid")) or light_paper(e, b):     # House: the same room under a light veil, ink words
        key, jpg = kit_room(e, b, work)
        if not jpg:
            return "", None
        key += "@house"; css = media(work, "room", key, ".css")
        css.write_text(f'''.nh-stage, html {{ background: url("{jpg.resolve().as_uri()}") center / cover no-repeat !important; }}
.nh-orb {{ display: none !important; }}\n''')
        return key, css
    t = round((float(b["start"]) + float(b["end"])) / 2, 2)
    m = person_matte(e, work) if room == "take" and blur_size(e) else None    # the empty room, never the speaker's smeared face
    key = f" @glass-ui-room={room}" + (f"@{t}@{src_stamp(e)}" if room == "take" else "") + ("@dark3" if m else "")
    css = media(work, "room", key, ".css")
    bg = INK_ROOM
    if room == "take" or photo:
        jpg = css.with_suffix(".jpg")
        if not jpg.is_file() and m:
            shutil.copy(kit_room(e, b, work, "dark")[1], jpg)
        elif not jpg.is_file():
            run(["ffmpeg", "-y", "-v", "error", "-nostdin", *(["-i", (e["_base"] / room).resolve()] if photo else ["-ss", f"{t:.2f}", "-i", e["_src"]]), "-frames:v", "1", "-vf", ROOM_VF, jpg],
                f"Glass UI room for {bname(b)}")
        bg = f'#0B1118 url("{jpg.resolve().as_uri()}") center / cover no-repeat'
    looks = SK / "assets" / "looks"
    css.write_text((looks / "glass-ui.css").read_text() + (looks / "glass-ui-room.css").read_text()
                   + f"\n.nh-stage, html {{ background: {bg} !important; }}\n")
    return key, css


def beat_tpl(b, css):
    """The page a beat renders. In the Glass UI room a Paper Cut beat drops its paper sheet (?bg=room) so the room shows
    under the paper pieces (owner, 2026-12-13: "Glass ui blurred- room background for every animation style used in the
    b rolls"); templates with a stage take the room from the CSS alone."""
    t = b["template"]
    if css and t.startswith("canvas-kit") and "data=" in t:      # Canvas Story blurs and moves its own room picture
        from urllib.parse import quote, unquote
        head, _, tail = t.partition("data=")
        raw, amp, rest = tail.partition("&") if tail.startswith("%7B") else (tail, "", "")
        try:
            d = json.loads(unquote(raw) if raw.startswith("%") else raw)
        except ValueError:
            return t
        if not d.get("room"):
            d["room"] = css.with_suffix(".jpg").resolve().as_uri()
            if not re.search(r'"(ink|poster)"', json.dumps(d)):
                d.setdefault("veil", 0.25)          # the picture is already light enough for ink words
            t = head + "data=" + quote(json.dumps(d, ensure_ascii=False)) + amp + rest
        return t
    if css and t.partition("?")[0] == "paper-cut.html" and not re.search(r"[?&]bg=", t):
        t += ("&" if "?" in t else "?") + "bg=room" + ("&tone=light" if b.get("_light") else "")
    return t


def beat_file(e, b, work, ext, blur=()):
    return media(work, "beat", b["template"] + beat_room(e, b, work)[0], ext, blur)


def render_beat(e, b, i, work, blur):
    key, css = beat_room(e, b, work); b["_light"] = light_paper(e, b)
    beat = draw_graphic(media(work, "beat", b["template"] + key, ".mp4", blur), [SK / "templates" / beat_tpl(b, css), *blur, *(["--css", css] if css else [])],
                f"render beat {bname(b)}" + (" (Glass UI room)" if css else ""))
    b["_file"] = str(beat)
    return beat


def overlay_media(e, o, work, blur):
    """The files an overlay needs, as draw_graphic() jobs: its picture and glass shapes, or the flat panels, and a front layer."""
    tpl, T = SK / "templates" / o["template"], o["template"]
    if o.get("glass", "real") == "real":
        look = e.get("look", "liquid"); css = look_css(look, e.get("style"), T)
        mov = media(work, "overlay", T + ((f" @look={look}" if look != "liquid" else " @style=glass-ui") if css else ""), ".glass.mov", blur)
        jobs = [(mov, [tpl, "--transparent", "--real-glass", *blur, *(["--css", css] if css else [])],
                 f"render overlay {T}" + (f" ({LOOKS.get(look) if look != 'liquid' else 'Glass UI skin'})" if css else "")),
                (media(work, "overlay", T, ".mask.mov", blur), [tpl, "--transparent", "--glass-mask", *blur], "render its glass shapes")]
    else:
        jobs = [(media(work, "overlay", T, ".mov", blur), [tpl, "--transparent", *blur], f"render overlay {T}")]
    if o.get("front"):
        f = T.replace("layer=back", "layer=front")
        jobs.append((media(work, "overlay", f, ".mov", blur), [SK / "templates" / f, "--transparent", *blur], f"render the front layer of {T[:40]}"))
    return jobs


def draw_all(e, work, blur):
    """Every graphic of the edit, two at a time, before the film passes need them (2026-12-22)."""
    from concurrent.futures import ThreadPoolExecutor
    jobs = {}
    for o in e.get("overlays", []):
        for j in overlay_media(e, o, work, blur):
            jobs[j[0]] = lambda j=j: draw_graphic(*j)
    for i, b in enumerate(e.get("broll", [])):
        if b.get("template"):
            jobs[media(work, "beat", b["template"] + beat_room(e, b, work)[0], ".mp4", blur)] = lambda i=i, b=b: render_beat(e, b, i, work, blur)
    with ThreadPoolExecutor(2) as pool:
        for f in [pool.submit(j) for j in jobs.values()]:
            f.result()


def export(e, render_media=True):
    """The edit as an OpenTimelineIO timeline: V1 speaker (graded, 1080x1920) then the end card, V2 b-roll and beats,
    V3 overlays (ProRes 4444 with alpha), A1 the voice, A2 the SFX kit placed on every cue, effects as markers,
    captions as an .srt. DaVinci Resolve: File > Import > Timeline (.otio)."""
    try:
        import opentimelineio as otio
    except ImportError:
        die("export needs OpenTimelineIO: pip install opentimelineio")
    D, info, issues, png = check(e)
    for lvl, msg in issues:
        print(f"{lvl}  {msg}")
    work = e["_base"] / "timeline_work"
    work.mkdir(exist_ok=True)
    blur = ["--blur", str(int(e["motion_blur"]))] if int(e.get("motion_blur", 1)) > 1 else []
    R = 30
    RT = lambda t: otio.opentime.RationalTime(round(t * R), R)
    TR = lambda a, d: otio.opentime.TimeRange(RT(a), RT(d))

    def ref(path):
        p = Path(path) if path else None
        if p and p.is_file():
            return otio.schema.ExternalReference(target_url=p.resolve().as_uri(), available_range=TR(0, probe(p)["dur"]))
        return otio.schema.MissingReference()

    def lay(track, items):
        t = 0.0
        for start, dur, clip in sorted(items, key=lambda x: x[0]):
            if start > t + 1e-3:
                track.append(otio.schema.Gap(source_range=TR(0, start - t)))
            track.append(clip)
            t = start + dur

    graded = work / "01_graded.mp4"
    if render_media and not graded.is_file():
        reframe(e, info, work)
    tl = otio.schema.Timeline(name=f"{Path(e['source']).stem} · Nutrition Hub edit")
    v1 = otio.schema.Track(name="V1 Speaker", kind=otio.schema.TrackKind.Video)
    speaker = otio.schema.Clip(name=Path(e["source"]).name, media_reference=ref(graded), source_range=TR(0, D))
    speaker.markers.append(otio.schema.Marker(name="Hook: speaker only", marked_range=TR(0, HOOK), color=otio.schema.MarkerColor.RED))
    for f in e.get("effects", []):
        speaker.markers.append(otio.schema.Marker(name=f"Effect: {f['effect']}" + (f" ({f['words']})" if f.get("words") else ""),
                                                  marked_range=TR(f["start"], f["end"] - f["start"]), color=otio.schema.MarkerColor.RED,
                                                  metadata={"nutrition_hub": {k: v for k, v in f.items() if not k.startswith("_")}}))
    for m in e.get("moves", []):
        if m.get("move") in MOVES:
            mi = move_info(m); a, b = mi["span"]
            speaker.markers.append(otio.schema.Marker(name=f"Move: {mi['label']}", marked_range=TR(a, b - a), color=otio.schema.MarkerColor.RED,
                                                      metadata={"nutrition_hub": {k: v for k, v in m.items() if not k.startswith("_")}}))
    v1.append(speaker)
    ec = e.get("endcard")
    card = media(work, "endcard", f"{ec['template']}@{ec.get('from', 0)}", ".mp4", blur) if ec else None
    if ec:
        if render_media and not card.is_file():
            run([*CJS(), SK / "templates" / ec["template"], "--from", str(ec.get("from", 0)), "--out", card, *blur], "render end card")
        v1.append(otio.schema.Clip(name="End card (original logo)", media_reference=ref(card), source_range=TR(0, ec["_dur"])))
    v2 = otio.schema.Track(name="V2 B-roll and beats", kind=otio.schema.TrackKind.Video)
    items = []
    for i, b in enumerate(e.get("broll", [])):
        path = beat_file(e, b, work, ".mp4", blur) if b.get("template") else b["_file"]
        if b.get("template") and render_media and not Path(path).is_file():
            render_beat(e, b, i, work, blur)
        items.append((b["start"], b["end"] - b["start"], otio.schema.Clip(name=bname(b), media_reference=ref(path),
                      source_range=TR(float(b.get("in", 0)), b["end"] - b["start"]), metadata={"nutrition_hub": {"transition": b.get("transition", "cut")}})))
    lay(v2, items)
    v3 = otio.schema.Track(name="V3 Overlays", kind=otio.schema.TrackKind.Video)
    items = []
    for i, o in enumerate(e.get("overlays", [])):
        mov = media(work, "overlay", o["template"], ".mov", blur)
        if render_media and not mov.is_file():
            run([*CJS(), SK / "templates" / o["template"], "--transparent", "--out", mov, *blur], f"render overlay {o['template']}")
        items.append((o["start"], min(o["_dur"], D - o["start"]), otio.schema.Clip(name=bname({"template": o["template"]}), media_reference=ref(mov),
                      source_range=TR(0, min(o["_dur"], D - o["start"])))))
    lay(v3, items)
    a1 = otio.schema.Track(name="A1 Voice", kind=otio.schema.TrackKind.Audio)
    a1.append(otio.schema.Clip(name="Voice", media_reference=ref(graded), source_range=TR(0, D)))
    a2 = otio.schema.Track(name="A2 SFX", kind=otio.schema.TrackKind.Audio)
    kit = work / "sfx_kit"
    run([PY, HERE / "sfx.py", "--kit", kit], "export the SFX kit")
    meta = json.loads((kit / "kit.json").read_text())
    cues = [(s["t"], s["sfx"]) for s in e.get("sfx", [])] + [(b["start"], TR_SOUND[b["transition"]]) for b in e.get("broll", []) if b.get("transition") in TR_SOUND]
    for i, b in enumerate(e.get("broll", [])):
        j = beat_file(e, b, work, ".sfx.json", blur) if b.get("template") else None
        if j and j.is_file():
            cues += [(b["start"] + c["t"], c["sfx"]) for c in json.loads(j.read_text())]
    for i, o in enumerate(e.get("overlays", [])):
        j = media(work, "overlay", o["template"], ".sfx.json", blur)
        if j.is_file():
            cues += [(o["start"] + c["t"], c["sfx"]) for c in json.loads(j.read_text())]
    if ec and card.with_suffix(".sfx.json").is_file():
        cues += [(D + c["t"], c["sfx"]) for c in json.loads(card.with_suffix(".sfx.json").read_text())]
    items, last = [], -1.0
    for t, name in sorted(cues):
        m = meta.get(name)
        if not m:
            continue
        wav = kit / m["file"]
        start = max(last, t - m["hit_seconds"])
        dur = probe(wav)["dur"]
        items.append((start, dur, otio.schema.Clip(name=f"{name} ({m['db_under_voice']} dB under voice)", media_reference=ref(wav), source_range=TR(0, dur))))
        last = start + dur
    lay(a2, items)
    tl.tracks.extend([v1, v2, v3, a1, a2])
    out = e["_path"].with_suffix(".otio")
    otio.adapters.write_to_file(tl, str(out))
    srt = None
    if e.get("_words") and Path(e["_words"]).is_file():
        sys.path.insert(0, str(HERE))
        from captions import load_words
        words = load_words(Path(e["_words"]))[0]
        lines, cur = [], []
        for w in words:
            if cur and (w["start"] - cur[-1]["end"] > 0.35 or len(cur) >= 3 or w["end"] - cur[0]["start"] > 1.4):
                lines.append(cur); cur = []
            cur.append(w)
        if cur:
            lines.append(cur)
        ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
        srt = e["_path"].with_suffix(".srt")
        srt.write_text("\n".join(f"{k + 1}\n{ts(l[0]['start'])} --> {ts(l[-1]['end'])}\n{' '.join(w['text'] for w in l)}\n" for k, l in enumerate(lines)))
    return out, srt, issues


NAMES = {"wheel": "Word Wheel", "menu": "Menu Switch", "count": "Count-up Bars", "toggle": "Toggle List", "split": "Word Split",
         "highlight": "Highlighter Sweep", "prompt": "Prompt Box", "morph": "Shape Morph", "scroll": "Big Scroll", "ring": "Text Ring",
         "progress": "Progress Pill", "panels": "Spatial Panels", "strip": "Photo Strip", "echo": "Echo Stack", "tracking": "Tracking Reveal",
         "banner": "Comment Banner", "cta": "Comment CTA", "lens": "Glass Lens", "photos": "Photo Scatter", "dots": "Dot Grid",
         "panels3": "Three Panels", "meter": "Level Meter", "steps": "Steps", "dose": "Dose Picker", "dial": "Fill Dial", "week": "Week Strip",
         "icons": "Icon Row", "fan": "Card Fan", "halo": "Glass Halo", "select": "Selection Frame", "lockup-captions": "Lockup Captions", "type-list": "Typed List",
         "headline-wall": "Headline Wall", "chat-takeover": "Chat Takeover", "phone-mockup": "Phone Mockup", "hook-slam": "Slam Hook",
         "ui-world": "UI World", "overlay-callout": "Data Callout", "reel-9x16": "End Card", "molecule-3d": "3D Molecule",
         "product-hero-3d": "Product Hero", "orbit": "Orbit", "escape": "Frame Escape", "behind": "Word Behind", "frames": "Photo Frames", "radio": "Radio Hook", "sticky": "Sticky Text",
         "wipe": "Before + After", "pullback": "Pull-back Reveal", "scatter": "Depth Scatter", "bgswap": "Green Screen",
         "outline": "Sticker Outline", "textbody": "Text Inside Body",                                       # R27
         "colorpop": "Colour Pop", "spotlight": "Spotlight Beam", "ribbon": "Ribbon Behind", "silhouette": "Silhouette Flash",
         "dust": "Dust Out", "bignum": "Big Number Behind", "iconpop": "Icon Pop",                            # R28/R29
         "across": "Words Across", "panel": "Side Panel",
         "bracket": "Bracket Open", "camera-captions": "3D Camera Captions", "canvas-kit": "Canvas Story", "flow-kit": "Flow Kit",
         "tracker": "List Tracker", "countdown": "Countdown Chip", "number": "Number Slam", "follow": "Follow Button",   # R25, R26
         "inaction": "In Action", "tracks": "Timeline Card", "logos": "Logo Montage", "event": "Event Title", "name": "Name Title"}


GUI_NAMES = {"ladder": "Step Ladder", "stack": "Glass Stack", "hook": "Hook Pill", "fill": "Fill Card", "connect": "Connect Card", "cta": "Comment Pill",
             "word": "Sand Word", "float": "Icon Float", "notify": "Notify Stack"}


def page_info(template):
    """A template's length and its own sound cues (window.__sfx), read headless in one go (for the beat chart)."""
    page, _, query = template.partition("?")
    path = SK / "templates" / page
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});"
          "const p=await b.newPage({viewport:{width:1080,height:1920}});"
          f"await p.goto('file://{path}{'?' + query if query else ''}');"
          "await p.waitForFunction(()=>window.__duration,null,{timeout:20000}).catch(()=>{});"
          "console.log(JSON.stringify(await p.evaluate(()=>({d:window.__duration||0,s:window.__sfx||[]}))));await b.close();})();")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True).stdout.strip().splitlines()
    try:
        return json.loads(out[-1])
    except (IndexError, ValueError):
        return {"d": 0, "s": []}


PRO_NAMES = {"pro-stack": "Tall Stack", "pro-bgsplit": "Split Background", "pro-bgcard": "Card Behind",
             "pro-inset": "Viewfinder Inset", "pro-circle": "Shrink to Circle", "pro-cardstage": "Speaker Card", "pro-neon": "Neon Echo Pass",
             "pro-headline": "Decode Headline", "pro-sweep": "Pixel Sweep", "pro-xray": "X-ray Flash",
             "pro-colorstack": "Colour Stack", "pro-statcard": "Stat Card", "pro-doodle": "Line Doodle",
             "pro-pointer": "Pointer Arrow", "pro-zoomcut": "Zoom Blur Cut", "pro-streak": "Streak Whip", "pro-burn": "Burn Change", "pro-rise": "Rise from the White Page", "pro-topicscene": "Topic Scene", "pro-iconpeek": "Icons from Behind", "pro-iconword": "Icon and Word", "pro-bwscene": "3D Black and White Scene",
             "blend-behind": "Blend Behind"}


def blend_words(e, f):
    """Blend Behind's word timings: the effect's own "words" (a words.json), else <take>.words.json next to edit.json
    (body_C.mov -> body.words.json, as voicefx.py finds them), else the edit's words when they are a .json."""
    base = Path(e["_base"])
    if f.get("words"):
        p = base / f["words"]
        return str(p.resolve()) if p.is_file() else None
    stem = Path(e["source"]).stem
    for c in (base / f"{stem}.words.json", base / f"{stem.split('_')[0]}.words.json"):
        if c.is_file():
            return str(c.resolve())
    w = e.get("_words")
    return str(w) if w and str(w).lower().endswith(".json") and Path(w).is_file() else None


def caption_cues(e):
    """(start, end, text) of every .srt caption cue, when the edit has captions from an .srt."""
    w = e.get("_words")
    if not (e.get("captions") and w and str(w).lower().endswith(".srt") and Path(w).is_file()):
        return []
    out = []
    for blk in Path(w).read_text(encoding="utf-8").replace("\r", "").split("\n\n"):
        ln = blk.strip().split("\n")
        if len(ln) >= 3 and "-->" in ln[1]:
            t0, t1 = [sum(float(x) * m for x, m in zip(v.strip().replace(",", ".").split(":"), (3600, 60, 1)))
                      for v in ln[1].split("-->")]
            out.append((t0, t1, re.sub(r"\{[^}]*\}", "", " ".join(ln[2:])).strip()))
    return out


def card_family(e):
    """The family name of the reel's card face (fonts.json), for the tools that draw with PIL or libass."""
    try:
        import fonts
        return fonts.get(e.get("font") or fonts.registry().get("default", "inter"))["name"]
    except Exception:
        return "Inter Display"
PRO_SCENES = {"counter": "Money Card", "tags": "Selection Tags", "chips": "Emoji Chips", "question": "Question Card",
              "chat": "Chat Bubbles", "tiles": "Mosaic Tiles", "price": "Rolling Price Tag", "feature": "Feature Card",
              "orbit": "Orbit Map"}


def describe(template):
    """A beat's name and its main words, from the template URL (e.g. 'Word Wheel: Vitamin D3, 01 / 05')."""
    from urllib.parse import parse_qsl
    page, _, q = template.partition("?")
    P = dict(parse_qsl(q, keep_blank_values=True))
    base = page.replace(".html", "")
    name = NAMES.get(P.get("scene", ""), NAMES.get(base, base))
    if base == "paper-cut" and P.get("scene") in ("plate", "pinni", "rajai", "phone", "paani", "scroll"):   # the food and winter scenes (2026-12-25)
        sc = P["scene"]
        name = "Paper Cut " + {"plate": "Plate", "pinni": "Pinni Box", "rajai": "Rajai", "phone": "Phone Away",
                               "paani": "Paani", "scroll": "Raat Scroll"}[sc]
        ks = {"plate": ("a", "b", "foods"), "pinni": ("label", "tag"), "rajai": ("win", "lose"), "phone": ("tag",), "paani": ("tag",), "scroll": ()}[sc]
        P = {"text": ", ".join(P[k].replace(";", ", ") for k in ks if P.get(k))}
    if base == "flow-kit":                                          # R40 to R42 (2026-12-24)
        name = {"giant": "Giant Word Pass", "fan": "Tile Fan", "read": "Small Print Zoom", "panels": "Panel Stack",
                "field": "Word Depth Field"}.get(P.get("scene", "fan"), "Flow Kit")
        P["text"] = re.sub(r"[*^]", "", P.get("text") or " / ".join(P[k] for k in ("title", "l1", "l2") if P.get(k))).replace("|", " ").replace("~", " ")
    if base == "pro-kit":                                           # the R31 pro editor pack (2026-12-17)
        name = PRO_SCENES.get(P.get("scene", "counter"), "Pro Kit")
        if P.get("items"):                                          # "emoji:Words" -> the words
            P["items"] = ", ".join(i.split(":")[-1] for i in P["items"].split(","))
        if P.get("rows"):                                           # chat "a|text;b|text" -> the texts
            P["text"] = " / ".join(r.split("|", 1)[-1] for r in P["rows"].split(";"))
        if P.get("q"):
            P["text"] = P["q"]
        if P.get("scene") == "counter":
            P["text"] = f"{P.get('prefix', '')}{P.get('to', '')}{P.get('unit', '')}, {P.get('label', '')}"
            P.pop("label", None)
    if base == "glass-ui":                                          # the Glass UI style (R30, decision 25)
        name = GUI_NAMES.get(P.get("scene", "stack"), "Glass UI")
        if P.get("items"):                                          # "icon:colour:Words" -> the words
            P["items"] = ", ".join(i.split(":")[-1] for i in P["items"].split(","))
        P.setdefault("text", P.get("word") or P.get("label") or P.get("icons", "").replace(",", ", "))
    if P.get("scene") == "cta" and P.get("pill", "").lower().startswith("follow"):
        name = "Follow Tap"
    if base == "camera-captions" and P.get("data"):            # the words in 3D: its groups, or the ring's phrases
        try:
            d = json.loads(P["data"])
            ws = [g["text"] for g in d.get("groups", [])] + [w[0] for w in (d.get("ring") or {}).get("words", [])]
            v = " / ".join(ws)
            return name, f"{name}: " + (v if len(v) <= 70 else v[:67] + "...")
        except (ValueError, KeyError, TypeError):
            pass
    if P.get("scene") == "bracket":
        return name, f"{name}: {P.get('num', '')} {P.get('unit', '')}".rstrip() + (f", {P['kicker']}" if P.get("kicker") else "")
    bits = []
    for k in ("pick", "value", "title", "label", "text", "lines", "name", "slam1", "line1", "message", "items", "words", "cards", "kicker", "punch", "labels"):
        v = P.get(k)
        if not v or (k == "words" and "pick" in P) or (k == "pick" and v.strip().isdigit()):
            continue
        if k == "cards":
            v = f"{len([c for c in v.split(';') if c.strip()])} real headlines"
        elif k in ("items", "words", "labels"):             # "01|Bones;02|Muscles" or "Energy,Nervous system"
            sep = ";" if ";" in v else ","
            v = ", ".join(" ".join(x.strip() for x in it.split("|") if x.strip()) for it in v.split(sep) if it.strip())
        v = v.replace("|", " ").replace("*", "").strip()
        bits.append(v if len(v) <= 70 else v[:67] + "...")
        if len(bits) == 2:
            break
    return name, ": ".join([name] + [", ".join(bits)]) if bits else name


def beats(e):
    """The beat chart (owner, 2026-11-28: "Always show beat chart of every video before rendering"): every beat in
    time order (b-roll, effects, glass overlays, the speaker between them, the end card) with the caption that starts
    in it, its position, and the sound cues; then the rule check. Writes edit.beats.png and edit.beats.md."""
    from PIL import Image, ImageDraw, ImageFont
    D, info, issues, _ = check(e)
    rows = []                                                   # (start, end, kind, text)
    sounds = [(s["t"], s["sfx"]) for s in e.get("sfx", [])]
    for b in e.get("broll", []):
        if b.get("template"):
            pi = page_info(b["template"]); name = describe(b["template"])[1]
            sounds += [(b["start"] + c["t"], c["sfx"]) for c in pi["s"] if c["t"] <= b["end"] - b["start"]]
        else:
            name = ({"split": "Split Stack: ", "stack": "Triple Stack: "}.get(b.get("layout"), "B-roll: ")
                    + (b.get("note") or " + ".join(Path(f).name for f in b.get("files") or [b["file"]])))
        if b.get("transition") in ("white", "flash"):
            sounds.append((b["start"], "swish"))
        elif b.get("transition") == "focus":
            sounds.append((b["start"], "whoosh"))
        elif b.get("transition") == "flashin":
            sounds += [(b["start"], "impact"), (b["end"], "impact")]
        elif b.get("transition") == "leak":
            sounds += [(b["start"] - 0.25, "whoosh"), (b["end"] - 0.25, "whoosh")]
        elif b.get("transition") == "stripes":
            sounds += [(b["start"] - 0.3, "swish"), (b["end"] - 0.3, "swish")]
        if b.get("transition") in ("flashin", "leak", "stripes"):
            name += " (" + {"flashin": "Flash In", "leak": "Light Leak " + b.get("leak_color", "red"),
                            "stripes": "Stripe Wipe " + b.get("stripe_color", "red")}[b["transition"]] + ")"
        rows.append((b["start"], b["end"], "B-roll", name))
    for b in e.get("_needs", []):                               # decision 23: footage to ask the owner for
        rows.append((b["start"], b["end"], "B-roll", "UPLOAD NEEDED: " + b["need"]))
    fx_sound = {"sticky": ("pop", 0.12), "wipe": ("swish", 0.8), "behind": ("thud", 0.18), "frames": ("shutter", 0.04),
                "outline": ("pop", 0.06), "textbody": ("swish", 0.02), "colorpop": ("thud", 0.02), "spotlight": ("swish", 0.1),
                "ribbon": ("swish", 0.12), "bignum": ("impact", 0.04), "dust": ("pop", 0.02), "iconpop": ("pop", 0.37),
                "across": ("tap", 0.14), "panel": ("whoosh", 0.02)}
    for f in e.get("effects", []):
        seq_ = [x.rpartition("@") for x in str(f.get("seq", "")).split("|") if "@" in x]   # R26 word sequence behind the head
        words = (f.get("words") or f.get("word") or f.get("text") or f.get("lines") or f.get("labels") or f.get("tags")
                 or (Path(f["clip"]).stem if f.get("clip") else "") or " / ".join(w for w, _, _ in seq_)).replace(",", " / ").replace("|", " / ")
        if f["effect"] == "pro-colorstack" and f.get("lines"):     # lines split on "|" only: a comma is part of a line
            words = " / ".join(ln.split(":")[0] for ln in str(f["lines"]).split("|"))
        if f["effect"] in DEPTH:
            words = " / ".join(str(f[k]) for k in ("lead", "text", "chip") if f.get(k))
        if f["effect"] == "pro-stack" and f.get("kicker"):
            words = f"{f['kicker']} / {words}"
        nm = PRO_NAMES.get(f["effect"]) or ("Typed Word Behind" if f["effect"] == "behind" and f.get("reveal") == "type" else
              "Outline Number" if f["effect"] == "bignum" and f.get("stroke") else NAMES.get(f["effect"], f["effect"]))
        nm += f" ({f['font'].replace('-', ' ').title()})" if f.get("font") else ""
        nm += {"clear": ", Glass", "red": ", Red Glass"}.get(f.get("glass"), "")       # Glass Type (owner, 2026-12-10)
        nm += (f", {round(f['opacity'] * 100)} %" if isinstance(f.get("opacity"), (int, float)) and f.get("opacity") != 0.7
               and not f.get("glass") else "")                 # the fill's opacity, when not the 70 % default
        nm += ", House Colours" if f.get("scheme") == "house" else ""
        nm += f", {f['red'].title()} Red" if f.get("red") not in (None, "light") and not f.get("glass") else ""
        rows.append((f["start"], f["end"], "Effect", nm + (" + Frame Down" if f.get("frame") == "down" else "")
                     + (f": {words}" if words else "")))
        sounds += [(float(at) + 0.12, f.get("word_sfx", "thud")) for _, _, at in seq_]
        snd, dt = fx_sound.get(f["effect"], ("whoosh", 0.25))
        if f["effect"] == "silhouette":                     # the flash sits on the cut at the end
            snd, dt = "whoosh", (float(f["word_at"]) if f.get("word_at") is not None else f["end"] - 0.1) - f["start"]
        if f["effect"] != "radio":                          # Radio Hook: silent; the drum and the score's punch open it
            sounds.append((f["start"] + dt, snd))
        if f["effect"] == "behind" and f.get("reveal") == "type":      # Typed Word Behind: typing, not a slam
            sounds[-1] = (f["start"] + 0.02, "type")
        one_panel = f["effect"] == "panel" and ";" not in str(f.get("text", ""))   # one pair: no slide across
        if f.get("word_at") is not None and f["effect"] != "silhouette" and not one_panel:
            at_ = float(f["word_at"])                          # what happens on word_at depends on the effect
            sounds += ([(at_, "whoosh"), (at_ + 0.2, "type")] if f["effect"] == "panel" else
                       [(at_, "fizz")] if f["effect"] == "dust" else [(at_ + 0.12, f.get("word_sfx", "thud"))])
    for m in e.get("moves", []):
        if m.get("move") in MOVES:
            mi = move_info(m)
            rows.append((*mi["span"], "Move", mi["label"]))
            sounds += mi["sounds"]
    for o in e.get("overlays", []):
        pi = page_info(o["template"])
        rows.append((o["start"], o["start"] + (o.get("_dur") or pi["d"]), "Overlay", describe(o["template"])[1]))
        sounds += [(o["start"] + c["t"], c["sfx"]) for c in pi["s"]]
    if (e.get("music") or {}).get("punches") is not None:
        sounds += [(p, "music punch") for p in music_punches(e)]
    if e.get("endcard"):
        ec = e["endcard"]; rows.append((D, D + ec.get("_dur", 0), "End card", describe(ec["template"])[1]))
    rows.sort()
    pics = [r for r in rows if r[2] in ("B-roll", "Effect")]
    t, gaps = 0.0, []                                          # the speaker on screen between full-picture beats
    for r in pics + [(D, D, "", "")]:
        if r[0] - t >= 0.3:
            gaps.append((t, r[0], "Speaker", "Talking head" + (" (hook)" if t < 0.01 and not e.get("continues") else "")))
        t = max(t, r[1])
    rows = sorted(rows + gaps)
    cues = []
    if e.get("captions") and str(e.get("_words", "")).lower().endswith(".srt"):
        for blk in Path(e["_words"]).read_text(encoding="utf-8").strip().split("\n\n"):
            ln = blk.strip().splitlines()
            if len(ln) >= 3 and "-->" in ln[1]:
                t0, t1 = [sum(float(x) * m for x, m in zip(v.strip().replace(",", ".").split(":"), (3600, 60, 1))) for v in ln[1].split("-->")]
                txt = " ".join(ln[2:]).strip()
                pos = e["captions"].get("position", "auto")
                if txt.startswith("{") and "}" in txt:
                    pos, txt = txt[1:txt.index("}")], txt[txt.index("}") + 1:].strip()
                cues.append((t0, t1, pos, txt))
    for c in (e.get("lockups") or {}).get("cues", []):
        cues.append((c["start"], c["end"], "lockup", f"{c.get('lead', '')} / {str(c['punch']).upper()}".strip(" /")))
    cues.sort()
    ts = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"
    def owner(t):                                           # each caption and sound belongs to one beat: the innermost
        hit = [i for i, r in enumerate(rows) if r[0] <= t < max(r[1], r[0] + 0.01)]
        if hit:
            return max(hit, key=lambda i: rows[i][0])
        # in no beat (before the first one starts, e.g. the 0.0 s boom ahead of a hook at 0.15 s): the nearest beat,
        # never the last one by default (fixed 2026-12-19: the first caption and boom were listed under the CTA)
        return min(range(len(rows)), key=lambda i: min(abs(t - rows[i][0]), abs(t - rows[i][1]))) if rows else None
    cap_of, snd_of = {}, {}
    for c in cues:
        cap_of.setdefault(owner(c[0]), []).append(c)
    for x in sounds:
        snd_of.setdefault(owner(x[0]), []).append(x)
    table = []
    for i, (a, b, kind, text) in enumerate(rows):
        caps = cap_of.get(i, [])
        snd = sorted(snd_of.get(i, []))
        table.append((f"{ts(a)}-{ts(b)}", kind, text, "  ".join(f'"{c[3]}" ({c[2]})' for c in caps),
                      ", ".join(f"{x[1]} {ts(x[0])}" for x in snd[:4]) + (" ..." if len(snd) > 4 else "")))
    # Markdown for the chat
    md = [f"# Beat chart: {e.get('out', e['_path'].stem)} ({D:.1f} s, {len(rows)} beats, look: {LOOKS.get(e.get('look', 'liquid'))})", "",
          "| # | Time | Beat | On screen | Caption (position) | Sound |", "|---|---|---|---|---|---|"]
    for i, r in enumerate(table, 1):
        md.append(f"| {i} | {r[0]} | {r[1]} | {r[2].replace('|', '/')} | {r[3].replace('|', '/')} | {r[4]} |")
    md += ["", *[f"- {lvl} {msg}" for lvl, msg in issues]]
    out_md = e["_path"].with_suffix(".beats.md"); out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    # the chart image
    def font(size, bold=False):
        for f in (("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf" if bold else "/usr/share/fonts/opentype/inter/Inter-Regular.otf"),
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            if Path(f).is_file():
                return ImageFont.truetype(f, size)
        return ImageFont.load_default()
    f, fb, fh = font(22), font(22, True), font(34, True)
    cols = [("#", 44), ("Time", 170), ("Beat", 120), ("On screen", 560), ("Caption (position)", 430), ("Sound", 300)]
    Wd = sum(w for _, w in cols) + 40
    probe_d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    def wrap(txt, w, fnt):
        out, line = [], ""
        for word in str(txt).split():
            t2 = (line + " " + word).strip()
            if probe_d.textlength(t2, font=fnt) <= w - 16: line = t2
            else:
                if line: out.append(line)
                line = word
        return out + ([line] if line else []) or [""]
    cells = [[wrap(v, w, f) for v, (_, w) in zip((i + 1,) + r, cols)] for i, r in enumerate(table)]
    heights = [max(len(c) for c in row) * 30 + 18 for row in cells]
    notes = [f"{lvl}  {msg}" for lvl, msg in issues]
    note_lines = [l for n in notes for l in wrap(n, Wd - 40, f)]
    Ht = 130 + 50 + sum(heights) + 30 + 32 * len(note_lines) + 30
    im = Image.new("RGB", (Wd, Ht), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.text((20, 24), f"Beat chart · {e.get('out', e['_path'].stem)}", font=fh, fill=(32, 43, 56))
    d.text((20, 74), f"{D:.1f} s · {len(rows)} beats · {len(cues)} captions · look: {LOOKS.get(e.get('look', 'liquid'))}"
                     f"{' · end card' if e.get('endcard') else ' · no end card'}", font=f, fill=(89, 104, 121))
    y = 130; x = 20
    d.rectangle((0, y, Wd, y + 50), fill=(234, 240, 246))
    for name, w in cols:
        d.text((x + 8, y + 13), name, font=fb, fill=(32, 43, 56)); x += w
    y += 50
    colour = {"B-roll": (211, 2, 4), "Effect": (32, 43, 56), "Move": (32, 43, 56), "Overlay": (89, 104, 121), "Speaker": (130, 144, 160), "End card": (211, 2, 4)}
    for k, (row, h) in enumerate(zip(cells, heights)):
        if k % 2: d.rectangle((0, y, Wd, y + h), fill=(247, 249, 251))
        x = 20
        for j, ((name, w), lines) in enumerate(zip(cols, row)):
            fnt = fb if j == 2 else f
            fill = colour.get(table[k][1], (32, 43, 56)) if j == 2 else (32, 43, 56)
            for li, l in enumerate(lines):
                d.text((x + 8, y + 9 + li * 30), l, font=fnt, fill=fill)
            x += w
        y += h
    y += 30
    for l in note_lines:
        d.text((20, y), l, font=f, fill=(196, 2, 5) if l.startswith("FAIL") else (89, 104, 121)); y += 32
    out = e["_path"].with_suffix(".beats.png"); im.save(out)
    return out, out_md, len(rows)


def caption_moment(e):
    """The middle of the first caption cue with a key word, else of the first cue (an .srt words file), or None."""
    kws = [k.lower() for k in e["captions"].get("keywords", [])]
    cues = []
    if str(e["_words"]).lower().endswith(".srt"):
        for blk in Path(e["_words"]).read_text(encoding="utf-8").strip().split("\n\n"):
            ln = blk.strip().splitlines()
            if len(ln) >= 3 and "-->" in ln[1]:
                t0, t1 = [sum(float(x) * m for x, m in zip(v.strip().replace(",", ".").split(":"), (3600, 60, 1)))
                          for v in ln[1].split("-->")]
                cues.append(((t0 + t1) / 2, " ".join(ln[2:]).lower()))
    else:                                               # words.json: the first word that is a key word, else the first
        try:
            ws = json.loads(Path(e["_words"]).read_text(encoding="utf-8"))
            ws = ws.get("words", ws) if isinstance(ws, dict) else ws
            cues = [((w["start"] + w["end"]) / 2, str(w.get("text", w.get("word", ""))).lower()) for w in ws]
        except (OSError, ValueError, KeyError, TypeError):
            cues = []
    hit = next((c for c in cues if any(k in c[1] for k in kws)), cues[0] if cues else None)
    return hit[0] if hit else None


def caption_still(e, cmd, ass, base, t, frame):
    """Burn one caption file on a still at time t; returns the y of each caption on screen then (\\pos)."""
    import re
    run(cmd, "captions")
    esc = str(ass).replace(":", r"\:")
    run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-loop", "1", "-framerate", "30", "-t", "0.2", "-i", base, "-vf",
         f"setpts=PTS+{t:.3f}/TB,ass={esc}:fontsdir={SK / 'assets' / 'fonts'}", "-frames:v", "1", frame], "caption frame")
    ys = []
    for ln in ass.read_text(encoding="utf-8").splitlines():
        if ln.startswith("Dialogue:"):
            f = ln.split(",", 9)
            t0, t1 = (sum(float(x) * m for x, m in zip(v.split(":"), (3600, 60, 1))) for v in (f[1], f[2]))
            m = re.search(r"\\pos\(\d+,(\d+)\)", f[9])
            if t0 <= t <= t1 and m:
                ys.append(int(m.group(1)))
    return ys


def looks(e, at=None, cap_at=None):
    """The same moment in every look, side by side, to ask the owner which one before the final render (owner,
    2026-11-28). Row 1: a glass card (the first real-glass overlay, or the one on screen at --at). Row 2: a caption
    with a key word (or the one at --caption-at). Renders single frames only: about a minute."""
    from PIL import Image, ImageDraw, ImageFont
    import re
    D, info, issues, _ = check(e)
    work = e["_base"] / "timeline_work"
    work.mkdir(exist_ok=True)
    sp = encode.probe(e["_src"])
    vf = (TONEMAP if info["hdr"] else "") + encode.scale(1080, 1920, sp["w"], sp["h"]) + \
        ("," + grade_vf(e) if grade_vf(e) else "") + ("," + e["correct"] if e.get("correct") else "") + ",setsar=1"

    def graded(t, out):
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{t:.3f}", "-i", e["_src"], "-vf", vf, "-frames:v", "1", out],
            f"graded frame at {t:.2f} s")

    ovs = [o for o in e.get("overlays", []) if o.get("glass", "real") == "real"]
    wordy = [o for o in ovs if not re.search(r"scene=(float|notify)\b", o["template"])]   # a card with words, not icons only
    o = next((o for o in ovs if at is not None and o["start"] <= at < o["start"] + o["_dur"]), None) if at is not None else \
        next(iter(wordy or ovs), None)
    if o is None:
        die("No glass card on screen there: give --at a time inside a real-glass overlay.")
    at = o["start"] + 0.75 * o["_dur"] if at is None else at
    tl = round(max(0.0, at - o["start"]), 2)
    tpl = SK / "templates" / o["template"]
    base, mask = work / "looks_base.png", work / "looks_mask.png"
    graded(at, base)
    run([*CJS(), tpl, "--transparent", "--glass-mask", "--still", str(tl), "--out", mask], "glass shapes")
    cards = {}
    for look in LOOKS:
        css = look_css(look, e.get("style"), o["template"])
        content, vid, frame = work / f"looks_{look}.png", work / f"looks_{look}.mp4", work / f"looks_{look}_card.png"
        run([*CJS(), tpl, "--transparent", "--real-glass", "--still", str(tl), "--out", content,
             *(["--css", css] if css else [])], f"{LOOKS[look]}: the card")
        run([PY, HERE / "glass.py", base, vid, "--content", content, "--mask", mask, "--at", "0", *glass_args(o, look, e.get("style"))],
            f"{LOOKS[look]}: real glass")
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", vid, "-frames:v", "1", frame], "frame")
        if o.get("behind"):                                 # the speaker in front of the card, as in the render
            mf = work / "looks_matte.png"
            run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{at:.3f}", "-i", (e["_base"] / o["behind"]).resolve(),
                 "-vf", "scale=1080:1920,format=gray", "-frames:v", "1", mf], "matte frame")
            card = Image.open(frame).convert("RGBA"); person = Image.open(base).convert("RGBA").resize(card.size)
            person.putalpha(Image.open(mf).convert("L").resize(card.size)); card.alpha_composite(person)
            card.convert("RGB").save(frame)
        cards[look] = frame
    caps = {}
    if e.get("captions"):
        if cap_at is None:
            cap_at = caption_moment(e)
        if cap_at is not None:
            cbase = work / "looks_capbase.png"
            graded(cap_at, cbase)
            src = work / "01_graded.mp4" if (work / "01_graded.mp4").is_file() else e["_src"]
            for look in LOOKS:
                ass = work / f"looks_{look}.ass"
                run(caption_cmd(e, src, ass, work, look) + ["--no-type-on"],   # the whole caption on the still, not half typed
                    f"{LOOKS[look]}: captions")
                frame = work / f"looks_{look}_cap.png"
                esc = str(ass).replace(":", r"\:")
                run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-loop", "1", "-framerate", "30", "-t", "0.2", "-i", cbase, "-vf",
                     f"setpts=PTS+{cap_at:.3f}/TB,ass={esc}:fontsdir={SK / 'assets' / 'fonts'}", "-frames:v", "1", frame], "caption frame")
                ys = []                                         # where the caption on screen at cap_at sits
                for ln in ass.read_text(encoding="utf-8").splitlines():
                    if ln.startswith("Dialogue:"):
                        f = ln.split(",", 9)
                        t0, t1 = (sum(float(x) * m for x, m in zip(v.split(":"), (3600, 60, 1))) for v in (f[1], f[2]))
                        m = re.search(r"\\pos\(\d+,(\d+)\)", f[9])
                        if t0 <= cap_at <= t1 and m:
                            ys.append(int(m.group(1)))
                caps[look] = (frame, ys)
    fb = next((f for f in ("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
               if Path(f).is_file()), None)
    F = ImageFont.truetype(fb, 30) if fb else ImageFont.load_default()
    cw, chh = 360, 640
    sheet = Image.new("RGB", (3 * cw + 20, 56 + chh + (120 if caps else 0)), "white")
    d = ImageDraw.Draw(sheet)
    for i, look in enumerate(LOOKS):
        x = i * (cw + 10)
        d.text((x + 6, 12), f"{i + 1}  {LOOKS[look]}" + ("  (now)" if look == e.get("look", "liquid") else ""), font=F, fill=(32, 43, 56))
        sheet.paste(Image.open(cards[look]).convert("RGB").resize((cw, chh)), (x, 56))
        if look in caps:
            fr, ys = caps[look]
            im = Image.open(fr).convert("RGB")
            y = int(sorted(ys)[len(ys) // 2]) if ys else 1500
            band = im.crop((90, max(0, y - 150), 990, min(1920, y + 40)))       # 900 x 190, scaled without squashing
            band = band.resize((cw, round(cw * band.height / band.width)))
            sheet.paste(band, (x, 56 + chh + 30))
    out = e["_path"].with_suffix(".looks.png")
    sheet.save(out)
    return out, at, cap_at


def fonts_sheet(e, keys=None, at=None, cap_at=None):
    """The same card and caption from this video in each font, to ask the owner which one (owner, 2026-12-11: "Make it
    flexible for different fonts use"). keys: the fonts to show (default: every font in assets/fonts/fonts.json; the
    plan shows the one now, the recommended upgrade and Poppins). A captions-only face shows the Inter card."""
    global CARD_FONT
    import fonts
    from PIL import Image, ImageDraw, ImageFont
    import re
    reg = fonts.registry()
    now = e.get("font", "inter")
    keys = list(dict.fromkeys(keys or fonts.keys()))
    for k in keys:
        fonts.get(k)
    D, info, issues, _ = check(e)
    work = e["_base"] / "timeline_work"
    work.mkdir(exist_ok=True)
    sp = encode.probe(e["_src"])
    vf = (TONEMAP if info["hdr"] else "") + encode.scale(1080, 1920, sp["w"], sp["h"]) + \
        ("," + grade_vf(e) if grade_vf(e) else "") + ("," + e["correct"] if e.get("correct") else "") + ",setsar=1"

    def graded(t, out):
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{t:.3f}", "-i", e["_src"], "-vf", vf, "-frames:v", "1", out],
            f"graded frame at {t:.2f} s")

    ovs = [o for o in e.get("overlays", []) if o.get("glass", "real") == "real"]
    wordy = [o for o in ovs if not re.search(r"scene=(float|notify)\b", o["template"])]
    o = next((o for o in ovs if at is not None and o["start"] <= at < o["start"] + o["_dur"]), None) if at is not None else \
        next(iter(wordy or ovs), None)
    cards, box = {}, None
    keep = CARD_FONT
    try:
        if o is not None:
            at = o["start"] + 0.75 * o["_dur"] if at is None else at
            tl = round(max(0.0, at - o["start"]), 2)
            tpl = SK / "templates" / o["template"]
            base = work / "fonts_base.png"
            graded(at, base)
            look = e.get("look", "liquid")
            css = look_css(look, e.get("style"), o["template"])
            for k in dict.fromkeys(k if reg["fonts"][k]["cards"] else "inter" for k in keys):
                CARD_FONT = None if k == "inter" else k
                mask, content, vid, frame = (work / f"fonts_{k}_{x}" for x in ("mask.png", "card.png", "card.mp4", "frame.png"))
                run([*CJS(), tpl, "--transparent", "--glass-mask", "--still", str(tl), "--out", mask], f"{k}: glass shapes")
                run([*CJS(), tpl, "--transparent", "--real-glass", "--still", str(tl), "--out", content,
                     *(["--css", css] if css else [])], f"{k}: the card")
                run([PY, HERE / "glass.py", base, vid, "--content", content, "--mask", mask, "--at", "0",
                     *glass_args(o, look, e.get("style"))], f"{k}: real glass")
                run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", vid, "-frames:v", "1", frame], "frame")
                cards[k] = frame
                a = np.maximum(np.asarray(Image.open(content).convert("RGBA"))[..., 3],   # the words and the glass
                               np.asarray(Image.open(mask).convert("RGBA"))[..., 3])
                ys, xs = np.nonzero(a > 12)
                if len(xs):
                    b = (xs.min(), ys.min(), xs.max(), ys.max())
                    box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    finally:
        CARD_FONT = keep
    caps = {}
    if e.get("captions"):
        cap_at = caption_moment(e) if cap_at is None else cap_at
        if cap_at is not None:
            cbase = work / "fonts_capbase.png"
            graded(cap_at, cbase)
            src = work / "01_graded.mp4" if (work / "01_graded.mp4").is_file() else e["_src"]
            for k in keys:
                ass, frame = work / f"fonts_{k}.ass", work / f"fonts_{k}_cap.png"
                cmd = [x for x in caption_cmd(e, src, ass, work) + ["--no-type-on"]]
                if "--font" in cmd:
                    i = cmd.index("--font"); del cmd[i:i + 2]
                cmd += ["--font", k]
                caps[k] = (frame, caption_still(e, cmd, ass, cbase, cap_at, frame))
    if not cards and not caps:
        die("No glass card or caption to show: the font sheet needs an overlay or captions.")
    fb = next((f for f in ("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
               if Path(f).is_file()), None)
    F = ImageFont.truetype(fb, 24) if fb else ImageFont.load_default()
    cw = 360
    if box is not None:                                     # the card, cropped to where it sits, padded
        x0, y0, x1, y1 = max(0, box[0] - 30), max(0, box[1] - 30), min(1080, box[2] + 30), min(1920, box[3] + 30)
        ch = round(cw * (y1 - y0) / (x1 - x0))
    capw, caph = 900, 330                                   # the caption band: room for a lead line and three lines
    cph = round(cw * caph / capw) if caps else 0
    cols = min(3, len(keys)); rows = -(-len(keys) // cols)
    cell = 44 + (ch + 8 if box is not None else 0) + cph
    sheet = Image.new("RGB", (cols * (cw + 12) - 12, rows * (cell + 16)), "white")
    d = ImageDraw.Draw(sheet)
    for i, k in enumerate(keys):
        x, y = (i % cols) * (cw + 12), (i // cols) * (cell + 16)
        tag = " (now)" if k == now else " (Upgrade)" if k == reg["recommended"] else \
            " (captions)" if not reg["fonts"][k]["cards"] else ""
        d.text((x + 4, y + 8), f"{i + 1}  {reg['fonts'][k]['name']}", font=F, fill=(32, 43, 56))
        d.text((x + 10 + d.textlength(f"{i + 1}  {reg['fonts'][k]['name']}", font=F), y + 8), tag, font=F,
               fill=(196, 2, 5) if tag == " (Upgrade)" else (110, 120, 132))
        yy = y + 44
        if box is not None:
            card = cards.get(k if reg["fonts"][k]["cards"] else "inter")
            sheet.paste(Image.open(card).convert("RGB").crop((x0, y0, x1, y1)).resize((cw, ch)), (x, yy))
            yy += ch + 8
        if k in caps:
            fr, ys = caps[k]
            im = Image.open(fr).convert("RGB")
            cy = int(sorted(ys)[len(ys) // 2]) if ys else 1500
            band = im.crop((90, max(0, cy - 170), 990, min(1920, cy + 160)))
            sheet.paste(band.resize((cw, round(cw * band.height / band.width))), (x, yy))
    out = e["_path"].with_suffix(".fonts.png")
    sheet.save(out)
    return out, at, cap_at


def styles(e):
    """Both styles on this video's own frame, side by side, to ask the owner which one before the render (owner,
    2026-12-11: "make it flexible. ask me the style then render video", "for better understanding"). 1 Glass UI: a Glass
    Stack in clear glass, white words, icon tiles. 2 House Liquid Glass: a Toggle List with the rose-to-ice tint and ink
    words. The same phrases in both: "style_words" in edit.json, else the first overlay's words. About a minute."""
    from PIL import Image, ImageDraw, ImageFont
    from urllib.parse import parse_qsl
    D, info, issues, _ = check(e)
    work = e["_base"] / "timeline_work"
    work.mkdir(exist_ok=True)
    words, o = e.get("style_words"), None
    for ov in e.get("overlays", []):                          # the first card with phrases (not the icon names of a float)
        if "scene=float" in ov["template"] or "scene=notify" in ov["template"]:
            continue
        parts = [w.strip() for w in describe(ov["template"])[1].split(":", 1)[-1].split(",") if w.strip()]
        if len(parts) >= 2:
            words, o = words or parts, ov
            break
    words = [str(w).replace(",", " ").replace(":", " ")[:24] for w in (words or ["Label checked", "Seal intact", "Batch code scanned"])][:3]
    o = o or next(iter(e.get("overlays", [])), None)
    at = o["start"] + 0.5 * o["_dur"] if o else 0.4 * D
    top = dict(parse_qsl(o["template"].partition("?")[2])).get("top", "1080") if o else "1080"
    sp = encode.probe(e["_src"])
    vf = (TONEMAP if info["hdr"] else "") + encode.scale(1080, 1920, sp["w"], sp["h"]) + \
        ("," + grade_vf(e) if grade_vf(e) else "") + ("," + e["correct"] if e.get("correct") else "") + ",setsar=1"
    base = work / "styles_base.png"
    run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{at:.3f}", "-i", e["_src"], "-vf", vf, "-frames:v", "1", base],
        f"graded frame at {at:.2f} s")
    icons = (("circle-check", "green"), ("shield-check", "blue"), ("sparkles", "purple"))
    pairs = {"glass-ui": ("glass-ui.html?scene=stack&top=" + top + "&items=" + ",".join(f"{icons[i][0]}:{icons[i][1]}:{w}" for i, w in enumerate(words)), 3.0),
             "house": ("motion-kit.html?scene=toggle&title=&items=" + ",".join(words), 2.6)}
    frames = {}
    for st, (tpl, tl) in pairs.items():
        content, mask, vid, frame = (work / f"styles_{st}{x}" for x in (".png", "_mask.png", ".mp4", "_card.png"))
        run([*CJS(), SK / "templates" / tpl, "--transparent", "--real-glass", "--still", str(tl), "--out", content],
            f"{STYLES[st]}: the card")
        run([*CJS(), SK / "templates" / tpl, "--transparent", "--glass-mask", "--still", str(tl), "--out", mask],
            f"{STYLES[st]}: glass shapes")
        run([PY, HERE / "glass.py", base, vid, "--content", content, "--mask", mask, "--at", "0", *glass_args({"template": tpl}, "liquid")],
            f"{STYLES[st]}: real glass")
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", vid, "-frames:v", "1", frame], "frame")
        frames[st] = frame
    fb = next((f for f in ("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
               if Path(f).is_file()), None)
    F, f2 = (ImageFont.truetype(fb, 30), ImageFont.truetype(fb, 21)) if fb else (ImageFont.load_default(),) * 2
    kind = "smoked" if GLASS_UI["smoke"] > 0 else "clear"         # medium smoke since 2026-12-22; an older reel stays clear
    notes = {"glass-ui": f"{kind} glass, white words, icon tiles; house cards, 3D UI and b-roll beats (in the speaker's "
                         f"blurred room) turn {kind} and white too; captions white, typed in as spoken, light red key word; "
                         "Glitch Cut, Light Wipe",
             "house": "rose-to-ice glass, ink words, Logo Red; b-roll beats on the white stage; captions white to ice, "
                      "Logo Red key word; calm springs; Whip Slide only"}
    cw, chh = 450, 800

    def wrap(text, font, width):                              # words to lines that fit the column (2026-12-11 fix: they ran over)
        lines, cur = [], ""
        for w in text.split():
            if cur and ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(cur + " " + w, font=font) > width:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        return lines + [cur]
    wrapped = {st: wrap(notes[st], f2, cw - 12) for st in STYLES}
    sheet = Image.new("RGB", (2 * cw + 10, 56 + chh + 16 + 28 * max(map(len, wrapped.values()))), "white")
    d = ImageDraw.Draw(sheet)
    for i, st in enumerate(STYLES):
        x = i * (cw + 10)
        head = f"{i + 1}  {STYLES[st]}" + (", recommended" if st == "glass-ui" else "") + (", now" if st == e.get("style") else "")
        hf = F
        while fb and d.textlength(head, font=hf) > cw - 12 and hf.size > 18:   # the header fits its own column
            hf = ImageFont.truetype(fb, hf.size - 2)
        d.text((x + 6, 12), head, font=hf, fill=(32, 43, 56))
        sheet.paste(Image.open(frames[st]).convert("RGB").resize((cw, chh)), (x, 56))
        for k, ln in enumerate(wrapped[st]):
            d.text((x + 6, 56 + chh + 8 + k * 28), ln, font=f2, fill=(70, 80, 92))
    out = e["_path"].with_suffix(".styles.png")
    sheet.save(out)
    return out, at


def studio_needs(e):
    """What the owner can send for studio-quality output (owner, 2026-12-11: "so i can full fill your recuirements for
    studio quality output"): checked on the take, not guessed."""
    p, needs = encode.probe(e["_src"]), []
    note = encode.source_note(e["_src"])
    if note:
        needs.append("the original camera file: " + note)
    elif p["vbr"] and p["vbr"] < 8_000_000 and min(p["w"], p["h"]) <= 1080:
        needs.append(f"the original camera file: this copy is {p['vbr'] / 1e6:.1f} Mbit/s, so fine detail is lost (attach it "
                     "as a Document in WhatsApp, or share it by Google Drive)")
    if not p["acodec"]:
        needs.append("the sound: this take has no audio track")
    elif p["abr"] and p["abr"] < 128_000:
        needs.append(f"cleaner sound: the audio is {p['abr'] // 1000} kbit/s; a separate mic recording if you have one")
    for b in e.get("_needs", []):
        needs.append(f"b-roll for {b['start']:.1f}-{b['end']:.1f} s: {b['need']}")
    return needs


def render(e, preview=False, plate_only=False):
    """preview (owner, 2026-12-03: "FIRST SHOW ME LOW QUALITY FINAL VIDEO"): the same edit and look, with fast steps,
    no motion-blur sub-frames and a small <out>-preview.mp4 (720x1280) instead of the delivery files.
    plate_only (2026-12-14, the Premiere export): stop after the b-roll, effects and moves and return that picture and its
    sound cues; the glass, captions and end card then go on their own tracks (premiere.py)."""
    import os
    global SS
    SS = 1 if preview else int(e.get("ss", 2))
    (e["_base"] / "timeline_work").mkdir(exist_ok=True)       # the scheme this film was made in, for later patches
    (e["_base"] / "timeline_work" / "scheme.txt").write_text(e.get("scheme", "r33"))
    (e["_base"] / "timeline_work" / "smoke.txt").write_text(str(GLASS_UI["smoke"]))
    if preview:
        os.environ["NH_PREVIEW"] = "1"                       # every script it runs encodes fast (encode.py)
        encode.WORK = encode.PREVIEW_WORK
    if e.get("_needs") and not preview:                       # decision 23: never a final cut with a shot missing
        die("These b-roll shots still need the owner's footage (decision 23): "
            + "; ".join(f"{b['start']:.1f}-{b['end']:.1f} s {b['need']}" for b in e["_needs"])
            + ". Ask for the upload, or drop the entries to cut without them.")
    if not preview and e.get("style") not in STYLES:          # decision 25: ask the style, then render
        die("Ask the owner the style first (decision 25): show the style sheet (timeline.py styles edit.json), then set "
            "\"style\": \"glass-ui\" or \"house\" in edit.json and render.")
    D, info, issues, png = check(e)
    for lvl, msg in issues:
        print(f"{lvl}  {msg}")
    if any(lvl == "FAIL" for lvl, _ in issues) and not e.get("_patch"):    # a patch window may cut a rule's context
        die("Fix the FAIL lines in edit.json first.")
    base = e["_base"]
    work = base / "timeline_work"
    work.mkdir(exist_ok=True)
    cur = reframe(e, info, work)
    def advance(old, new):
        # a final render keeps only the newest step file (2026-12-12: every 05_overlay copy, about 0.8 GB at CRF 4, was
        # kept and twelve of them filled the session's disk allowance mid-render); 01_graded stays for looks and music
        old = Path(old)
        if not preview and old != Path(new) and old.parent == Path(work) and old.name[:2] in {"02", "03", "04", "05", "06"} \
                and old.is_file():
            old.unlink()
        return new
    blur = ["--blur", str(int(e["motion_blur"]))] if int(e.get("motion_blur", 1)) > 1 and not preview else []
    cues = []                                   # (file, offset) for sfx.py
    spans = card_spans(e) if blur_size(e) and not plate_only else []
    if blur_size(e) and (spans or any(b.get("template") for b in e.get("broll", []))):
        m = person_matte(e, work, make=True)
        for k, (a, b) in enumerate(spans):                    # before everything else, so words behind the head stay sharp
            nxt = work / f"02_room{k}.mp4"
            windowed(cur, nxt, a - 0.35, b, lambda src, dst, off, ms: [PY, HERE / "room_blur.py", "video", src, dst, "--matte", ms[0],
                     "--when", f"{max(0.0, a - off):.3f}-{b - off:.3f}", "--sigma", blur_size(e)], f"soft room behind the card {a:.1f}-{b:.1f} s", [m])
            cur = advance(cur, nxt)
    (work / "room_blur.txt").write_text(json.dumps(e.get("room_blur", "broll")))
    if not plate_only:
        draw_all(e, work, blur)
    if e.get("broll"):
        for i, b in enumerate(e["broll"]):
            if b.get("template"):               # a motion-kit beat: render it, keep its colours ungraded, keep its sounds
                beat = render_beat(e, b, i, work, blur)
                if beat.with_suffix(".sfx.json").is_file():
                    cues.append((beat.with_suffix(".sfx.json"), b["start"] - float(b.get("in", 0))))
        spec = work / "broll.json"
        spec.write_text(json.dumps([{k: v for k, v in b.items() if not k.startswith("_") and k != "template"} | {"file": b["_file"]}
                                    | ({"grade": False} if b.get("template") else {})
                                    | ({"grade": e["grade"]} if e.get("grade") in ("lowkey", *GLOW_COLOUR) and not b.get("template") and "grade" not in b else {})
                                    | ({"glow": e["glow"]} if e.get("glow") and not b.get("template") else {})
                                    for b in e["broll"]]))
        nxt = work / "02_broll.mp4"
        room = e.get("beat_room", "take")    # Glass UI: the transitions and cut-out stills in the speaker's room too (2026-12-13)
        room = ["--room", room] if e.get("style") == "glass-ui" and not look_css(e.get("look", "liquid")) and room in ("take", "ink") else []
        run([PY, HERE / "broll.py", cur, nxt, "--spec", spec, "--plan-out", work / "broll_plan.json", *room,
             *(["--hold-start", "0"] if e.get("continues") else [])], "b-roll cutaways" + (" (Glass UI room)" if room else ""))   # a middle part has no hook
        cur = advance(cur, nxt)
    for i, f in enumerate(sorted(e.get("effects", []), key=lambda f: f["start"])):
        nxt = work / f"03_fx{i}_{f['effect']}.mp4"
        if f["effect"] in PRO:                                   # R31 pro pack (fx_pro.py)
            eff = f["effect"][4:]
            cmd = []
            for k in PRO_KEYS:
                v = f.get(k, e.get("_accent") if k == "accent" else None)
                if v is None:
                    continue
                if k == "clip":
                    v = str((base / v).resolve())
                if k == "objects":                               # prop names stay names; pictures become full paths
                    v = "|".join(q if (HERE.parent / f"assets/props3d/{q}.png").is_file() else str((base / q).resolve()) for q in str(v).split("|"))
                if k == "fan":
                    v = "|".join(str((base / q).resolve()) for q in str(v).split("|"))
                cmd += [f"--{k.replace('_', '-')}", str(v)]
            cmd += [f"--{k}" for k in PRO_FLAGS if f.get(k)]
            if f.get("lead_in") is False:
                cmd += ["--no-lead-in"]
            if e.get("scheme", "r33") == "house" and "theme" not in f:
                cmd += ["--theme", "reference"]            # the R31 look these pieces had before the R33 scheme
            if eff in ("stack", "bgsplit", "bgcard", "inset", "colorstack", "statcard", "pointer", "doodle", "rise", "topicscene", "bwscene", "iconpeek", "iconword"):
                m = f.get("matte")                               # (cut to the effect's seconds below)
                if m in (None, "auto"):                          # reuse the edit's own matte before making one (2026-12-20)
                    m = e.get("matte") or next((g["matte"] for g in e["effects"]
                                                if g.get("matte") not in (None, "auto")), None)
                if m in (None, "auto"):
                    m = work / f"person_matte_{Path(e['source']).stem}.mp4"
                    if not m.is_file():
                        src = work / "01_graded.mp4" if (work / "01_graded.mp4").is_file() else e["_src"]
                        run([PY, HERE / "person_cutout.py", src, work / "_cutout_unused.mp4", "--no-grade", "--matte-out", m],
                            "the person's matte for the R31 pieces (about 20 minutes, once)")
                else:
                    m = (base / m).resolve()
                if eff in ("inset", "doodle") and not f.get("behind"):
                    m = None
            else:
                m = None
            opts = list(cmd)
            def make(src, dst, off, ms, f=f, eff=eff, opts=opts):
                sec = lambda k: f"{max(0.0, float(f[k]) - off):.4f}"
                at = sec("at" if "at" in f else "start") if eff in PRO_AT else f"{sec('start')}-{sec('end')}"
                return [PY, HERE / "fx_pro.py", eff, src, dst, "--at", at, *opts, *(["--matte", ms[0]] if ms else [])]
            what, ms = f"{f['effect']} {f['start']}-{f['end']} s", [m] if m else []
            if f.get("colors") == "auto" or eff in PRO_AT:         # auto colours read the whole take; the cut effects are short passes round a cut
                run(make(cur, nxt, 0.0, ms), what); off = 0.0
            else:
                off = windowed(cur, nxt, float(f["start"]), float(f["end"]), make, what, ms)
            cues.append((nxt.with_suffix(".sfx.json"), off))
            if nxt.with_suffix(".boxes.json").is_file():          # the Colour Stack's line boxes, for the captions
                e.setdefault("_boxes", []).extend(dict(b, t0=round(b["t0"] + off, 3), t1=round(b["t1"] + off, 3))
                                                  for b in json.loads(nxt.with_suffix(".boxes.json").read_text()))
            cur = advance(cur, nxt)
            continue
        if f["effect"] in BLEND:                                 # Blend Behind (blend.py behind, 2026-12-19): every
            group = sorted((g for g in e["effects"] if g["effect"] in BLEND), key=lambda g: g["start"])  # window in one pass, one size (owner: "each
            if f is not group[0]:                                # word behind the head")
                continue
            m = f.get("matte")
            if m in (None, "auto"):
                m = work / f"person_matte_{Path(e['source']).stem}.mp4"
                if not m.is_file():
                    src = work / "01_graded.mp4" if (work / "01_graded.mp4").is_file() else e["_src"]
                    run([PY, HERE / "person_cutout.py", src, work / "_cutout_unused.mp4", "--no-grade", "--matte-out", m],
                        "the person's matte (about 20 minutes, once)")
            else:
                m = (base / m).resolve()
            spec = [{"at": f"{g['start']}-{g['end']}", "key_colour": g.get("key_colour") or e.get("_accent") or "#D30204",
                     **{k: g[k] for k in BLEND_KEYS if g.get(k) is not None and k not in ("size", "fit", "track", "font")}}
                    for g in group]
            (work / "blend_behind.json").write_text(json.dumps(spec, indent=1))
            cmd = [PY, HERE / "blend.py", "behind", cur, nxt, "--spec", work / "blend_behind.json",
                   "--words", blend_words(e, f), "--matte", m, "--font", f.get("font") or card_family(e)]
            for k in ("size", "fit", "track"):                   # one size for every word: from the first entry
                if f.get(k) is not None:
                    cmd += [f"--{k}", str(f[k])]
            run(cmd, "Blend Behind " + ", ".join(x["at"] + " s" for x in spec))
            cur = advance(cur, nxt)
            continue
        cmd = [PY, HERE / "fx.py", f["effect"], cur, nxt, "--at", f"{f['start']}-{f['end']}"]
        for k in ("words", "matte", "tilt", "spheres", "radius", "stage", "text", "badge", "anchor", "bg", "before", "mode", "top", "word", "word_at", "word_sfx", "seq", "bars", "color", "items", "list_title", "images", "layout",
                  "tone", "shape", "source", "icons", "frame", "scale", "font", "reveal", "stroke", "glass", "opacity", "scheme", "red"):
            if k in f:
                v = f[k]
                if k == "stroke":                                  # an on/off flag (Outline Number)
                    cmd += ["--stroke"] if v else []
                    continue
                if k in ("matte", "bg", "before") and v not in ("wall", "head", "stage", "blur"):
                    v = str((base / v).resolve())
                if k == "images":                                   # Photo Frames: each photo next to edit.json
                    v = ",".join(str((base / x.strip()).resolve()) for x in (v if isinstance(v, list) else str(v).split(",")))
                cmd += [f"--{k.replace('_', '-')}", str(v)]
        if f["effect"] == "wipe" and "before" not in f:          # before = the same reframe without the grade
            raw = work / "00_ungraded.mp4"
            if not raw.is_file():
                run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", e["_src"], "-vf",
                     (TONEMAP if info["hdr"] else "") + encode.scale(1080, 1920, *(lambda p: (p["w"], p["h"]))(encode.probe(e["_src"]))) + ",fps=30,setsar=1",
                     *encode.WORK, "-an", raw], "ungraded reframe for before + after")
            cmd += ["--before", raw]
        run(cmd, f"{f['effect']} {f['start']}-{f['end']} s")
        cues.append((nxt.with_suffix(".sfx.json"), 0))
        cur = advance(cur, nxt)
    if e.get("moves"):                          # Whip Slide and Slide Aside and Back (slide.py, owner's OK 2026-12-03)
        spec = work / "moves.json"
        spec.write_text(json.dumps([{k: v for k, v in m.items() if not k.startswith("_")} for m in e["moves"]]))
        nxt = work / "03a_moves.mp4"
        run([PY, HERE / "slide.py", cur, nxt, "--spec", spec], "whip slides and slide aside")
        cues.append((nxt.with_suffix(".sfx.json"), 0))
        cur = advance(cur, nxt)
    if plate_only:
        return cur, cues
    if e.get("bottom_blur"):                    # R6 band under low cards and captions (owner, 2026-11-30); only in its windows
        bb = e["bottom_blur"] if isinstance(e["bottom_blur"], dict) else {}
        nxt = work / "03b_bottom_blur.mp4"
        run([PY, HERE / "bottom_blur.py", cur, nxt, *(["--when", bb["when"]] if bb.get("when") else []),
             *(["--tone", bb["tone"]] if bb.get("tone") else []),
             *[x for k in ("start", "full", "sigma", "fade") if bb.get(k) is not None for x in (f"--{k}", str(bb[k]))]], "bottom blur band")
        cur = advance(cur, nxt)
    cap = e.get("captions")
    ass = None
    if cap and e.get("_ass"):                   # a patch: the full film's own captions, shifted to the window
        ass = Path(e["_ass"])
    elif cap:
        ass = work / "captions.ass"
        run(caption_cmd(e, cur, ass, work), "captions")
        if cap.get("blur"):
            nxt = work / "04_blur.mp4"
            run([PY, HERE / "bottom_blur.py", cur, nxt, "--plan", work / "caption_plan.json"], "bottom blur band (only when needed)")
            cur = advance(cur, nxt)
    # a Canvas Story laid over the talk fills the frame: a caption still up when it opens ends there (2026-12-22: a held
    # "gayi," stayed on the dark scene for 0.18 s)
    full = [{"t0": float(o["start"]), "t1": float(o["start"]) + float(o["_dur"]), "box": [0, 0, 1080, 1920]}
            for o in e.get("overlays", []) if o["template"].startswith("canvas-kit")]
    if ass and (e.get("_boxes") or full):
        ass_yield(ass, e.get("_boxes", []) + full)
    for i, o in sorted(enumerate(e.get("overlays", [])), key=lambda x: x[1]["start"]):
        tpl, nxt = SK / "templates" / o["template"], work / f"05_overlay{i}.mp4"
        if o.get("glass", "real") == "real":    # real glass: the footage is bent, frosted and lit under each panel (glass.py)
            look = e.get("look", "liquid")
            mov, mask = (draw_graphic(*x) for x in overlay_media(e, o, work, blur)[:2])
            windowed(cur, nxt, float(o["start"]), float(o["start"]) + float(o["_dur"]),
                     lambda src, dst, off, ms: [PY, HERE / "glass.py", src, dst, "--content", mov, "--mask", mask, "--at", f"{o['start'] - off:.4f}",
                                                *glass_args(o, look, e.get("style"))], "real glass over the footage")
            if not preview:
                note_cards(work, o["template"], glass=mov, mask=mask)
        else:                                   # "glass": "flat": the near-opaque panels, as rendered
            mov = draw_graphic(*overlay_media(e, o, work, blur)[0])
            windowed(cur, nxt, float(o["start"]), float(o["start"]) + float(o["_dur"]),
                     lambda src, dst, off, ms: ["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", src, "-itsoffset", f"{o['start'] - off:.4f}", "-i", mov,
                                                "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass[v]", "-map", "[v]", "-map", "0:a?",
                                                *encode.WORK, "-c:a", "copy", dst], "composite overlay")
            if not preview:
                note_cards(work, o["template"], mov=mov)
        if mov.with_suffix(".sfx.json").is_file():
            cues.append((mov.with_suffix(".sfx.json"), o["start"]))
        if o.get("behind"):                     # the person back on top (Glass Halo, Card Fan): footage before the overlay, keyed by the matte
            fin = work / f"05_overlay{i}_behind.mp4"
            a, z = o["start"], o["start"] + o["_dur"]
            run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", nxt, "-i", cur, "-i", (base / o["behind"]).resolve(), "-filter_complex",
                 "[2:v]scale=1080:1920,format=gray[m];[1:v]format=yuva420p[p0];[p0][m]alphamerge[p];"
                 f"[0:v][p]overlay=0:0:enable='between(t,{a:.3f},{z:.3f})'[v]", "-map", "[v]", "-map", "0:a?", *encode.WORK,
                 "-c:a", "copy", fin], "the speaker in front of the overlay")
            nxt = fin
        if o.get("front"):                      # 3D Camera Captions: the same page's front layer, over the speaker
            fmov = draw_graphic(*overlay_media(e, o, work, blur)[-1])
            fin = work / f"05_overlay{i}_front.mp4"
            run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", nxt, "-itsoffset", str(o["start"]), "-i", fmov, "-filter_complex",
                 "[0:v][1:v]overlay=0:0:eof_action=pass[v]", "-map", "[v]", "-map", "0:a?", *encode.WORK,
                 "-c:a", "copy", fin], "the words in front of the speaker")
            nxt = fin
            if not preview:
                note_cards(work, o["template"], front=fmov)
        cur = advance(cur, nxt)
    if (e.get("lockups") or {}).get("cues"):     # lead-in + punch captions (R3, R21, R24), over everything but the captions
        from urllib.parse import quote
        lk = e["lockups"]; data = {"cues": lk["cues"], "y": lk.get("y", 0.185), "size": lk.get("size", 1)}
        tpl = "lockup-captions.html?data=" + quote(json.dumps(data, ensure_ascii=False)) + \
              "".join(f"&{k}={lk[k]}" for k in ("tone", "accent", "pair") if lk.get(k))
        mov = media(work, "lockups", tpl, ".mov", blur)
        if not cached(mov, "render the lockup captions"):
            run([*CJS(), SK / "templates" / tpl, "--transparent", "--out", mov, *blur], "render the lockup captions")
        nxt = work / "05_lockups.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", cur, "-i", mov, "-filter_complex",
             "[0:v][1:v]overlay=0:0:eof_action=pass[v]", "-map", "[v]", "-map", "0:a?", *encode.WORK, "-c:a", "copy", nxt], "lay in the lockup captions")
        cur = advance(cur, nxt)
    if ass:
        run([PY, HERE / "caption_tone.py", ass, cur], "caption tone at the cuts")   # a word held over a cut takes the new shot's tone
        nxt = work / "06_captions.mp4"
        esc = str(ass).replace(":", r"\:")
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", cur, "-vf", f"ass={esc}:fontsdir={SK / 'assets' / 'fonts'}",
             *encode.WORK, "-c:a", "copy", nxt], "burn captions")
        if not preview and not e.get("_patch") and Path(cur).parent == Path(work) and Path(cur).name[:2] in {"02", "03", "04", "05"}:
            Path(cur).replace(work / "05_clean.mp4"); cur = nxt     # the picture before the captions, for stress.py (2026-12-29: it was deleted here)
        else:
            cur = advance(cur, nxt)
    if e.get("_patch"):                         # the window's picture, for patch() to splice in
        return cur
    if e.get("endcard"):
        ec = e["endcard"]
        card = media(work, "endcard", f"{ec['template']}@{ec.get('from', 0)}", ".mp4", blur)
        if not cached(card, "render end card"):
            run([*CJS(), SK / "templates" / ec["template"], "--from", str(ec.get("from", 0)), "--out", card, *blur], "render end card")
        main_d, X = probe(cur)["dur"], 0.4
        off = round(main_d - X, 3)
        if card.with_suffix(".sfx.json").is_file():
            cues.append((card.with_suffix(".sfx.json"), off))
        card_d = probe(card)["dur"]
        has_a = probe(cur)["audio"]
        nxt = work / "07_endcard.mp4"
        audio_in = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"] if not has_a else []
        a_src = "[2:a]atrim=0:%s," % main_d if not has_a else "[0:a]"
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", cur, "-i", card, *audio_in, "-filter_complex",
             f"[0:v]fps=30,format=yuv420p,setsar=1[a];[1:v]fps=30,format=yuv420p,setsar=1[b];"
             f"[a][b]xfade=transition=fadewhite:duration={X}:offset={off}[v];"
             f"{a_src}afade=t=out:st={off}:d={X},apad=pad_dur={round(card_d - X, 3)},aresample=48000[a2]",
             "-map", "[v]", "-map", "[a2]", *encode.WORK, *encode.AUDIO, nxt],
            "append the end card (dip to white)")
        cur = advance(cur, nxt)
    out = (base / e.get("out", "final.mp4")).resolve()
    mixed = work / "08_mixed.mp4"
    cmd = [PY, HERE / "sfx.py", cur, mixed]
    for f, o in cues:
        if Path(f).is_file():
            cmd += ["--cues", f"{f}@{o}"]
    if (work / "broll_plan.json").is_file():
        cmd += ["--broll", work / "broll_plan.json"]
    for s in e.get("sfx", []):
        cmd += ["--at", f"{s['t']}={s['sfx']}" + (f"@{s['gain']}" if "gain" in s else "")]
    if len(cmd) > 4:
        run(cmd, "sound effects and loudness")
    elif probe(cur)["audio"]:
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", cur, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:attack=1:release=60:level=disabled,aresample=48000",
             *encode.AUDIO, mixed], "loudness")
    else:
        shutil.copy(cur, mixed)
    return deliver(e, music_mix(e, mixed, work), out, png, preview)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    vals = [ln.split()[1] for ln in r.stderr.splitlines() if ln.strip().startswith("I:")]
    return float(vals[-1]) if vals else -70.0


def music_plan(e, T):
    """The score's cue points from the edit, when "music" doesn't list them: every whip, b-roll start, overlay start and
    lockup; times within 0.5 s count once (a whip wins, else the earliest). The intro lands on the first beat of an
    overlay that opens the reel; the ending (the score resolves and fades) at the call to action, else 3 s before the end."""
    m = e.get("music") or {}
    from urllib.parse import parse_qs, urlsplit
    ov = sorted(e.get("overlays", []), key=lambda o: o["start"])
    cta = [o["start"] for o in ov if parse_qs(urlsplit(o["template"]).query).get("scene", [""])[0] == "cta"]
    ending = float(m["ending"]) if "ending" in m else (cta[-1] if cta else max(0.0, T - 3.0))
    intro = m.get("intro")
    if intro is None:
        first = [o for o in ov if o["start"] < 1.5 and o.get("beats")]
        intro = round(first[0]["start"] + float(first[0]["beats"][0]), 3) if first else 0.0
    if "cuts" in m:
        cuts = [float(c) for c in m["cuts"]]
    else:
        pts = [(float(v["at"]), 0) for v in e.get("moves", []) if v.get("move") in CUT_MOVES]
        pts += [(float(b["start"]), 1) for b in e.get("broll", [])]
        pts += [(float(o["start"]), 2) for o in ov]
        pts += [(float(c["start"]), 2) for c in (e.get("lockups") or {}).get("cues", [])]
        pts = sorted(p for p in pts if 0.3 <= p[0] < ending - 0.5)
        cuts, group = [], []
        for t, k in pts + [(1e9, 9)]:
            if group and t - group[0][0] > 0.5:
                cuts.append(min(group, key=lambda g: (g[1], g[0]))[0]); group = []
            group.append((t, k))
        if intro > 0.2 and all(abs(intro - c) > 0.5 for c in cuts):
            cuts = sorted([intro] + cuts)
    return {"cuts": [round(c, 3) for c in cuts], "intro": round(float(intro), 3), "ending": round(ending, 3),
            "mood": m.get("mood", "drama"), "under": float(m.get("under", 14)), "file": m.get("file"),
            "punches": [p for p in music_punches(e) if 0.3 <= p < T - 0.5]}


def music_punches(e):
    """Punch lines where the score hits (score.py --punches; owner, 2026-12-06: "USE INTENSE MUSIC FOR PUNCH LINES
    ALSO"): "punches" in "music" lists the seconds, or "drums" takes every drum and drums cue in "sfx" (the escape
    word's drum too), so the music lands with the drum."""
    m = e.get("music") or {}
    pu = m.get("punches")
    if pu == "drums":
        ts = [float(s["t"]) for s in e.get("sfx", []) if s.get("sfx") in ("drum", "drums")]
        ts += [float(f["word_at"]) + 0.12 for f in e.get("effects", []) if f.get("word_sfx") in ("drum", "drums") and f.get("word_at") is not None]
        return sorted(ts)
    return sorted(float(x) for x in pu) if isinstance(pu, list) else []


def music_mix(e, mixed, work):
    """The original score (score.py, no licence to check) or a cleared track under the finished voice + SFX mix,
    "under" dB below it, then -14 LUFS, true peak -2 (two-pass loudnorm). Returns the file the delivery encodes."""
    if not e.get("music"):
        return mixed
    T = probe(mixed)["dur"]
    mp = music_plan(e, T)
    wav = work / "music.wav"
    if mp["file"]:
        src = e["_base"] / mp["file"]
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", src, "-af", f"apad,atrim=0:{T},afade=t=out:st={max(0, T - 2)}:d=2,aresample=48000",
             "-ac", "2", wav], f"the music track {src.name}")
    else:
        run([PY, HERE / "score.py", wav, "--dur", f"{T:.3f}", "--cuts", ",".join(f"{c:g}" for c in mp["cuts"]) or "0",
             "--intro", f"{mp['intro']:g}", "--ending", f"{mp['ending']:g}", "--mood", mp["mood"],
             *(["--punches", ",".join(f"{c:g}" for c in mp["punches"])] if mp["punches"] else [])],
            f"original score ({mp['mood']}; cues {', '.join(f'{c:g}' for c in mp['cuts'])}; ending {mp['ending']:g} s"
            + (f"; punches {', '.join(f'{c:g}' for c in mp['punches'])}" if mp["punches"] else "") + ")")
    V, M = lufs(mixed), lufs(wav)
    G = round((V - mp["under"]) - M, 2)
    print(f"   voice mix {V:.1f} LUFS, music {M:.1f} LUFS -> music {G:+.1f} dB ({mp['under']:g} dB under the voice)", flush=True)
    F = f"[1:a]volume={G}dB[m];[0:a][m]amix=inputs=2:duration=first:normalize=0"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(mixed), "-i", str(wav), "-filter_complex",
                        F + ",loudnorm=I=-14:TP=-2:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    out = work / "09_music.mov"
    run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", mixed, "-i", wav, "-filter_complex",
         F + f",loudnorm=I=-14:TP=-2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
         f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s16le", out], "music under the voice, -14 LUFS")
    return out


def deliver(e, mixed, out, png, preview=False):
    if e.get("_no_export"):                                 # patch --no-export: tempo.py makes the delivery file (2026-12-29)
        print(f"the new picture is in {mixed}; no delivery file was made")
        return mixed
    if preview:
        pv = out.with_name(out.stem + "-preview.mp4")
        encode.preview(mixed, pv)
        print(f"\nwrote the preview {pv} ({pv.stat().st_size / 1e6:.0f} MB, 720x1280; not for posting)\ntimeline: {png}")
        return pv
    print(f"→ delivery encode (x264 High, CRF {encode.FINAL_CRF}, slow: one compact file, owner 2026-12-17)", flush=True)
    encode.deliver(mixed, out)
    qa = subprocess.run([PY, HERE / "qa.py", out, "--source", e["_src"],     # the reel's own key colour is not a stray
                         *(["--accent", ",".join(x for x in (e.get("_accent"), *(("#01D0FE", "#0190FF") if e.get("scheme", "r33") == "r33" else ())) if x)]
                           if e.get("_accent") or e.get("scheme", "r33") == "r33" else [])],   # hue (2026-12-19); R33's blues (2026-12-20)
                        capture_output=True, text=True)
    print(qa.stdout.strip())
    try:
        verify(e, out)                          # the frame-by-frame reel check (2026-12-17)
    except Exception as err:                    # a check must never cost a finished render
        print(f"WARN  the reel check didn't run: {err}")
    if e.get("_accent"):                 # fresh looks (2026-12-17): the next auto pick skips the last two keys
        hist = Path(os.environ.get("NH_PALETTE_HISTORY", "/home/user/nutrition-hub-reels/palette-history.json"))
        if hist.parent.is_dir():
            import datetime
            try:
                h = json.loads(hist.read_text())
            except (OSError, ValueError):
                h = []
            own = [x for x in h if x.get("reel") == Path(out).stem]
            if not (own and own[-1].get("accent") == e["_accent"]):     # a patch or re-render in the same colour keeps
                h = [x for x in h if x.get("reel") != Path(out).stem]   # its first date and place (2026-12-19: a patch
                h.append({"date": datetime.date.today().isoformat(),    # restamped the test reel's entry); one per reel
                          "reel": Path(out).stem, "accent": e["_accent"], "name": e.get("_accent_name", "")})
                hist.write_text(json.dumps(h[-20:], indent=1) + "\n")
    try:                                 # the picker's memory (2026-12-22): the next reel gets another world and other pieces
        import director
        if not preview:
            director.log(e)
    except Exception as err:
        print(f"WARN  the reel wasn't noted in reel-history.json: {err}")
    print(f"\nwrote {out} ({out.stat().st_size / 1e6:.0f} MB)\ntimeline: {png}")


def verify(e, out=None):
    """The finished reel checked frame by frame (owner, 2026-12-17: "YES DO ALL FOUR"; the caption "vich" sat on the
    protein card in the first R31 reel and was caught by eye). Runs after every render and patch:
      - captions: the film's own captions.ass drawn alone (libass on black, so the exact shapes, 3D turns included),
        sampled through every caption line, against each card's box (overlay_box) while it shows, and the face
      - face: every 0.5 s outside b-roll, a face found in the graded take must still be found in the reel; two misses
        in a row are reported with what was on screen
      - flashes: more than 3 light/dark flashes in any second (a whole-frame swing of 10 % or more each way)
      - safe area: words below y 1590 (Instagram's caption and audio bar) or in the right rail (x 960+, y 1000-1650)
        where the like, comment and share buttons sit; cards below y 1500 (decision 18)
    Prints PASS / WARN lines and writes <out>-verify.jpg with the flagged frames marked."""
    import cv2
    base, work = e["_base"], e["_base"] / "timeline_work"
    out = Path(out or (base / e.get("out", "final.mp4")).resolve())
    D, _, _, _ = check(e)
    res, marks = [], []
    def say(ok, msg):
        res.append(("PASS" if ok else "WARN") + "  " + msg)
    W, H, FPS = 1080, 1920, 10
    body = probe(e["_src"])["dur"]
    # the captions alone, 10 frames a second
    cap = np.zeros((int(body * FPS) + 1, 1), bool)
    capbox = {}
    ass = work / "captions.ass"
    if ass.is_file():
        esc = str(ass).replace(":", r"\:")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={body:.2f}",
                              "-vf", f"ass={esc}:fontsdir={SK / 'assets' / 'fonts'},scale=540:960,format=gray", "-f", "rawvideo", "-"],
                             stdout=subprocess.PIPE)
        k = 0
        while True:
            buf = p.stdout.read(540 * 960)
            if len(buf) < 540 * 960:
                break
            m = np.frombuffer(buf, np.uint8).reshape(960, 540) > 60
            if m.any():
                ys, xs = np.nonzero(m)
                capbox[k] = (xs.min() * 2, ys.min() * 2, xs.max() * 2, ys.max() * 2, m)
            k += 1
        p.wait()
    blur = ["--blur", str(int(e["motion_blur"]))] if int(e.get("motion_blur", 1)) > 1 else []
    look = e.get("look", "liquid")
    try:
        cards = json.loads((work / "overlays.json").read_text())
    except (OSError, ValueError):
        cards = {}
    def card_frames(o):
        """The card's own pixels, 10 a second (540x960): its rendered content and glass shapes, read back."""
        global SS
        css = look_css(look, e.get("style"), o["template"])
        gkey = o["template"] + ((f" @look={look}" if look != "liquid" else " @style=glass-ui") if css else "")
        ent = cards.get(o["template"]) or {}         # the files this reel's render used (2026-12-19), found even
        files = [work / ent[k] for k in ("glass", "mask", "mov") if ent.get(k) and (work / ent[k]).is_file()]
        keep = SS                                    # after a skill update changed their names
        for key, ext in (() if files else ((gkey, ".glass.mov"), (o["template"], ".mask.mov"), (o["template"], ".mov"))):
            for ss in (int(e.get("ss", 2)), 1):             # also renders named before the @ss key (2026-12-17)
                SS = ss
                f = media(work, "overlay", key, ext, blur)
                if f.is_file():
                    files.append(f); break
        SS = keep
        if not files:
            return None
        fr = None
        for f in files:
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"fps={FPS},alphaextract,scale=540:960",
                                "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
            a = np.frombuffer(r.stdout, np.uint8)
            a = a[:a.size // (540 * 960) * 540 * 960].reshape(-1, 960, 540) > 40
            fr = a if fr is None else (np.concatenate([fr, np.zeros((max(0, len(a) - len(fr)), 960, 540), bool)])[:max(len(fr), len(a))] |
                                       np.concatenate([a, np.zeros((max(0, len(fr) - len(a)), 960, 540), bool)])[:max(len(fr), len(a))])
        return fr
    boxes, rough, band = [], set(), set()    # rough: measured by the whole-life box (render files not found); band:
                                             # placed in the blur band on purpose (slot=blur)
    for o in e.get("overlays", []):
        name = o["template"].split("&")[0][:48]
        if low_ok(o["template"]):
            band.add(name)
        fr = card_frames(o)
        if fr is not None and fr.any():
            ys = np.nonzero(fr.any(axis=(0, 2)))[0]
            xs = np.nonzero(fr.any(axis=(0, 1)))[0]
            boxes.append((o["start"], o["start"] + o["_dur"], (xs.min() * 2, ys.min() * 2, xs.max() * 2, ys.max() * 2), name, fr))
        else:
            bx = overlay_box(o["template"], o["_dur"], work, alpha=40)  # the body (alpha > 40), like the card files
            if bx:
                boxes.append((o["start"], o["start"] + o["_dur"], bx, name, None))
                rough.add(name)
    broll = [(b["start"], b["end"]) for b in e.get("broll", [])]
    in_broll = lambda t: any(a <= t <= z for a, z in broll)
    # captions over cards, and in the bottom bar or the right rail
    hits, low, rail = [], [], []
    for k, (x0, y0, x1, y1, m) in capbox.items():
        t = k / FPS
        for a, z, (bx0, by0, bx1, by1), name, fr in boxes:
            if fr is not None:                            # the card's pixels at this very moment
                i = int(round((t - a) * FPS))
                if 0 <= i < len(fr) and (m & fr[i]).sum() > 0.02 * m.sum():
                    hits.append((t, name, (x0, y0, x1, y1)))
            elif a + 0.2 <= t <= z - 0.2:
                sub = m[max(0, by0 // 2 + 8):by1 // 2 - 8, max(0, bx0 // 2 + 8):bx1 // 2 - 8]
                if sub.size and sub.sum() > 0.02 * m.sum():
                    hits.append((t, name, (x0, y0, x1, y1)))
        if y1 > 1590:
            low.append(t)
        if x1 > 960 and y1 > 1000 and y0 < 1650:
            rail.append(t)
    def spans(ts):
        out_, cur = [], None
        for t in sorted(ts):
            if cur and t - cur[1] <= 0.15:
                cur[1] = t
            else:
                cur = [t, t]; out_.append(cur)
        return ", ".join(f"{a:.1f}-{b:.1f} s" if b > a else f"{a:.1f} s" for a, b in out_)
    if hits:
        seen = {}
        for t, name, bx in hits:
            seen.setdefault(name, []).append(t)
        for name, ts in seen.items():
            if name in rough:                # only the box of all its frames: a caption beside a later chip counts
                say(False, f"a caption may sit on a card ({name}) at {spans(ts)}: measured by the card's whole-life box "
                           "(its render files weren't found), so check the frame by eye before changing anything")
            else:
                say(False, f"a caption sits on a card ({name}) at {spans(ts)}: drop it there (hand over to the card) or move it")
            marks.append((ts[0], "caption on a card"))
    else:
        say(True, "no caption on a card")
    big = [b for q in work.glob("03_fx*_pro-colorstack.boxes.json") for b in json.loads(q.read_text())
           if any(f["effect"] == "pro-colorstack" and f["start"] - 0.05 <= b["t0"] <= f["end"] and b["text"] in f.get("lines", "")
                  for f in e.get("effects", []))]
    over = [k / FPS for k, (x0, y0, x1, y1, _) in capbox.items() for b in big if b["t0"] + 0.04 < k / FPS < b["t1"]
            and min(x1, b["box"][2]) - max(x0, b["box"][0]) > 12 and min(y1, b["box"][3]) - max(y0, b["box"][1]) > 12]
    say(not over, "no caption on a big word" + (f"; on one at {spans(over)}" if over else ""))
    say(not low, "captions above Instagram's bottom bar (y 1590)" + (f"; below it at {spans(low)}" if low else ""))
    say(not rail, "captions clear of the right-hand buttons" + (f"; in them at {spans(rail)}" if rail else ""))
    deep = [(name, bx) for a, z, bx, name, _ in boxes if bx[3] > 1500 + 8 and name not in band]
    say(not deep, "cards end above y 1500" + ("; " + ", ".join(f"{n} to y {bx[3]}" for n, bx in deep) if deep else ""))
    # face kept, captions off the face, flashes
    face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    def faces(img):
        g = cv2.cvtColor(cv2.resize(img, (540, 960)), cv2.COLOR_BGR2GRAY)
        f = face.detectMultiScale(g, 1.1, 5, minSize=(45, 45))
        return [tuple(int(v * 2) for v in r) for r in f]
    ref = work / "01_graded.mp4"
    A, B = cv2.VideoCapture(str(out)), cv2.VideoCapture(str(ref)) if ref.is_file() else None
    lum, miss, onface, prev = [], [], [], None
    n = 0
    while True:
        ok, fa = A.read()
        if not ok:
            break
        fb = None
        if B is not None:
            okb, fb = B.read()
            fb = fb if okb else None
        t = n / 30
        lum.append(float(cv2.cvtColor(cv2.resize(fa, (90, 160)), cv2.COLOR_BGR2GRAY).mean()) / 255)
        if n % 15 == 0 and t < body - 0.5 and fb is not None and not in_broll(t):
            fr, fg = faces(fa), faces(fb)
            if fg and not fr:
                miss.append(t)
            k = int(round(t * FPS))
            if fr and k in capbox:
                x, y, w, h = max(fr, key=lambda r: r[2] * r[3])
                m = capbox[k][4][y // 2:(y + h) // 2, x // 2:(x + w) // 2]
                if m.sum() > 40:
                    onface.append(t)
        n += 1
    runs, cur = [], []
    for t in miss:
        if cur and t - cur[-1] <= 0.55:
            cur.append(t)
        else:
            if len(cur) >= 2:
                runs.append(cur)
            cur = [t]
    if len(cur) >= 2:
        runs.append(cur)
    if runs:
        for r in runs:
            on = [b[3] for b in boxes if b[0] <= r[0] <= b[1]] + [f["effect"] for f in e.get("effects", []) if f["start"] <= r[0] <= f["end"]]
            say(False, f"the face is hidden at {r[0]:.1f}-{r[-1]:.1f} s" + (f" (on screen: {', '.join(on)})" if on else ""))
            marks.append((r[0], "face hidden"))
    else:
        say(True, "the face is never hidden outside b-roll")
    if onface:
        say(False, f"a caption crosses the face at {spans(onface)}: put it beside the head")
        marks.append((onface[0], "caption on the face"))
    else:
        say(True, "captions stay off the face")
    L = np.array(lum)
    d = np.diff(L)
    ev = [i / 30 for i in range(1, len(d)) if abs(d[i]) > 0.10 and abs(d[i - 1]) <= 0.10]
    sign = {i / 30: np.sign(d[i]) for i in range(len(d))}
    worst, wt = 0, 0
    for t0 in ev:
        win = [t for t in ev if t0 <= t < t0 + 1]
        flips = sum(1 for a_, b_ in zip(win, win[1:]) if sign.get(a_, 0) != sign.get(b_, 0))
        if flips // 2 + 1 > worst:
            worst, wt = flips // 2 + 1, t0
    say(worst <= 3, f"flashes: at most {worst} in any second (3 is the safe limit)" + (f", at {wt:.1f} s" if worst > 3 else ""))
    if worst > 3:
        marks.append((wt, "flashes"))
    # the sheet
    if marks:
        tiles = []
        for t, why in marks[:8]:
            A.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, f = A.read()
            if ok:
                f = cv2.resize(f, (360, 640))
                cv2.rectangle(f, (0, 0), (359, 639), (40, 40, 230), 6)
                cv2.putText(f, f"{t:.1f}s {why}", (10, 625), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
                tiles.append(f)
        if tiles:
            sheet = out.with_name(out.stem + "-verify.jpg")
            cv2.imwrite(str(sheet), np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88])
            res.append(f"INFO  flagged frames: {sheet}")
    print("Reel check (timeline.py verify)\n" + "\n".join(res))
    return res


def ass_yield(path, boxes):
    """Captions hand over to the big words (2026-12-22: a held "te" sat on ZAROOR): a caption still up when a Colour Stack
    line lands on its place ends there; one that would show for under 0.08 s is dropped. boxes: the lines' t0, t1, box."""
    def ts(x):
        h, m, sec = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(sec)
    out, n = [], 0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("Dialogue:") and boxes:
            head, rest = line.split(":", 1)
            f = rest.split(",", 9)
            pos = re.search(r"\\pos\(([\d.]+),([\d.]+)\)", f[9])
            if pos:
                s0, s1, y = ts(f[1].strip()), ts(f[2].strip()), float(pos[2])
                y0, y1 = (y - 110, y) if "\\an2" in f[9] else (y - 55, y + 55)
                cut = [b["t0"] for b in boxes if s0 < b["t0"] < s1 and b["box"][1] < y1 and b["box"][3] > y0]
                if cut:
                    n += 1
                    if min(cut) - s0 < 0.08:
                        continue
                    t = min(cut)
                    f[2] = f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
                    line = head + ":" + ",".join(f)
        out.append(line)
    if n:
        Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")
    return n


def ass_shift(src, dst, a, b):
    """A libass file moved to a window: every Dialogue line's times less a, lines outside a..b dropped. Each line's
    animation tags (\\t, \\fad, \\move) are relative to its own start, so they come along unchanged."""
    def ts(x):
        h, m, sec = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(sec)
    def fmt(t):
        t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); return f"{h}:{m:02d}:{t % 60:05.2f}"
    out = []
    for line in Path(src).read_text(encoding="utf-8").splitlines():
        if line.startswith("Dialogue:"):
            head, rest = line.split(":", 1)
            f = rest.split(",", 9)
            s0, s1 = ts(f[1].strip()), ts(f[2].strip())
            if s1 <= a or s0 >= b:
                continue
            f[1], f[2] = fmt(s0 - a), fmt(s1 - a)
            line = head + ":" + ",".join(f)
        out.append(line)
    Path(dst).write_text("\n".join(out) + "\n", encoding="utf-8")


def patch(e, at, recaption=False):
    """One or more patch windows ("23.4-25.6" or "3-5,27-29"), each rendered and spliced in turn, then one delivery
    encode, QA and reel check for them all."""
    png = None
    for w in [x.strip() for x in at.split(",") if x.strip()]:
        png = _patch_one(e, w, recaption)
    out = (e["_base"] / e.get("out", "final.mp4")).resolve()
    return deliver(e, e["_base"] / "timeline_work" / "09_music.mov", out, png)


def _patch_one(e, at, recaption=False):
    """Patch render (owner, 2026-12-17: "ALSO ADD SKILLS TO IMPROVES VIDEO EDITING PERFORMANCE TOO"): after a change to
    a few seconds of a finished reel (an icon, a card, a b-roll, an effect), re-render only those seconds and splice
    them into the delivered film, instead of the whole render again (about an hour on a 46 s R31 reel; a patch is
    minutes). The window grows to cover every effect, overlay, b-roll and caption it touches, whole, plus 0.5 s of
    lead-in; that stretch of the take (and its matte) is cut out losslessly and rendered with the same edit, the same
    colour and the film's own captions; its frames replace the old ones in timeline_work/09_music.mov (kept lossless,
    so the next patch starts from it), and the delivery file (CRF 14) and QA are made again from that. The
    sound is kept as it was: a change that adds or moves a sound needs the full render."""
    base, work = e["_base"], e["_base"] / "timeline_work"
    full = work / "09_music.mov"
    if not full.is_file():
        die("patch starts from a finished render (timeline_work/09_music.mov): run timeline.py render first.")
    if not (work / "captions.ass").is_file() and e.get("captions") and not recaption:
        die("the film's captions.ass is missing: patch with --recaption, or render in full.")
    t0, t1 = (float(v) for v in at.split("-"))
    D, _, _, png = check(e)                     # also gives each overlay its length (_dur)
    D = probe(e["_src"])["dur"]
    XF = 0.4                                     # the end card's dip to white (render: X = 0.4)
    if t1 > D + 0.01:
        die(f"the window runs past the talk (it ends at {D:.2f} s): the end card itself needs the whole render.")
    items = [(f["start"], f["end"]) for f in e.get("effects", [])] + \
            [(o["start"], o["start"] + o["_dur"]) for o in e.get("overlays", [])] + \
            [(b["start"], b["end"]) for b in e.get("broll", [])] + \
            [(m["start"], m["end"]) for m in e.get("moves", []) if "start" in m and "end" in m]
    caps = []
    for line in (work / "captions.ass").read_text(encoding="utf-8").splitlines() if (work / "captions.ass").is_file() else []:
        if line.startswith("Dialogue:"):
            f = line.split(":", 1)[1].split(",", 9)
            hms = lambda x: sum(float(p) * k for p, k in zip(x.strip().split(":"), (3600, 60, 1)))
            caps.append((hms(f[1]), hms(f[2])))
    # the splice: the changed seconds plus every effect, card, b-roll or move they touch, whole (a changed item is
    # replaced everywhere it shows); the render range: the splice plus every item and caption line touching it, whole,
    # so the frames on both sides of each splice edge come out as they were
    hit = lambda lo, hi, spans: [(x, y) for x, y in spans if x < hi and y > lo]
    s0, s1 = min([t0] + [x for x, _ in hit(t0, t1, items)]), max([t1] + [y for _, y in hit(t0, t1, items)])
    s0, s1 = max(0.0, math.floor(s0 * 30) / 30), min(D, math.ceil(s1 * 30) / 30)
    tail = bool(e.get("endcard")) and s1 > D - XF - 1e-3      # the splice reaches the dip to the end card
    touch = hit(s0, s1, items + caps)
    a = min([s0] + [x for x, _ in touch]) - 0.5
    b = max([s1] + [y for _, y in touch]) + 0.3
    a, b = max(0.0, math.floor(a * 30) / 30), min(D, math.ceil(b * 30) / 30)
    pd = work / "patch"
    if pd.exists():
        shutil.rmtree(pd)
    pd.mkdir()
    print(f"patch: splice {s0:.2f}-{s1:.2f} s (asked {t0:.2f}-{t1:.2f}), rendered from {a:.2f}-{b:.2f} s")
    def cut(src, dst):
        run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-ss", f"{a:.4f}", "-i", str(src), "-t", f"{b - a:.4f}",
             "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-c:a", "pcm_s16le", str(dst)], f"cut {Path(src).name} {a:.2f}-{b:.2f} s")
        return str(dst)
    raw = json.loads(e["_path"].read_text())
    sub = {k: v for k, v in raw.items() if k not in ("endcard", "music", "sfx", "broll", "effects", "overlays", "moves")}
    sub.update(source=cut(e["_src"], pd / "take.mov"), out="patch.mp4", continues=True)
    sub["glass_smoke"] = e["glass_smoke"]        # the film's own glass: the patch folder has no finished render to tell it (2026-12-22)
    if e.get("_accent"):
        sub["accent"] = e["_accent"]
    if raw.get("words"):
        sub["words"] = str((base / raw["words"]).resolve())
    # an item that fades out past the talk's last frame still belongs to a window that reaches the end (2026-12-22: the
    # closing card was left out of a patch this way)
    inside = lambda x0, x1: x0 >= a - 1e-3 and (x1 <= b + 1e-3 or b >= D - 1e-3)
    lost = [i for i in hit(s0, s1, items) if not inside(*i)]
    if lost:
        die("the patch would leave out what shows at " + ", ".join(f"{x:.2f}-{y:.2f} s" for x, y in lost) + ": widen --window.")
    def shift(item):
        item = dict(item)
        for k in ("start", "end", "at", "word_at"):
            if isinstance(item.get(k), (int, float)):
                item[k] = round(item[k] - a, 4)
        return item
    mattes = {}
    def matte(m):
        src = (base / m).resolve()
        if src not in mattes:
            mattes[src] = cut(src, pd / f"matte{len(mattes)}.mov")
        return mattes[src]
    sub["room_blur"] = e["room_blur"]            # and the film's own blurred or sharp room, with the whole take's matte cut to the window
    pm = person_matte(e, work)
    sub.pop("bg_matte", None) if pm else None
    if pm:
        sub["matte"] = matte(pm)
        if raw.get("bg_grade"):
            sub["bg_matte"] = sub["matte"]
    sub["effects"] = []
    for f in raw.get("effects", []):
        if not inside(f["start"], f["end"]):
            continue
        g = shift(f)
        if f.get("matte") and f["matte"] != "auto" and f["matte"] not in ("wall", "head", "stage", "blur"):
            g["matte"] = matte(f["matte"])
        elif f.get("matte") == "auto":
            g["matte"] = matte(work / f"person_matte_{Path(e['source']).stem}.mp4")
        for k in ("clip", "images", "bg", "before"):
            if isinstance(g.get(k), str) and k in ("clip", "bg", "before") and not g[k] in ("wall", "head", "stage", "blur"):
                g[k] = str((base / g[k]).resolve())
        sub["effects"].append(g)
    sub["overlays"] = []
    for o, oo in zip(raw.get("overlays", []), e.get("overlays", [])):
        if inside(oo["start"], oo["start"] + oo["_dur"]):
            g = shift(o)
            if isinstance(g.get("behind"), str):
                g["behind"] = matte(g["behind"])          # the matte that puts the speaker back in front, cut to the window
            sub["overlays"].append(g)
    if (raw.get("lockups") or {}).get("cues"):
        die("patch doesn't move lockup captions yet: render the whole reel.")
    bb_ = raw.get("bottom_blur")
    if isinstance(bb_, dict) and bb_.get("when"):
        # only the parts inside the window, from 0 (2026-12-22: a part before it became "-15.2--6.1" and stopped the patch)
        ws = [(max(0.0, float(x) - a), min(b - a, float(y) - a)) for x, y in (w.split("-") for w in bb_["when"].split(","))]
        ws = [f"{x:.3f}-{y:.3f}" for x, y in ws if y - x > 0.03]
        if ws:
            sub["bottom_blur"] = dict(bb_, when=",".join(ws))
        else:
            sub.pop("bottom_blur", None)
    sub["broll"] = []
    for bb in raw.get("broll", []):
        if inside(bb["start"], bb["end"]):
            g = shift(bb)
            if g.get("file"):
                g["file"] = str((base / g["file"]).resolve())
            if g.get("files"):
                g["files"] = [str((base / x).resolve()) for x in g["files"]]
            sub["broll"].append(g)
    sub["moves"] = [shift(m) for m in raw.get("moves", []) if "start" in m and inside(m["start"], m["end"])]
    if recaption and raw.get("words", "").endswith(".srt"):     # the cues moved to the window, for captions.py
        def t2s(x):
            h, m, r_ = x.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(r_)
        def s2t(t):
            t = max(0.0, t); return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}".replace(".", ",")
        blocks, n = [], 0
        for blk in (base / raw["words"]).read_text(encoding="utf-8").strip().split("\n\n"):
            ls = blk.strip().splitlines()
            if len(ls) < 3 or "-->" not in ls[1]:
                continue
            x0, x1 = (t2s(v.strip()) for v in ls[1].split("-->"))
            if x1 <= a or x0 >= b:
                continue
            n += 1
            blocks.append(f"{n}\n{s2t(x0 - a)} --> {s2t(x1 - a)}\n" + "\n".join(ls[2:]))
        (pd / "captions.srt").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
        sub["words"] = str(pd / "captions.srt")
    elif e.get("captions"):
        ass_shift(work / "captions.ass", pd / "captions.ass", a, b)
    (pd / "timeline_work").mkdir()
    for f in work.iterdir():                  # the film's rendered graphics, reused (named by what made them)
        if re.match(r"^[a-z]+-[0-9a-f]{10}\.", f.name) and f.is_file():
            os.link(os.path.realpath(f), pd / "timeline_work" / f.name)   # the file itself: a shortcut breaks one folder deeper (2026-12-29)
    sp = pd / "edit.patch.json"
    sp.write_text(json.dumps(sub, indent=1, ensure_ascii=False))
    se = load(sp)
    se["_patch"] = True
    # the blur runs on between two close cards, and the next card can sit outside the window: the room came back sharp for
    # a few frames at the splice (2026-12-26, the winter reel)
    se["_room"] = [[max(0.0, x - a), y - a] for x, y in card_spans(e) if x < b and y > a]
    if e.get("captions") and not recaption:
        se["_ass"] = str(pd / "captions.ass")
    pic = render(se)
    n0, n1, m0 = round(s0 * 30), round(s1 * 30), round((s0 - a) * 30)
    ins = ["-i", str(full), "-i", str(pic)]
    parts, labels = [], []
    if n0 > 0:
        parts.append(f"[0:v]trim=start_frame=0:end_frame={n0},setpts=PTS-STARTPTS[p0]"); labels.append("[p0]")
    if tail:
        # the talk's last frames dip to white into the end card: the new frames up to the dip, then the dip made again
        # from the new frames and the end card (the render's own xfade), then the film's end card frames as they were
        nb = round(D * 30)                       # frames in the talk
        nx = round(XF * 30)
        ec = e["endcard"]
        bl = ["--blur", str(int(e["motion_blur"]))] if int(e.get("motion_blur", 1)) > 1 else []
        card = media(work, "endcard", f"{ec['template']}@{ec.get('from', 0)}", ".mp4", bl)
        if not cached(card, "render end card"):
            run([*CJS(), SK / "templates" / ec["template"], "--from", str(ec.get("from", 0)), "--out", card, *bl], "render end card")
        ins += ["-i", str(card)]
        mb = m0 + (nb - nx - n0)
        parts.append(f"[1:v]fps=30,format=yuv420p,setsar=1,trim=start_frame={m0}:end_frame={mb},setpts=PTS-STARTPTS[p1]"); labels.append("[p1]")
        parts.append(f"[1:v]fps=30,format=yuv420p,setsar=1,trim=start_frame={mb}:end_frame={mb + nx},setpts=PTS-STARTPTS[t1]")
        parts.append(f"[2:v]fps=30,format=yuv420p,setsar=1,trim=start_frame=0:end_frame={nx},setpts=PTS-STARTPTS[c1]")
        parts.append(f"[t1][c1]xfade=transition=fadewhite:duration={XF}:offset=0,trim=start_frame=0:end_frame={nx},setpts=PTS-STARTPTS[px]")
        labels.append("[px]")
        parts.append(f"[0:v]trim=start_frame={nb},setpts=PTS-STARTPTS[p2]"); labels.append("[p2]")
        what = f"splice the new {s0:.2f}-{D:.2f} s and the dip to the end card into the film"
    else:
        parts.append(f"[1:v]fps=30,format=yuv420p,trim=start_frame={m0}:end_frame={m0 + n1 - n0},setpts=PTS-STARTPTS[p1]"); labels.append("[p1]")
        parts.append(f"[0:v]trim=start_frame={n1},setpts=PTS-STARTPTS[p2]"); labels.append("[p2]")
        what = f"splice the new {s0:.2f}-{s1:.2f} s into the film"
    fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0[v]"
    new = work / "09_music.patched.mov"
    run(["ffmpeg", "-y", "-v", "error", "-nostdin", *ins, "-filter_complex", fc,
         "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
         "-c:a", "copy", str(new)], what)
    if abs(probe(new)["dur"] - probe(full)["dur"]) > 0.05:
        die(f"the patched film is {probe(new)['dur']:.2f} s, the film was {probe(full)['dur']:.2f} s: kept the old one.")
    new.replace(full)
    out = (base / e.get("out", "final.mp4")).resolve()
    for f in (pd / "timeline_work").iterdir():  # graphics the patch drew go into the reel's cache for the next run
        if re.match(r"^[a-z]+-[0-9a-f]{10}\.", f.name) and f.is_file() and not (work / f.name).exists():
            shutil.move(str(f), work / f.name)
    try:                                        # and the cards it drew into the film's card list (overlays.json)
        for tpl, files in json.loads((pd / "timeline_work" / "overlays.json").read_text()).items():
            note_cards(work, tpl, **files)
    except (OSError, ValueError):
        pass
    shutil.rmtree(pd, ignore_errors=True)
    return png


def take_joins(e):
    """The joins between takes on the source: "cuts" in edit.json, else the <body>.segments.json that takes.py (or the
    body builder) writes beside the source (body_B.mp4 also finds body.segments.json). [(t, take before, take after)]."""
    if e.get("cuts"):
        return [(float(t), "", "") for t in e["cuts"]]
    src = Path(e["_src"])
    for cand in (src.with_suffix(".segments.json"), src.with_name(src.stem.rsplit("_", 1)[0] + ".segments.json")):
        if cand.is_file():
            seg = json.loads(cand.read_text(encoding="utf-8"))
            return [(float(b["start"]), a.get("take", ""), b.get("take", "")) for a, b in zip(seg, seg[1:])
                    if a.get("take") != b.get("take")]
    return []


def frame_lab(path, t):
    """The mean CIELAB colour of one frame (small scale): exposure (L) and white balance (a, b)."""
    import cv2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(path), "-frames:v", "1",
                          "-vf", "scale=135:240", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(raw) != 135 * 240 * 3:
        return None
    im = np.frombuffer(raw, np.uint8).reshape(240, 135, 3).astype(np.float32) / 255
    return cv2.cvtColor(im, cv2.COLOR_RGB2LAB).reshape(-1, 3).mean(0)


def polish(e, D, sounds):
    """The editor's polish pass (decision 35; owner, 2026-12-19: "Full fiill the gaps"): four checks before the render,
    as rows (ok, check, now, fix). Tips only: they don't change the Director's score."""
    rows = []
    # 1. colour across the takes: a jump in exposure or white balance at a join reads as a mistake
    joins = take_joins(e)
    if joins and Path(e["_src"]).is_file():
        worst = (0.0, 0.0, "", "")
        for t, ta, tb in joins:
            a, b = frame_lab(e["_src"], t - 0.1), frame_lab(e["_src"], t + 0.1)
            if a is not None and b is not None:
                d = float(np.linalg.norm(a - b))
                worst = max(worst, (d, t, ta, tb))
        d, t, ta, tb = worst
        names = f" ({ta} -> {tb})" if ta else ""
        rows.append((d <= 4.0, "Polish: colour matches across the takes (target: a jump under 4 ΔE)",
                     f"worst {d:.1f} ΔE at {t:.1f} s{names}, {len(joins)} joins",
                     f"match the takes before the build (takes.py build --match, shown on a still first: decision 29), "
                     f"or re-film {tb or 'that take'} in the same light"))
    else:
        rows.append((True, "Polish: colour matches across the takes", "one take (no joins listed: \"cuts\" in edit.json or "
                     "a <body>.segments.json beside the source)", ""))
    # 2. J and L cuts: a cutaway with its own sound brings it in early (J) and lets it trail out (L)
    real = [b for b in e.get("broll", []) if not b.get("template") and b.get("file") and not b.get("need")]
    loud = []
    for b in real:
        f = (e["_base"] / b["file"]) if not Path(b["file"]).is_absolute() else Path(b["file"])
        if f.is_file() and f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp") and subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(f)],
                capture_output=True, text=True).stdout.strip():
            loud.append(b)
    bare = [b for b in loud if not b.get("nat")]
    nojl = [b for b in loud if b.get("nat") and not (b.get("j") and b.get("l"))]
    if not loud:
        rows.append((True, "Polish: J and L cuts on the b-roll joins", "no cutaway has a sound of its own: the voice runs "
                     "across every cut", ""))
    else:
        rows.append((not bare and not nojl, "Polish: J and L cuts on the b-roll joins",
                     f"{len(loud) - len(bare) - len(nojl)} of {len(loud)} cutaways with their own sound have them",
                     "give the cutaways their natural sound under the voice with a J and an L cut (\"nat\": -16, \"j\": 0.5, "
                     "\"l\": 0.6) at " + ", ".join(f"{b['start']:.1f}" for b in (bare + nojl)[:6]) + " s"))
    # 3. a sound on every cut (R25 97 %, R26 84 %)
    cut_ts = [x for b in real for x in (b["start"], b["end"])]
    silent = [x for x in cut_ts if not any(abs(x - s[0]) <= 0.2 for s in sounds)]
    rows.append((not silent, "Polish: a sound on every cut (R25 97 %, R26 84 %)", f"{len(cut_ts) - len(silent)} of {len(cut_ts)} cuts",
                 "give the silent cuts a transition with a sound (focus, white, flashin, stripes) or an sfx cue: "
                 + ", ".join(f"{x:.1f}" for x in silent[:6])))
    # 4. the reel check: its pre-render half here (rules and the card floor); render runs verify on the film after
    _, _, iss, _ = check(e)
    fails = [m for l, m in iss + card_floor(e) if l == "FAIL"]
    rows.append((not fails, "Polish: reel check before the render (rules, card floor; render runs verify on the film)",
                 "pass" if not fails else f"{len(fails)} FAIL: {fails[0][:90]}", "fix the FAIL lines, then plan again"))
    return rows


def director_picks(e):
    """The reel's own world and a fresh piece per spoken line (director.py; owner, 2026-12-22: "So you can make every
    video unique in their own way"). Empty when the take has no word timings."""
    import director
    words = director.spoken(e)
    return director.table(e, words) if words else []


def direct(e):
    """The Director's report (owner, 2026-12-03: "add director skill for editing improvement"; reference/direction.md):
    attention checks on the plan, a score out of 100 and timestamped fixes. Writes edit.direct.md."""
    D, info, issues, _ = check(e)
    br, fx, ov = e.get("broll", []), e.get("effects", []), e.get("overlays", [])
    lk = (e.get("lockups") or {}).get("cues", [])
    cues = []                                                   # srt captions, if any
    if e.get("captions") and str(e.get("_words", "")).lower().endswith(".srt"):
        for blk in Path(e["_words"]).read_text(encoding="utf-8").strip().split("\n\n"):
            ln = blk.strip().splitlines()
            if len(ln) >= 3 and "-->" in ln[1]:
                cues.append([sum(float(x) * m for x, m in zip(v.strip().replace(",", ".").split(":"), (3600, 60, 1))) for v in ln[1].split("-->")])
    sounds = [(float(s["t"]), s["sfx"]) for s in e.get("sfx", [])]
    for o in ov:
        sounds += [(o["start"] + c["t"], c["sfx"]) for c in page_info(o["template"])["s"]]
    for b in br:
        if b.get("template"):
            sounds += [(b["start"] + c["t"], c["sfx"]) for c in page_info(b["template"])["s"] if c["t"] <= b["end"] - b["start"]]
        elif b.get("transition") in ("white", "flash"):
            sounds.append((b["start"], "swish"))
        if not b.get("template") and b.get("transition") in TR_SOUND and b.get("transition") != "soft":   # both cuts carry the sound
            sounds += [(b["start"], TR_SOUND[b["transition"]]), (b["end"], TR_SOUND[b["transition"]])]
    sounds += [(f["start"] + 0.2, "fx") for f in fx]
    mv = [move_info(m) for m in e.get("moves", []) if m.get("move") in MOVES]
    sounds += [s for mi in mv for s in mi["sounds"]]
    sounds = sorted(s for s in sounds if 0 <= s[0] <= D + 0.01)
    starts = {c["start"] for c in lk} | {c.get("fill", c["start"]) for c in lk} | {c[0] for c in cues}
    lands = {float(f["word_at"]) for f in fx if f.get("word_at") is not None}   # an effect's word landing is a new picture (2026-12-14)
    lands |= {f["start"] + float(x) for f in fx for x in f.get("beats", [])}       # moments inside an effect (2026-12-19)
    lands |= {f["start"] + float(x) for f in fx if f.get("effect") == "pro-colorstack"    # each Colour Stack line landing
              for x in str(f.get("times", "")).split(",") if x.strip()}                  # is a new picture (2026-12-20)
    pics = {0.0} | {x for b in br for x in (b["start"], b["end"])} | {f["start"] for f in fx} | lands | starts \
        | {x for o in ov for x in (o["start"], min(o["start"] + o.get("_dur", 0), D))} \
        | {o["start"] + float(x) for o in ov for x in o.get("beats", [])} | {float(x) for x in e.get("cuts", [])} \
        | {b["start"] + float(x) for b in br for x in b.get("beats", [])} | {x for mi in mv for x in mi["pics"]}
    pics = sorted(x for x in pics if 0 <= x <= D)
    seq = pics + [D]
    gaps = sorted(((b - a, a, b) for a, b in zip(seq, seq[1:])), reverse=True)
    beats_ = sorted({b["start"] for b in br} | {f["start"] for f in fx} | lands | {o["start"] for o in ov} | {o["start"] + float(x) for o in ov for x in o.get("beats", [])}
                    | {b["start"] + float(x) for b in br for x in b.get("beats", [])}
                    | {c.get("fill", c["start"]) for c in lk} | {x for mi in mv for x in mi["pics"]})
    rh = sorted(((b - a, a, b) for a, b in zip([0.0] + beats_, beats_ + [D])), reverse=True)
    cover, last = 0.0, 0.0      # words on screen: lockups, srt cues, and cards and beats that carry words (not glass-only halo / photo fan)
    wordy = [(o["start"], min(o["start"] + o.get("_dur", 0), D)) for o in ov if not any(k in o["template"] for k in ("scene=halo", "scene=fan", "scene=lens"))]
    wordy += [(b["start"], b["end"]) for b in br if b.get("template") and "molecule-3d" not in b["template"] and "product-hero" not in b["template"]]
    wordy += [w for mi in mv for w in mi["words"]]
    for a, b in sorted([(c["start"], c["end"]) for c in lk] + [tuple(c) for c in cues] + wordy):
        a = max(a, last); cover += max(0.0, b - a); last = max(last, b)
    groups = [s for i, s in enumerate(sounds) if i == 0 or s[0] - sounds[i - 1][0] > 0.6]
    rate = len(groups) / D * 10 if D else 0
    cta = bool(e.get("endcard")) or any(("scene=cta" in o["template"] or "scene=follow" in o["template"] or "chat-takeover" in o["template"])
                                        and o["start"] + o.get("_dur", 0) >= D - 4 for o in ov)
    rows, score = [], 100
    def item(ok, what, detail, fix, w):
        nonlocal score
        score -= 0 if ok else w
        rows.append(("PASS" if ok else ("TIP" if w == 0 else "IMPROVE"), what, detail, "" if ok else fix))
    first = next((x for x in pics if x > 0.05), D)
    item(any(s[0] <= 0.1 for s in sounds), "Hook sound on frame 0", ", ".join(f"{s[1]} {s[0]:.2f}s" for s in sounds if s[0] <= 0.5) or "none",
         "add \"sfx\": [{\"t\": 0.0, \"sfx\": \"boom\"}] (and a riser + thud on the hook word)", 10)
    item(any(x <= 0.5 for x in [o["start"] for o in ov] + [f["start"] for f in fx] + [c["start"] for c in lk] + [c[0] for c in cues]),
         "Hook visual in the first 0.5 s", f"first element at {min([o['start'] for o in ov] + [f['start'] for f in fx] + [c['start'] for c in lk] + [c[0] for c in cues] + [D]):.2f} s",
         "start a Glass Halo / Word Behind / lockup on frame 0", 10)
    item(first <= 1.5, "First visual change by 1.5 s", f"{first:.2f} s", "land the hook word (lockup fill or Slam) by 1.5 s", 10)
    g, a0, b0 = gaps[0] if gaps else (0, 0, 0)
    item(g <= 3.0, "Longest stretch with no new picture (target 3 s)", f"{g:.1f} s at {a0:.1f}-{b0:.1f} s",
         f"add a beat between {a0:.1f} and {b0:.1f} s on a spoken word (card, lockup, effect), or list the clip joins in \"cuts\"", 15)
    mean = D / max(1, len(pics))
    item(mean <= 2.5, "Average time between new pictures (target 2.5 s)", f"{mean:.1f} s ({len(pics)} changes in {D:.1f} s)",
         "add lockup captions or card elements in the slow stretches", 10)
    r, ra, rb = rh[0] if rh else (0, 0, 0)
    item(r <= 7.0, "Re-hook at least every 7 s", f"longest {r:.1f} s at {ra:.1f}-{rb:.1f} s",
         f"add a re-hook (a question, a number, a big word, a card) between {ra:.1f} and {rb:.1f} s", 10)
    item(2 <= rate <= 5, "Sound beats (2-5 per 10 s)", f"{rate:.1f} per 10 s ({len(groups)} beats)",
         "add whooshes on scene changes and pops on cards" if rate < 2 else "drop sounds that sit on every word", 10)
    item(cover / D >= 0.55 if D else False, "Words on screen: captions and word cards (target 55 %)", f"{cover / D:.0%}" if D else "0%",
         "add lockup captions on the spoken lines without a card", 10)
    item(cta, "Call to action in the last 4 s", "yes" if cta else "none", "end on the Follow card or an end card", 10)
    # measured on R25 and R26 (2026-12-10): a cut every 2.2 s and 1.8 s, a sound on 38 of 39 and 21 of 25 cuts, and a burst of
    # 9-12 shots (0.34-0.41 s each) in the 4 s before the call to action. Tips only: they don't change the score.
    real = [b for b in br if not b.get("template")]
    ncut = sum(2 for b in real) + len(e.get("cuts", [])) + sum(1 for m in e.get("moves", []) if m.get("move") in CUT_MOVES)
    asl = D / (ncut + 1) if D else 0
    item(asl <= 4.0, "Cut pace (R25 a cut every 2.2 s, R26 every 1.8 s)", f"a cut every {asl:.1f} s ({ncut} cuts)",
         "add b-roll cutaways on the nouns the talk names (decision 23 asks for the footage)", 0)
    # R43 (2026-12-27): vary the length of the shots, and find the slowest tenth of the reel
    edge = sorted({0.0, D} | {x for b in br for x in (b["start"], b["end"])} | {float(x) for x in e.get("cuts", [])}
                  | {float(m.get("at", m.get("start", 0))) for m in e.get("moves", []) if m.get("move") in CUT_MOVES})
    shot = [b - a for a, b in zip(edge, edge[1:]) if b - a > 0.05 and b <= D + 0.01]
    vary = (sum((x - sum(shot) / len(shot)) ** 2 for x in shot) / len(shot)) ** 0.5 / (sum(shot) / len(shot)) if len(shot) > 3 else 0
    item(vary >= 0.35, "Varied shot length (even shots feel like a slideshow)",
         f"{min(shot):.1f} to {max(shot):.1f} s, {len(shot)} shots" if shot else "one shot",
         "hold the shot of the main point longer and cut the shots round it shorter", 0)
    busy = sorted(set(pics) | {s[0] for s in sounds})
    dull = sorted((sum(1 for x in busy if t <= x < t + 2) + 0.5 * sum(1 for c in cues if t <= c[0] < t + 2), t) for t in
                  [k * 0.5 for k in range(int(max(0, D - 2) * 2) + 1)])
    slow, pickd = [], max(1, round(D * 0.10 / 2))                              # spots of 2 s that add up to about a tenth
    for n_, t in dull:
        if len(slow) < pickd and all(abs(t - q) >= 2 for q in slow):
            slow.append(t)
    item(not dull or dull[0][0] >= 2, "The slowest 10 % of the reel", ", ".join(f"{t:.1f}-{t + 2:.1f} s" for t in sorted(slow)) or "none",
         "watch these seconds first: cut the line shorter, or give it a picture or a sound", 0)
    burst = [b for b in real if b["end"] - b["start"] <= 0.6 and D - 8 <= b["start"] <= D]
    item(len(burst) >= 3 or not real, "Montage burst before the call to action (R25, R26: 9-12 shots in 4 s)",
         f"{len(burst)} quick shots in the last 8 s", "cut 4-8 shots of 0.35-0.5 s on the beat just before the CTA (a stack for 2-3 of them)", 0)
    fails = [m for l, m in issues if l == "FAIL"]
    item(not fails, "Rule check (timeline.py check)", "no FAIL" if not fails else f"{len(fails)} FAIL", "fix the FAIL lines first", 5)
    import director                                             # a mix of its own (owner, 2026-12-22)
    if e.get("preset") == "signature":          # the signature run: repeats are the point; count the fresh pieces (decision 39)
        sigp = {v for r in SIG["roles"].values() for v in r} | director.SIGNATURE
        fresh = sorted(director.used(e) - sigp)
        item(len(fresh) <= SIG["fresh"], f"Signature set: fresh pieces (at most {SIG['fresh']}, decision 39)",
             f"{len(fresh)} fresh" + (": " + ", ".join(director.piece_name(k) for k in fresh[:6]) if fresh else ""),
             "keep the 1-2 that serve the words best; the signature pieces or the face carry the rest", 0)
    else:
        share, reel, both = director.overlap(e)
        item(share <= 0.35, "Unique: pieces shared with the last reel (target 35 % or less)",
             f"{share:.0%} with {reel}" if reel else "no earlier reel noted",
             "swap for the Director's picks below: " + ", ".join(director.P[k][0] if k in director.P else k for k in both[:6]), 0)
    for ok, what, detail, fix in polish(e, D, sounds):          # the editor's polish pass (decision 35, 2026-12-19)
        item(ok, what, detail, fix, 0)
    md = [f"# Director's report: {e.get('out', e['_path'].stem)} ({D:.1f} s) · score {score}/100", "",
          "| | Check | Now | Fix |", "|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows]
    pk = director_picks(e)
    if pk:
        md += ["", *pk]
    md += ["", "Rules: reference/direction.md. Picture changes counted: " + ", ".join(f"{x:.1f}" for x in pics)]
    out = e["_path"].with_suffix(".direct.md"); out.write_text("\n".join(md) + "\n", encoding="utf-8")
    return score, rows, out


def beat_spans(md):
    """(start, end, label) per row of edit.beats.md."""
    spans = []
    for ln in Path(md).read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in ln.split("|")]
        if len(c) > 5 and c[1].isdigit() and "-" in c[2]:
            a, b = (sum(float(x) * m for x, m in zip(t.split(":"), (60, 1))) for t in c[2].split("-"))
            spans.append((a, b, f"{c[3]}: {c[4]}"))
    return spans


def plan_stills(e, md):
    """A fast preview render (render --preview), then one still per beat on one sheet, with the safe floor
    (y 1500 of 1920) drawn on each (decision 19)."""
    from PIL import Image, ImageDraw, ImageFont
    pv = render(e, preview=True)
    work = e["_base"] / "timeline_work" / "plan_stills"; work.mkdir(parents=True, exist_ok=True)
    spans = [s for s in beat_spans(md) if not s[2].startswith("Speaker")] or beat_spans(md)
    fb = next((f for f in ("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
               if Path(f).is_file()), None)
    F = ImageFont.truetype(fb, 20) if fb else ImageFont.load_default()
    tw, th, cols = 270, 480, 6
    rows = (len(spans) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 86) + 10), "white"); d = ImageDraw.Draw(sheet)

    def fit(label):                                      # the label in up to two lines inside the tile, never into the next
        lines, cur = [], ""
        for w in label.split():
            if d.textlength((cur + " " + w).strip(), font=F) <= tw - 4:
                cur = (cur + " " + w).strip()
            else:
                lines.append(cur); cur = w
        lines = [s for s in lines + [cur] if s]
        if len(lines) > 2:
            lines = lines[:2]; lines[1] += " …"
        for k, s in enumerate(lines):                    # a single word wider than the tile is cut
            while d.textlength(s, font=F) > tw - 4 and len(s) > 2:
                s = s[:-2] + "…"
            lines[k] = s
        return lines
    for i, (a, b, label) in enumerate(spans):
        t = round(a + min(1.2, (b - a) * 0.6), 2)          # once the beat has landed
        fr = work / f"b{i + 1:02d}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(pv), "-frames:v", "1", "-vf", f"scale={tw}:{th}", str(fr)], check=True)
        im = Image.open(fr).convert("RGB"); di = ImageDraw.Draw(im)
        y = round(th * 1500 / 1920)
        for x in range(0, tw, 12):
            di.line((x, y, x + 6, y), fill=(211, 2, 4), width=2)
        x0, y0 = 10 + (i % cols) * (tw + 10), 10 + (i // cols) * (th + 86)
        sheet.paste(im, (x0, y0))
        d.text((x0, y0 + th + 6), f"{i + 1}  {t:.1f} s", font=F, fill=(196, 2, 5))
        for k, s in enumerate(fit(label)):
            d.text((x0, y0 + th + 32 + 24 * k), s, font=F, fill=(32, 43, 56))
    out = e["_path"].with_suffix(".stills.png"); sheet.save(out)
    return out, pv


def font_question(e, font_png=None):
    """The plan's Font question: Current beside the Upgrade (recommended), as decision 15 asks."""
    import fonts
    reg = fonts.registry()
    now, rec = fonts.get(e.get("font")), fonts.get(reg["recommended"])
    if e.get("scheme") == "r33":        # R33's face is Outfit in every role (owner, 2026-12-20; decision 37)
        rec = fonts.get(reg["recommended"])
    up = (f", Upgrade (recommended) {rec['name']}: {rec['note'].split(':')[0]}" if now["key"] != rec["key"] else
          " (the recommended face)")
    return (f"**Font** for the cards and captions (decision 26): Current {now['name']}{up}; or any other in `timeline.py "
            f"fonts edit.json`" + (f", see {Path(font_png).name}" if font_png else ""))


def plan(e, motion=False, with_looks=True, stills=False):
    """Everything the owner sees before a final render, in one command (decision 9; owner, 2026-12-05: "make the
    process smoother", fewer tokens): the rule check and timeline drawing, the beat chart, the Director's report, the
    look sheet and, with --stills, a fast preview with one still per beat. Writes edit.plan.md: a short summary, the
    files to show, and every question for the owner, to ask in one go."""
    if e.get("preset") == "signature":          # the recipe fixes the style, look and font (decision 39): no sheets to make,
        with_looks = False                      # about 2-3 minutes saved per plan
    D, info, issues, png = check(e, motion)
    issues = issues + card_floor(e)             # decision 18 on the cards' own stills, before the render (2026-12-19)
    bpng, bmd, n = beats(e)
    score, drows, dmd = direct(e)
    fixes = [r for r in drows if r[0] != "PASS"]
    look_png = None
    if with_looks:
        try:
            look_png = looks(e)[0]
        except SystemExit:                                       # no glass card or caption to show: skip the sheet
            look_png = None
    style_png = None
    if with_looks:
        try:
            style_png = styles(e)[0]
        except SystemExit:
            style_png = None
    font_png = None
    if with_looks:
        import fonts
        reg = fonts.registry()
        try:
            font_png = fonts_sheet(e, [e.get("font", "inter"), reg["recommended"], "poppins"])[0]
        except SystemExit:
            font_png = None
    still_png = pv = None
    if stills:
        still_png, pv = plan_stills(e, bmd)
    nf, nw = sum(1 for l, _ in issues if l == "FAIL"), sum(1 for l, _ in issues if l == "WARN")
    look = LOOKS.get(e.get("look", "liquid"))
    show = [p for p in (bpng, png, still_png, style_png, look_png, font_png) if p]
    needs = studio_needs(e)
    vfx = []                                    # scene voice FX, option C (decision 36, owner 2026-12-19)
    try:
        import voicefx
        vfx = voicefx.propose(e)
    except (SystemExit, Exception) as ex:       # no word timings or no audio: the plan still runs, without option C
        print(f"voice FX map skipped: {ex}")
    vmoments = list(dict.fromkeys(it["scene"] for it in vfx))
    import fonts                                # the Director's cut (decision 34, owner 2026-12-19): one tap for every pick
    picks = [f"style {STYLES.get(e.get('style'), 'Glass UI')}", f"look {look}", f"font {fonts.get(e.get('font'))['name']}",
             f"colour {e.get('_accent_name') or e.get('accent') or 'Logo Red'}",
             "end card " + ("in" if e.get("endcard") else "none")]
    q = [f"**Director's cut** (recommended, decision 34): approve every pick in one go ({', '.join(picks)}; the voice "
         "and the upgrade as recommended below), or change any item",
         f"**Style** (decision 25): 1 Glass UI (recommended), 2 House Liquid Glass (now: {STYLES.get(e.get('style'), 'not asked yet')})"
         + (f", see {Path(style_png).name}" if style_png else "") + ". The render waits for this answer",
         "**For studio quality** (send if you can): " + ("; ".join(needs) if needs else (lambda p: "nothing more needed: the "
         f"take is {p['w']}x{p['h']} at {p['vbr'] / 1e6:.0f} Mbit/s, sound {p['abr'] // 1000} kbit/s {p['acodec']}")(encode.probe(e["_src"])))] + \
        (["**Upload b-roll** (decision 23): " + "; ".join(f"{b['start']:.1f}-{b['end']:.1f} s {b['need']}"
          for b in e["_needs"]) + ". Original camera files, vertical, 6-8 s each, people only with consent"]
         if e.get("_needs") else []) + [f"**Look** for the glass cards and captions: {', '.join(f'{i + 1} {v}' for i, v in enumerate(LOOKS.values()))}"
         f" (now: {look}; decision 13)" + (f", see {Path(look_png).name}" if look_png else ""),
         font_question(e, font_png),
         ("**Voice** (decisions 20, 36): A clean, B reverb throws on 2-4 key words (name them), or C scene voice FX "
          f"(Upgrade, recommended: {len(vmoments)} moments, " + ", ".join(dict.fromkeys(it['name'] for it in vfx)) +
          "; the Voice FX table above). Send A, B and C as a sound check (same music and SFX, -14 LUFS)" if len(vmoments) >= 3 else
          "**Voice**: A clean, or B reverb throws on 2-4 key words (name the words; send both as a sound check; decision 20)"),
         ("**End card** is in the edit: keep it?" if e.get("endcard") else
          "**End card and logo**: none planned. Add one? (decision 1: ask, never assume)"),
         "**Upgrades**: at least one Upgrade (recommended) next to Current on the same still, one line why; "
         "the OK takes the recommended one unless Current is picked (decisions 15, 22)"]
    if e.get("preset") == "signature":          # one tap approves the recipe; only what is new is asked (decision 39)
        import director
        k, of = director.freeze(e)
        q = [f"**Signature reel {k} of {of}** (recommended, decision 39): approve the recipe and the Director's picks in one go: "
             + "; ".join(SIG["recipe"]) + f". Glass UI with medium smoke, Inter Display tight, look {look}, voice {SIG['voice']}. "
             "Or change any item for this reel"] + \
            (["**For studio quality** (send if you can): " + "; ".join(needs)] if needs else []) + \
            (["**Upload b-roll** (decision 23): " + "; ".join(f"{b['start']:.1f}-{b['end']:.1f} s {b['need']}" for b in e["_needs"])
              + ". Original camera files, vertical, 6-8 s each, people only with consent"] if e.get("_needs") else []) + \
            ["**Fresh pieces** (1-2 this reel, decision 39): the Director's picks marked fresh, each on a still; keep or swap"] + \
            ([f"**Voice C**, optional: {len(vmoments)} scene voice FX moments found (" + ", ".join(dict.fromkeys(it['name'] for it in vfx))
              + "); the signature voice is A clean"] if len(vmoments) >= 3 else [])
        if k > of:
            q.insert(0, "**The signature run is over** (10 reels): review saves, watch time and shares with the owner's numbers, then keep, "
                        "change or replace the recipe (decision 39)")
    md = [f"# Plan: {e.get('out', e['_path'].stem)}", "",
          f"{D:.1f} s · {n} beats · look: {look} · {'end card' if e.get('endcard') else 'no end card'} · "
          f"rules: {nf} FAIL, {nw} WARN · Director: {score}/100", "",
          "## Show the owner", *[f"- {Path(p).name}" for p in show], f"- {Path(bmd).name} (the beat table, paste it)", "",
          "## Fix first" if nf else "## Rule notes", *([f"- {l} {m}" for l, m in issues] or ["- none"]), "",
          "## Director's fixes", *([f"- {r[1]}: {r[2]} -> {r[3]}" for r in fixes] or ["- none"]), "",
          *(["## Voice FX by scene (option C; `voicefx.py plan` writes voicefx.json, `voicefx.py clean.mov body_C.mov --fx voicefx.json`)",
              voicefx.table(vfx), ""] if vfx else []),
          *([*pk, ""] if (pk := director_picks(e)) else []),
          "## Ask in one go (one question card, before the final render)", *[f"{i + 1}. {x}" for i, x in enumerate(q)], "",
          "Render only after the owner's OK; say how long it will take. Never render a full film unasked."]
    out = e["_path"].with_suffix(".plan.md"); out.write_text("\n".join(md) + "\n", encoding="utf-8")
    return out, D, n, nf, nw, score, fixes, show, pv


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["plan", "check", "beats", "direct", "edit", "looks", "styles", "fonts", "render", "patch", "verify", "music", "export"]); ap.add_argument("edit")
    ap.add_argument("--window", help="patch: the seconds that changed, e.g. 23.4-25.6, or several: 3-5,27-29 (each grown to whole items)")
    ap.add_argument("--recaption", action="store_true", help="patch: the captions changed too: make them again for the window")
    ap.add_argument("--no-export", action="store_true", help="patch: only the new picture, no delivery file (a reel that goes through tempo.py)")
    ap.add_argument("--fonts", help="fonts: the keys to show, comma-separated (default: all in assets/fonts/fonts.json)")
    ap.add_argument("--no-looks", action="store_true", help="plan: skip the look sheet (it renders a few frames, about a minute)")
    ap.add_argument("--stills", action="store_true", help="plan: also a fast preview render and one still per beat (minutes)")
    ap.add_argument("--out", help="music: write the delivery file here instead of the edit's \"out\"")
    ap.add_argument("--at", type=float, help="looks: a time with a glass card on screen (default: the first one)")
    ap.add_argument("--caption-at", type=float, help="looks: a time with a caption (default: the first with a key word)")
    ap.add_argument("--no-render", action="store_true", help="export: don't render missing media (they import offline)")
    ap.add_argument("--to", choices=["resolve", "premiere", "iphone"], default="resolve",
                    help="export: resolve = an OpenTimelineIO timeline (.otio); premiere = a Premiere Pro project folder "
                         "(Final Cut Pro 7 XML, media, captions, the grade as a LUT; premiere.py); iphone = the kit for Premiere "
                         "on iPhone (plain files; premiere.phone_kit)")
    ap.add_argument("--motion", action="store_true", help="check: add head and hand moments to the drawing")
    ap.add_argument("--preview", action="store_true", help="render: a fast, small 720x1280 preview of the whole reel to check the edit")
    a = ap.parse_args()
    e = load(a.edit)
    if a.action == "verify":
        verify(e)
        return
    if a.action == "patch":
        if not a.window:
            die("patch needs --window, the seconds that changed, e.g. --window 23.4-25.6")
        e["_no_export"] = a.no_export
        patch(e, a.window, a.recaption)
        return
    if a.action == "plan":
        out, D, n, nf, nw, score, fixes, show, pv = plan(e, a.motion, not a.no_looks, a.stills)
        print(f"plan: {D:.1f} s, {n} beats, rules {nf} FAIL / {nw} WARN, Director {score}/100, {len(fixes)} fix(es)")
        print("show the owner: " + ", ".join(Path(p).name for p in show) + (f"\npreview video: {pv}" if pv else ""))
        print(f"summary and the questions to ask in one go: {out}")
        sys.exit(1 if nf else 0)
    if a.action == "check":
        D, info, issues, png = check(e, a.motion)
        issues = issues + card_floor(e)
        print(f"{Path(e['source']).name}: {D:.2f} s take" + (", HDR (will be tone-mapped)" if info["hdr"] else ""))
        for lvl, msg in issues:
            print(f"{lvl}  {msg}")
        print(("no problems found" if not issues else f"{sum(1 for l, _ in issues if l == 'FAIL')} to fix, "
               f"{sum(1 for l, _ in issues if l == 'WARN')} to look at") + f"\ntimeline: {png}")
        sys.exit(1 if any(l == "FAIL" for l, _ in issues) else 0)
    if a.action == "edit":
        out, issues = editor(e, a.motion)
        print(f"timeline editor: {out}\nOpen it in a browser: drag and trim, then Copy edit.json and save it over {e['_path'].name}"
              f" (or paste it back to Claude). {len(issues)} rule note(s) now.")
        return
    if a.action == "direct":
        score, rows, out = direct(e)
        print(f"Director's report: {score}/100")
        for r in rows:
            print(f"{r[0]:<8} {r[1]}: {r[2]}" + (f"  ->  {r[3]}" if r[3] else ""))
        print(f"report: {out}")
        return
    if a.action == "beats":
        out, md, n = beats(e)
        print(f"beat chart: {out} ({n} beats)\ntable: {md}\nShow the owner before rendering (standing decision 9).")
        return
    if a.action == "looks":
        out, at, cap_at = looks(e, a.at, a.caption_at)
        print(f"looks: {out} (card at {at:.2f} s" + (f", caption at {cap_at:.2f} s)" if cap_at is not None else ")") +
              "\nShow the owner and ask which one; then set \"look\" in edit.json (" + ", ".join(LOOKS) + ") and render.")
        return
    if a.action == "fonts":
        out, at, cap_at = fonts_sheet(e, [k.strip() for k in a.fonts.split(",")] if a.fonts else None, a.at, a.caption_at)
        print(f"fonts: {out}" + (f" (card at {at:.2f} s" if at is not None else " (") +
              (f", caption at {cap_at:.2f} s)" if cap_at is not None else ")") +
              "\nShow the owner and ask which one; then set \"font\" in edit.json (or \"captions\": {\"font\"} for the "
              "captions only) and render.")
        return
    if a.action == "styles":
        out, at = styles(e)
        print(f"styles: {out} (frame at {at:.2f} s)\nShow the owner and ask which one; then set \"style\" in edit.json "
              "(glass-ui or house) and render.")
        return
    if a.action == "export" and a.to == "iphone":     # Premiere on iPhone (owner, 2026-12-15): it can't open the XML
        import premiere
        kit, out, gain = premiere.phone_kit(e)
        print(f"iPhone kit: {kit}\nOn the phone: save the files to Files, then in Premiere on iPhone add {out.name}. "
              f"Steps: {kit / 'READ ME (iPhone).txt'}")
        return
    if a.action == "export" and a.to == "premiere":   # Adobe Premiere Pro (owner, 2026-12-14: "Add adobe premiere")
        import premiere
        pkg, xml = premiere.export(e)
        print(f"Premiere Pro project: {pkg}\nIn Premiere: File > Import > {xml.name}; if the clips show offline, Link Media > "
              f"Locate > pick any file in media/ (the rest relink). Steps: {pkg / 'READ ME.txt'}")
        return
    if a.action == "export":
        out, srt, issues = export(e, render_media=not a.no_render)
        print(f"timeline: {out}" + (f"\ncaptions: {srt}" if srt else "") +
              "\nDaVinci Resolve: File > Import > Timeline, pick the .otio (media links to timeline_work/). "
              "Effects are markers on V1; render them with timeline.py render.")
        return
    if a.action == "music":
        work = e["_base"] / "timeline_work"
        mixed = work / "08_mixed.mp4"
        if not mixed.is_file():
            die(f"{mixed} is missing: run timeline.py render first (the music goes on the rendered mix)")
        if not e.get("music"):
            die('edit.json has no "music": add e.g. {"mood": "drama", "under": 14}')
        out = Path(a.out).resolve() if a.out else (e["_base"] / e.get("out", "final.mp4")).resolve()
        deliver(e, music_mix(e, mixed, work), out, e["_base"] / "edit.timeline.png", a.preview)
        return
    render(e, preview=a.preview)


if __name__ == "__main__":
    main()
