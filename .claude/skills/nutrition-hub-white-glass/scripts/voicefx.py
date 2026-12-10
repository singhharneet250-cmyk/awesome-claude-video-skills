#!/usr/bin/env python3
"""
Voice throws (owner, 2026-12-03: "add voice reverb or other voice sound if needed"): a reverb tail, and on the hook word
an echo, thrown on a few key words only. The voice itself stays dry, clear and natural (standing decision 7): the
throw is a filtered copy of the word (300 Hz - 6.5 kHz, so it never muddies or hisses) sent through a short plate,
mixed well under the dry voice and ducked by it, so the tail blooms in the gaps after the word and drops away while
the next words are spoken. Put throws on the 2-4 words that already carry a hit (a slam word, a number, the last
word before the CTA), at most one every 4-5 s, never on every sentence.

    python3 voicefx.py clean.mov out.mov --throw 0.46-0.98:echo --throw 8.30-8.78 --throw 23.52-23.96
    python3 voicefx.py clean.mov out.wav ...      # just the voice
    options: --wet -13 (dB, tail level against the word), --rt 1.3 (s, plate decay), --duck 9 (dB under speech)

Attention effects (owner, 2026-12-06: "ALSO USE VOICE EFFECTS TO MAKE VIDEO MORE ATTENTION GRABING"), still on a few
moments only, every word still clear:
  S-E:reverse   a reverse swell: the word's own reverb played backwards rises into it (about 0.7 s, --swell -12 dB, not ducked,
                so it builds over the gap or the word before), then the normal tail after it. For a slam word.
  --radio S-E   the hook's set-up line through a small speaker (380 Hz - 3.3 kHz, a little drive, a 35 ms slap),
                level matched; the voice opens to full at E (a 60 ms crossfade) on the punch, where the music hits.
    python3 voicefx.py clean.mov fx.mov --radio 0-2.12 --throw 2.62-2.90:echo --throw 5.07-5.61:reverse --throw 8.77-9.05

Run it after voice.py (the cleaned voice) and before timeline.py (its output becomes the source).
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000


def load(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).copy()
    if not len(x):
        sys.exit(f"no audio in {path}")
    return x


def band(x, lo=300.0, hi=6500.0):
    n = 1 << int(np.ceil(np.log2(len(x) + 1)))
    X = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / SR)
    g = np.clip((f - lo * 0.7) / (lo * 0.3), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * g, n)[:len(x)]


def plate(rt=1.3, pre=0.022, seed=7):
    """A synthetic plate: a few early reflections, then dense noise decaying 60 dB in rt seconds, band-limited."""
    rng = np.random.default_rng(seed)
    n = int((pre + rt * 1.1) * SR); t = np.arange(n) / SR
    ir = np.zeros(n, np.float64)
    for d, g in ((0.011, 0.5), (0.019, 0.38), (0.027, 0.3), (0.037, 0.24)):
        ir[int((pre + d) * SR)] += g
    tail = rng.standard_normal(n) * np.exp(-6.91 * np.clip(t - pre, 0, None) / rt) * (t >= pre)
    ir += tail * 0.12
    ir = band(ir, 250, 7000)
    return ir / np.sqrt((ir ** 2).sum())


def echo_taps(seg, taps=((0.19, -7), (0.38, -13), (0.57, -19))):
    out = np.zeros(len(seg) + int(max(t for t, _ in taps) * SR) + 1)
    for d, g in taps:
        i = int(d * SR); out[i:i + len(seg)] += seg * 10 ** (g / 20)
    return band(out, 350, 5000)


def env_db(x, win=0.02):
    k = max(1, int(win * SR))
    p = np.convolve(x.astype(np.float64) ** 2, np.ones(k) / k, "same")
    return 10 * np.log10(p + 1e-10)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--throw", action="append", default=[], metavar="S-E[:echo|:reverse]")
    ap.add_argument("--radio", action="append", default=[], metavar="S-E", help="small-speaker voice from S, opening to full at E")
    ap.add_argument("--wet", type=float, default=-13.0); ap.add_argument("--rt", type=float, default=1.3)
    ap.add_argument("--duck", type=float, default=9.0)
    ap.add_argument("--swell", type=float, default=-12.0, help="reverse swell level against the word, in dB (its last 0.25 s)")
    o = ap.parse_args()
    if not o.throw and not o.radio:
        ap.error("give at least one --throw or --radio")
    x = load(o.src); ir = plate(o.rt)
    wet = np.zeros(len(x) + len(ir) + SR, np.float64)
    pre = np.zeros(len(x), np.float64)                        # reverse swells: not ducked, they build into the word
    for th in o.throw:
        span, _, kind = th.partition(":")
        a, b = (float(v) for v in span.split("-"))
        i, j = int(a * SR), int(b * SR)
        seg = x[i:j].astype(np.float64)
        fi, fo = int(0.01 * SR), int(0.03 * SR)
        seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
        seg = band(seg)
        n = len(seg) + len(ir) - 1; m = 1 << int(np.ceil(np.log2(n)))
        tail = np.fft.irfft(np.fft.rfft(seg, m) * np.fft.rfft(ir, m), m)[:n]
        ref = np.sqrt((x[i:j].astype(np.float64) ** 2).mean()) + 1e-9          # the word's level
        lvl = np.sqrt((tail[:len(seg) + int(0.3 * SR)] ** 2).mean()) + 1e-9     # the tail's level over the word and 0.3 s after
        tail *= (ref / lvl) * 10 ** (o.wet / 20)
        if kind == "echo":
            e = echo_taps(seg) * (ref / (np.sqrt((seg ** 2).mean()) + 1e-9)) * 10 ** ((o.wet + 4) / 20)
            if len(e) > len(tail):
                tail = np.pad(tail, (0, len(e) - len(tail)))
            tail[:len(e)] += e
        wet[i:i + len(tail)] += tail[:len(wet) - i]
        if kind == "reverse":                                 # reverse(plate(reverse(word))): rises into the onset
            r = seg[::-1]
            c = np.fft.irfft(np.fft.rfft(r, m) * np.fft.rfft(ir, m), m)[:n][::-1]
            lead = min(len(ir) - 1, int(0.7 * SR), i)
            sw = c[len(ir) - 1 - lead:len(ir) - 1 + int(0.03 * SR)].copy()
            sw *= np.linspace(0, 1, len(sw)) ** 1.5           # a smooth rise, no click at its start
            sw[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
            q = sw[max(0, lead - int(0.25 * SR)):lead]
            sw *= ref / (np.sqrt((q ** 2).mean()) + 1e-9) * 10 ** (o.swell / 20)
            k0 = i - lead
            pre[k0:k0 + len(sw)] += sw[:len(pre) - k0]
        print(f"throw {a:.2f}-{b:.2f} s{' + ' + kind if kind else ''}: plate {o.rt} s at {o.wet} dB")
    wet = wet[:len(x)]
    # duck the tails under the dry voice: up to --duck dB while words are spoken, fully open in the gaps
    hop = int(0.005 * SR)                                     # 5 ms frames
    d = env_db(x)[::hop]
    k = np.clip((d + 42) / 18, 0, 1)                          # 0 in silence (-42 dBFS), 1 on full speech (-24 dBFS)
    hold = 24                                                 # hold 120 ms after each word, then release over 60 ms
    kp = np.pad(k, (hold - 1, 0))
    k = np.lib.stride_tricks.sliding_window_view(kp, hold).max(1)
    k = np.convolve(k, np.ones(12) / 12, "same")
    k = np.interp(np.arange(len(x)) / hop, np.arange(len(k)), k)
    wet *= 10 ** (-o.duck * k / 20)
    dry = x.astype(np.float64).copy()
    for span in o.radio:                                      # small speaker, then the voice opens to full at E
        a, b = (float(v) for v in span.split("-"))
        i, j = max(0, int(a * SR)), min(len(x), int(b * SR))
        xf = int(0.06 * SR)
        seg = dry[i:min(len(x), j + xf)].copy()
        rad = band(seg, 380, 3300)
        rad = rad / (np.abs(rad).max() + 1e-9)
        rad = np.tanh(rad * 2.2) / np.tanh(2.2)               # a little drive, like a small speaker
        sl = int(0.035 * SR); rad[sl:] += rad[:-sl] * 10 ** (-14 / 20)
        rad = band(rad, 380, 3300)
        rad *= (np.sqrt((seg ** 2).mean()) / (np.sqrt((rad ** 2).mean()) + 1e-9)) * 10 ** (1 / 20)   # level matched, +1 dB
        g = np.ones(len(seg)); g[-xf:] = np.linspace(1, 0, xf) if j + xf <= len(x) else g[-xf:]
        if i > 0:
            g[:xf] = np.linspace(0, 1, xf)
        dry[i:i + len(seg)] = dry[i:i + len(seg)] * (1 - g) + rad * g
        print(f"radio {a:.2f}-{b:.2f} s: small speaker, opens to full at {b:.2f} s")
    y = dry + wet + pre
    peak = np.abs(y).max()
    if peak > 0.97:
        y *= 0.97 / peak
    out = Path(o.out)
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    if out.suffix.lower() == ".wav":
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", str(out)]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", o.src, "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
               "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "pcm_s16le", str(out)]
    subprocess.run(cmd, input=pcm, check=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
