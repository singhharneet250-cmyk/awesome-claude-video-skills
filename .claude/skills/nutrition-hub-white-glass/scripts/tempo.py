#!/usr/bin/env python3
"""A faster, more energetic version of a finished reel (owner, 2026-12-26: "One video with increase tempo and sound more
energetic"), made from the render's lossless picture, so no scene is rendered again and the normal reel stays as it is.

    python3 tempo.py edit.json --out Reel-Fast.mp4 [--speed 1.15] [--bpm 128] [--under 4] [--audio-only]
    python3 tempo.py edit.json --out Reel-Energy.mp4 --speed 1 --vfx energy.json [--preview]

  picture  timeline_work/09_music.mov played faster at 30 fps
  voice    voice and effects (08_mixed.mp4) stretched with rubberband: faster, same pitch
  music    score.py --mood energy made for the new length, lifted to --bpm, hits on the cuts and on the big words, and
           ducked by the voice (it steps back while someone speaks and comes up in the gaps)
  --vfx    energy.json (vfx_pass.py): effects on the cuts, light behind the speaker and an extra layer of sound effects
  output   -14 LUFS, true peak -2 dB, the usual delivery encode; --audio-only writes the .wav for a listen
"""
import argparse, json, subprocess
from pathlib import Path

import encode
import timeline as tl


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit", type=Path); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--speed", type=float, default=1.15); ap.add_argument("--bpm", type=float, default=128)
    ap.add_argument("--under", type=float, default=4, help="music under the voice in dB, before the ducking")
    ap.add_argument("--mood", choices=["energy", "acoustic", "acoustic-drama", "drama", "neon"], default="energy", help="the score; use --bpm 120 with a guitar, so it stays in tune")
    ap.add_argument("--audio-only", action="store_true"); ap.add_argument("--vfx", type=Path); ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    e = tl.load(a.edit); tl.check(e)
    work = e["_base"] / "timeline_work"
    film, mix = work / "09_music.mov", work / "08_mixed.mp4"
    if not (film.is_file() and mix.is_file()):
        tl.die("tempo.py starts from a finished render (timeline_work/09_music.mov and 08_mixed.mp4).")
    d = work / "tempo"; d.mkdir(exist_ok=True)
    S, r = a.speed, a.bpm / 120
    frames = round(tl.probe(film)["dur"] / S * 30); T = frames / 30
    ff = ["ffmpeg", "-y", "-v", "error", "-nostdin"]
    lift = ""
    if a.vfx:
        spec = json.loads(a.vfx.read_text()); extra = spec.get("sfx", [])
        lift = "".join(f"volume=2.5dB:enable='between(t,{x / S - .02:.3f},{y / S + .02:.3f})'," for x, y in spec.get("lift", []))    # the stressed words
        if extra:                                         # a small picture carries the sound through sfx.py
            tl.run([*ff, "-f", "lavfi", "-i", f"color=black:s=64x64:r=30:d={tl.probe(mix)['dur']}", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                    "-preset", "ultrafast", "-c:a", "pcm_s16le", "-shortest", d / "mix0.mov"], "the sound so far")
            tl.run([tl.PY, tl.HERE / "sfx.py", d / "mix0.mov", d / "mix1.mov", "--no-master", *[x for c in extra for x in ("--at", f"{c['t']}={c['sfx']}" + (f"@{c['gain']}" if "gain" in c else ""))]],
                   f"{len(extra)} more sound effects")
            mix = d / "mix1.mov"
        if not a.audio_only:
            if spec.get("words"):
                clean = max(work.glob("05_*.mp4"), key=lambda f: f.stat().st_mtime, default=None)
                if not clean:
                    raise SystemExit(f"no picture from before the captions in {work}: run timeline.py render once more, it now keeps 05_clean.mp4")
                tl.run([tl.PY, tl.HERE / "stress.py", film, d / "words.mov", "--clean", clean,
                        "--ass", work / "captions.ass", "--spec", a.vfx], "the stressed words, bigger and in colour")
                film = d / "words.mov"
            tl.run([tl.PY, tl.HERE / "vfx_pass.py", film, d / "vfx.mov", "--spec", a.vfx, "--matte", (e["_base"] / e["bg_matte"]).resolve() if e.get("bg_matte")
                    else tl.person_matte(e, work)], "effects on the cuts, light behind the speaker")
            film = d / "vfx.mov"
    tl.run([*ff, "-i", mix, "-vn", "-af", (f"rubberband=tempo={S}:transients=crisp:formant=preserved:pitchq=quality," if S != 1 else "")
            + ("equalizer=f=3200:t=q:w=1.1:g=2.5," if a.vfx else "") + lift + f"aresample=48000,apad=whole_dur={T},atrim=0:{T}",
            "-ac", "2", d / "voice.wav"], f"voice and effects {S:g}x, same pitch")
    # the big words: each Colour Stack's last line (its own sound cue says when it lands), 2.5 s or more apart
    punch = []
    for i, fx in sorted(enumerate(e.get("effects", [])), key=lambda x: x[1]["start"]):
        f = next(iter(work.glob(f"03_fx{i}_*.sfx.json")), None)          # its cues are in the clip's own seconds: the first is the effect's start
        ts = [c["t"] for c in json.loads(f.read_text())] if f else []
        t = ts and float(fx["start"]) + max(ts) - min(ts)
        if t and (not punch or t - max(punch) >= 2.5 * S):
            punch.append(t)
    if a.vfx and spec.get("punch"):                       # energy.json "punch": [0.98, 8.17]: the hits by hand, for 3D Camera Captions (2026-12-29)
        punch = sorted(spec["punch"])
    e["music"] = dict(e.get("music") or {}, mood=a.mood); mp = tl.music_plan(e, T * S)
    k = lambda ts: ",".join(f"{t / S * r:.3f}" for t in ts)
    tl.run([tl.PY, tl.HERE / "score.py", d / "m120.wav", "--dur", f"{T * r:.3f}", "--cuts", k(mp["cuts"]) or "0", "--intro", k([mp["intro"]]),
            "--ending", k([mp["ending"]]), "--mood", a.mood, *(["--punches", k(punch)] if punch else [])],
           f"{a.mood} score, {a.bpm:g} BPM; hits on the words at " + ", ".join(f"{t / S:.1f}" for t in punch)
           + " s, on the cuts at " + ", ".join(f"{t / S:.1f}" for t in mp["cuts"]) + " s")
    tl.run([*ff, "-i", d / "m120.wav", "-af", f"asetrate={round(48000 * r)},aresample=48000,apad,atrim=0:{T}", d / "music.wav"], f"lift it to {a.bpm:g} BPM")
    G = round(tl.lufs(d / "voice.wav") - a.under - tl.lufs(d / "music.wav"), 2)
    hush = "+".join(f"between(t,{t / S - .32:.3f},{t / S - .03:.3f})" for t in punch) or "0"
    F = (f"[1:a]volume={G}dB,volume='1-.85*({hush})':eval=frame[m];[0:a]asplit[v][k];[m][k]sidechaincompress=threshold=0.06:ratio=2.5:attack=15:release=220:knee=4[md];"
         "[v][md]amix=inputs=2:duration=first:normalize=0,")
    ins = ["-i", d / "voice.wav", "-i", d / "music.wav"]
    # one steady gain and a limiter: loudnorm falls back to riding the level when a hit peaks, which flattened the hits
    raw = d / "raw.wav"
    tl.run([*ff, *ins, "-filter_complex", F + "aresample=48000", "-c:a", "pcm_f32le", raw], "mix, music ducked by the voice")
    gain = -14 - tl.lufs(raw)
    for _ in range(3):                                    # the limiter takes a little back: measure and correct
        tl.run([*ff, "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.76:attack=2:release=60:level=disabled,aresample=48000", d / "mix.wav"],
               f"-14 LUFS with one steady gain ({gain:+.1f} dB)")
        off = -14 - tl.lufs(d / "mix.wav")
        if abs(off) < .15:
            break
        gain += off
    if a.audio_only:
        print(d / "mix.wav"); return
    pace, look = f"setpts=PTS/{S},fps=30:round=near", float(spec.get("film", 0)) if a.vfx else 0     # "film": 1 = the Film Look (film_look.py, 2026-12-29)
    if look:
        import film_look
        g = film_look.graph(d, look, "p", "2:v")          # writes the corner picture first
        pic = ["-loop", "1", "-framerate", "30", "-i", d / "corners.png", "-filter_complex", f"[0:v]{pace}[p];" + g, "-map", "[film]", "-map", "1:a",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    else:
        pic = ["-map", "0:v", "-map", "1:a", "-vf", pace]
    tl.run([*ff, "-i", film, "-i", d / "mix.wav", *pic, "-frames:v", frames,
            "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", d / "film.mov"], f"picture {S:g}x" + (f", film look {look:g}" if look else ""))
    if a.preview:
        encode.preview(d / "film.mov", a.out); (d / "film.mov").unlink()
        print(f"wrote the preview {a.out} ({a.out.stat().st_size / 1e6:.0f} MB, {T:.1f} s)"); return
    encode.deliver(d / "film.mov", a.out)
    (d / "film.mov").unlink()
    print(subprocess.run([str(x) for x in [tl.PY, tl.HERE / "qa.py", a.out, "--source", e["_src"]]], capture_output=True, text=True).stdout.strip())
    print(f"wrote {a.out} ({a.out.stat().st_size / 1e6:.0f} MB, {T:.1f} s)")


if __name__ == "__main__":
    main()
