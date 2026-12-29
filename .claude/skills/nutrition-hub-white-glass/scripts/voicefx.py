#!/usr/bin/env python3
"""
Voice effects, a few moments a reel, every word still clear (standing decisions 7 and 20). The voice stays dry and
natural everywhere else: an effect sits on one word or one short line, it is level matched, and it is capped in length.

Voice throws (owner, 2026-12-03: "add voice reverb or other voice sound if needed"): a reverb tail, and on the hook word
an echo, thrown on a few key words only. The throw is a filtered copy of the word (300 Hz - 6.5 kHz, so it never muddies
or hisses) sent through a short plate, mixed well under the dry voice and ducked by it, so the tail blooms in the gaps
after the word and drops away while the next words are spoken. At most one every 4-5 s, never on every sentence.

    python3 voicefx.py clean.mov out.mov --throw 0.46-0.98:echo --throw 8.30-8.78 --throw 23.52-23.96
    python3 voicefx.py clean.mov out.wav ...      # just the voice
    options: --wet -13 (dB, tail level against the word), --rt 1.3 (s, plate decay), --duck 9 (dB under speech)

Attention effects (owner, 2026-12-06: "ALSO USE VOICE EFFECTS TO MAKE VIDEO MORE ATTENTION GRABING"):
  S-E:reverse   a reverse swell: the word's own reverb played backwards rises into it (about 0.7 s, --swell -12 dB, not
                ducked), then the normal tail after it. For a slam word.
  --radio S-E   the hook's set-up line through a small speaker (380 Hz - 3.3 kHz, a little drive, a 35 ms slap),
                level matched; the voice opens to full at E (a 60 ms crossfade) on the punch, where the music hits.

Scene voice effects (owner, 2026-12-19: "Also add voice effects according to scenes for better attention", "Add more
voice effects skills"). Each one belongs to a kind of scene; `plan` picks them from edit.json:
  S-E:hall      Hall Throw: a 2.4 s hall tail on the last word of the reel
  S-E:beat      Beat Echo: four echoes on the 120 BPM grid (eighth notes), each darker, on the word before a whip
  S-E:stutter   Stutter: the word's first syllable twice in the pause before it ("pro-pro-PROTEIN"), after a Glitch Cut
  --phone S-E   Phone Voice: a chat or DM line, a quoted line (300 Hz - 3.4 kHz, a little drive), up to 3 s
  --megaphone S-E  Megaphone: an announcement the speaker says aloud (500 Hz - 4.5 kHz, a horn), up to 1.6 s
  --muffle S-E  Muffle Open: the voice behind glass, opening to full by E, on a Focus Pull, up to 1.5 s
  --tapestop S-E  Tape Stop: the end of a myth line slows to a stop (0.3-0.6 s, needs a pause after it)
  --double S-E  Power Double: a second voice 21 ms behind and a third 33 ms, 8-11 dB under, on a headline line, up to 2.6 s
  --close S-E   Close Mic: closer and warmer (+3 dB under 160 Hz, +2 dB at 3.2 kHz, 2:1), a question to the viewer or
                the CTA, up to 4.5 s
  --thought S-E  Thought Voice: an inner thought, a small room 11 dB under (0.55 s), up to 3 s
  --press S-E   Pressure Word: the word 3 dB up, fuller and clearer, no echo; for the words the speaker leans on, up to 0.9 s
  --fx voicefx.json  every effect from the scene plan (the file `plan` writes)

    python3 voicefx.py plan edit.json                    # scene -> effect map, writes voicefx.json next to edit.json
    python3 voicefx.py clean.mov body_C.mov --fx voicefx.json
    python3 voicefx.py samples clean.mov Voice-FX-Samples.mp4 --words clean.words.json   # each effect: dry, then with it

Run it after voice.py (the cleaned voice) and before timeline.py (its output becomes the source).
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
BPM = 120                     # score.py's grid
PAUSE_DB = 18                 # a pause is under the speech level by this much (breaths and room tone sit about 20 dB under)

# fx -> (name, the scene it is for, longest span in s or None for a throw on one word)
FX = {
    "throw": ("Reverb Throw", "a number or a key word that carries a hit", None),
    "echo": ("Echo Throw", "the hook word", None),
    "reverse": ("Reverse Swell", "a slam word, a word behind the head", None),
    "hall": ("Hall Throw", "the last word of the reel", None),
    "beat": ("Beat Echo", "the last word before a whip or a topic join", None),
    "stutter": ("Stutter", "the key word after a Glitch Cut (a pause before it)", None),
    "radio": ("Radio Hook", "the hook's set-up line, opening to full on the punch", 3.0),
    "phone": ("Phone Voice", "a chat or DM line, a quoted line", 3.0),
    "megaphone": ("Megaphone", "an announcement said aloud", 1.6),
    "muffle": ("Muffle Open", "a Focus Pull: the voice comes into focus", 1.5),
    "tapestop": ("Tape Stop", "the last word of a myth or a wrong habit (a pause after it)", 0.6),
    "double": ("Power Double", "a headline line, a Slide Aside phrase", 2.6),
    "close": ("Close Mic", "a question to the viewer, the CTA", 4.5),
    "thought": ("Thought Voice", "an inner thought or a craving", 3.0),
    "press": ("Pressure Word", "a word the speaker leans on: a number, the turn, the answer", 0.9),
}
THROWS = ("throw", "echo", "reverse", "hall", "beat", "stutter")
ONCE = ("phone", "megaphone", "muffle", "tapestop", "thought", "stutter", "double", "beat")   # once a reel each


def load(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).copy()
    if not len(x):
        sys.exit(f"no audio in {path}")
    return x


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) + 1e-9


def fftgain(x, gain):
    """Zero-phase filter: gain(f) is the amplitude at each frequency."""
    n = 1 << int(np.ceil(np.log2(len(x) + 1)))
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, n) * gain(f), n)[:len(x)]


def band(x, lo=300.0, hi=6500.0):
    return fftgain(x, lambda f: np.clip((f - lo * 0.7) / (lo * 0.3), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1))


def peq(f, f0, db, bw):
    """A bell in dB: db at f0, bw octaves wide."""
    return db * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / f0) / bw) ** 2)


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


def conv(a, b):
    n = len(a) + len(b) - 1; m = 1 << int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(b, m), m)[:n]


def echo_taps(seg, taps=((0.19, -7), (0.38, -13), (0.57, -19))):
    out = np.zeros(len(seg) + int(max(t for t, _ in taps) * SR) + 1)
    for d, g in taps:
        i = int(d * SR); out[i:i + len(seg)] += seg * 10 ** (g / 20)
    return band(out, 350, 5000)


def beat_taps(seg, bpm=BPM):
    """Four echoes on the music's eighth notes, each one darker and thinner, like a tape echo."""
    step = 30.0 / bpm
    out = np.zeros(len(seg) + int(4 * step * SR) + 1)
    for k in range(1, 5):
        i = int(k * step * SR)
        out[i:i + len(seg)] += band(seg, 350 + 120 * k, 5200 - 800 * k) * 10 ** ((-6 - 5 * (k - 1)) / 20)
    return out


def env_db(x, win=0.02):
    k = max(1, int(win * SR))
    p = np.convolve(x.astype(np.float64) ** 2, np.ones(k) / k, "same")
    return 10 * np.log10(p + 1e-10)


def speech_level(x):
    return float(np.percentile(env_db(x)[::240], 90))


def stft(seg, fn, N=2048, hop=512):
    """Time-varying filter: fn(t, f) gives the gain at time t (s from the segment start)."""
    x = np.pad(seg.astype(np.float64), (N, N * 2))
    win = np.hanning(N + 1)[:-1]
    f = np.fft.rfftfreq(N, 1 / SR)
    out = np.zeros(len(x)); ws = np.zeros(len(x))
    for s in range(0, len(x) - N, hop):
        X = np.fft.rfft(x[s:s + N] * win)
        out[s:s + N] += np.fft.irfft(X * fn((s + N / 2 - N) / SR, f), N) * win
        ws[s:s + N] += win ** 2
    return (out / np.maximum(ws, 1e-3))[N:N + len(seg)]


def splice(dry, i, j, new, xin=0.03, xout=0.03):
    """Put new (len j-i) over dry[i:j] with short crossfades, so no click at either edge."""
    g = np.ones(j - i)
    a, b = min(int(xin * SR), (j - i) // 2), min(int(xout * SR), (j - i) // 2)
    if i > 0 and a:
        g[:a] = np.linspace(0, 1, a)
    if j < len(dry) and b:
        g[-b:] = np.linspace(1, 0, b)
    dry[i:j] = dry[i:j] * (1 - g) + new * g


# ---- the effects on the dry voice (each returns the same length) ----

def fx_radio(seg):
    rad = band(seg, 380, 3300)
    rad = rad / (np.abs(rad).max() + 1e-9)
    rad = np.tanh(rad * 2.2) / np.tanh(2.2)                   # a little drive, like a small speaker
    sl = int(0.035 * SR); rad[sl:] += rad[:-sl] * 10 ** (-14 / 20)
    rad = band(rad, 380, 3300)
    return rad * rms(seg) / rms(rad) * 10 ** (1 / 20)         # level matched, +1 dB


def fx_phone(seg):
    tel = lambda f: np.clip((f - 260) / 90, 0, 1) * np.clip((3700 - f) / 400, 0, 1)
    y = fftgain(seg, lambda f: tel(f) * 10 ** (peq(f, 1800, 3, 0.7) / 20))
    y = y / (np.abs(y).max() + 1e-9)
    y = np.tanh(y * 1.8) / np.tanh(1.8)
    y = fftgain(y, tel)
    return y * rms(seg) / rms(y) * 10 ** (1.5 / 20)           # a narrow band sounds quieter: +1.5 dB


def fx_megaphone(seg):
    y = fftgain(seg, lambda f: np.clip((f - 450) / 150, 0, 1) * np.clip((4400 - f) / 500, 0, 1) * 10 ** (peq(f, 1500, 7, 0.6) / 20))
    y = y / (np.abs(y).max() + 1e-9)
    y = np.tanh(y * 3.2) / np.tanh(3.2)
    d = int(0.0012 * SR); y[d:] += 0.35 * y[:-d]              # the horn's short resonance
    y = band(y, 500, 4500)
    return y * rms(seg) / rms(y)


def fx_muffle(seg):
    T = len(seg) / SR

    def gain(t, f):
        u = min(max(t / T, 0.0), 1.0)
        fc = 450 * (18000 / 450) ** (u ** 2)                  # held low, then opens fast to full by E
        return 10 ** (6 * (1 - u) ** 1.5 / 20) / np.sqrt(1 + (f / fc) ** 4)
    return stft(seg, gain)


def fx_close(seg):
    y = fftgain(seg, lambda f: 10 ** ((3 / (1 + (np.maximum(f, 1) / 160) ** 2) + peq(f, 3200, 2, 1.0)) / 20))
    e = env_db(y, 0.015)
    thr = 20 * np.log10(rms(seg)) - 4
    gdb = -np.maximum(e - thr, 0) * 0.5                       # 2:1 over the threshold
    gdb = np.convolve(gdb, np.ones(int(0.03 * SR)) / int(0.03 * SR), "same")
    y = y * 10 ** (gdb / 20)
    return y * rms(seg) / rms(y) * 10 ** (1.5 / 20)           # closer, so a little louder


def fx_press(seg):
    """Pressure Word (owner, 2026-12-29: "And pressure words"): the word leans in: 3 dB up, fuller under 200 Hz, clearer at 3 kHz, no echo"""
    y = fftgain(seg, lambda f: 10 ** ((peq(f, 150, 3.0, 1.0) + peq(f, 3000, 2.5, 1.2)) / 20))
    return y * rms(seg) / rms(y) * 10 ** (3 / 20)


def fx_thought_dry(seg):
    y = band(seg, 150, 6500)
    return y * rms(seg) / rms(y) * 10 ** (-1 / 20)


def fx_tapestop(x, i, j):
    T = (j - i) / SR; t = np.arange(j - i) / SR
    p = t - t * t / (2 * T)                                   # the tape slows from full speed to a stop at E
    y = np.interp(i + p * SR, np.arange(len(x)), x.astype(np.float64))
    y = stft(y, lambda tc, f: 1 / np.sqrt(1 + (f / (250 + 11000 * min(max(1 - tc / T, 0.0), 1.0))) ** 4))
    return y * np.clip((1 - t / T) / 0.3, 0, 1) ** 1.2        # fades out over its last 30 %


# ---- layers added under the voice (not ducked) ----

def layer_double(x, i, j):
    k = min(len(x), j + int(0.06 * SR))
    t = np.arange(k - i) / SR
    out = np.zeros(k - i)
    for d0, dep, rate, ph, g in ((0.021, 0.0012, 0.8, 0.0, -8), (0.033, 0.0015, 0.55, 1.3, -11)):
        d = d0 + dep * np.sin(2 * np.pi * rate * t + ph)
        out += np.interp((i / SR + t - d) * SR, np.arange(len(x)), x.astype(np.float64), left=0, right=0) * 10 ** (g / 20)
    out = band(out, 220, 9000)
    a, b = int(0.06 * SR), int(0.08 * SR)
    out[:a] *= np.linspace(0, 1, a); out[-b:] *= np.linspace(1, 0, b)
    return out


def layer_thought(x, i, j):
    seg = band(x[i:j].astype(np.float64), 200, 6000)
    room = conv(seg, plate(0.55, 0.012, 3))[:len(seg) + int(0.8 * SR)]
    room *= rms(x[i:j]) / rms(room[:len(seg)]) * 10 ** (-11 / 20)
    f = int(0.2 * SR); room[-f:] *= np.linspace(1, 0, f)
    return room


def silent_before(x, i, lvl, step=0.01, most=1.0):
    """How long the take is silent just before sample i (s)."""
    t, k = 0.0, int(step * SR)
    while t < most and i - int((t + step) * SR) > 0 and 20 * np.log10(rms(x[i - int((t + step) * SR):i - int(t * SR)])) < lvl - PAUSE_DB:
        t += step
    return t


def layer_stutter(x, i, j, lvl, n=2):
    """The word's first syllable n times in the pause before it, building up (-6, -3 dB). The pieces shrink to fit the
    pause (each 50-120 ms); with under 0.17 s of pause there is no room and it returns None."""
    p = silent_before(x, i + int(0.01 * SR), lvl)
    g = int(0.02 * SR)
    c = int(np.clip(min(0.4 * (j - i) / SR, (p - 0.03) / n - 0.02), 0.05, 0.12) * SR)
    total = n * (c + g)
    if p < n * 0.07 + 0.03 or i - total < 0:
        return None, 0
    chunk = x[i:i + c].astype(np.float64).copy()
    chunk[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    chunk[-int(0.015 * SR):] *= np.linspace(1, 0, int(0.015 * SR))
    out = np.zeros(total)
    for k in range(n):
        out[k * (c + g):k * (c + g) + c] += chunk * 10 ** ((-3 * (n - k)) / 20)
    return out, i - total


def parse_span(s):
    span, _, kind = s.partition(":")
    a, b = (float(v) for v in span.split("-"))
    return a, b, kind


def apply(x, items, wet_db=-13.0, rt=1.3, duck=9.0, swell=-12.0, bpm=BPM, say=print):
    """items: [{"fx": name, "start": s, "end": s}]. Returns the processed voice and a level check per item."""
    ir = plate(rt); hall = plate(2.4, 0.035, 11)
    wet = np.zeros(len(x) + len(hall) + 3 * SR, np.float64)
    pre = np.zeros(len(x) + 2 * SR, np.float64)              # swells, stutters, doubles, rooms: not ducked
    dry = x.astype(np.float64).copy()
    lvl = speech_level(x)
    done = []
    for it in sorted(items, key=lambda d: float(d["start"])):
        fx, a, b = it["fx"], float(it["start"]), float(it["end"])
        if fx not in FX:
            say(f"skip {fx}: unknown effect (one of {', '.join(FX)})"); continue
        cap = FX[fx][2]
        if cap and b - a > cap + 1e-6:
            say(f"{FX[fx][0]} {a:.2f}-{b:.2f} s is {b - a:.1f} s: cut to {cap} s (the cap keeps every word clear)")
            b = a + cap
        if fx == "tapestop" and b - a < 0.3:
            b = a + 0.3
        i, j = max(0, int(a * SR)), min(len(x), int(b * SR))
        if j - i < int(0.05 * SR):
            say(f"skip {fx} {a:.2f}-{b:.2f} s: too short"); continue
        if fx in THROWS:
            seg = x[i:j].astype(np.float64).copy()
            fi, fo = int(0.01 * SR), int(0.03 * SR)
            seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
            seg = band(seg)
            ref = rms(x[i:j])
            if fx == "stutter":
                lay, k0 = layer_stutter(x, i, j, lvl)
                if lay is None:
                    say(f"skip Stutter {a:.2f}-{b:.2f} s: no pause before the word (needs 0.17 s or more)"); continue
                pre[k0:k0 + len(lay)] += lay
            elif fx == "beat":
                e = beat_taps(seg, bpm) * (ref / rms(seg)) * 10 ** ((wet_db + 4) / 20)
                wet[i:i + len(e)] += e[:len(wet) - i]
            else:
                tail = conv(seg, hall if fx == "hall" else ir)
                tail *= (ref / rms(tail[:len(seg) + int(0.3 * SR)])) * 10 ** (wet_db / 20)
                if fx == "echo":
                    e = echo_taps(seg) * (ref / rms(seg)) * 10 ** ((wet_db + 4) / 20)
                    if len(e) > len(tail):
                        tail = np.pad(tail, (0, len(e) - len(tail)))
                    tail[:len(e)] += e
                wet[i:i + len(tail)] += tail[:len(wet) - i]
                if fx == "reverse":                           # reverse(plate(reverse(word))): rises into the onset
                    c = conv(seg[::-1], ir)[::-1]
                    lead = min(len(ir) - 1, int(0.7 * SR), i)
                    sw = c[len(ir) - 1 - lead:len(ir) - 1 + int(0.03 * SR)].copy()
                    sw *= np.linspace(0, 1, len(sw)) ** 1.5   # a smooth rise, no click at its start
                    sw[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
                    q = sw[max(0, lead - int(0.25 * SR)):lead]
                    sw *= ref / rms(q) * 10 ** (swell / 20)
                    pre[i - lead:i - lead + len(sw)] += sw[:len(pre) - (i - lead)]
        elif fx == "radio":                                   # small speaker, then the voice opens to full at E
            xf = int(0.06 * SR); k = min(len(x), j + xf)
            splice(dry, i, k, fx_radio(dry[i:k]), 0.06 if i > 0 else 0, 0.06)
        elif fx == "tapestop":
            lost = x[i + (j - i) // 2:j]
            if 20 * np.log10(rms(lost)) > lvl - 18:
                say(f"note Tape Stop {a:.2f}-{b:.2f} s: speech in its last half is dropped; start it later or end it sooner")
            splice(dry, i, j, fx_tapestop(x, i, j), 0.008, 0.02)
        elif fx in ("phone", "megaphone", "muffle", "close", "thought", "press"):
            f = {"phone": fx_phone, "megaphone": fx_megaphone, "muffle": fx_muffle, "close": fx_close, "thought": fx_thought_dry, "press": fx_press}[fx]
            splice(dry, i, j, f(dry[i:j]), 0.04, 0.03 if fx == "muffle" else 0.05)
            if fx == "thought":
                r = layer_thought(x, i, j); pre[i:i + len(r)] += r[:len(pre) - i]
        elif fx == "double":
            d = layer_double(x, i, j); pre[i:i + len(d)] += d[:len(pre) - i]
        done.append((fx, a, b, it))
    wet = wet[:len(x)]
    hop = int(0.005 * SR)                                     # duck the tails under the dry voice (5 ms frames)
    d = env_db(x)[::hop]
    k = np.clip((d + 42) / 18, 0, 1)                          # 0 in silence (-42 dBFS), 1 on full speech (-24 dBFS)
    hold = 24                                                 # hold 120 ms after each word, then release over 60 ms
    kp = np.pad(k, (hold - 1, 0))
    k = np.lib.stride_tricks.sliding_window_view(kp, hold).max(1)
    k = np.convolve(k, np.ones(12) / 12, "same")
    k = np.interp(np.arange(len(x)) / hop, np.arange(len(k)), k)
    wet *= 10 ** (-duck * k / 20)
    y = dry + wet + pre[:len(x)]
    peak = np.abs(y).max()
    if peak > 0.97:
        y *= 0.97 / peak
    report = []
    for fx, a, b, it in done:
        i, j = int(a * SR), int(b * SR)
        dl = 20 * np.log10(rms(y[i:j]) / rms(x[i:j]))
        ok = abs(dl) <= (3.6 if fx == "press" else 2.0) or fx in ("tapestop", "stutter")
        report.append({**{k2: v for k2, v in it.items() if k2 not in ("fx", "start", "end")}, "fx": fx, "start": round(a, 3),
                       "end": round(b, 3), "level_db": round(dl, 1), "ok": bool(ok)})
        say(f"{FX[fx][0]:14s} {a:6.2f}-{b:6.2f} s  level {dl:+.1f} dB{'' if ok else '  CHECK: more than 2 dB off the dry voice'}")
    return y, report


def write(y, src, out):
    out = Path(out)
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    if out.suffix.lower() == ".wav":
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", str(out)]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
               "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "pcm_s16le", str(out)]
    subprocess.run(cmd, input=pcm, check=True)


# ---- the scene planner: which effect goes on which scene ----

CTA_WORDS = ("dm", "whatsapp", "comment", "follow", "link", "call", "visit", "message", "likho", "save", "share")
SLAMS = ("behind", "bignum", "colorpop", "radio", "pro-stack", "escape", "silhouette")
# 2026-12-19 (pre-workout label reel): small words a hook's echo never lands on (Punjabi, Hindi, English helpers);
# negative verdicts that make chips or pills a myth or a "no"; warnings said like an announcement
FUNCTION_WORDS = {"te", "ate", "de", "da", "di", "nu", "ne", "ki", "ke", "ka", "vich", "ch", "hai", "han", "si", "ho",
                  "karan", "karo", "karna", "kar", "lagge", "laggi", "keeta", "keete", "gaye", "gayi", "eh", "oh", "is",
                  "us", "jo", "ja", "ya", "par", "and", "the", "a", "an", "to", "of", "in", "is", "are", "for", "buy"}
NO_WORDS = ("nahi", "nahin", "na", "no", "not", "galat", "myth", "wrong")
WARN_WORDS = ("alert", "savdhan", "saavdhan", "dhyan", "warning", "khatra", "careful", "bacho", "bach")


def norm(w):
    return re.sub(r"[^a-z0-9]", "", str(w).lower())


def load_words(e, explicit=None):
    base = e["_path"].parent
    src = Path(e.get("_src") or base / e["source"])
    cands = [explicit] if explicit else []
    if str(e.get("words", "")).endswith(".json"):
        cands.append(base / e["words"])
    cands += [src.with_suffix(".words.json"), src.with_name(src.stem.split("_")[0] + ".words.json"), base / "captions.words.json"]
    for c in cands:
        if c and Path(c).exists():
            w = json.loads(Path(c).read_text())
            w = w["words"] if isinstance(w, dict) else w
            return [{"word": str(v.get("word", v.get("text", ""))), "start": float(v["start"]), "end": float(v["end"])} for v in w], Path(c)
    sys.exit("no word timings: give --words FILE (the take's .words.json)")


def clean_source(e):
    """The cleaned voice before any effect: body_B.mp4 or body_C.mov -> body.mp4 when it exists."""
    src = Path(e.get("_src") or e["_path"].parent / e["source"])
    m = re.match(r"(.+)_[A-Z]$", src.stem)
    if m:
        for ext in (src.suffix, ".mp4", ".mov"):
            c = src.with_name(m.group(1) + ext)
            if c.exists():
                return c
    return src


def qs(template):
    from urllib.parse import parse_qs, urlsplit
    u = urlsplit(template)
    return Path(u.path).name, {k: v[-1] for k, v in parse_qs(u.query).items()}


def propose(e, words=None, x=None, gap=2.0, most=None, say=lambda *a: None):
    """Pick one voice effect per scene: moments at least `gap` s apart (start to start) with 1 s of dry voice between,
    about one every 6 s in all, each character effect once, plain throws at most 3.
    Returns [{"fx", "start", "end", "scene", "words", "why"}] in time order."""
    if words is None:
        words, _ = load_words(e)
    if x is None:
        x = load(clean_source(e))
    D = len(x) / SR
    lvl = speech_level(x)
    hop = 240
    env = env_db(x)[::hop]

    def quiet(a, b):                                        # is the take silent from a to b (s)?
        i, j = int(max(0, a) * SR / hop), int(min(D, b) * SR / hop)
        return j <= i or float(env[i:j].max()) < lvl - PAUSE_DB

    def pause_before(w):
        t = w["start"]
        while t > 0 and quiet(t - 0.02, t):
            t -= 0.02
        return w["start"] - t

    def pause_after(w):
        t = w["end"]
        while t < D and quiet(t, t + 0.02):
            t += 0.02
        return t - w["end"]

    def inside(a, b):
        return [w for w in words if w["end"] > a + 0.05 and w["start"] < b - 0.05]

    def find(text, a, b, last=True):
        toks = [norm(t) for t in re.split(r"[\s|,;:/–-]+", text) if len(norm(t)) > 1]
        best = None
        for w in inside(a - 1.0, b + 1.0):
            for t in toks:
                r = difflib.SequenceMatcher(None, norm(w["word"]), t).ratio()
                if r >= 0.75 and (best is None or r > best[0] + 0.05 or (last and abs(r - best[0]) <= 0.05)):
                    best = (r, w)
        return best[1] if best else None

    def line(w, longest=3.0):
        """The spoken line around word w: words joined until a pause of 0.25 s or a full stop."""
        k = words.index(w); s = k
        while s > 0 and words[s].get("start") - words[s - 1]["end"] < 0.25 and not re.search(r"[.?!,]$", words[s - 1]["word"]):
            s -= 1
        t = k
        while t < len(words) - 1 and words[t + 1]["start"] - words[t]["end"] < 0.25 and not re.search(r"[.?!,]$", words[t]["word"]):
            t += 1
        return words[s:t + 1]

    def same(w, t):                                         # a short word must match exactly
        n = norm(w["word"])
        return n == t if len(t) <= 3 else difflib.SequenceMatcher(None, n, t).ratio() >= 0.75

    def match(text, a, b, cover=0.5, extend=True):
        """The spoken words that say this text (from 0.3 s before the scene to 1 s after it):
        from the first matching word to the last, then to the line's end. Half the text's words must be said."""
        toks = [norm(t) for t in re.split(r"[\s|,;:/–-]+", text) if len(norm(t)) > 1]
        hit = [w for w in inside(a - 0.3, b + 1.0) if any(same(w, t) for t in toks)]
        if not toks or sum(any(same(w, t) for w in hit) for t in toks) < cover * len(toks):
            return []
        got, last = set(), hit[0]                            # stop once every word of the text has been said
        for w in hit:
            new = {t for t in toks if same(w, t)} - got
            if new:
                got |= new; last = w
            if len(got) == len(set(toks)):
                break
        k0, k1 = words.index(hit[0]), words.index(last)
        while extend and k1 < len(words) - 1 and words[k1 + 1]["start"] - words[k1]["end"] < 0.25 and not re.search(r"[.?!,]$", words[k1]["word"]):
            k1 += 1
        return words[k0:k1 + 1]

    def said(ws):
        return " ".join(w["word"] for w in ws)

    keys = [norm(k) for k in (e.get("captions") or {}).get("keywords", [])]
    room = D - words[-1]["end"]                             # a hall tail needs about 1 s after the last word
    end_fx = "hall" if room >= 1.0 else "throw"
    if end_fx == "throw":
        say(f"the take ends {room:.2f} s after the last word: a Reverb Throw there, not a Hall Throw "
            "(leave 1 s more on the last take for the hall)")
    cand = []                                               # (priority, [items], scene, why)

    def add(pri, items, scene, why):
        items = [it for it in items if it]
        if items:
            cand.append((pri, items, scene, why))

    def item(fx, a, b, ws):
        return {"fx": fx, "start": round(a, 3), "end": round(b, 3), "words": said(ws)}

    # what is on screen: effects, overlays, b-roll, moves (start, end, kind, text, params)
    scenes = []
    for f in e.get("effects", []):
        scenes.append((float(f.get("start", 0)), float(f.get("end", f.get("start", 0))), f.get("effect", ""), f))
    for o in e.get("overlays", []):
        name, p = qs(o.get("template", ""))
        s = float(o.get("start", 0))
        dur = float(o.get("dur", p.get("out", 2.5)) or 2.5)
        scenes.append((s, float(o.get("end", s + dur)), name.replace(".html", "") + ":" + p.get("scene", ""), {**o, **p}))
    for b in e.get("broll", []):
        if b.get("transition") == "focus":
            scenes.append((float(b["start"]), float(b["end"]), "focus", b))
    for m in e.get("moves", []):
        if m.get("move") in ("glitch", "whip"):
            scenes.append((float(m["at"]), float(m["at"]), m["move"], m))
        elif m.get("move") == "aside":
            scenes.append((float(m["start"]), float(m["end"]), "aside", m))
    scenes.sort(key=lambda s: s[0])

    hook_done = False
    for s, en, kind, p in scenes:
        if not hook_done and s < 3.5 and (kind in SLAMS or kind.startswith("hook-slam") or kind.endswith(":slam")):
            hook_done = True
            lines = str(p.get("lines", p.get("text", p.get("word", "")))).split("|")
            key = lines[min(len(lines), int(p.get("key", len(lines)))) - 1] if lines and lines[0] else ""
            if kind == "radio":                             # fx.py Radio Hook: the voice goes with the picture
                add(100, [item("radio", s, en, inside(s, en))], "hook: Radio Hook", "the voice goes small with the picture")
                continue
            w = find(key, s, max(en, 3.5)) or next((v for v in inside(0, 3.5) if norm(v["word"]) in keys), None)
            if not w:                                       # the hook's words come later (a question the reel answers):
                first_line = [v for v in line(words[0], 3.0) if v["start"] < 3.5]   # the last content word of the
                content = [v for v in first_line if norm(v["word"]) not in FUNCTION_WORDS and len(norm(v["word"])) >= 3
                           and 0.8 <= v["start"] - words[0]["start"] <= 3.0]       # first spoken line (2026-12-19)
                w = content[-1] if content else None
            if w:
                first = words[0]
                its = [item("echo", w["start"], w["end"] + 0.08, [w])]
                if 0.8 <= w["start"] - first["start"] <= 3.0:
                    its.insert(0, item("radio", first["start"], w["start"], inside(first["start"], w["start"])))
                add(100, its, f"hook: {kind} {p.get('lines', key)}",
                    "the set-up line through a small speaker, the voice opens to full on the hook word, an echo on it")
            continue
        if kind in SLAMS or kind.startswith("hook-slam"):
            lines = str(p.get("lines", p.get("text", ""))).split("|")
            key = lines[min(len(lines), int(p.get("key", len(lines)))) - 1] if lines and lines[0] else ""
            w = find(key, s, en)
            if w:
                add(80, [item("reverse", w["start"], w["end"] + 0.06, [w])], f"slam: {kind} {p.get('lines', key)}",
                    "the word's own reverb rises into it, then a tail")
        elif kind in ("pro-kit:counter", "bignum") or "counter" in kind:
            w = next((v for v in inside(s - 0.5, en + 2.5) if re.search(r"\d", v["word"])), None)
            if w:
                k = words.index(w)
                ws = [w] + ([words[k + 1]] if k + 1 < len(words) and words[k + 1]["start"] - w["end"] < 0.1
                            and len(norm(words[k + 1]["word"])) <= 5 else [])
                add(70, [item("throw", ws[0]["start"], ws[-1]["end"] + 0.06, ws)], f"number: {kind}",
                    "a plate tail on the number and its unit")
        elif kind.endswith(":chat") or kind.endswith(":notify") or kind.endswith(":phone"):
            rows = [r.split("|", 1)[-1] for r in str(p.get("rows", "")).split(";") if r]
            ws = match(rows[0], s, en) if rows else []
            if ws and ws[-1]["end"] - ws[0]["start"] <= 3.0:
                cta = [v for v in words[words.index(ws[-1]) + 1:] if v["start"] < ws[-1]["end"] + 4.5]
                its = [item("phone", ws[0]["start"], ws[-1]["end"] + 0.04, ws)]
                if cta and any(norm(v["word"]) in CTA_WORDS for v in cta) and cta[-1] is words[-1]:
                    its.append(item(end_fx, cta[-1]["start"], cta[-1]["end"] + 0.08, [cta[-1]]))
                add(85 if len(its) > 1 else 60, its, f"chat: {rows[0]}",
                    "the DM line sounds like a message, the CTA after it is dry and close" +
                    (f", a {'hall' if end_fx == 'hall' else 'plate'} tail on its last word" if len(its) > 1 else ""))
        elif kind.endswith(":question"):
            ws = match(p.get("q", ""), s, en)
            if ws and ws[-1]["end"] - ws[0]["start"] <= 4.5:
                add(50, [item("close", ws[0]["start"], ws[-1]["end"] + 0.05, ws)], "question to the viewer",
                    "closer and warmer, as if said to one person")
        elif kind in ("pro-headline",) or kind.endswith(":headline") or kind == "aside":
            ws = inside(s, en)
            if ws:
                add(55, [item("double", ws[0]["start"], min(ws[-1]["end"], ws[0]["start"] + 2.6), ws)],
                    f"headline: {p.get('text') or ' / '.join(str(v.get('text', '')) for v in p.get('words', [])) or kind}",
                    "a second and a third voice just behind: bigger, still clear")
        elif kind in ("pro-bgsplit",) or kind.endswith(":split"):
            ws = inside(s, en)
            ws = line(ws[len(ws) // 2]) if ws else []
            if ws and ws[-1]["end"] - ws[0]["start"] <= 3.0:
                add(45, [item("thought", ws[0]["start"], ws[-1]["end"] + 0.05, ws)], f"split: {p.get('labels', '')}",
                    "the craving as an inner thought: a small room, a little softer")
        elif (kind.endswith(":chips") or kind.endswith(":stack")) and ("cross:" in str(p.get("items", "")) or "x" in
                str(p.get("mark", "")).split(",") or any(norm(t) in NO_WORDS for t in re.split(r"[\s,–-]+", str(p.get("items", "")))))\
                or kind.endswith(":flip") or "myth" in kind:
            ws = inside(s - 0.3, en + 0.5)                  # + the card's 0.4 s fade-out: the verdict word often
            ends = [v for v in ws if re.search(r"[.?!]$", v["word"])] or ws[-1:]   # lands as it leaves (2026-12-19)
            w = ends[0] if ends else None
            if w and pause_after(w) >= 0.15:
                a = max(w["start"], w["end"] - 0.18)
                k = words.index(w)                          # never into the next word (a soft first sound reads as
                nxt = words[k + 1]["start"] - 0.03 if k + 1 < len(words) else D     # silence; 2026-12-19)
                nxt = min([nxt] + [float(c) - 0.03 for c in e.get("cuts", []) if float(c) > w["end"] - 0.01])  # nor over a join
                add(45, [item("tapestop", a, min(nxt, a + min(0.6, max(0.3, 0.18 + pause_after(w) - 0.03))), [w])],
                    f"verdict: {kind}", "the wrong habit stops dead before the fact")
        elif kind in ("glitch", "pro-xray"):
            w = next((v for v in words if v["start"] >= s - 0.05 and len(norm(v["word"])) >= 3), None)
            if w and pause_before(w) >= 0.17:
                add(40, [item("stutter", w["start"], w["end"], [w])], f"cut: {kind}", "the first syllable twice in the pause")
        elif kind == "whip":
            w = next((v for v in reversed(words) if v["end"] <= s + 0.05), None)
            if w and pause_after(w) >= 0.2:
                add(35, [item("beat", w["start"], w["end"] + 0.05, [w])], "whip", "echoes on the beat into the whip")
        elif kind == "focus":
            ws = inside(s, s + 1.2)
            if ws:
                add(35, [item("muffle", max(s, ws[0]["start"] - 0.05), min(s + 1.2, ws[-1]["end"]), ws)], "Focus Pull",
                    "the voice comes into focus with the picture")
        elif kind.endswith(":neon") or kind == "pro-neon":
            ws = match(p.get("text", ""), s, en + 0.5, cover=0.67, extend=False)
            if ws and ws[-1]["end"] - ws[0]["start"] <= 1.6:
                add(45, [item("megaphone", ws[0]["start"], ws[-1]["end"] + 0.04, ws)], f"sign: {p.get('text', '')}",
                    "said like an announcement")
        elif kind in ("pro-circle",) or kind.endswith(":tags") or kind.endswith(":chips") or kind == "glass-ui:stack":
            label = str(p.get("items", p.get("tags", "")))
            ws = inside(s, en + 0.5)
            w = find(re.sub(r"\b[a-z-]+:", "", label), s, en + 0.5) or next((v for v in ws if norm(v["word"]) in keys), None) \
                or (max(ws, key=lambda v: len(norm(v["word"]))) if ws else None)
            if w:
                add(30, [item("throw", w["start"], w["end"] + 0.06, [w])], f"tags: {re.sub(r'[a-z-]+:', '', label)[:40]}",
                    "a plate tail on the key word")
    # a warning ("zaroor alert ho jao"): said like an announcement (2026-12-19)
    for w in words:
        if norm(w["word"]) in WARN_WORDS:
            ws = [v for v in line(w) if v["start"] >= w["start"] - 0.45 and v["end"] <= w["end"] + 0.6]
            if ws and ws[-1]["end"] - ws[0]["start"] <= 1.6:
                add(50, [item("megaphone", ws[0]["start"], ws[-1]["end"] + 0.04, ws)], f"warning: {said(ws)}",
                    "a warning said like an announcement")
            break
    # the CTA: a hall tail on the last word, a close voice on the line (when no chat line took it)
    last = words[-1]
    cta = line(last, 4.5)
    if not any(norm(v["word"]) in CTA_WORDS for v in cta):  # the ask word before a comma ("comment ... dasso, tusi
        ask = [v for v in words if norm(v["word"]) in CTA_WORDS and v["start"] >= last["end"] - 4.5]   # kaju ...?")
        if ask:
            k = words.index(ask[0])
            cta = words[k:]
    if any(norm(v["word"]) in CTA_WORDS for v in cta) and not any(c[2].startswith("chat") and len(c[1]) > 1 for c in cand):
        add(90, [item("close", cta[0]["start"], min(cta[-1]["end"], cta[0]["start"] + 4.5), cta),
                 item(end_fx, last["start"], last["end"] + 0.08, [last])], "CTA",
            f"closer on the ask, a {'hall' if end_fx == 'hall' else 'plate'} tail on the last word")
    # greedy by priority: no two moments within `gap` s (start to start) or 1 s (end to start); each kind once
    most = most or max(3, int(D / 6))
    chosen = []
    for pri, items, scene, why in sorted(cand, key=lambda c: -c[0]):
        a, b = items[0]["start"], items[-1]["end"]
        if len(chosen) >= most:
            break
        if any(abs(a - c[1][0]["start"]) < gap or (a < c[1][-1]["end"] + 1.0 and c[1][0]["start"] < b + 1.0) for c in chosen):
            say(f"left out {scene} at {a:.1f} s: too close to another moment"); continue
        used = [it["fx"] for c in chosen for it in c[1]]
        if any(it["fx"] in ONCE and it["fx"] in used for it in items) or \
                (items[0]["fx"] == "throw" and used.count("throw") >= 3 and scene != "CTA"):
            say(f"left out {scene} at {a:.1f} s: that effect is already in the reel"); continue
        chosen.append((pri, items, scene, why))
    out = []
    for pri, items, scene, why in sorted(chosen, key=lambda c: c[1][0]["start"]):
        scene = re.sub(r"\b[a-z0-9-]+\.?(?:html)?:(\w+)", lambda m: m.group(1).title(), scene)      # pro-kit:counter -> Counter
        scene = re.sub(r"\bpro-(\w+)", lambda m: m.group(1).title(), scene).replace("|", " / ")  # pro-stack -> Stack
        for it in items:
            out.append({**it, "name": FX[it["fx"]][0], "scene": scene, "why": why})
    return out


def table(fx):
    rows = ["| Time | Scene | Effect | Words | Why |", "|---|---|---|---|---|"]
    for it in fx:
        rows.append(f"| {it['start']:.2f}-{it['end']:.2f} s | {it['scene']} | {it['name']} | {it['words']} | {it['why']} |")
    return "\n".join(rows)


def plan_main(argv):
    ap = argparse.ArgumentParser(prog="voicefx.py plan", description="Scene -> voice effect map from edit.json")
    ap.add_argument("edit"); ap.add_argument("--words"); ap.add_argument("--out")
    ap.add_argument("--gap", type=float, default=2.0, help="seconds between moments, start to start (default 2)")
    ap.add_argument("--most", type=int, help="moments in all (default: one every 6 s)")
    o = ap.parse_args(argv)
    p = Path(o.edit).resolve()
    e = json.loads(p.read_text()); e["_path"] = p; e["_src"] = p.parent / e["source"]
    words, wpath = load_words(e, Path(o.words) if o.words else None)
    src = clean_source(e)
    fx = propose(e, words, load(src), o.gap, o.most, say=print)
    out = Path(o.out) if o.out else p.with_name("voicefx.json")
    stem = src.stem
    out.write_text(json.dumps({"source": src.name, "words": wpath.name, "fx": fx,
                               "command": f"python3 voicefx.py {src.name} {stem}_C.mov --fx {out.name}"}, indent=1, ensure_ascii=False))
    print(table(fx))
    print(f"\n{len({(i['scene']) for i in fx})} moments, {len(fx)} effects; wrote {out}")
    print(f"apply: python3 voicefx.py {src} {src.with_name(stem + '_C.mov')} --fx {out}")


# ---- samples: every effect on the owner's own voice, dry then with it ----

def pick_samples(words, x):
    """One place per effect on this take, each on different words: phrases of the right length for the line effects,
    the words with the longest pause after them for the throws and Tape Stop, before them for Stutter and Muffle Open."""
    D = len(x) / SR; lvl = speech_level(x)

    def silent(t, step):
        n = 0.0
        while 0 < t + n + step < D and 20 * np.log10(rms(x[int(min(t + n, t + n + step) * SR):int(max(t + n, t + n + step) * SR)])) < lvl - PAUSE_DB:
            n += step
        return abs(n)

    lines, cur = [], [words[0]]
    for w in words[1:]:
        if w["start"] - cur[-1]["end"] >= 0.2 or re.search(r"[.?!,]$", cur[-1]["word"]):
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    used = []

    def free(a, b):
        return all(b < u0 - 0.4 or a > u1 + 0.4 for u0, u1 in used)

    def phrase(lo, hi, frac, question=False):
        c = []
        for ln in lines:
            ws = []
            for w in ln:
                if w["end"] - ln[0]["start"] > hi:
                    break
                ws.append(w)
            if ws and ln[0]["start"] > 3.5 and ws[-1]["end"] - ws[0]["start"] >= lo and free(ws[0]["start"], ws[-1]["end"]):
                c.append(ws)
        if question:
            c = [ws for ws in c if ws[-1]["word"].endswith("?")] or c
        if not c:
            return None
        ws = c[int(frac * (len(c) - 1))]
        used.append((ws[0]["start"], ws[-1]["end"]))
        return ws[0]["start"], ws[-1]["end"] + 0.04

    def word(side):
        c = [w for w in words if len(norm(w["word"])) >= 4 and w["end"] - w["start"] >= 0.2 and w["start"] > 3.5 and w is not words[-1]
             and free(w["start"], w["end"])]
        if not c:
            return None
        w = max(c, key=lambda w: silent(w["end"], 0.01) if side == "after" else silent(w["start"], -0.01))
        used.append((w["start"], w["end"]))
        return w

    picks = {}
    k = next((i for i, w in enumerate(words) if w["start"] - words[0]["start"] >= 1.6), 3)
    picks["radio"] = (words[0]["start"], words[k]["start"]); used.append(picks["radio"])
    w = word("after")
    if w:                                                   # the longest pause after a word: Tape Stop needs it most
        a = max(w["start"], w["end"] - 0.18); picks["tapestop"] = (a, a + min(0.6, max(0.3, 0.18 + silent(w["end"], 0.01) - 0.03)))
    if D - words[-1]["end"] >= 1.0:                         # the hall on the last word when its tail fits
        picks["hall"] = (words[-1]["start"], words[-1]["end"] + 0.08); used.append(picks["hall"])
    for fx in ("hall", "echo", "throw", "reverse", "beat"):
        if fx in picks:
            continue
        w = word("after")
        if w:
            picks[fx] = (w["start"], w["end"] + 0.06)
    w = word("before")
    if w:
        picks["stutter"] = (w["start"], w["end"])
    w = word("before")
    if w:
        picks["muffle"] = (max(0, w["start"] - 0.05), min(D, w["start"] + 1.3))
    for fx, lo, hi, frac in (("phone", 1.2, 2.8, 0.5), ("megaphone", 0.6, 1.5, 0.2), ("double", 1.2, 2.4, 0.8),
                             ("close", 1.5, 3.2, 0.3), ("thought", 1.0, 2.6, 0.6)):
        r = phrase(lo, hi, frac, question=fx == "thought")
        if r:
            picks[fx] = r
    return picks


def slate(path, title, sub, state, n, total, font):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 720, 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 24, W - 24, H - 24), 28, fill=(255, 255, 255, 236))
    F = lambda s: ImageFont.truetype(font, s)
    d.text((56, 48), f"{n}/{total}", font=F(26), fill=(120, 120, 128))
    d.text((56, 84), title, font=F(54), fill=(17, 17, 20))
    d.text((56, 156), sub, font=F(24), fill=(80, 80, 88))
    col = (211, 2, 4) if state == "with" else (90, 90, 98)
    lab = "WITH THE EFFECT" if state == "with" else "DRY (CLEAN VOICE)"
    tw = d.textlength(lab, font=F(28))
    d.rounded_rectangle((56, 204, 56 + tw + 36, 252), 24, fill=col)
    d.text((74, 211), lab, font=F(28), fill=(255, 255, 255))
    im.save(path)


def samples_main(argv):
    ap = argparse.ArgumentParser(prog="voicefx.py samples", description="Every effect on the take: dry, then with it")
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--words", required=True)
    ap.add_argument("--only", help="comma list of effects"); ap.add_argument("--fx", help="voicefx.json: use the plan's places first")
    ap.add_argument("--work", default=None)
    o = ap.parse_args(argv)
    x = load(o.src)
    w = json.loads(Path(o.words).read_text()); w = w["words"] if isinstance(w, dict) else w
    words = [{"word": str(v.get("word", v.get("text", ""))), "start": float(v["start"]), "end": float(v["end"])} for v in w]
    picks = pick_samples(words, x)
    if o.fx:                                                # the reel's own moments, where the plan has them
        for it in json.loads(Path(o.fx).read_text())["fx"]:
            if it["fx"] not in ("throw",) or "throw" not in picks:
                picks[it["fx"]] = (it["start"], it["end"])
    order = [k for k in ("radio", "echo", "throw", "reverse", "hall", "beat", "stutter", "phone", "megaphone", "muffle",
                         "tapestop", "double", "close", "thought") if k in picks]
    if o.only:
        order = [k for k in order if k in o.only.split(",")]
    work = Path(o.work or Path(o.out).with_suffix("")); work.mkdir(parents=True, exist_ok=True)
    fonts = sorted(Path(__file__).resolve().parents[2].glob("*/remotion/public/fonts/Inter-Bold.ttf")) + \
        [Path(__file__).resolve().parents[1] / "assets/fonts/Montserrat-Bold.ttf"]
    font = str(next(f for f in fonts if f.exists()))
    audio, segs, rows = [], [], []
    fps = 30
    for n, fx in enumerate(order, 1):
        a, b = picks[fx]
        y, rep = apply(x, [{"fx": fx, "start": a, "end": b}], say=lambda *m: None)
        tail = {"hall": 2.2, "beat": 1.4, "echo": 1.0, "throw": 1.0, "reverse": 1.0}.get(fx, 0.6)
        lead = 1.0 if fx in ("reverse", "stutter") else 0.35
        s0, s1 = max(0, a - lead), min(len(x) / SR, (b + 0.06 if fx == "radio" else b) + tail)
        if fx == "radio":
            s1 = min(len(x) / SR, b + 1.2)
        f0, f1 = round(s0 * fps), round(s1 * fps)
        for state, sig in (("dry", x), ("with", y)):
            png = work / f"{n:02d}-{fx}-{state}.png"
            slate(png, FX[fx][0], FX[fx][1], state, n, len(order), font)
            mp4 = work / f"{n:02d}-{fx}-{state}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{f0 / fps:.4f}", "-i", o.src, "-i", str(png), "-frames:v",
                            str(f1 - f0), "-filter_complex", "[0:v]scale=720:1280,fps=30,setsar=1[v];[v][1:v]overlay=0:56",
                            "-an", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(mp4)], check=True)
            segs.append(mp4)
            audio.append(sig[int(f0 / fps * SR):int(f0 / fps * SR) + int((f1 - f0) / fps * SR)])
        rows.append({"n": n, "fx": fx, "name": FX[fx][0], "for": FX[fx][1], "at": f"{a:.2f}-{b:.2f} s",
                     "sample": f"{f0 / fps:.2f}-{f1 / fps:.2f} s", "level_db": rep[0]["level_db"] if rep else None})
        print(f"{n:2d} {FX[fx][0]:14s} {a:6.2f}-{b:6.2f} s")
    lst = work / "list.txt"; lst.write_text("".join(f"file '{p.resolve()}'\n" for p in segs))
    y = np.concatenate(audio)
    g = 10 ** ((-16 - 20 * np.log10(rms(y[np.abs(y) > 1e-4]) + 1e-9) - 3) / 20)   # about -16 LUFS for speech
    y = np.clip(y * min(g, 0.97 / (np.abs(y).max() + 1e-9)), -1, 1)
    pcm = (y * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-f", "s16le", "-ar", str(SR),
                    "-ac", "1", "-i", "-", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", o.out], input=pcm, check=True)
    Path(o.out).with_suffix(".json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print(f"wrote {o.out} ({len(order)} effects, dry then with each)")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "plan":
        return plan_main(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "samples":
        return samples_main(sys.argv[2:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--throw", action="append", default=[], metavar="S-E[:echo|:reverse|:hall|:beat|:stutter]")
    for k in ("radio", "phone", "megaphone", "muffle", "tapestop", "double", "close", "thought", "press"):
        ap.add_argument(f"--{k}", action="append", default=[], metavar="S-E", help=f"{FX[k][0]}: {FX[k][1]}")
    ap.add_argument("--fx", help="voicefx.json from `voicefx.py plan`")
    ap.add_argument("--wet", type=float, default=-13.0); ap.add_argument("--rt", type=float, default=1.3)
    ap.add_argument("--duck", type=float, default=9.0)
    ap.add_argument("--swell", type=float, default=-12.0, help="reverse swell level against the word, in dB (its last 0.25 s)")
    ap.add_argument("--bpm", type=float, default=BPM, help="the music's tempo, for Beat Echo")
    ap.add_argument("--report", help="write the level check as JSON")
    o = ap.parse_args()
    items = []
    for th in o.throw:
        a, b, kind = parse_span(th)
        items.append({"fx": kind or "throw", "start": a, "end": b})
    for k in ("radio", "phone", "megaphone", "muffle", "tapestop", "double", "close", "thought", "press"):
        for s in getattr(o, k):
            a, b, _ = parse_span(s); items.append({"fx": k, "start": a, "end": b})
    if o.fx:
        items += [{"fx": it["fx"], "start": it["start"], "end": it["end"]} for it in json.loads(Path(o.fx).read_text())["fx"]]
    if not items:
        ap.error("give at least one effect (--throw, --radio, --phone ... or --fx voicefx.json)")
    x = load(o.src)
    y, rep = apply(x, items, o.wet, o.rt, o.duck, o.swell, o.bpm)
    write(y, o.src, o.out)
    if o.report:
        Path(o.report).write_text(json.dumps(rep, indent=1))
    print(f"wrote {o.out}")


if __name__ == "__main__":
    main()
