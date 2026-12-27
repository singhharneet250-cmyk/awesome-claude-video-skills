#!/usr/bin/env python3
"""Room tone (R43, 2026-12-27): the quiet sound of the room, laid under the whole take, so a cut between two clips or a
cleaned pause never drops to dead silence.

    python3 roomtone.py body.mov out.mov                       # the tone from the take's own pauses, picture copied
    python3 roomtone.py body.mov out.mov --from IMG_1141.mov   # from the camera original: better after voice.py cleaned the take
    python3 roomtone.py body.mov out.mov --under 46            # how far under the voice, in dB (38 to 60; default 46)

The tone keeps the room's own colour of sound but is made new (random phase), so it never loops audibly and holds no words.
Most useful where the music is hushed or off. Offer it with a short sound check (decision 14). It never touches the voice.
"""
import argparse
import subprocess
import sys

import numpy as np

SR = 48000


def read(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    if r.returncode or len(x) < SR:
        sys.exit(f"no sound to read in {p}")
    return x.reshape(-1, 2)


def rms(x, n):
    m = len(x) // n; return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-14)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take"); ap.add_argument("out"); ap.add_argument("--from", dest="src"); ap.add_argument("--under", type=float, default=46)
    a = ap.parse_args()
    if not 38 <= a.under <= 60:
        sys.exit("--under is 38 to 60 dB: louder is hiss, softer is not heard")
    x = read(a.take); s = read(a.src).mean(1) if a.src else x.mean(1); n = SR // 20
    v = 20 * np.log10(rms(x.mean(1), n)); voice = float(np.percentile(v, 85))
    q = 20 * np.log10(rms(s, n)); sv = np.percentile(q, 85)
    ok = (q < sv - 18) & (q > -96)                                           # a pause, but not digital silence
    run, best = 0, []
    for i, o in enumerate(np.append(ok, False)):
        if o:
            run += 1
        else:
            if run >= 5:
                best.append((float(np.median(q[i - run:i])), i - run + 1, i - 1))   # the edges can hold a breath or a word's tail
            run = 0
    if sum(b - c for _, c, b in best) < 6:
        sys.exit("no clean pauses to take the room from: give the camera original with --from")
    best = sorted(best)[:max(3, len(best) * 2 // 3)]; F = 4096; w = np.hanning(F); P = []
    for _, c, b in best:
        seg = s[c * n:b * n]
        seg = np.pad(seg, (0, max(0, F - len(seg))))
        P += [np.abs(np.fft.rfft(seg[i:i + F] * w)) ** 2 for i in range(0, len(seg) - F + 1, F // 2)]
    mag = np.sqrt(np.median(P, 0)); f = np.fft.rfftfreq(F, 1 / SR); mag = np.exp(np.convolve(np.pad(np.log(mag + 1e-9), 4, mode="edge"), np.ones(9) / 9, "valid"))
    mag *= np.clip((f - 40) / 60, 0, 1) * np.clip((14000 - f) / 4000, 0, 1)    # no rumble, no top hiss
    L = len(x); m = np.interp(np.fft.rfftfreq(L, 1 / SR), f, mag); rng = np.random.default_rng(7); ch = []
    for _ in range(2):
        ch.append(np.fft.irfft(m * np.exp(2j * np.pi * rng.random(len(m))), L))
    t = np.stack([ch[0], .75 * ch[0] + .66 * ch[1]], 1); t *= 10 ** ((voice - a.under) / 20) / np.sqrt((t ** 2).mean())
    k = min(SR // 4, L // 4); t[:k] *= np.linspace(0, 1, k)[:, None]; t[-k:] *= np.linspace(1, 0, k)[:, None]
    y = (x + t).astype(np.float32)
    c = ["ffmpeg", "-v", "error", "-y", "-i", a.take, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map", "0:v?", "-map", "1:a", "-c:v", "copy"]
    c += (["-c:a", "pcm_s24le"] if a.out.lower().endswith((".mov", ".wav")) else ["-c:a", "aac", "-b:a", "320k"]) + [a.out]
    r = subprocess.run(c, input=y.tobytes(), capture_output=True)
    if r.returncode:
        sys.exit(r.stderr.decode()[:300])
    b = 20 * np.log10(rms(y.mean(1), n))
    print(f"wrote {a.out}: tone from {len(best)} pauses, {a.under:.0f} dB under the voice; quietest moment {v.min():.0f} -> {b[6:-6].min():.0f} dB")


if __name__ == "__main__":
    main()
