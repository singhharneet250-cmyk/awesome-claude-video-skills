#!/usr/bin/env python3
"""
White Glass sound effects: an original kit synthesised in code (no samples, no licence needed)
and a mixer that places them on a video, under the voice (SKILL.md §5 Sound).

    # the cue sheet render.cjs writes next to each render (slams, pills, cards, logo)
    python3 sfx.py final.mp4 out.mp4 --cues hook.sfx.json
    python3 sfx.py final.mp4 out.mp4 --cues callout.sfx.json@1 --cues endcard.sfx.json@11.6   # FILE@START in this video

    # b-roll: a swish into each dip to white, a soft whoosh into each dissolve, split in and out on a Split Stack
    # (plain cuts stay silent)
    python3 sfx.py final.mp4 out.mp4 --broll broll_plan.json
    # J-cut and L-cut (R25, 2026-12-10): a b-roll entry with "nat": -16 brings in the clip's own sound, 16 dB under the
    # voice; "j": 0.4 starts it 0.4 s before the picture (you hear it first), "l": 0.5 lets it linger 0.5 s after the
    # cut back (the sound spills over). In edit.json these go on the b-roll entry; timeline.py passes them through.

    # by hand: TIME=SOUND, optionally @GAIN in dB
    python3 sfx.py final.mp4 out.mp4 --at 4.9=thud --at 6.5=tick --at 8.2=glass@-2

    python3 sfx.py --kit sfx_kit/          # export the kit as WAV files + kit.json (CapCut, Premiere...)
    python3 sfx.py --preview kit.wav       # every sound once, to listen to

The kit (each sound lands its "hit" exactly on the cue time):
  boom    a dramatic opening hit on the first frame        5 dB under the voice
  thud    a slam word lands (low, soft impact)             6 dB under the voice
  riser   leads into a slam (ends on the cue)              14 dB under
  whoosh  a dissolve or a scene change (soft air)          10 dB under
  swish   a dip to white (airy, with a glass sheen)        10 dB under
  pop     a glass card or callout appears                  12 dB under
  tick    a check pill, badge or list item (glass tick;    14 dB under
          ticks in a row step up in pitch)
  glass   the logo or end card (glass bell shimmer)        11 dB under

More of the kit (owner, 2026-12-04: "Add more sfx"):
  tap       a tap or click on a phone or UI                  15 dB under (a run varies a semitone)
  type      words typing on (a run of keys, about 1 s)       16 dB under
  notify    a message, comment or notification arrives       13 dB under
  fact      a FACT, a right answer or a result               12 dB under
  myth      a MYTH or a wrong answer (soft, never a buzzer)  14 dB under
  stamp     a stamp or verdict lands (MYTH / FACT, approved)  8 dB under
  shutter   a freeze frame, a photo or a before-and-after    14 dB under
  drop      a liquid-glass drop: a card, lens or bubble      13 dB under (a run steps up)
  fizz      effervescence: a tablet dissolving, electrolytes 17 dB under
  reverse   a reverse swell into a reveal (ends on the cue)  13 dB under
  impact    a big mid-reel hit: the key number or reveal      7 dB under
  scroll    a scroll or flick through a feed or a list       15 dB under
  count     a number counting up (lands on the cue)          15 dB under
  heartbeat a heartbeat: tension, a heart-health point        9 dB under
  sparkle   a shine sweep or glint on glass or a product     16 dB under
  rattle    capsules rattling in a tub (a product shake)     14 dB under
  lid       a tub lid twisting open (the pop on the cue)     12 dB under

Drums (owner, 2026-12-06: "USE INTENSE BACKGROUND AND DRUMS"):
  drum      a taiko drum hit on a slam word                  6 dB under
  drums     a taiko fill (ta-ka-DUM) landing on the cue      7 dB under

For the R25 tools (owner, 2026-12-10: "Add sounds in your skills"):
  split     a Split Stack opens (falling air, a soft seat);  13 dB under (sfx.py --broll adds it on every split,
            "v": 1 closes it (rising air)                      and the close 4 dB lighter)
  check     a check mark draws on: a pen stroke, a glass ring 15 dB under (a run steps up)
  clock     a countdown's last seconds: tick, tock ("v")      17 dB under
  timeup    the countdown reaches zero: a soft ding-dong      12 dB under
  glitch    a Glitch Cut: a digital stutter on the cut (R30)  12 dB under
  island    a glass pill grows out of a drop (R30 Island Pop) 14 dB under (a run steps up)

For the R31 pro editor pack (owner, 2026-12-17: "Sfx"):
  sub       a sub drop under a big type move (Stack, Split)   9 dB under
  air       a light word, inset or card slides in             16 dB under
  pixel     a pixel mosaic resolves (Mosaic Tiles, X-ray)     16 dB under (a run steps up)
  xray      the X-ray Flash: a scan buzz, white on the cue    13 dB under
  dclick    a cursor double-clicks a chip or button           14 dB under
  uiblip    a tag, chip or sticker appears                    15 dB under (a run steps up)
  crack     a split or a hard reveal lands                    10 dB under
  decode    a headline scrambles and lands (ends on the cue)  17 dB under

Levels follow the voice: each sound's loudest 400 ms is set relative to the voice's integrated
loudness (BS.1770 K-weighted). With a voice, the mix is mastered to -14 LUFS, true peak -2 (headroom so
the AAC encode stays under qa.py's -1.5 limit)
(skip with --no-master). With no voice, sounds sit where they would against a mastered voice
(-14 LUFS) and nothing is mastered. Run it LAST, on the finished video, after the end card.
The video stream is copied unchanged. Needs ffmpeg and numpy.
"""
import argparse
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
MIN_GAP = 0.15        # two cues closer than this: the later one is dropped
MAX_RATE = 0.5        # more than one cue every 2 s on average gets a warning
SILENT_REF = -14.0    # no voice: place sounds where they would sit against a mastered voice


# ---------------------------------------------------------------- synthesis helpers
def tvec(dur):
    return np.arange(int(round(dur * SR))) / SR


def fades(x, fin=0.0015, fout=0.012):
    n_in, n_out = max(1, int(fin * SR)), max(1, int(fout * SR))
    x = x.copy()
    x[:n_in] *= np.linspace(0, 1, n_in)[:, None] if x.ndim == 2 else np.linspace(0, 1, n_in)
    x[-n_out:] *= np.linspace(1, 0, n_out)[:, None] if x.ndim == 2 else np.linspace(1, 0, n_out)
    return x


def shaped_noise(dur, fc, sigma_oct, seed):
    """Noise whose spectrum is a band centred on fc(t) (Hz, per frame), sigma in octaves. STFT overlap-add."""
    rng = np.random.default_rng(seed)
    n, N, hop = int(round(dur * SR)), 2048, 512
    x = rng.standard_normal(n + N)
    win = np.hanning(N)
    freqs = np.fft.rfftfreq(N, 1 / SR)
    lf = np.log2(np.maximum(freqs, 20.0))
    out, norm = np.zeros(n + N), np.zeros(n + N)
    for start in range(0, n, hop):
        c = fc(min((start + N / 2) / SR, dur))
        band = np.exp(-0.5 * ((lf - np.log2(c)) / sigma_oct) ** 2)
        seg = np.fft.irfft(np.fft.rfft(x[start:start + N] * win) * band, N) * win
        out[start:start + N] += seg
        norm[start:start + N] += win ** 2
    return out[:n] / np.maximum(norm[:n], 1e-3)


def pan(mono, p):
    """p in -1..1 (scalar or per sample), equal-power."""
    a = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)], axis=1)


def sweep(t, f0, f1, f2, hit):
    """Exponential glide f0 -> f1 at the hit, then toward f2."""
    def fc(s):
        if s <= hit:
            return f0 * (f1 / f0) ** (s / hit)
        return f1 * (f2 / f1) ** min(1.0, (s - hit) / max(t - hit, 1e-3))
    return fc


def air(dur, hit, f0, f1, f2, sigma, seed, rise=2.2, tail=0.11, width=0.35):
    t = tvec(dur)
    env = np.where(t <= hit, (t / hit) ** rise, np.exp(-(t - hit) / tail))
    left = shaped_noise(dur, sweep(dur, f0, f1, f2, hit), sigma, seed) * env
    right = shaped_noise(dur, sweep(dur, f0, f1, f2, hit), sigma, seed + 1) * env
    p = np.linspace(-width, width, len(t))
    a = (p + 1) * np.pi / 4
    return np.stack([left * np.cos(a) * 1.2, right * np.sin(a) * 1.2], axis=1)


# ---------------------------------------------------------------- the kit
def s_whoosh(v=0):
    return fades(air(0.62, 0.32, 320, 2400, 900, 0.55, 11))


def s_swish(v=0):
    dur, hit = 0.7, 0.30
    x = air(dur, hit, 1100, 6500, 3200, 0.7, 21, rise=2.6, tail=0.09)
    t = tvec(dur)
    after = np.clip(t - hit, 0, None)
    ramp = np.clip(after / 0.006, 0, 1) * (t >= hit)          # 6 ms fade-in: a hard start would click
    sheen = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-after / d) * ramp
                for f, a, d in ((3520, 0.10, 0.22), (5274, 0.07, 0.16), (7040, 0.05, 0.11)))
    return fades(x + np.stack([sheen, sheen * 0.92], axis=1))


def s_thud(v=0):
    t = tvec(0.62)
    f = 48 + 62 * np.exp(-t / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16) * np.minimum(1, t / 0.002)
    rng = np.random.default_rng(31)
    click = np.convolve(rng.standard_normal(len(t)), np.ones(14) / 14, "same") * np.exp(-t / 0.006) * 2.2
    m = np.tanh(1.6 * (body + click)) / np.tanh(1.6)
    return fades(pan(m, 0.0), fin=0.0005)


def s_riser(v=0):
    dur = 1.0
    t = tvec(dur)
    env = (t / dur) ** 3
    noise = shaped_noise(dur, lambda s: 300 * (6000 / 300) ** (s / dur), 0.6, 41) * env
    tone = np.sin(2 * np.pi * np.cumsum(220 * 4 ** (t / dur)) / SR) * env * 0.18
    return fades(pan(noise + tone, np.linspace(-0.2, 0.2, len(t))), fout=0.015)


def s_tick(v=0):
    k = 2 ** ((v % 4) / 12 * 2)          # a run of ticks steps up a whole tone each
    t = tvec(0.16)
    m = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d)
            for f, a, d in ((2637, 1.0, 0.028), (3951, 0.5, 0.02), (6271, 0.3, 0.012)))
    rng = np.random.default_rng(51)
    m = m + np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t / 0.0012) * 0.25
    return fades(pan(m * np.minimum(1, t / 0.0006), 0.12 * ((v % 3) - 1)), fin=0.0003)


def s_pop(v=0):
    t = tvec(0.18)
    f = 340 + 260 * np.exp(-t / 0.018)
    ph = 2 * np.pi * np.cumsum(f) / SR
    m = (np.sin(ph) + 0.15 * np.sin(2 * ph)) * np.exp(-t / 0.04) * np.minimum(1, t / 0.0025)
    return fades(pan(np.tanh(1.3 * m), 0.0), fin=0.0005)


def s_glass(v=0):
    t = tvec(1.7)
    base = 1318.5
    att = np.minimum(1, t / 0.004)
    chans = []
    for det in (-0.8, 0.8):
        m = sum(a * np.sin(2 * np.pi * (base * r + det * r) * t) * np.exp(-t / d)
                for r, a, d in ((1.0, 1.0, 1.0), (2.0, 0.35, 0.6), (2.76, 0.5, 0.5), (4.07, 0.2, 0.35), (5.4, 0.25, 0.25)))
        chans.append(m * att * (1 + 0.04 * np.sin(2 * np.pi * 6 * t)))
    sheen = shaped_noise(1.7, lambda s: 8000, 0.4, 61) * np.exp(-t / 0.05) * np.minimum(1, t / 0.01) * 0.6
    return fades(np.stack([chans[0] + sheen, chans[1] + sheen], axis=1), fout=0.05)


def s_boom(v=0):
    """A cinematic opening hit (owner, 2026-11-30: "dramatic sound in the beginning"): a sub drop with a soft click, a
    dark detuned low chord that swells out of the hit, and a long filtered rumble tail, wide in stereo."""
    dur = 3.2
    t = tvec(dur)
    f = 34 + 58 * np.exp(-t / 0.09)                                       # sub drop
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9) * np.minimum(1, t / 0.003)
    rng = np.random.default_rng(71)
    click = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same") * np.exp(-t / 0.008) * 1.6
    chord = sum(np.sin(2 * np.pi * fr * t + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * a
                for fr, a in ((55.0, 0.6), (82.4, 0.38), (110.6, 0.30), (165.0, 0.16), (220.9, 0.08)))   # A minor-ish, slightly detuned
    chord = chord * np.minimum(1, t / 0.02) * np.exp(-t / 1.1)
    rumble = shaped_noise(dur, lambda s: 140 * (60 / 140) ** min(1.0, s / dur), 0.7, 73) * np.exp(-t / 1.0) * 0.9
    m = np.tanh(1.4 * (sub * 1.1 + click + chord * 0.55)) / np.tanh(1.4)
    left = m + rumble
    right = m + shaped_noise(dur, lambda s: 140 * (60 / 140) ** min(1.0, s / dur), 0.7, 74) * np.exp(-t / 1.0) * 0.9
    return fades(np.stack([left, right], axis=1), fin=0.0005, fout=0.4)


# ---------------------------------------------------------------- more of the kit (owner, 2026-12-04: "Add more sfx")
# UI and phone moments, verdicts, numbers, the product, liquid glass and big reveals. Same rules: original, calm,
# glassy, each "hit" on the cue; low sounds carry harmonics so they still read on a phone speaker.
def put(buf, x, t0, p=0.0, g=1.0):
    """Add a mono or stereo sound into a stereo buffer at t0 seconds (panned if mono)."""
    x = pan(x, p) if x.ndim == 1 else x
    i = int(round(t0 * SR))
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i + n] += x[:n] * g
    return buf


def bp(n, fc, sigma_oct, rng):
    """A short burst of noise in one band (unit RMS)."""
    x = rng.standard_normal(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    band = np.exp(-0.5 * ((np.log2(np.maximum(f, 20.0)) - np.log2(fc)) / sigma_oct) ** 2)
    y = np.fft.irfft(np.fft.rfft(x) * band, n)
    return y / (np.std(y) + 1e-12)


def glide(t, f0, f1, tau):
    """A sine gliding from f0 toward f1 (time constant tau)."""
    return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / tau)) / SR)


def mallet(t, f, d):
    """A soft glass mallet note: the fundamental, a quiet octave and a quick bright partial."""
    return np.minimum(1, t / 0.002) * (np.sin(2 * np.pi * f * t) * np.exp(-t / d)
                                       + 0.18 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / (0.6 * d))
                                       + 0.22 * np.sin(2 * np.pi * 3.98 * f * t) * np.exp(-t / (0.2 * d)))


def bell(t, f, d):
    """A small glass bell (the partials of s_glass)."""
    return np.minimum(1, t / 0.003) * sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * dd))
                                          for r, a, dd in ((1.0, 1.0, 1.0), (2.0, 0.25, 0.6), (2.76, 0.18, 0.45), (4.07, 0.08, 0.3)))


def s_tap(v=0):
    """A tap on a phone or a UI control (toggle, button, cursor click); a run varies a semitone."""
    k = 2 ** (((v % 3) - 1) / 12)
    t = tvec(0.1)
    rng = np.random.default_rng(91)
    m = (0.8 * np.sin(2 * np.pi * 1150 * k * t) * np.exp(-t / 0.009) + 0.35 * np.sin(2 * np.pi * 2310 * k * t) * np.exp(-t / 0.004)
         + 0.55 * np.sin(2 * np.pi * 430 * k * t) * np.exp(-t / 0.013))
    m = m * np.minimum(1, t / 0.0004) + np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t / 0.0007) * 0.18
    return fades(pan(m, 0.0), fin=0.0002, fout=0.01)


def s_glitch(v=0):
    """A digital stutter for the Glitch Cut (R30, 2026-12-11): bit-crushed noise and square blips in 20-45 ms
    chops, a low click on the cut; about 0.32 s, the hit 0.12 s in (the cut)."""
    rng = np.random.default_rng(301 + v)
    dur, hit = 0.32, 0.12
    t = tvec(dur)
    m = np.zeros(len(t))
    pos = 0
    while pos < len(t):
        n = int(rng.uniform(0.02, 0.045) * SR)
        seg = np.arange(min(n, len(t) - pos)) / SR
        if rng.random() < 0.5:                                    # a square blip at a random pitch
            f = rng.choice([220, 330, 440, 880, 1320, 1760, 2640])
            s = np.sign(np.sin(2 * np.pi * f * seg)) * 0.55
        else:                                                     # crushed noise: held samples (a low sample rate)
            hold = int(rng.integers(6, 40))
            s = np.repeat(rng.standard_normal(len(seg) // hold + 1), hold)[:len(seg)] * 0.5
        s = np.round(s * 6) / 6                                   # 3-bit steps
        m[pos:pos + len(seg)] = s * (0.35 if rng.random() < 0.3 else 1.0)
        pos += len(seg)
    env = np.where(t <= hit, 0.55 + 0.45 * t / hit, np.exp(-(t - hit) / 0.09))
    m = m * env + 0.8 * np.sin(2 * np.pi * 70 * t) * np.exp(-np.abs(t - hit) / 0.02) * (t >= hit - 0.004)
    return fades(np.stack([m * 0.9, np.roll(m, 37) * 0.9], axis=1) * 0.7, fin=0.002, fout=0.02)


def s_island(v=0):
    """A soft liquid bloop as a glass pill grows out of a drop (R30 Island Pop): a quick rising sine with an airy
    tick on top; a run steps a whole tone."""
    k = 2 ** ((v % 4) / 6)
    t = tvec(0.22)
    f = (420 + 520 * (1 - np.exp(-t / 0.03))) * k
    ph = 2 * np.pi * np.cumsum(f) / SR
    m = np.sin(ph) * np.exp(-t / 0.05) * np.minimum(1, t / 0.004)
    rng = np.random.default_rng(77)
    m = m + 0.12 * np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t / 0.002)
    return fades(pan(np.tanh(1.2 * m) * 0.9, 0.0), fin=0.0004)


def s_type(v=0):
    """Words typing on: a run of soft keys over about 1 s (a thock and a small click each, every fifth a space bar)."""
    rng = np.random.default_rng(81 + v)
    out = np.zeros((len(tvec(1.25)), 2))
    t0, i = 0.0, 0
    while t0 < 1.0:
        space = i % 5 == 4
        tt = tvec(0.06)
        thock = np.sin(2 * np.pi * (128 if space else rng.uniform(165, 215)) * tt) * np.exp(-tt / (0.022 if space else 0.014))
        click = bp(len(tt), rng.uniform(2300, 3600), 0.35, rng) * np.exp(-tt / 0.0035) * 0.45
        key = (0.75 * thock + click) * np.minimum(1, tt / 0.0003) * rng.uniform(0.7, 1.0) * (1.15 if space else 1.0)
        put(out, key, t0, rng.uniform(-0.15, 0.15))
        t0 += rng.uniform(0.07, 0.15); i += 1
    return fades(out, fin=0.0002, fout=0.02)


def s_notify(v=0):
    """A message, comment or notification arrives: two soft glass mallet notes, a fourth apart, rising."""
    out = np.zeros((len(tvec(0.9)), 2))
    for t0, f, p, g in ((0.0, 1318.5, -0.15, 0.85), (0.105, 1760.0, 0.15, 1.0)):
        put(out, mallet(tvec(0.9 - t0), f, 0.22), t0, p, g)
    return fades(out, fout=0.08)


def s_fact(v=0):
    """A FACT, a right answer or a result: three quick glass bell notes rising (C, E, G)."""
    out = np.zeros((len(tvec(1.0)), 2))
    for i, (t0, f) in enumerate(((0.0, 1046.5), (0.075, 1318.5), (0.15, 1568.0))):
        put(out, bell(tvec(1.0 - t0), f, 0.18 if i < 2 else 0.45), t0, -0.2 + 0.2 * i, 0.8 + 0.1 * i)
    return fades(out, fout=0.1)


def s_myth(v=0):
    """A MYTH or a wrong answer: two soft, low notes falling (rounded, never a harsh buzzer)."""
    out = np.zeros((len(tvec(0.5)), 2))
    for t0, f in ((0.0, 311.1), (0.2, 233.1)):
        tt = tvec(0.24)
        ph = 2 * np.pi * np.cumsum(f * (1 - 0.03 * tt / 0.24)) / SR
        m = np.sin(ph) + 0.33 * np.sin(3 * ph) + 0.15 * np.sin(5 * ph) + 0.07 * np.sin(7 * ph)
        env = np.minimum(1, tt / 0.006) * np.exp(-tt / 0.15) * np.clip((0.24 - tt) / 0.04, 0, 1)
        put(out, m * env * 0.7, t0)
    return fades(out, fout=0.02)


def s_stamp(v=0):
    """A stamp or verdict lands (MYTH / FACT, approved): a dull thump, a papery slap, a little wood."""
    t = tvec(0.4)
    rng = np.random.default_rng(131)
    thump = np.sin(2 * np.pi * np.cumsum(85 + 90 * np.exp(-t / 0.012)) / SR) * np.exp(-t / 0.055)
    slap = bp(len(t), 1300, 0.9, rng) * np.exp(-t / 0.014) * 0.35
    wood = np.sin(2 * np.pi * 620 * t) * np.exp(-t / 0.028) * 0.35 + np.sin(2 * np.pi * 1490 * t) * np.exp(-t / 0.012) * 0.15
    m = np.tanh(1.5 * (thump + slap + wood)) / np.tanh(1.5) * np.minimum(1, t / 0.0004)
    return fades(pan(m, 0.0), fin=0.0003, fout=0.03)


def s_shutter(v=0):
    """A freeze frame, a photo or a before-and-after: a camera shutter, two quick mechanical clicks."""
    rng = np.random.default_rng(141)
    t = tvec(0.25)
    out = np.zeros((len(t), 2))
    for t0, g, fc in ((0.0, 1.0, 4200), (0.052, 0.75, 3600)):
        tt = tvec(0.06)
        c = (bp(len(tt), fc, 0.6, rng) * np.exp(-tt / 0.003) * 0.5 + np.sin(2 * np.pi * 2750 * tt) * np.exp(-tt / 0.005) * 0.35
             + np.sin(2 * np.pi * 240 * tt) * np.exp(-tt / 0.009) * 0.45)
        put(out, c * np.minimum(1, tt / 0.0002), t0, 0.0, g)
    whir = bp(len(t), 1600, 0.5, rng) * 0.05 * np.exp(-0.5 * ((t - 0.027) / 0.011) ** 2)
    return fades(put(out, whir, 0.0), fin=0.0002, fout=0.03)


def s_drop(v=0):
    """Liquid glass: a drop forms (a card, a lens or a bubble appears). The bubble's pitch rises; a run steps up."""
    k = 2 ** ((v % 4) * 2 / 12)
    out = np.zeros((len(tvec(0.32)), 2))
    for t0, g, f0, f1, p in ((0.0, 1.0, 480, 1750, 0.0), (0.085, 0.32, 900, 2600, 0.25)):
        tt = tvec(0.32 - t0)
        put(out, glide(tt, f0 * k, f1 * k, 0.012) * np.exp(-tt / 0.03) * np.minimum(1, tt / 0.0008), t0, p, g)
    return fades(out, fin=0.0002, fout=0.03)


def s_fizz(v=0):
    """Effervescence (a tablet dissolving, electrolytes): hundreds of tiny bubbles over a soft hiss, about 2 s."""
    dur = 2.2
    t = tvec(dur)
    rng = np.random.default_rng(151 + v)
    dens = np.minimum(1, t / 0.12) * np.exp(-t / 0.9)
    cdf = np.cumsum(dens); cdf /= cdf[-1]
    out = np.zeros((len(t), 2))
    for u in rng.random(320):
        t0 = t[min(np.searchsorted(cdf, u), len(t) - 1)]
        tt = tvec(0.008)
        f0 = rng.uniform(2500, 7500)
        pop = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * tt / 0.008)) / SR) * np.exp(-tt / 0.0018) * np.minimum(1, tt / 0.0003)
        put(out, pop * rng.uniform(0.2, 1.0), t0, rng.uniform(-0.7, 0.7))
    hiss = np.stack([shaped_noise(dur, lambda s: 7500, 0.45, 153 + i) * dens * 0.12 for i in (0, 1)], axis=1)
    return fades(out + hiss, fout=0.2)


def s_reverse(v=0):
    """A reverse cymbal swell into a reveal: a metallic shimmer played backwards, ending exactly on the cue."""
    dur = 1.5
    t = tvec(dur)
    rng = np.random.default_rng(161)
    chans = []
    for c in (0, 1):
        metal = sum(np.sin(2 * np.pi * f * t + ph) for f, ph in zip(rng.uniform(3000, 11000, 24), rng.uniform(0, 2 * np.pi, 24))) / np.sqrt(24)
        x = (shaped_noise(dur, lambda s: 7500, 0.8, 163 + c) * 0.6 + metal * 0.25) * np.exp(-t / 0.55)
        chans.append(x[::-1])
    return fades(np.stack(chans, axis=1), fin=0.05, fout=0.004)


def s_impact(v=0):
    """A big mid-reel hit (the key number or the reveal): a sub drop with a mid body and a low ring, shorter than boom."""
    dur = 1.8
    t = tvec(dur)
    rng = np.random.default_rng(171)
    sub = np.sin(2 * np.pi * np.cumsum(42 + 70 * np.exp(-t / 0.06)) / SR) * np.exp(-t / 0.42) * np.minimum(1, t / 0.002)
    click = np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, "same") * np.exp(-t / 0.006) * 1.4
    body = bp(len(t), 260, 0.8, rng) * np.exp(-t / 0.07) * 0.5
    ring = (np.sin(2 * np.pi * 98 * t) + 0.5 * np.sin(2 * np.pi * 235 * t) + 0.25 * np.sin(2 * np.pi * 412 * t)) * np.exp(-t / 0.5) * 0.22
    m = np.tanh(1.5 * (sub + click + body + ring)) / np.tanh(1.5)
    tails = [shaped_noise(dur, lambda s: 220 * (90 / 220) ** min(1.0, s / dur), 0.8, 173 + i) * np.exp(-t / 0.45) * 0.5 for i in (0, 1)]
    return fades(np.stack([m + tails[0], m + tails[1]], axis=1), fin=0.0005, fout=0.3)


def s_scroll(v=0):
    """A scroll or a flick through a feed or a list: quick soft ticks that slow down, over a light swipe of air."""
    dur = 0.55
    rng = np.random.default_rng(181)
    out = np.zeros((len(tvec(dur)), 2))
    t0 = 0.0
    for i in range(13):
        tt = tvec(0.03)
        tick = (np.sin(2 * np.pi * (1900 - 25 * i) * tt) * np.exp(-tt / 0.0035) * np.minimum(1, tt / 0.0003)
                + np.diff(rng.standard_normal(len(tt) + 1)) * np.exp(-tt / 0.0005) * 0.08)
        put(out, tick, t0, -0.25 + 0.5 * i / 12, 0.9 * (1 - 0.05 * i))
        t0 += 0.016 + 0.045 * (i / 12) ** 1.6
    out += air(dur, 0.06, 1800, 4200, 2400, 0.6, 183, rise=1.5, tail=0.12, width=0.3) * 0.22
    return fades(out, fin=0.0003, fout=0.04)


def s_count(v=0):
    """A number counting up (data callouts): ticks that speed up and rise, then a small bell when it lands on the cue."""
    dur, hit = 1.7, 1.0
    out = np.zeros((len(tvec(dur)), 2))
    t0 = 0.0
    while t0 < hit - 0.05:
        x = t0 / (hit - 0.05)
        tt = tvec(0.03)
        tick = np.sin(2 * np.pi * 1500 * 1.7 ** x * tt) * np.exp(-tt / 0.004) * np.minimum(1, tt / 0.0003)
        put(out, tick, t0, 0.0, 0.45 + 0.15 * x)
        t0 += 0.09 - 0.058 * x
    put(out, bell(tvec(dur - hit), 2093.0, 0.5), hit)
    return fades(out, fin=0.0003, fout=0.1)


def s_heartbeat(v=0):
    """A heartbeat (tension, a heart-health point): lub-dub, saturated so it still reads on a phone speaker."""
    rng = np.random.default_rng(191)
    out = np.zeros((len(tvec(0.9)), 2))
    for t0, f0, g, d in ((0.0, 58, 1.0, 0.085), (0.27, 66, 0.72, 0.07)):
        tt = tvec(0.5)
        beat = np.sin(2 * np.pi * np.cumsum(f0 + 45 * np.exp(-tt / 0.02)) / SR) * np.exp(-tt / d) * np.minimum(1, tt / 0.004)
        thup = np.convolve(rng.standard_normal(len(tt)), np.ones(60) / 60, "same") * np.exp(-tt / 0.012) * 2.0
        knock = bp(len(tt), 380, 0.6, rng) * np.exp(-tt / 0.03) * np.minimum(1, tt / 0.003) * 0.45   # reads on a phone
        put(out, np.tanh(3.0 * (beat + thup + knock)) / np.tanh(3.0), t0, 0.0, g)
    return fades(out, fin=0.0005, fout=0.05)


def s_sparkle(v=0):
    """A shine sweep or a glint on glass or a product: a scatter of high glass pings over a breath of air."""
    dur = 1.1
    t = tvec(dur)
    rng = np.random.default_rng(111 + v)
    notes = (2093, 2349, 2637, 3136, 3520, 4186, 4699, 5274, 6272, 7040)
    out = np.zeros((len(t), 2))
    for t0 in np.sort(rng.beta(1.3, 3.0, 14) * 0.75):
        f, d = rng.choice(notes), rng.uniform(0.06, 0.22)
        tt = tvec(dur - t0)
        ping = (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / d) * np.minimum(1, tt / 0.0015)
        put(out, ping, t0, rng.uniform(-0.6, 0.6), rng.uniform(0.35, 1.0))
    breath = np.minimum(1, t / 0.15) * np.exp(-np.maximum(t - 0.15, 0) / 0.25)
    out += np.stack([shaped_noise(dur, lambda s: 9000, 0.4, 113 + i) * breath * 0.08 for i in (0, 1)], axis=1)
    return fades(out, fout=0.08)


def s_rattle(v=0):
    """Capsules rattling in a tub (a product shake): three shakes, each a knock on the tub wall and a spray of hard grains."""
    rng = np.random.default_rng(121 + v)
    out = np.zeros((len(tvec(0.95)), 2))
    for t0, g in ((0.0, 1.0), (0.29, 0.85), (0.58, 0.72)):
        tt = tvec(0.08)
        wall = (np.sin(2 * np.pi * 410 * tt) + 0.5 * np.sin(2 * np.pi * 980 * tt)) * np.exp(-tt / 0.025) * np.minimum(1, tt / 0.0005)
        put(out, wall, t0, 0.0, 0.35 * g)
        for gt in t0 + rng.gamma(2.0, 0.025, 28):
            tt = tvec(0.02)
            grain = (np.sin(2 * np.pi * rng.uniform(2600, 6200) * tt) * np.exp(-tt / rng.uniform(0.0015, 0.004))
                     + 0.4 * rng.standard_normal(len(tt)) * np.exp(-tt / 0.0008)) * np.minimum(1, tt / 0.0002)
            put(out, grain, gt, rng.uniform(-0.35, 0.35), rng.uniform(0.15, 0.6) * g)
    return fades(out, fin=0.0002, fout=0.05)


def s_lid(v=0):
    """A tub lid twisting open: a few plastic ratchet clicks, then the pop as it comes off (the pop lands on the cue)."""
    rng = np.random.default_rng(201)
    hit = 0.36
    out = np.zeros((len(tvec(0.75)), 2))
    for t0 in (0.0, 0.065, 0.128, 0.19, 0.25):
        tt = tvec(0.03)
        c = (np.sin(2 * np.pi * rng.uniform(1750, 2150) * tt) * np.exp(-tt / 0.004) * 0.55
             + np.sin(2 * np.pi * 620 * tt) * np.exp(-tt / 0.007) * 0.35
             + rng.standard_normal(len(tt)) * np.exp(-tt / 0.0007) * 0.2) * np.minimum(1, tt / 0.0002)
        put(out, c, t0 + rng.uniform(-0.006, 0.006), 0.0, rng.uniform(0.55, 0.7))
    tt = tvec(0.3)
    pop = glide(tt, 950, 300, 0.006) * np.exp(-tt / 0.035) * np.minimum(1, tt / 0.0006)
    puff = bp(len(tt), 1100, 0.7, rng) * np.exp(-tt / 0.025) * 0.25
    put(out, np.tanh(1.3 * (pop + puff)) / np.tanh(1.3), hit)
    return fades(out, fin=0.0002, fout=0.05)


def _taiko(t, f0, d, rng):
    """One taiko stroke: a pitched body that drops onto f0, a skin slap and a sub an octave down."""
    body = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * np.exp(-t / 0.018))) / SR) * np.exp(-t / d)
    skin = bp(len(t), 700, 1.0, rng) * np.exp(-t / 0.025) * 0.6
    sub = np.sin(2 * np.pi * f0 * 0.5 * t) * np.exp(-t / (d * 1.3)) * 0.5
    return (body + skin + sub) * np.minimum(1, t / 0.0015)


def s_drum(v=0):
    """A taiko drum hit on a slam word (owner, 2026-12-06: "drums"): deep, with a skin slap, saturated to read on a phone."""
    rng = np.random.default_rng(211)
    dur = 1.4
    t = tvec(dur)
    m = np.tanh(2.0 * _taiko(t, 78, 0.32, rng)) / np.tanh(2.0)
    tails = [shaped_noise(dur, lambda s: 180, 0.8, 213 + i) * np.exp(-t / 0.25) * 0.22 for i in (0, 1)]
    return fades(np.stack([m + tails[0], m + tails[1]], axis=1), fin=0.0005, fout=0.2)


def s_drums(v=0):
    """A short taiko fill that lands on the cue (ta-ka-DUM): two lighter strokes lead in, the big one is on the cue."""
    rng = np.random.default_rng(221)
    out = np.zeros((len(tvec(1.65)), 2))
    for t0, f0, g, p, d in ((0.0, 122, 0.42, -0.3, 0.14), (0.125, 104, 0.58, 0.3, 0.16), (0.25, 78, 1.0, 0.0, 0.32)):
        tt = tvec(1.4 if g == 1.0 else 0.5)
        put(out, np.tanh(2.0 * _taiko(tt, f0, d, rng)) / np.tanh(2.0), t0, p, g)
    return fades(out, fin=0.0005, fout=0.2)


# 2026-12-10, "Add sounds in your skills": sounds for the R25 tools (Split Stack, List Tracker, Countdown Chip)
def s_split(v=0):
    """Split Stack: v 0 = the example drops into the top half (falling air, a soft seat on the seam);
    v 1 = it lifts away (rising air, lighter)."""
    if v % 2 == 0:
        out = air(0.62, 0.30, 5200, 1500, 900, 0.8, 131, rise=2.6, tail=0.07, width=0.25)
        t = tvec(0.32)
        seat = (np.sin(2 * np.pi * 118 * t) * np.exp(-t / 0.05) + 0.4 * np.sin(2 * np.pi * 236 * t) * np.exp(-t / 0.03)) * np.minimum(1, t / 0.003)
        put(out, seat, 0.30, 0.0, 0.55)
        put(out, mallet(tvec(0.32), 1760.0, 0.05), 0.30, 0.1, 0.12)
    else:
        out = air(0.62, 0.30, 1100, 3800, 6000, 0.8, 137, rise=2.0, tail=0.09, width=0.25) * 0.8
    return fades(out, fout=0.05)


def s_check(v=0):
    """A check mark draws on: a quick pen stroke, then a small glass ring (a run steps up)."""
    k = 2 ** ((v % 4) / 12 * 2)
    out = np.zeros((len(tvec(0.5)), 2))
    t = tvec(0.07)
    stroke = shaped_noise(0.07, lambda s: 3000 + 60000 * s, 0.5, 141) * np.sin(np.pi * t / 0.07) ** 2
    put(out, stroke, 0.0, -0.1, 0.35)
    put(out, mallet(tvec(0.44), 2093.0 * k, 0.09), 0.06, 0.05, 1.0)
    put(out, mallet(tvec(0.40), 3136.0 * k, 0.06), 0.095, 0.15, 0.45)
    return fades(out, fout=0.06)


def s_clock(v=0):
    """A clock tick (v even) or tock (v odd): a dry wooden click with a short body, for a countdown's last seconds."""
    t = tvec(0.09)
    f = 1250.0 if v % 2 == 0 else 930.0
    click = shaped_noise(0.09, lambda s: 2600, 0.45, 151 + v % 2) * np.exp(-t / 0.004)
    body = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.014) + 0.3 * np.sin(2 * np.pi * 2.7 * f * t) * np.exp(-t / 0.006))
    m = (0.9 * click + body) * np.minimum(1, t / 0.0003)
    return fades(pan(m, 0.08 if v % 2 == 0 else -0.08), fin=0.0002, fout=0.01)


def s_timeup(v=0):
    """The countdown reaches zero: two soft glass bell notes, ding-dong (G, then E flat), never an alarm."""
    out = np.zeros((len(tvec(1.4)), 2))
    put(out, bell(tvec(1.4), 1568.0, 0.42), 0.0, -0.15, 1.0)
    put(out, bell(tvec(1.22), 1244.5, 0.6), 0.18, 0.15, 0.9)
    return fades(out, fout=0.1)



# ---------------------------------------------------------------- R31 pro editor pack (2026-12-17)
def s_sub(v=0):
    """A sub drop under a big type move (the stack's ghost zoom, a split reveal): 58 -> 34 Hz, a soft click on top."""
    t = tvec(0.9)
    f = 34 + 24 * np.exp(-t / 0.09)
    m = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.32) * np.minimum(1, t / 0.006)
    rng = np.random.default_rng(311)
    m = np.tanh(1.6 * m) + 0.15 * bp(len(t), 1800, 0.6, rng) * np.exp(-t / 0.004)
    return fades(pan(m * 0.9, 0.0), fin=0.0005, fout=0.08)


def s_airy(v=0):
    """A short breath of air as a light word or inset slides in (softer and shorter than whoosh); hit 0.16 s in."""
    return fades(air(0.42, 0.16, 1400, 4200, 2600, 0.45, 321 + v, rise=1.6, tail=0.08, width=0.5) * 0.8, fin=0.003, fout=0.04)


def s_pixel(v=0):
    """A pixel mosaic resolving (tiles, the X-ray's first frame): three 8-bit square blips stepping up, 28 ms each."""
    k = 2 ** ((v % 3) / 12 * 2)
    out = np.zeros((len(tvec(0.16)), 2))
    for i, f in enumerate((1047, 1319, 1568)):
        tt = tvec(0.03)
        sq = np.sign(np.sin(2 * np.pi * f * k * tt)) * np.exp(-tt / 0.012) * 0.38
        put(out, np.round(sq * 5) / 5, i * 0.028, 0.15 * (i - 1), 1.0)
    return fades(out, fin=0.0003, fout=0.01)


def s_xray(v=0):
    """The X-ray Flash: a rising scan buzz (a low saw and a bright band) that flashes white on the hit, 0.3 s in."""
    dur, hit = 0.55, 0.3
    t = tvec(dur)
    f = 95 * 2 ** (1.2 * np.minimum(t, hit) / hit)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    rng = np.random.default_rng(331)
    band = shaped_noise(dur, sweep(dur, 1500, 5200, 3000, hit), 0.35, 332)
    env = np.where(t <= hit, (t / hit) ** 1.8, np.exp(-(t - hit) / 0.06))
    m = (0.45 * saw + 0.8 * band) * env + 0.5 * bp(len(t), 5000, 0.8, rng) * np.exp(-np.abs(t - hit) / 0.01) * (t >= hit)
    return fades(pan(np.tanh(1.4 * m) * 0.8, 0.0), fin=0.002, fout=0.03)


def s_dclick(v=0):
    """A double click on a UI (the cursor picks a chip): two short clicks 72 ms apart, the second a touch lower."""
    out = np.zeros((len(tvec(0.18)), 2))
    rng = np.random.default_rng(341)
    for i, (f, g) in enumerate(((2600, 1.0), (2300, 0.85))):
        tt = tvec(0.05)
        c = (np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.0028) + 0.6 * np.sin(2 * np.pi * 620 * tt) * np.exp(-tt / 0.006)
             + 0.3 * bp(len(tt), 4200, 0.5, rng) * np.exp(-tt / 0.0008))
        put(out, c * np.minimum(1, tt / 0.0002), i * 0.072, 0.0, g * 0.8)
    return fades(out, fin=0.0002, fout=0.01)


def s_uiblip(v=0):
    """A soft UI blip as a tag, chip or sticker appears: a sine that glides up a fifth, 70 ms; a run steps up."""
    k = 2 ** ((v % 4) / 12 * 2)
    t = tvec(0.12)
    m = glide(t, 1250 * k, 1870 * k, 0.012) * np.exp(-t / 0.03) * np.minimum(1, t / 0.0015)
    m = m + 0.25 * np.sin(2 * np.pi * 3740 * k * t) * np.exp(-t / 0.01)
    return fades(pan(m * 0.8, 0.1 * ((v % 3) - 1)), fin=0.0003, fout=0.015)


def s_crack(v=0):
    """A sharp crack as a split or a hard reveal lands: a bright noise snap over a short low body."""
    t = tvec(0.35)
    rng = np.random.default_rng(351 + v)
    snap = bp(len(t), 3600, 0.9, rng) * np.exp(-t / 0.008)
    body = np.sin(2 * np.pi * np.cumsum(90 + 140 * np.exp(-t / 0.01)) / SR) * np.exp(-t / 0.07)
    m = np.tanh(1.8 * (0.9 * snap + 0.7 * body)) * np.minimum(1, t / 0.0003)
    return fades(np.stack([m, np.roll(m, 24)], axis=1) * 0.85, fin=0.0002, fout=0.04)


def s_decode(v=0):
    """Data decoding under a scrambling headline: a 0.5 s chatter of square blips at random pitches that settles on
    the cue (a lead: the last letter lands on the hit)."""
    dur, hit = 0.62, 0.5
    out = np.zeros((len(tvec(dur)), 2))
    rng = np.random.default_rng(361 + v)
    t0 = 0.0
    while t0 < hit - 0.02:
        tt = tvec(0.016)
        f = rng.choice([1760, 2093, 2349, 2637, 3136, 3520])
        put(out, np.sign(np.sin(2 * np.pi * f * tt)) * 0.22 * np.exp(-tt / 0.01), t0, rng.uniform(-0.3, 0.3), 1.0)
        t0 += rng.uniform(0.018, 0.034)
    tt = tvec(dur - hit)
    put(out, np.sin(2 * np.pi * 1568 * tt) * np.exp(-tt / 0.04) * 0.6, hit, 0.0, 1.0)
    return fades(out, fin=0.0003, fout=0.03)


KIT = {   # name: (synth, hit time in the sound, dB relative to the voice, use)
    "boom": (s_boom, 0.0, -5, "a dramatic opening hit on the first frame"),
    "thud": (s_thud, 0.0, -6, "a slam word lands"),
    "riser": (s_riser, 1.0, -14, "leads into a slam (ends on the cue)"),
    "whoosh": (s_whoosh, 0.32, -10, "a dissolve or a scene change"),
    "swish": (s_swish, 0.30, -10, "a dip to white"),
    "pop": (s_pop, 0.0, -12, "a glass card or callout appears"),
    "tick": (s_tick, 0.0, -14, "a check pill, badge or list item"),
    "glass": (s_glass, 0.02, -11, "the logo or end card"),
    # 2026-12-04, "Add more sfx"
    "tap": (s_tap, 0.0, -15, "a tap or click on a phone or UI (toggle, button, cursor)"),
    "type": (s_type, 0.0, -16, "words typing on (a run of keys, about 1 s)"),
    "notify": (s_notify, 0.0, -13, "a message, comment or notification arrives"),
    "fact": (s_fact, 0.0, -12, "a FACT, a right answer or a result"),
    "myth": (s_myth, 0.0, -14, "a MYTH or a wrong answer (soft, never a buzzer)"),
    "stamp": (s_stamp, 0.0, -8, "a stamp or verdict lands (MYTH / FACT, approved)"),
    "shutter": (s_shutter, 0.0, -14, "a freeze frame, a photo or a before-and-after"),
    "drop": (s_drop, 0.0, -13, "a liquid-glass drop: a card, lens or bubble forms"),
    "fizz": (s_fizz, 0.0, -17, "effervescence: a tablet dissolving, electrolytes"),
    "reverse": (s_reverse, 1.5, -13, "a reverse swell into a reveal (ends on the cue)"),
    "impact": (s_impact, 0.0, -7, "a big mid-reel hit: the key number or the reveal"),
    "scroll": (s_scroll, 0.0, -15, "a scroll or flick through a feed or a list"),
    "count": (s_count, 1.0, -15, "a number counting up (lands on the cue)"),
    "heartbeat": (s_heartbeat, 0.0, -9, "a heartbeat: tension, a heart-health point"),
    "sparkle": (s_sparkle, 0.0, -16, "a shine sweep or glint on glass or a product"),
    "rattle": (s_rattle, 0.0, -14, "capsules rattling in a tub (a product shake)"),
    "lid": (s_lid, 0.36, -12, "a tub lid twisting open (the pop lands on the cue)"),
    "drum": (s_drum, 0.0, -6, "a taiko drum hit on a slam word"),
    "drums": (s_drums, 0.25, -7, "a taiko fill (ta-ka-DUM) that lands on the cue"),
    # 2026-12-10, "Add sounds in your skills"
    "split": (s_split, 0.30, -13, "a Split Stack opens (v 1: closes)"),
    "check": (s_check, 0.06, -15, "a check mark draws on (List Tracker, Follow)"),
    "clock": (s_clock, 0.0, -17, "a countdown's last seconds (tick, tock)"),
    "timeup": (s_timeup, 0.0, -12, "the countdown reaches zero (ding-dong)"),
    # 2026-12-11, R30 glass UI style ("That style exactly i want")
    "glitch": (s_glitch, 0.12, -12, "a Glitch Cut (RGB slices) between two shots"),
    "island": (s_island, 0.0, -14, "a glass pill grows out of a drop (Island Pop, Glass Stack)"),
    # 2026-12-17, R31 pro editor pack ("Sfx"): the footage effects (fx_pro.py) and the UI kit (pro-kit.html)
    "sub": (s_sub, 0.0, -9, "a sub drop under a big type move (Stack ghost zoom, Split Reveal)"),
    "air": (s_airy, 0.16, -16, "a light word, inset or card slides in (short breath of air)"),
    "pixel": (s_pixel, 0.0, -16, "a pixel mosaic resolves (Mosaic Tiles, X-ray Flash start)"),
    "xray": (s_xray, 0.3, -13, "the X-ray Flash: a scan buzz that flashes white on the cue"),
    "dclick": (s_dclick, 0.0, -14, "a cursor double-clicks a chip or button"),
    "uiblip": (s_uiblip, 0.0, -15, "a tag, chip or sticker appears (a run steps up)"),
    "crack": (s_crack, 0.0, -10, "a split or a hard reveal lands"),
    "decode": (s_decode, 0.5, -17, "a headline scrambles and lands (Decode Headline; ends on the cue)"),
}
LEADS = {"riser", "reverse", "count", "lid", "decode"}     # sounds that build up to their cue: a hit may share it
RUNS = {"tick", "tap", "drop", "check", "island", "uiblip", "pixel"}                   # a run of these within 1 s steps in pitch


# ---------------------------------------------------------------- loudness (ITU-R BS.1770)
K_STAGES = (((1.53512485958697, -2.69169618940638, 1.19839281085285), (1.0, -1.69065929318241, 0.73248077421585)),
            ((1.0, -2.0, 1.0), (1.0, -1.99004745483398, 0.99007225036621)))


def k_weight(x):
    """K-weighting applied as a magnitude response in the frequency domain (power is what loudness needs)."""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    z = np.exp(-2j * np.pi * f / SR)
    h = np.ones_like(z)
    for b, a in K_STAGES:
        h *= (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * np.abs(h)[:, None], n, axis=0)


def block_loudness(x):
    y = k_weight(x)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    if len(y) < blk:
        y = np.pad(y, ((0, blk - len(y)), (0, 0)))
    ms = np.array([np.mean(np.sum(y[i:i + blk] ** 2, axis=1)) for i in range(0, len(y) - blk + 1, hop)])
    return -0.691 + 10 * np.log10(np.maximum(ms, 1e-12)), ms


def integrated(x):
    lk, ms = block_loudness(x)
    keep = lk > -70
    if not keep.any():
        return None
    rel = -0.691 + 10 * np.log10(np.mean(ms[keep])) - 10
    keep &= lk > rel
    return -0.691 + 10 * np.log10(np.mean(ms[keep])) if keep.any() else None


def momentary_max(x):
    return float(np.max(block_loudness(x)[0]))


# ---------------------------------------------------------------- io
def probe(path):
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True)
    try:
        info = json.loads(r.stdout)
        dur = float(info["format"]["duration"])
    except (json.JSONDecodeError, KeyError, ValueError):
        sys.exit(f"Could not read {path}. Is it a video file?")
    kinds = [s.get("codec_type") for s in info.get("streams", [])]
    if "video" not in kinds:
        sys.exit(f"{path} has no picture; sfx.py adds sound to a video.")
    return dur, "audio" in kinds


def read_audio(path, dur, has_audio):
    n = int(round(dur * SR))
    if not has_audio:
        return np.zeros((n, 2), np.float32)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    return np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:max(n, len(a))]


def write_wav(path, x, peak_db=-3.0):
    x = x / max(np.max(np.abs(x)), 1e-9) * 10 ** (peak_db / 20)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


# ---------------------------------------------------------------- cues
def parse_at(text):
    m = re.fullmatch(r"\s*([\d.]+)\s*=\s*([a-z]+)\s*(?:@\s*(-?[\d.]+))?\s*", text)
    if not m:
        sys.exit(f"--at {text!r}: write it as TIME=SOUND or TIME=SOUND@GAIN, e.g. 4.9=thud or 8.2=glass@-2")
    return {"t": float(m.group(1)), "sfx": m.group(2), "gain": float(m.group(3) or 0), "what": "by hand"}


def load_json(path, what):
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"Could not read the {what} {path}: {e}")
    return data.get("cuts", data) if isinstance(data, dict) else data


def broll_cues(plan):
    out, cuts = [], 0
    for c in plan:
        tr = c.get("transition", "cut")
        if c.get("layout") == "split":   # Split Stack: the example drops in, then lifts away
            out.append({"t": float(c["start"]), "sfx": "split", "gain": 0, "what": f"Split Stack opens: {Path(c['file']).name}"})
            out.append({"t": float(c["end"]), "sfx": "split", "v": 1, "gain": -4, "what": "Split Stack closes"})
        elif c.get("layout") == "stack":   # Triple Stack (R26): the panels land together
            out.append({"t": float(c["start"]), "sfx": "split", "gain": -2, "what": f"Triple Stack: {len(c.get('files', []))} clips"})
            if tr == "focus":
                out.append({"t": float(c["start"]) - 0.2, "sfx": "whoosh", "gain": -6, "what": "focus pull"})
        elif c.get("flick"):   # a 1-frame flick: a dry shutter click
            out.append({"t": float(c["start"]), "sfx": "shutter", "gain": -6, "what": f"flick: {Path(c['file']).name}"})
        elif tr in ("white", "flash"):
            out.append({"t": float(c["start"]), "sfx": "swish", "gain": 0, "what": f"dip to white into {Path(c['file']).name}"})
            out.append({"t": float(c["end"]), "sfx": "swish", "gain": -6, "what": "dip to white: back to the speaker"})   # R25/R26: a sound on every cut
        elif tr == "soft":
            out.append({"t": float(c["start"]), "sfx": "whoosh", "gain": -3, "what": f"dissolve into {Path(c['file']).name}"})
        elif tr == "focus":   # Focus Pull (R26): a soft air move through the defocus
            out.append({"t": float(c["start"]) - 0.2, "sfx": "whoosh", "gain": -6, "what": f"focus pull into {Path(c['file']).name}"})
            out.append({"t": float(c["end"]) - 0.2, "sfx": "whoosh", "gain": -9, "what": "focus pull: back to the speaker"})
        elif tr == "flashin":   # Flash In (R26: every flash-in cut lands on a hit)
            out.append({"t": float(c["start"]), "sfx": "impact", "gain": -4, "what": f"flash in: {Path(c['file']).name}"})
            out.append({"t": float(c["end"]), "sfx": "impact", "gain": -8, "what": "flash in: back to the speaker"})
        elif tr == "leak":   # Light Leak (R26): an air move rides the flare
            out.append({"t": float(c["start"]) - 0.25, "sfx": "whoosh", "gain": -4, "what": f"light leak into {Path(c['file']).name}"})
            out.append({"t": float(c["end"]) - 0.25, "sfx": "whoosh", "gain": -8, "what": "light leak: back to the speaker"})
        elif tr == "stripes":   # Stripe Wipe (R27): a swish as the stripes sweep in, a lighter one as they part
            out.append({"t": float(c["start"]) - 0.3, "sfx": "swish", "gain": -3, "what": f"stripe wipe into {Path(c['file']).name}"})
            out.append({"t": float(c["end"]) - 0.3, "sfx": "swish", "gain": -7, "what": "stripe wipe: back to the speaker"})
        else:
            cuts += 1
    return out, cuts


def broll_nat(plan, dur):
    """J-cut and L-cut sound (R25, 2026-12-10): a b-roll's own sound ("nat", dB under the voice) starts "j" seconds before
    its picture and lingers "l" seconds after the cut back. Stills, templates and slow-motion shots are skipped."""
    out, notes = [], []
    for c in plan:
        if c.get("nat") is None:
            continue
        f = Path(c["file"]); name = f.name
        if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            notes.append(f"{name}: a still or a rendered beat has no sound of its own; nat skipped"); continue
        if abs(float(c.get("speed", 1)) - 1) > 1e-3:
            notes.append(f"{name}: slow motion would stretch its sound; nat skipped"); continue
        j, l = max(0.0, float(c.get("j", 0))), max(0.0, float(c.get("l", 0)))
        s, e = float(c["start"]), float(c["end"])
        t0 = max(0.0, s - j); lead = s - t0
        src0 = float(c.get("in", 0)) - lead
        pre = max(0.0, -src0)                        # the clip starts too late for the whole lead: silence first
        length = min((e - s) + lead + l, dur - t0)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{max(0.0, src0):.3f}", "-t", f"{max(0.05, length - pre):.3f}",
                              "-i", str(f), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
        if not len(x) or np.max(np.abs(x)) < 1e-4:
            notes.append(f"{name}: the clip has no sound; nat skipped"); continue
        x = np.concatenate([np.zeros((int(round(pre * SR)), 2)), x])
        tt = np.arange(len(x)) / SR
        fin, fout = (min(lead, 0.25) if lead else 0.04), (max(0.12, 0.6 * l) if l else 0.08)
        env = np.clip(tt / fin, 0, 1) * np.clip((len(x) / SR - tt) / fout, 0, 1)
        x = x * (np.sin(env * np.pi / 2) ** 2)[:, None]
        out.append({"t": t0, "x": x / 10 ** (momentary_max(x) / 20), "gain": float(c["nat"]),
                    "what": f"{name} own sound" + (f", J-cut {lead:.2f} s" if lead else "") + (f", L-cut {l:.2f} s" if l else "")})
    return out, notes


def place(cues, dur):
    notes, kept = [], []
    for c in sorted(cues, key=lambda c: c["t"]):
        if c["sfx"] not in KIT:
            sys.exit(f"Unknown sound {c['sfx']!r}. The kit has: {', '.join(KIT)}.")
        if not 0 <= c["t"] < dur:
            notes.append(f"{c['t']:.2f} s {c['sfx']}: outside the video (0–{dur:.2f} s), skipped"); continue
        if kept and c["t"] - kept[-1]["t"] < MIN_GAP and not LEADS & {c["sfx"], kept[-1]["sfx"]}:   # a lead-in shares its hit
            notes.append(f"{c['t']:.2f} s {c['sfx']}: {c['t'] - kept[-1]['t']:.2f} s after {kept[-1]['sfx']}, skipped"); continue
        kept.append(c)
    # a run of ticks (taps, drops) steps in pitch
    run = 0
    for i, c in enumerate(kept):
        prev = next((p for p in reversed(kept[:i]) if p["sfx"] == c["sfx"]), None)
        if c["sfx"] in RUNS and prev and c["t"] - prev["t"] < 1.0:
            run = (run if kept[i - 1]["sfx"] == c["sfx"] else 0) + 1
        else:
            run = 0
        c["variant"] = run if c["sfx"] in RUNS else int(c.get("v", 0))   # "v": a sound's own variant (split 1 = close)
    beats = sum(1 for i, c in enumerate(kept) if i == 0 or c["t"] - kept[i - 1]["t"] > 0.6)   # a run of ticks is one beat
    if dur and beats / dur > MAX_RATE:
        notes.append(f"{beats} sound beats in {dur:.1f} s: keep SFX for structure (slams, dips, pills, logo), not every word")
    return kept, notes


def mix(base, cues, ref, level):
    out = base.copy()
    cache = {}
    for c in cues:
        key = (c["sfx"], c["variant"])
        if key not in cache:
            snd = KIT[c["sfx"]][0](c["variant"])
            cache[key] = snd / 10 ** (momentary_max(snd) / 20)      # loudest 400 ms at 0 LUFS
        snd = cache[key] * 10 ** ((ref + KIT[c["sfx"]][2] + c.get("gain", 0) + level) / 20)
        start = int(round((c["t"] - KIT[c["sfx"]][1]) * SR))
        if start < 0:
            snd, start = snd[-start:], 0
        end = min(len(out), start + len(snd))
        out[start:end] += snd[:end - start]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?"); ap.add_argument("out", nargs="?")
    ap.add_argument("--cues", action="append", default=[], metavar="FILE[@START]",
                    help="cue sheet from render.cjs; @START = where that render begins in this video")
    ap.add_argument("--offset", type=float, default=0.0, help="default START for --cues given without @")
    ap.add_argument("--broll", help="placements from broll.py --plan-out")
    ap.add_argument("--at", action="append", default=[], metavar="TIME=SOUND[@GAIN]")
    ap.add_argument("--level", type=float, default=0.0, help="raise or lower every sound (dB)")
    ap.add_argument("--no-master", action="store_true", help="keep the voice level as it is (no loudnorm)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stem", metavar="WAV", help="write only the placed sounds (no voice, no mastering) at their levels against "
                    "the video's voice: the SFX track of a Premiere or Resolve export (2026-12-14)")
    ap.add_argument("--kit", metavar="DIR", help="export the kit as WAV files")
    ap.add_argument("--preview", metavar="WAV", help="write every sound once, to listen to")
    a = ap.parse_args()

    if a.kit:
        d = Path(a.kit); d.mkdir(parents=True, exist_ok=True)
        meta = {}
        for name, (fn, hit, rel, use) in KIT.items():
            write_wav(d / f"nh-{name}.wav", fn(0))
            meta[name] = {"file": f"nh-{name}.wav", "hit_seconds": hit, "db_under_voice": -rel, "use": use}
        (d / "kit.json").write_text(json.dumps(meta, indent=2))
        print(f"{len(KIT)} sounds → {d}/ (hit_seconds = where the sound lands; line that point up with the event)")
        return
    if a.preview:
        parts = []
        for name, (fn, hit, rel, use) in KIT.items():
            s = fn(0); s = s / 10 ** (momentary_max(s) / 20) * 10 ** ((-18 + rel + 6) / 20)
            parts += [s, np.zeros((int(0.6 * SR), 2))]
            print(f"  {sum(len(p) for p in parts[:-2]) / SR:5.2f} s  {name:9s} {use}")
        write_wav(a.preview, np.concatenate(parts), peak_db=-6)
        print(f"wrote {a.preview}")
        return
    if not a.video or not (a.out or a.stem):
        sys.exit("Give a video and an output: sfx.py final.mp4 out.mp4 --cues ... (or --kit DIR / --preview kit.wav)")

    dur, has_audio = probe(a.video)
    cues = [parse_at(t) for t in a.at]
    for spec in a.cues:
        f, sep, off = spec.rpartition("@")
        if not sep or not re.fullmatch(r"-?[\d.]+", off):
            f, off = spec, a.offset
        off = float(off)
        for c in load_json(f, "cue sheet"):
            if "t" not in c or "sfx" not in c:
                sys.exit(f"{f}: each cue needs t and sfx: {c}")
            cues.append({"t": float(c["t"]) + off, "sfx": c["sfx"], "gain": float(c.get("gain", 0)), "what": c.get("what", "")})
    nat = []
    if a.broll:
        plan = load_json(a.broll, "b-roll plan")
        found, cuts = broll_cues(plan)
        cues += found
        nat, nat_notes = broll_nat(plan, dur)
        for n in nat_notes:
            print("note: " + n)
        cuts = sum(1 for c in plan if c.get("transition", "cut") not in ("white", "flash", "soft", "focus", "flashin", "leak", "stripes") and c.get("nat") is None
                   and c.get("layout") not in ("split", "stack") and not c.get("flick"))
        if cuts:
            print(f"note: {cuts} plain cut{'s' if cuts > 1 else ''} into b-roll left silent (natural cutaways); add one with --at, "
                  'or give the entry "nat" (with "j"/"l") for its own sound')
    if not cues and not nat:
        sys.exit("No sounds to place. Give --cues, --broll or --at.")
    kept, notes = place(cues, dur)
    for n in notes:
        print("note: " + n)

    base = read_audio(a.video, dur, has_audio)
    voice = integrated(base) if has_audio else None
    ref = voice if voice is not None else SILENT_REF
    print(f"{len(kept)} sound{'s' if len(kept) != 1 else ''}" + (f" and {len(nat)} b-roll sound{'s' if len(nat) != 1 else ''}" if nat else "")
          + f" on {Path(a.video).name} ({dur:.2f} s), "
          + (f"voice at {voice:.1f} LUFS" if voice is not None else f"no voice: sounds set against {SILENT_REF:g} LUFS, not mastered"))
    for c in kept:
        print(f"  {c['t']:6.2f}  {c['sfx']:9s} {KIT[c['sfx']][2] + c.get('gain', 0) + a.level:+.0f} dB  {c.get('what', '')}")
    for c in nat:
        print(f"  {c['t']:6.2f}  {'nat':9s} {c['gain'] + a.level:+.0f} dB  {c['what']}")
    if a.dry_run:
        return

    if a.stem:                                          # the sounds alone, for an editor's SFX track (2026-12-14)
        base = np.zeros_like(base)
    out = mix(base, kept, ref, a.level)
    for c in nat:                                       # the b-rolls' own sound, under the voice
        start = int(round(c["t"] * SR)); x = c["x"] * 10 ** ((ref + c["gain"] + a.level) / 20)
        end = min(len(out), start + len(x))
        out[start:end] += x[:end - start]
    if a.stem:
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le",
                            str(a.stem)], input=out.astype(np.float32).tobytes(), capture_output=True)
        if r.returncode:
            sys.exit("ffmpeg failed:\n" + r.stderr.decode(errors="replace")[-2000:])
        print(f"wrote {a.stem} (the sounds alone, peak {20 * np.log10(max(1e-9, np.max(np.abs(out)))):.1f} dBFS)")
        return
    master = voice is not None and not a.no_master
    if not master and np.max(np.abs(out)) > 0.89:        # keep a little headroom without a mastering pass
        out *= 0.89 / np.max(np.abs(out))
    af = ["-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:attack=1:release=60:level=disabled,aresample=48000"] if master else []
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(a.video), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", *af, "-c:a", "aac", "-b:a", "320k", "-ar", str(SR),
           "-shortest", "-movflags", "+faststart", str(a.out)]
    r = subprocess.run(cmd, input=out.astype(np.float32).tobytes(), capture_output=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr.decode(errors="replace")[-2000:])
    print(f"wrote {a.out}" + (" (mastered to -14 LUFS)" if master else ""))


if __name__ == "__main__":
    main()
