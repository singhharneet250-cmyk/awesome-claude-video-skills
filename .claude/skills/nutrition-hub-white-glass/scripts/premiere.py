#!/usr/bin/env python3
"""
Adobe Premiere Pro export (owner, 2026-12-14: "Add adobe premiere"): a reel's edit.json as a folder that Premiere Pro
opens as an editable sequence, with every layer on its own track.

    python3 scripts/timeline.py export edit.json --to premiere      # the usual way
    python3 scripts/premiere.py edit.json                           # the same

It writes <out>-Premiere/ next to edit.json:
  <out>.xml                    Final Cut Pro 7 XML (xmeml 4). Premiere: File > Import. A 1080x1920, 30 fps sequence.
  media/                       every file the sequence uses. If the clips show offline: Link Media > Locate > pick any
                               file in media/ and the rest relink.
  <out>.srt                    the captions in Roman script, to edit as Premiere captions (File > Import, drag on).
  Nutrition-Hub-Grade.cube     the house grade as a LUT for new clips (Lumetri Color > Creative > Look).
  READ ME.txt                  these steps.

Tracks (bottom to top):
  V1  the speaker, graded, cut at every join (the clip names are the camera files when pieces.json is there)
  V2  baked: the b-roll, effects (Dust Out, Spotlight, Big Number...) and moves (Whip Slide, Glitch Cut...) from the
      render, only over their own seconds
      then the bottom blur band (decision 19) as a layer with alpha: over the footage it gives the render's blur exactly
  V3+ the glass cards (ProRes 4444 with alpha; real glass bent over the footage under each panel), front layers and
      lockups
  Vn  the captions as rendered (ProRes 4444 with alpha), then the end card (original logo), then the finished reel
      as a reference (switched off: turn it on to compare)
  A1/A2 voice, A3/A4 music (already the right level under the voice), A5/A6 the sound effects
Markers: the hook, every effect and move, and the end card.

Premiere Pro runs on the owner's computer; this container can't open it, so the XML is checked here by reading it
back (xml.etree and OpenTimelineIO's fcp_xml reader), not by Premiere itself. Export from Premiere with Loudness
Normalization on (ITU BS.1770-3, -14 LUFS, true peak -2 dBTP) to match the house delivery.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
SK = HERE.parent
sys.path.insert(0, str(HERE))
import encode  # noqa: E402
import timeline as T  # noqa: E402

FPS = 30
RATE = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"
TC = f"<timecode>{RATE}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>"
# ProRes 4444 at qscale 4: visually lossless (62 dB against the default on the blur band, alpha exact) at a quarter of
# the default's size (2026-12-14)
PRORES = ["-c:v", "prores_ks", "-profile:v", "4444", "-qscale:v", "4", "-pix_fmt", "yuva444p10le", "-vendor", "apl0", "-an"]
H264 = [*encode.WORK, "-an"]
X = 0.4   # the end card's dip, as timeline.render lays it
# where a layer is fully clear its colour is blanked: the glass layers carry the whole footage under their alpha, and
# blanking it cuts the ProRes file about 9x with no visible change (325 MB -> 35 MB on a 4.7 s card, 2026-12-14)
BLANK = "geq=lum='if(alpha(X,Y),lum(X,Y),16)':cb='if(alpha(X,Y),cb(X,Y),128)':cr='if(alpha(X,Y),cr(X,Y),128)':a='alpha(X,Y)'"


def to709(p):
    """A package file made with BT.601 values (every untagged render step) -> BT.709 values, tagged, in place. Premiere
    reads HD video as Rec.709, so untagged BT.601 would show Logo Red orange-red and skin warmer, the shift the delivery
    files lost on 2026-12-12 (encode.deliver). Already BT.709 (the dip, the reference): left as it is. ProRes keeps its
    alpha exactly: only the colour planes are converted."""
    if encode.matrix(p) == "bt709":
        return p
    tmp = p.with_name(p.stem + ".709" + p.suffix)
    if p.suffix == ".mov":
        fc = (f"[0:v]format=yuva444p12le,split[c][a];[c]format=yuv444p12le,{encode.TO709}:format=yuv444p12[cc];"
              f"[a]alphaextract[aa];[cc][aa]alphamerge[v]")
        ff(["-i", p, "-filter_complex", fc, "-map", "[v]", *PRORES, *encode.TAGS709, tmp], f"{p.name} to BT.709")
    else:
        ff(["-i", p, "-map", "0:v", "-vf", f"{encode.TO709}:format=yuv420p", *H264, *encode.TAGS709, tmp], f"{p.name} to BT.709")
    os.replace(tmp, p)    # a hardlinked file gets a new one: the render's own work file stays as it is
    return p


def fr(t):
    return int(round(float(t) * FPS))


def info(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,channels:format=duration",
                        "-of", "json", str(p)], capture_output=True, text=True)
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    return {"dur": float(j["format"]["duration"]), "w": v and v["width"], "h": v and v["height"], "ch": a and a.get("channels", 2)}


class Seq:
    """A Final Cut Pro 7 XML sequence, in the form Premiere Pro imports and writes itself."""

    def __init__(s, name, W=1080, H=1920):
        s.name, s.W, s.H, s.files, s.n = name, W, H, {}, 0
        s.video, s.audio, s.markers, s.end = [], [], [], 0

    def file(s, p):
        p = Path(p).resolve()
        if p in s.files:
            return f'<file id="{s.files[p][0]}"/>'
        m = info(p); fid = f"file-{len(s.files) + 1}"; s.files[p] = (fid, m)
        sc = f"<anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance>"
        med = (f"<video><samplecharacteristics>{RATE}<width>{m['w']}</width><height>{m['h']}</height>{sc}</samplecharacteristics></video>"
               if m["w"] else "")
        med += (f"<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics>"
                f"<channelcount>{m['ch']}</channelcount></audio>" if m["ch"] else "")
        return (f'<file id="{fid}"><name>{escape(p.name)}</name><pathurl>file://localhost{quote(str(p))}</pathurl>{RATE}'
                f"<duration>{fr(m['dur'])}</duration>{TC}<media>{med}</media></file>")

    def item(s, path, start, dur, src_in=0.0, name=None, enabled=True, channel=None, links=""):
        """One clipitem: frames on the sequence (start/end) and in the file (in/out)."""
        s.n += 1
        a, b = fr(start), fr(start + dur)
        i = fr(src_in)
        f = s.file(path)
        fdur = fr(s.files[Path(path).resolve()][1]["dur"])
        st = (f"<sourcetrack><mediatype>audio</mediatype><trackindex>{channel}</trackindex></sourcetrack>" if channel else "")
        s.end = max(s.end, b)
        return (f'<clipitem id="clipitem-{s.n}"' + (' premiereChannelType="stereo"' if channel else "") +
                f"><name>{escape(name or Path(path).name)}</name><enabled>{'TRUE' if enabled else 'FALSE'}</enabled>"
                f"<duration>{fdur}</duration>{RATE}<start>{a}</start><end>{b}</end><in>{i}</in><out>{i + b - a}</out>"
                f"{f}{st}{links}</clipitem>")

    def video_track(s, clips):
        """clips: (path, start, dur, src_in, name, enabled[, transition_in_seconds])."""
        if not clips:
            return
        body = ""
        for c in sorted(clips, key=lambda c: c[1]):
            path, start, dur, src_in, name, enabled = c[:6]
            if len(c) > 6 and c[6]:   # a Cross Dissolve in at the head (over the tracks below)
                body += (f"<transitionitem><start>{fr(start)}</start><end>{fr(start + c[6])}</end><alignment>start-black</alignment>"
                         f"{RATE}<effect><name>Cross Dissolve</name><effectid>Cross Dissolve</effectid><effectcategory>Dissolve"
                         f"</effectcategory><effecttype>transition</effecttype><mediatype>video</mediatype></effect></transitionitem>")
            body += s.item(path, start, dur, src_in, name, enabled)
        s.video.append(f"<track><enabled>TRUE</enabled><locked>FALSE</locked>{body}</track>")

    def stereo_track(s, clips):
        """A stereo track as Premiere writes one: two exploded tracks, one channel each, the two halves linked."""
        if not clips:
            return
        k = len(s.audio) + 1          # this pair's first audio track number
        halves = ["", ""]
        for j, (path, start, dur, src_in, name) in enumerate(sorted(clips, key=lambda c: c[1])):
            ids = [s.n + 1, s.n + 2]
            links = "".join(f"<link><linkclipref>clipitem-{ids[c]}</linkclipref><mediatype>audio</mediatype><trackindex>{k + c}"
                            f"</trackindex><clipindex>{j + 1}</clipindex><groupindex>1</groupindex></link>" for c in (0, 1))
            for c in (0, 1):
                halves[c] += s.item(path, start, dur, src_in, name, channel=c + 1, links=links)
        for c in (0, 1):
            s.audio.append(f'<track currentExplodedTrackIndex="{c}" totalExplodedTrackCount="2" premiereTrackType="Stereo">'
                           f"<enabled>TRUE</enabled><locked>FALSE</locked>{halves[c]}<outputchannelindex>{c + 1}</outputchannelindex></track>")

    def marker(s, name, start, end=None, comment=""):
        s.markers.append(f"<marker><comment>{escape(comment)}</comment><name>{escape(name)}</name><in>{fr(start)}</in>"
                         f"<out>{fr(end) if end is not None else -1}</out></marker>")

    def write(s, out):
        sc = (f"<samplecharacteristics>{RATE}<width>{s.W}</width><height>{s.H}</height><anamorphic>FALSE</anamorphic>"
              f"<pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance><colordepth>24</colordepth></samplecharacteristics>")
        outs = "".join(f"<group><index>{c}</index><numchannels>1</numchannels><downmix>0</downmix><channel><index>{c}</index></channel></group>"
                       for c in (1, 2))
        x = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4">'
             f'<sequence id="sequence-1"><name>{escape(s.name)}</name><duration>{s.end}</duration>{RATE}{TC}<media>'
             f"<video><format>{sc}</format>{''.join(s.video)}</video>"
             f"<audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>16</depth><samplerate>48000"
             f"</samplerate></samplecharacteristics></format><outputs>{outs}</outputs>{''.join(s.audio)}</audio>"
             f"</media>{''.join(s.markers)}</sequence></xmeml>\n")
        Path(out).write_text(x)


def card_name(tpl):
    """A card's name as the owner says it: Glass UI · Glass Stack, Icon Row, 3D Camera Captions..."""
    page, _, q = tpl.partition("?")
    scene = dict(x.split("=", 1) for x in q.split("&") if "=" in x).get("scene")
    stem = Path(page).stem
    if stem == "glass-ui":
        return "Glass UI · " + T.GUI_NAMES.get(scene, scene or "card")
    return T.NAMES.get(scene) or T.NAMES.get(stem) or T.bname({"template": tpl})


def lanes(items):
    """Items (start, dur, ...) on as few tracks as they need without overlapping."""
    tracks = []
    for it in sorted(items, key=lambda c: c[1]):
        for t in tracks:
            if t[-1][1] + t[-1][2] <= it[1] + 1e-3:
                t.append(it); break
        else:
            tracks.append([it])
    return tracks


def ff(args, what):
    T.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *map(str, args)], what)


def lut(e, out):
    """The take's grade (grade_vf) as a 33-point .cube: a grid of every colour run through the same ffmpeg filters.
    Only the colour part of a Soft Glow grade fits a LUT (its glow is a blur)."""
    import numpy as np
    from PIL import Image
    g = e.get("grade", True)
    vf = (T.GLOW_COLOUR[g] + "," + T.FILM_CURVE) if g in T.GLOW_COLOUR else T.grade_vf(e)
    if not vf:
        return None
    N = 33
    i = np.arange(N ** 3)
    r, gg, b = i % N, (i // N) % N, i // (N * N)
    grid = np.stack([r, gg, b], 1).astype(np.float64) / (N - 1)
    img = np.round(grid * 255).astype(np.uint8).reshape(N, N * N, 3)
    src, dst = out.with_suffix(".in.png"), out.with_suffix(".out.png")
    Image.fromarray(img).save(src)
    ff(["-i", src, "-vf", f"format=yuv444p,{vf},format=rgb24", "-frames:v", "1", dst], "the grade as a LUT")
    res = np.asarray(Image.open(dst).convert("RGB"), np.float64).reshape(-1, 3) / 255
    src.unlink(); dst.unlink()
    out.write_text(f'TITLE "Nutrition Hub grade"\n# the house grade of timeline.py ({g if isinstance(g, str) else "studio"})\n'
                   f"LUT_3D_SIZE {N}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n" +
                   "\n".join(f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in res) + "\n")
    return out


def srt(e, out):
    if not (e.get("_words") and Path(e["_words"]).is_file()):
        return None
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
    out.write_text("\n".join(f"{k + 1}\n{ts(l[0]['start'])} --> {ts(l[-1]['end'])}\n{' '.join(w['text'] for w in l)}\n"
                             for k, l in enumerate(lines)))
    return out


def export(e):
    base = e["_base"]
    work = base / "timeline_work"; work.mkdir(exist_ok=True)
    stem = Path(e.get("out", "final.mp4")).stem
    pkg = base / f"{stem}-Premiere"
    if pkg.exists():
        shutil.rmtree(pkg)
    med = pkg / "media"; med.mkdir(parents=True)
    blur = ["--blur", str(int(e["motion_blur"]))] if int(e.get("motion_blur", 1)) > 1 else []

    def put(src, name):
        dst = med / name
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)
        return dst

    plate, cues = T.render(e, plate_only=True)        # graded take + b-roll + effects + moves, and their sound cues
    graded = work / "01_graded.mp4"
    D = info(graded)["dur"]
    seq = Seq(f"{stem} · Nutrition Hub")

    # V1 the speaker, graded, one clip per piece
    cuts = [0.0] + sorted(float(c) for c in e.get("cuts", []) if 0 < float(c) < D) + [D]
    pj = base / "pieces.json"
    pieces = json.loads(pj.read_text())["pieces"] if pj.is_file() else []
    names = [f"{p['clip']} ({p.get('angle', 'take')})" for p in pieces] if len(pieces) == len(cuts) - 1 else []
    sp = put(graded, "V1-Speaker-graded.mp4")
    seq.video_track([(sp, a, b - a, a, names[k] if names else f"Speaker {k + 1}", True) for k, (a, b) in enumerate(zip(cuts, cuts[1:]))])

    # V2 baked: the render's own b-roll, effects and moves, only over their seconds
    spans = [(float(b["start"]), float(b["end"]), T.bname(b)) for b in e.get("broll", [])]
    spans += [(float(f["start"]), float(f["end"]), T.NAMES.get(f["effect"], f["effect"]) + (f" ({f.get('word') or f.get('words')})" if f.get("word") or f.get("words") else ""))
              for f in e.get("effects", [])]
    for m in e.get("moves", []):
        if m.get("move") in T.MOVES:
            mi = T.move_info(m); spans.append((mi["span"][0], mi["span"][1], mi["label"]))
    merged = []
    for a, b, n in sorted(spans):
        a, b = max(0.0, a), min(D, b)
        if merged and a <= merged[-1][1] + 0.1:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]), merged[-1][2] + " + " + n)
        else:
            merged.append((a, b, n))
    baked = []
    if Path(plate) != graded:
        for k, (a, b, n) in enumerate(merged):
            a, b = fr(a) / FPS, fr(b) / FPS
            if b - a < 1 / FPS:
                continue
            f = med / f"V2-Baked-{k + 1:02d}.mp4"
            ff(["-ss", f"{a:.4f}", "-i", plate, "-t", f"{b - a:.4f}", *H264, f], f"baked {n} ({a:.2f}-{b:.2f} s)")
            baked.append((f, a, b - a, 0.0, n, True))
    seq.video_track(baked)

    # the bottom blur bands (decision 19) as layers: over the footage they give exactly the render's blurred picture
    under, blurs = plate, []
    bb = e.get("bottom_blur")
    if bb:
        bb = bb if isinstance(bb, dict) else {}
        args = [*(["--when", bb["when"]] if bb.get("when") else []), *(["--tone", bb["tone"]] if bb.get("tone") else [])]
        blurs.append(med / "V2-Bottom-blur.mov")
        T.run([T.PY, HERE / "bottom_blur.py", plate, blurs[-1], *args, "--layer"], "the bottom blur band as a layer")
        under = work / "pr_blurred.mp4"
        T.run([T.PY, HERE / "bottom_blur.py", plate, under, *args], "the bottom blur band, under the glass")
    ass = None
    if e.get("captions"):                       # captions planned on the picture they sit on, as in the render
        ass = work / "captions.ass"
        T.run(T.caption_cmd(e, under, ass, work), "captions")
        if e["captions"].get("blur"):
            blurs.append(med / "V2-Caption-blur.mov")
            T.run([T.PY, HERE / "bottom_blur.py", under, blurs[-1], "--plan", work / "caption_plan.json", "--layer"], "the caption blur band as a layer")
            nxt = work / "pr_blurred2.mp4"
            T.run([T.PY, HERE / "bottom_blur.py", under, nxt, "--plan", work / "caption_plan.json"], "the caption blur band, under the glass")
            under = nxt
    for b in blurs:
        seq.video_track([(b, 0.0, min(info(b)["dur"], D), 0.0, "Bottom blur band" if "Bottom" in b.name else "Caption blur band", True)])

    # V3+ the glass cards, their front layers and the lockups, each with its own alpha
    layers, look = [], e.get("look", "liquid")
    matte_of = lambda o: (base / o["behind"]).resolve() if o.get("behind") else None
    for i, o in sorted(enumerate(e.get("overlays", [])), key=lambda x: x[1]["start"]):
        tpl, start = o["template"], float(o["start"])
        dur = min(float(o["_dur"]), D - start)
        if dur <= 0:
            continue
        name = card_name(tpl)
        out = med / f"V3-Card-{i + 1:02d}.mov"
        matte = matte_of(o)
        cut_matte = (["-ss", f"{start:.4f}", "-t", f"{dur:.4f}", "-i", matte] if matte else [])
        inv = (";[m]scale=1080:1920,format=gray,negate[iv];[a0][iv]blend=all_mode=multiply[a]" if matte else ";[a0]null[a]")
        if o.get("glass", "real") == "real":
            css = T.look_css(look, e.get("style"), tpl)
            mov = T.media(work, "overlay", tpl + ((f" @look={look}" if look != "liquid" else " @style=glass-ui") if css else ""), ".glass.mov", blur)
            mask = T.media(work, "overlay", tpl, ".mask.mov", blur)
            if not mov.is_file():
                T.run([*T.CJS(), SK / "templates" / tpl, "--transparent", "--real-glass", "--out", mov, *blur, *(["--css", css] if css else [])], f"render {name}")
            if not mask.is_file():
                T.run([*T.CJS(), SK / "templates" / tpl, "--transparent", "--glass-mask", "--out", mask, *blur], "render its glass shapes")
            seg, comp = work / f"pr_seg{i}.mp4", work / f"pr_glass{i}.mp4"
            ff(["-ss", f"{start:.4f}", "-i", under, "-t", f"{dur:.4f}", *H264, seg], f"the footage under {name}")
            T.run([T.PY, HERE / "glass.py", seg, comp, "--content", mov, "--mask", mask, "--at", "0", *T.glass_args(o, look, e.get("style"))],
                  f"real glass for {name}")
            m_in = "[3:v]" if matte else ""
            ff(["-i", comp, "-i", mov, "-i", mask, *cut_matte, "-filter_complex",
                "[1:v]alphaextract,format=gray[ca];[2:v]alphaextract,format=gray[ma];[ca][ma]blend=all_mode=lighten[a0]" +
                inv.replace("[m]", m_in) + ";[0:v]format=yuv444p[c];[c][a]alphamerge," + BLANK + "[v]", "-map", "[v]", "-t", f"{dur:.4f}", *PRORES, out],
               f"{name} with its alpha")
            seg.unlink(missing_ok=True); comp.unlink(missing_ok=True)
            sfxj = mov.with_suffix(".sfx.json")
        else:
            mov = T.media(work, "overlay", tpl, ".mov", blur)
            if not mov.is_file():
                T.run([*T.CJS(), SK / "templates" / tpl, "--transparent", "--out", mov, *blur], f"render {name}")
            if matte:
                ff(["-i", mov, *cut_matte, "-filter_complex",
                    "[0:v]split[c][c1];[c1]alphaextract,format=gray[a0]" + inv.replace("[m]", "[1:v]") + ";[c][a]alphamerge[v]",
                    "-map", "[v]", "-t", f"{dur:.4f}", *PRORES, out], f"{name}, the speaker in front")
            else:
                ff(["-i", mov, "-t", f"{dur:.4f}", *PRORES, out], name)
            sfxj = mov.with_suffix(".sfx.json")
        if sfxj.is_file():
            cues.append((sfxj, start))
        layers.append((out, start, dur, 0.0, name, True))
        if o.get("front"):
            ftpl = tpl.replace("layer=back", "layer=front")
            fmov = T.media(work, "overlay", ftpl, ".mov", blur)
            if not fmov.is_file():
                T.run([*T.CJS(), SK / "templates" / ftpl, "--transparent", "--out", fmov, *blur], f"render the front layer of {name}")
            fout = med / f"V3-Card-{i + 1:02d}-front.mov"
            ff(["-i", fmov, "-t", f"{dur:.4f}", *PRORES, fout], f"{name}, front layer")
            layers.append((fout, start, dur, 0.0, name + " (front)", True))
    if (e.get("lockups") or {}).get("cues"):
        lk = e["lockups"]; data = {"cues": lk["cues"], "y": lk.get("y", 0.185), "size": lk.get("size", 1)}
        tpl = "lockup-captions.html?data=" + quote(json.dumps(data, ensure_ascii=False)) + \
              "".join(f"&{k}={lk[k]}" for k in ("tone", "accent", "pair") if lk.get(k))
        mov = T.media(work, "lockups", tpl, ".mov", blur)
        if not mov.is_file():
            T.run([*T.CJS(), SK / "templates" / tpl, "--transparent", "--out", mov, *blur], "render the lockup captions")
        lo = med / "V4-Lockups.mov"
        ff(["-i", mov, "-t", f"{D:.4f}", *PRORES, lo], "lockups")
        layers.append((lo, 0.0, min(info(lo)["dur"], D), 0.0, "Lockup captions", True))
    for t in lanes(layers):
        seq.video_track(t)

    # the captions as rendered, with alpha (the .srt beside the XML is the editable copy)
    if ass:
        cap = med / "V5-Captions.mov"
        esc = str(ass).replace(":", r"\:")
        ff(["-f", "lavfi", "-i", f"color=c=black@0.0:s=1080x1920:r={FPS}:d={D:.4f},format=rgba", "-vf",
            f"ass={esc}:fontsdir={SK / 'assets' / 'fonts'}:alpha=1", *PRORES, cap], "captions with alpha")
        seq.video_track([(cap, 0.0, D, 0.0, "Captions (as rendered)", True)])

    # the end card (original logo), after the render's own dip to white
    total, off = D, None
    fin = (base / e.get("out", "final.mp4"))
    light = fin.with_name(fin.stem + "-CRF12.mp4")
    ec = e.get("endcard")
    if ec:
        card = T.media(work, "endcard", f"{ec['template']}@{ec.get('from', 0)}", ".mp4", blur)
        if not card.is_file():
            T.run([*T.CJS(), SK / "templates" / ec["template"], "--from", str(ec.get("from", 0)), "--out", card, *blur], "render end card")
        off = round(D - X, 3); cd = info(card)["dur"]
        if card.with_suffix(".sfx.json").is_file():
            cues.append((card.with_suffix(".sfx.json"), off))
        ecf = put(card, "V6-End-card.mp4")
        total = off + cd
        if fin.is_file() and info(fin)["dur"] >= total - 0.05:     # the 12 frames of the dip, exactly as rendered
            dip = med / "V6-Dip-to-white.mp4"
            ff(["-ss", f"{off:.4f}", "-i", fin, "-t", f"{X:.4f}", *H264, *encode.TAGS709, dip], "the dip to white, as rendered")
            seq.video_track([(dip, off, X, 0.0, "Dip to white (as rendered)", True), (ecf, off + X, cd - X, X, "End card (original logo)", True)])
        else:                                                       # no render yet: a Cross Dissolve in its place
            seq.video_track([(ecf, off, cd, 0.0, "End card (original logo)", True, X)])
        seq.marker("End card", off, total, "original logo file, after a 0.4 s dip to white (Premiere: Dip to White if you re-cut)")

    # the finished reel, switched off: turn it on to compare
    ref = light if light.is_file() else fin
    if ref.is_file():
        rf = put(ref, "Finished-reel-reference.mp4")
        seq.video_track([(rf, 0.0, min(info(rf)["dur"], total), 0.0, "Finished reel (reference, off)", False)])

    # A1/A2 voice
    voice = med / "A1-Voice.wav"
    ff(["-i", e["_src"], "-vn", "-ac", "2", "-ar", "48000", "-af", (f"afade=t=out:st={off}:d={X}," if off else "") + f"atrim=0:{D:.4f}",
        "-c:a", "pcm_s24le", voice], "the voice")
    seq.stereo_track([(voice, 0.0, info(voice)["dur"], 0.0, "Voice")])
    V = T.lufs(voice)

    # A3/A4 music, already sitting "under" dB below the voice
    if e.get("music"):
        mp = T.music_plan(e, total)
        raw = work / "pr_music.wav"
        if mp["file"]:
            ff(["-i", base / mp["file"], "-af", f"apad,atrim=0:{total},afade=t=out:st={max(0, total - 2)}:d=2,aresample=48000", "-ac", "2", raw],
               "the music track")
        else:
            T.run([T.PY, HERE / "score.py", raw, "--dur", f"{total:.3f}", "--cuts", ",".join(f"{c:g}" for c in mp["cuts"]) or "0",
                   "--intro", f"{mp['intro']:g}", "--ending", f"{mp['ending']:g}", "--mood", mp["mood"],
                   *(["--punches", ",".join(f"{c:g}" for c in mp["punches"])] if mp["punches"] else [])], f"original score ({mp['mood']})")
        G = round((V - mp["under"]) - T.lufs(raw), 2)
        music = med / "A3-Music.wav"
        ff(["-i", raw, "-af", f"volume={G}dB", "-c:a", "pcm_s24le", music], f"music {G:+.1f} dB ({mp['under']:g} dB under the voice)")
        raw.unlink(missing_ok=True)
        seq.stereo_track([(music, 0.0, info(music)["dur"], 0.0, f"Music ({mp['mood']}, original)")])

    # A5/A6 the sound effects, at their levels against the voice
    vref = work / "pr_voice_ref.mp4"
    ff(["-f", "lavfi", "-i", f"color=c=black:s=16x16:r={FPS}:d={total:.4f}", "-i", voice, "-af", "apad", "-t", f"{total:.4f}",
        "-c:v", "libx264", "-c:a", "pcm_s16le", vref], "a reference for the sound levels")
    cmd = [T.PY, HERE / "sfx.py", vref, "--stem", med / "A5-SFX.wav"]
    cmd += [x for f, o in cues if Path(f).is_file() for x in ("--cues", f"{f}@{o}")]
    if (work / "broll_plan.json").is_file() and e.get("broll"):
        cmd += ["--broll", work / "broll_plan.json"]
    for s in e.get("sfx", []):
        cmd += ["--at", f"{s['t']}={s['sfx']}" + (f"@{s['gain']}" if "gain" in s else "")]
    if len(cmd) > 5:
        T.run(cmd, "the sound effects track")
        seq.stereo_track([(med / "A5-SFX.wav", 0.0, info(med / "A5-SFX.wav")["dur"], 0.0, "Sound effects (original kit)")])
    vref.unlink(missing_ok=True)
    for f in ("pr_blurred.mp4", "pr_blurred2.mp4"):
        (work / f).unlink(missing_ok=True)
    # every picture file in BT.709, tagged, as Premiere reads them (2026-12-15); asked first (decision 29),
    # "bt709": false in edit.json keeps them as rendered
    if e.get("bt709", True):
        for p in sorted(med.iterdir()):
            if p.suffix in (".mp4", ".mov"):
                to709(p)

    # markers
    seq.marker("Hook: speaker only", 0, min(T.HOOK, D))
    for f in e.get("effects", []):
        seq.marker(f"Effect: {T.NAMES.get(f['effect'], f['effect'])}", float(f["start"]), float(f["end"]),
                   str(f.get("word") or f.get("words") or ""))
    for m in e.get("moves", []):
        if m.get("move") in T.MOVES:
            mi = T.move_info(m); seq.marker(f"Move: {mi['label']}", *mi["span"])

    xml = pkg / f"{stem}.xml"
    seq.write(xml)
    s_ = srt(e, pkg / f"{stem}.srt")
    cube = lut(e, pkg / "Nutrition-Hub-Grade.cube")
    (pkg / "READ ME.txt").write_text(f"""Nutrition Hub · {stem} · Adobe Premiere Pro project
Made by timeline.py export --to premiere (premiere.py).

1. Keep this folder together (the XML and media/ side by side), anywhere on your computer.
2. Premiere Pro: File > Import > {xml.name}. It opens as the sequence "{seq.name}" (1080x1920, 30 fps).
3. If the clips show offline (red): right-click them > Link Media > Locate, pick the same-named file in media/;
   Premiere relinks the rest from that folder.
4. Tracks, bottom to top:
   V1  the speaker, graded, one clip per camera piece
   V2  baked b-roll, effects and moves from our render, only over their own seconds; above it the soft blur
       band under low cards (alpha layer; switch it off to see the hands sharp)
   V3+ glass cards with alpha (real glass under each panel), front layers, lockups
   then the captions as rendered (alpha), the end card (original logo), and the finished reel (switched off:
   select it and press Shift+E to compare)
   A1/A2 voice, A3/A4 music (already under the voice), A5/A6 sound effects
   Markers name every effect and move.
5. Editable captions: File > Import > {s_.name if s_ else "(no captions file)"}, drag it onto the sequence, then switch
   off the "Captions (as rendered)" clip. House caption type: Inter Display Bold, about 62 px, white, key word red #FC472D.
6. {cube.name if cube else "No LUT"}: the house grade for NEW clips you add (Lumetri Color > Creative > Look). V1 is already graded.
7. Export: H.264, 1080x1920, 30 fps, high bitrate; Effects > Loudness Normalization ITU BS.1770-3, -14 LUFS,
   true peak -2 dBTP (our delivery level).
Rules that still hold in Premiere: the logo file only as it is (never redrawn or recoloured), every number with a
unit and a source, no cure claims.
""")
    return pkg, xml


# ---------------------------------------------------------------------------------------------------------------------
# iPhone kit (owner, 2026-12-15: "How did i open it in premiere pro for mobile ios app", then "Yes" to the kit).
# Premiere on iPhone can't open the XML: Adobe's link between the apps runs one way, phone to desktop
# (File > Import > Import Premiere Mobile Project), so the reel goes to the phone as plain files the app takes.
# Built from the Premiere package's own layers, which match the finished reel (2026-12-14 check), so nothing is
# re-designed: the same layers minus the captions, the same dip to white (xfade fadewhite, as timeline.render lays it).
NOT_IN_KIT = ("Captions (as rendered)", "Dip to white", "End card", "Finished reel")   # by clip name, as export() writes them


def kit_layers(xml):
    """The package's enabled video clips, bottom track first, minus NOT_IN_KIT, as (name, media file, start, end, in) in
    frames; clips of one file that run on without a jump are merged (the speaker track is one input, not 14)."""
    import xml.etree.ElementTree as ET
    from urllib.parse import unquote
    root = ET.parse(xml).getroot()
    med = Path(xml).parent / "media"
    files = {f.get("id"): med / Path(unquote(f.findtext("pathurl"))).name for f in root.iter("file") if f.find("pathurl") is not None}
    out = []
    for tr in root.find("sequence").findall("media/video/track"):
        for c in tr.findall("clipitem"):
            name = c.findtext("name") or ""
            if c.findtext("enabled") != "TRUE" or name.startswith(NOT_IN_KIT):
                continue
            s, e, i, f = int(c.findtext("start")), int(c.findtext("end")), int(c.findtext("in")), files[c.find("file").get("id")]
            p = out[-1] if out else None
            if p and p[1] == f and p[3] == s and p[4] - p[2] == i - s:
                out[-1] = (p[0], f, p[2], e, p[4])
            else:
                out.append((name, f, s, e, i))
    return out


def phone_kit(e):
    """<out>-iPhone/ beside edit.json: the reel without captions (CRF 2 + CRF 12 copy, the reel's own mixed sound),
    the voice, music and sound effects as AAC 320k files, one glass card as a see-through test (ProRes 4444 with alpha),
    the captions as .srt, the caption font (Inter Display, SIL OFL) and READ ME (iPhone).txt. Builds the Premiere
    package first when it isn't there."""
    base = e["_base"]
    stem = Path(e.get("out", "final.mp4")).stem
    pkg = base / f"{stem}-Premiere"
    xml = pkg / f"{stem}.xml"
    if not xml.is_file():
        export(e)
    master = base / e.get("out", "final.mp4")
    if not master.is_file():
        sys.exit(f"No finished reel at {master}: render it first (timeline.py render edit.json), then make the kit.")
    kit = base / f"{stem}-iPhone"
    if kit.exists():
        shutil.rmtree(kit)
    kit.mkdir()
    med = pkg / "media"
    total = info(master)["dur"]
    card_f = med / "V6-End-card.mp4"
    # where the end card starts; without one the reel ends where the layers end
    layers = kit_layers(xml)
    D = max(c[3] for c in layers) / FPS
    args, chain = [], []
    args += ["-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r={FPS}:d={D:.4f}"]
    for k, (name, f, s, en, i) in enumerate(layers, 1):
        args += ["-ss", f"{i / FPS:.4f}", "-t", f"{(en - s) / FPS:.4f}", "-i", f]
        chain.append(f"[{k}:v]setpts=PTS-STARTPTS+{s / FPS:.4f}/TB[l{k}]")
    fc = ";".join(chain) + ";[0:v]format=yuv444p[b0]"
    for k in range(1, len(layers) + 1):
        fc += f";[b{k - 1}][l{k}]overlay=eof_action=pass:format=yuv444[b{k}]"
    n = len(layers) + 1
    fc += f";[b{len(layers)}]fps={FPS},format=yuv420p,setsar=1"
    has_card = e.get("endcard") and card_f.is_file()
    if has_card:
        off = round(D - X, 3)
        args += ["-i", card_f]
        fc += f"[m];[{n}:v]fps={FPS},format=yuv420p,setsar=1[c];[m][c]xfade=transition=fadewhite:duration={X}:offset={off}"
        n += 1
    if e.get("bt709", True) and encode.matrix(layers[0][1]) == "bt601":   # BT.601 layers (made before 2026-12-15)
        fc += f",{encode.TO709}:format=yuv420p"
    fc += "[v]"
    args += ["-i", master]
    name = f"{stem}-No-Captions"
    out = kit / f"{name}.mp4"
    T.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *map(str, args), "-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a",
           "-t", f"{total:.4f}", *encode.FINAL, "-c:a", "copy", out], "the reel without captions (CRF 2)")
    T.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", out, "-map", "0", *encode.LIGHT, "-c:a", "copy",
           kit / f"{name}-CRF12.mp4"], "its CRF 12 copy")
    # the sound in three parts: one common gain so the three together sit near the reel's -14 LUFS, peaks under -1 dBFS
    stems = [(med / "A1-Voice.wav", "Voice.m4a"), (med / "A3-Music.wav", "Music.m4a"), (med / "A5-SFX.wav", "Sound-effects.m4a")]
    stems = [(a, b) for a, b in stems if a.is_file()]
    gain, L = 0.0, None
    if stems:
        mix = kit / "_mix.wav"
        ins = sum((["-i", a] for a, _ in stems), [])
        T.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *map(str, ins), "-filter_complex",
               f"amix=inputs={len(stems)}:normalize=0:duration=longest", "-c:a", "pcm_f32le", mix], "the three sounds together")
        r = subprocess.run(["ffmpeg", "-nostats", "-i", str(mix), "-af", "ebur128=peak=sample", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        L = T.lufs(mix)
        peak = max((float(ln.split()[1]) for ln in r.splitlines() if ln.strip().startswith("Peak:")), default=-1.0)
        mix.unlink()
        gain = round(min(-14.0 - L, -1.0 - peak), 1)
        for a, b in stems:
            T.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", a, "-af", f"volume={gain}dB", *encode.AUDIO, kit / b], b)
    # one glass card to test whether the app keeps see-through video
    test = next((f for nm, f, *_ in layers if nm.startswith("Glass UI")), None) or next(
        (f for nm, f, *_ in layers if f.suffix == ".mov" and "blur" not in f.name.lower()), None)
    if test:
        shutil.copy2(test, kit / "Test-see-through-card.mov")
    srt_f = pkg / f"{stem}.srt"
    if srt_f.is_file():
        shutil.copy2(srt_f, kit / f"{stem}-captions.srt")
    fd = kit / "fonts"; fd.mkdir()
    for f in ("InterDisplay-Bold.otf", "InterDisplay-SemiBold.otf"):
        p = Path("/usr/share/fonts/opentype/inter") / f
        if p.is_file():
            shutil.copy2(p, fd / f)
    lic = Path("/usr/share/doc/fonts-inter/copyright")
    if lic.is_file():
        shutil.copy2(lic, fd / "Inter licence (SIL OFL 1.1).txt")
    (kit / "READ ME (iPhone).txt").write_text(f"""{stem}: the iPhone kit for Premiere on iPhone
Premiere on iPhone can't open the Premiere Pro (.xml) project: Adobe's link between the two apps runs one way, from the
phone to the computer. So the reel comes here as plain files the app takes.

1. Save these files to the Files app, then in Premiere on iPhone start a new project and add {name}.mp4 from Files.
   It is the finished reel with every effect, card and the end card, but no captions; its sound is the finished mix.
   ({name}-CRF12.mp4 is the same picture in a smaller file.)
2. Captions: add your own in the app. {stem}-captions.srt has our caption words and times (Roman Punjabi) to copy.
   House look: Inter Display Bold, white, the key word light red #FC472D. The fonts/ folder has Inter Display
   (free, SIL OFL licence): Premiere on iPhone can import custom fonts.
3. Sound: to change the music or the levels, mute the video's sound and add Voice.m4a, Music.m4a and
   Sound-effects.m4a at 0:00 on three audio tracks. Together they give the reel's balance
   {f"(all three moved by {gain:+.1f} dB: together {L + gain:.1f} LUFS, peaks at -1 dBFS; the reel is -14 LUFS)" if L is not None else ""}.
4. See-through test: put Test-see-through-card.mov on a track above the video. If you see the video around the card,
   the app keeps see-through video: tell Claude and every card comes as its own layer. If it shows black around the
   card, it doesn't.
5. Export at 1080x1920 (or the highest the app offers), 30 fps.
Rules that still hold: the logo file only as it is (never redrawn or recoloured), every number with a unit and a
source, no cure claims.
""")
    return kit, out, gain


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit")
    ap.add_argument("--iphone", action="store_true", help="also the iPhone kit (Premiere on iPhone can't open the XML)")
    a = ap.parse_args()
    e = T.load(a.edit)
    if a.iphone:
        kit, out, gain = phone_kit(e)
        print(f"iPhone kit: {kit}")
        return
    pkg, xml = export(e)
    print(f"Premiere Pro project: {pkg}\nIn Premiere: File > Import > {xml.name}")


if __name__ == "__main__":
    main()
