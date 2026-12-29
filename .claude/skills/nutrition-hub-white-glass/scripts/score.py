#!/usr/bin/env python3
"""
Original music for Nutrition Hub films, made in code, so there is no licence to check (owner, 2026-11-26: the
Winter Wellness reel, "no voice: text + music"; assets.mixkit.co is not reachable from the cloud environment).

A calm cinematic bed at 120 BPM, so every scene change on a whole or half second lands on a beat:
  pad    warm, detuned voices on each chord, slow attack and release, gently filtered
  pluck  a soft FM arpeggio in eighth notes through the main section (a second octave joins in the second half)
  bells  a high FM bell motif in the intro and the ending
  pulse  a soft sub on beats 1 and 3 from the first scene change until the ending
  swells a short reverse swell into each scene change and a low bloom on it (--cuts)
Everything goes through a stereo convolution hall. The ending resolves on C add9 and fades.

--mood drama (owner, 2026-12-03: "make background music more dramatic and intense"): the same 120 BPM grid, so cuts
still land on beats, in a dark cinematic style:
  strings  Am · F · Dm · E (harmonic minor, the E pulls back to A) on low, filtered string pads, over a low A drone
  ostinato a driving bass in sixteenth notes; its filter opens through the reel, and an octave-up line joins halfway
  drums    taiko-style hits, light in the first half; in the second half a fuller pattern, a snare on 2 and 4 and
           sixteenth hats; a taiko roll builds into the ending
  braams   a low brass-like blast where the main section starts, at the first cut after halfway, and at the ending
  hits     a reverse swell into every cut, then a sub boom and a big drum on it
  tension  high tremolo strings through the second half
The ending (F · E · Am) keeps a half-time drum to the last cut and fades.

--mood energy (owner, 2026-12-12: "Also add vfx and background sound", "To make video more energetic"): the same
120 BPM grid in a bright, driving club-pop style:
  drums    a four-on-the-floor kick, a clap on 2 and 4, offbeat open hats and sixteenth closed hats, from the first
           second (the hook) with the pads filtered; the filter opens into the main section
  bass     a pumping offbeat bass on the chord roots (Am · F · C · G), from the main section
  pads     wide pads that duck on every kick (the sidechain pump)
  pluck    a bright FM arpeggio in sixteenths through the main section; an octave lift joins in the second half
  hits     a noise riser into every cut, then a sub boom, a crash and a one-beat drop of the hats on it
The ending keeps the groove to the end, lands on Am with a last hit and fades.

--mood acoustic (owner, 2026-12-29: "Background music acoustic"): the same 120 BPM grid, played by a steel-string guitar made in code
(a plucked-string model with a wooden body, no samples, so no licence):
  guitar   C add9 · G · Am7 · F, fingerpicked from the first second, soft strums join in the second half
  bass     a round upright-style note on beats 1 and 3
  drums    light: a cajon thump on 1 and 3, a soft slap on 2 and 4, a shaker in eighths
  hits     a strum and a cajon thump on every cut, no riser
The ending rings out on C add9.
--mood acoustic-drama (owner, 2026-12-29: "more attention grabbing and dramatic"): the same guitar gone cinematic: Am · F · Dm · E, driving muted
eighths and hard strums, low strings, a taiko and a deep hit on every cut and punch, a silence before each punch.

--mood neon (owner, 2026-12-29: no guitar, "replace with other the suits the overall theme"; made for the blue and pink glass room): a dark, modern
synth track: Am · F · Dm · E on wide soft pads, a pulsing bass that ducks on the kick, a glassy arpeggio, a half-time beat (kick, a clap on 3, hats
with short rolls), a deep gliding sub; a silence and a hit on every punch.

--punches (owner, 2026-12-06: "USE INTENSE MUSIC FOR PUNCH LINES ALSO"): on each punch line the music itself hits.
The bed drops away for a breath (to -12 dB over the 0.45 s before), a reverse swell rises into the word, and on it
land a short braam on the chord's root, a string stab and a sub boom; the bed is back at once. Give the time the punch
word lands (the drum cue's time). calm: a swell and a soft bloom only. Keep 2.5 s or more between punches.
Output: 48 kHz stereo WAV at about -20 LUFS; sfx.py adds the sound effects and sets the final -14 LUFS.

    python3 score.py music.wav --dur 48 --cuts 5,12,19,26,33,40
    python3 score.py music.wav --dur 30 --cuts 6,12,18,24 --ending 24
    python3 score.py music.wav --dur 51 --cuts 1.6,8.1,14.75,25.2 --intro 1.6 --ending 44.4 --mood drama
    python3 score.py music.wav --dur 46 --cuts 3.05,5.65,10.3 --mood drama --punches 2.32,5.19,8.89,14.07
    python3 score.py music.wav --dur 80 --cuts 5.9,12.8,20.05 --intro 5.9 --ending 76 --mood energy --punches 4.56,24.65

Needs numpy and scipy.
"""
import argparse
import sys

import numpy as np

try:
    from scipy.signal import butter, fftconvolve, sosfilt
except ImportError:
    sys.exit("score.py needs scipy: pip install scipy")

SR = 48000
BPM = 120
BEAT = 60 / BPM
BAR = 4 * BEAT
# A minor, winter colour: Am9 · Fmaj7 · C add9 · G6, one bar each (MIDI notes)
CHORDS = {
    "Am9": [45, 52, 55, 59, 60], "Fmaj7": [41, 48, 52, 57, 64], "Cadd9": [48, 55, 62, 64, 67], "G6": [43, 50, 55, 59, 64],
}
ARP = {"Am9": [69, 72, 76, 71], "Fmaj7": [69, 72, 76, 77], "Cadd9": [67, 72, 74, 76], "G6": [67, 71, 74, 76]}
LOOP = ["Am9", "Fmaj7", "Cadd9", "G6"]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, r, sustain_n):
    """Attack a s, hold, release r s; n samples in total."""
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-3))
    rel_start = sustain_n / SR
    e = e * np.where(t > rel_start, np.exp(-(t - rel_start) / max(r, 1e-3)), 1)
    return e


def pad_note(f, dur, a=0.9, r=1.4, cutoff=1500, detune=(-0.07, 0.0, 0.07)):
    n = int((dur + r * 3) * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for k, cents in enumerate(detune):
        fd = f * 2 ** (cents / 12)
        v = np.zeros(n)
        for h in range(1, 13):
            fh = fd * h
            if fh > 9000:
                break
            v += np.sin(2 * np.pi * fh * t + h * 0.7 + k) * (1 / h) / (1 + (fh / cutoff) ** 2)
        p = (k - 1) * 0.45
        out[:, 0] += v * np.sqrt(0.5 * (1 - p)); out[:, 1] += v * np.sqrt(0.5 * (1 + p))
    return out * env_adsr(n, a, r, int(dur * SR))[:, None] * 0.12


def fm(f, dur, ratio, index, idecay, adecay, attack=0.004, amp=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    mod = index * np.exp(-t / idecay) * np.sin(2 * np.pi * f * ratio * t)
    v = np.sin(2 * np.pi * f * t + mod) * np.exp(-t / adecay) * np.minimum(1, t / attack)
    return v * amp


def sub_hit(f=55.0, dur=0.6, amp=0.32):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t / 0.035))) / SR
    return np.sin(ph) * np.exp(-t / 0.22) * np.minimum(1, t / 0.006) * amp


def swell(dur=0.7, seed=0, amp=0.05):
    """A soft reverse swell: filtered noise rising into the cut."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((np.log2(np.maximum(fr, 1) / 2500)) ** 2) / 2)
    x = np.fft.irfft(X, n)
    x /= np.abs(x).max() + 1e-9
    e = (np.arange(n) / n) ** 2.6
    return x * e * amp


def add(buf, sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    if sig.ndim == 1:
        l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
        sig = np.stack([sig * l, sig * r], 1)
    if i < 0:                                   # a sound that starts before 0 s (a swell into a hit in the first second): its tail
        sig, i = sig[-i:], 0
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def hall(seconds=2.8, seed=3):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t / 0.75)[:, None]
    k = 24
    ir = np.stack([np.convolve(ir[:, c], np.ones(k) / k, "same") for c in range(2)], 1)   # darker tail
    ir[: int(0.012 * SR)] = 0                                                           # pre-delay
    return ir / np.sqrt((ir ** 2).sum(0, keepdims=True))


# ---- --mood drama --------------------------------------------------------------------------------------------------
DRAMA = {"Am": [45, 52, 57, 60, 64], "F": [41, 48, 53, 57, 60], "Dm": [38, 50, 53, 57, 62], "E": [40, 52, 56, 59, 64]}
DROOT = {"Am": 45, "F": 41, "Dm": 38, "E": 40}          # the ostinato's root (A2, F2, D2, E2)
DLOOP = ["Am", "F", "Dm", "E"]


def _filt(x, fc, kind="lowpass", order=2):
    return sosfilt(butter(order, fc, btype=kind, fs=SR, output="sos"), x, axis=0)


def saw(f, n, detune=0.0, phase=0.0):
    t = np.arange(n) / SR
    return 2 * ((f * 2 ** (detune / 12) * t + phase) % 1) - 1


def bass_note(f, dur, cutoff, decay=0.11, amp=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = _filt(saw(f, n) + saw(f, n, 0.08, 0.3) + 0.6 * np.sin(np.pi * f * t), cutoff)
    return v * np.minimum(1, t / 0.003) * np.exp(-t / decay) * amp


def taiko(f0=90.0, dur=0.9, amp=0.5, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * np.exp(-t / 0.018))) / SR) * np.exp(-t / 0.3)
    skin = _filt(rng.standard_normal(n), 900) * np.exp(-t / 0.025) * 0.6
    return (body + skin) * np.minimum(1, t / 0.0015) * amp


def snare(amp=0.2, seed=0):
    rng = np.random.default_rng(100 + seed)
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    noise = _filt(rng.standard_normal(n), [1200, 7000], "bandpass") * np.exp(-t / 0.11)
    return (noise * 0.8 + np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.05) * 0.6) * np.minimum(1, t / 0.001) * amp


def hat(amp=0.03, seed=0):
    rng = np.random.default_rng(200 + seed)
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return _filt(rng.standard_normal(n), 7000, "highpass") * np.exp(-t / 0.018) * amp


def braam(m=33, dur=2.6, amp=0.5):
    """A low brass-like blast: root, octave and fifth on detuned saws; the filter opens at once and closes slowly."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = sum(saw(hz(x), n, d, (x + d) % 1) for x in (m, m + 12, m + 19) for d in (-0.1, 0.1)) / 6
    bright = np.exp(-t / 0.5) * np.minimum(1, t / 0.08)
    return (_filt(v, 220) * (1 - bright) + _filt(v, 1400) * bright) * np.minimum(1, t / 0.05) * np.exp(-t / 1.1) * amp


def tremolo(m, dur, amp=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = _filt(saw(hz(m), n, -0.06) + saw(hz(m), n, 0.06, 0.5), 3000)
    env = np.clip(np.minimum(t / 0.6, (dur - t) / 0.4), 0, 1)
    return v * (0.5 + 0.5 * np.cos(2 * np.pi * 8 * t)) ** 2 * env * amp


def stab(ms, dur=0.6, amp=0.06):
    """A short string stab: the chord's top notes an octave up on bright detuned saws, a fast attack and decay."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = sum(saw(hz(m + 12), n, d, (m + d) % 1) for m in ms for d in (-0.08, 0.08)) / (2 * len(ms))
    return _filt(v, 3500) * np.minimum(1, t / 0.008) * np.exp(-t / 0.22) * amp


def chord_at(t, intro, ending):
    """The drama chord under time t (the loop of bars from the intro; the ending's F · E · Am after it)."""
    if t < intro:
        return "Am"
    if t >= ending:
        return ["F", "E", "Am"][min(2, int((t - ending) // BAR))]
    return DLOOP[int((t - intro) // BAR) % 4]


def punch_layer(punches, intro, ending, N, mood="drama"):
    """The punch hits and the bed's gain (the breath before each one)."""
    hit, gain = np.zeros((N, 2)), np.ones(N)
    for i, p in enumerate(punches):
        a, b = int((p - 0.45) * SR), int((p - 0.12) * SR)
        c = int(p * SR)
        if a > 0 and c < N:
            gain[a:b] = np.minimum(gain[a:b], np.linspace(1, 0.25, b - a))
            gain[b:c] = np.minimum(gain[b:c], 0.25)
            r = int(0.006 * SR)
            gain[c:c + r] = np.minimum(gain[c:c + r], np.linspace(0.25, 1, r))
        add(hit, swell(0.6, seed=70 + i, amp=0.11 if mood == "drama" else 0.07), p - 0.6)
        if mood == "energy":                    # a kick, a clap, a crash and a bright stab on the word
            name = energy_chord(p, intro, ending)
            add(hit, kick(0.9), p); add(hit, clap(0.3, seed=60 + i), p)
            add(hit, crash(0.12, seed=i), p, pan=0.2 if i % 2 else -0.2)
            add(hit, stab(ENERGY[name], 0.5, 0.08), p, pan=-0.15 if i % 2 else 0.15)
            add(hit, sub_hit(41.2, 1.0, 0.3), p)
            continue
        if mood != "drama":
            add(hit, sub_hit(41.2, 1.0, 0.22), p)
            continue
        name = chord_at(p, intro, ending)
        add(hit, braam(DROOT[name] - 12, 1.5, 0.75), p)
        add(hit, stab(DRAMA[name][-3:], 0.6, 0.07), p, pan=0.2 if i % 2 else -0.2)
        add(hit, sub_hit(41.2, 1.2, 0.3), p)
    return hit, gain


def drama(dur, cuts, intro, ending, N):
    """The dark cinematic arrangement: returns the tonal layers and the drums (they get less hall)."""
    dry, drums = np.zeros((N, 2)), np.zeros((N, 2))
    mid = (intro + ending) / 2
    plan, t, k = [], intro, 0
    while t < ending - 1e-6:
        d = min(BAR, ending - t)
        plan.append((DLOOP[k % 4], t, d)); t += d; k += 1
    end_plan = [p for p in [("F", ending, BAR), ("E", ending + BAR, BAR), ("Am", ending + 2 * BAR, max(BAR, dur - ending - 2 * BAR))]
                if p[1] < dur]
    for name, t0, d in [("Am", 0.0, intro)] + plan + end_plan:            # strings
        for m in DRAMA[name]:
            add(dry, pad_note(hz(m), d, a=0.8 if t0 == 0 else 0.25, r=0.8, cutoff=1100), t0, gain=0.28)
    n = int(dur * SR)                                                     # low A drone, swelling in through the intro
    tt = np.arange(n) / SR
    add(dry, _filt(saw(55, n) + saw(55, n, 0.1, 0.5), 150) * np.clip(0.35 + 0.65 * tt / max(intro, 0.5), 0, 1) * 0.07, 0)
    pat = [0, 0, 12, 0, 0, 12, 0, 7, 0, 0, 12, 0, 7, 0, 12, 0]
    for name, t0, d in plan:                                              # ostinato
        cutoff = 600 + 1400 * float(np.clip((t0 - intro) / max(ending - intro, 1), 0, 1))
        for s in range(int(round(d / (BEAT / 4)))):
            x, vel = t0 + s * BEAT / 4, 1.0 if s % 4 == 0 else 0.7
            add(dry, bass_note(hz(DROOT[name] + pat[s % 16]), 0.22, cutoff, amp=0.11 * vel), x)
            if t0 >= mid and s % 2 == 0:
                add(dry, bass_note(hz(DROOT[name] + 24 + pat[s % 16]), 0.18, 2500, decay=0.07, amp=0.05 * vel), x,
                    pan=0.4 if s % 4 == 0 else -0.4)
    for name, t0, d in plan:                                              # drums
        second = t0 >= mid
        hits = {0: 1.0, 2: 0.45, 3: 0.6, 4: 0.9, 6: 0.5, 7: 0.65} if second else {0: 1.0, 3: 0.5, 4: 0.8}
        for e, v in hits.items():
            if e * BEAT / 2 < d:
                add(drums, taiko(88 if e % 4 == 0 else 120, amp=0.6 * v, seed=e), t0 + e * BEAT / 2, pan=0.15 * (e % 3 - 1))
        if second:
            for b in (1, 3):
                if b * BEAT < d:
                    add(drums, snare(0.28, seed=b), t0 + b * BEAT)
            for s in range(int(round(d / (BEAT / 4)))):
                add(drums, hat(0.05 if s % 2 else 0.03, seed=s), t0 + s * BEAT / 4, pan=0.3)
            for m in DRAMA[name][-2:]:
                add(dry, tremolo(m + 12, d), t0, pan=0.5 if m % 2 else -0.5)
    for s in range(16):                                                   # a taiko roll into the ending
        x = ending - BAR + s * BEAT / 4
        if x > intro:
            add(drums, taiko(110, 0.5, 0.12 + 0.4 * s / 15, seed=30 + s), x, pan=0.3 if s % 2 else -0.3)
    last = max(cuts) if cuts else dur
    x = ending
    while x < min(last, dur):                                             # half time to the last cut
        add(drums, taiko(80, amp=0.4, seed=50), x)
        x += BAR
    for i, c in enumerate(cuts):                                          # every cut: swell, boom, big drum
        add(dry, swell(0.9, seed=i, amp=0.08), c - 0.9)
        add(drums, sub_hit(41.2, 1.4, 0.34), c)
        add(drums, taiko(70, 1.2, 0.75, seed=10 + i), c)
    after = [c for c in cuts if c >= mid]
    for b in [intro, after[0] if after else None, ending]:
        if b is not None and b < dur:
            add(dry, braam(33, 2.6, 0.8), b)
    return dry, drums


# ---- --mood energy -------------------------------------------------------------------------------------------------
ENERGY = {"Am": [57, 60, 64, 69], "F": [53, 57, 60, 65], "C": [55, 60, 64, 67], "G": [55, 59, 62, 67]}
EROOT = {"Am": 33, "F": 29, "C": 36, "G": 31}           # the bass roots (A1, F1, C2, G1)
EARP = {"Am": [69, 72, 76, 81], "F": [69, 72, 77, 81], "C": [67, 72, 76, 79], "G": [67, 71, 74, 79]}
ELOOP = ["Am", "F", "C", "G"]


def energy_chord(t, intro, ending):
    if t < intro:
        return "Am"
    return ELOOP[int((t - intro) // BAR) % 4] if t < ending else "Am"


def kick(amp=0.8):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(48 * (1 + 2.6 * np.exp(-t / 0.03))) / SR) * np.exp(-t / 0.16)
    click = _filt(np.random.default_rng(7).standard_normal(n), 3000, "highpass") * np.exp(-t / 0.004) * 0.25
    return np.tanh((body + click) * 1.6) * np.minimum(1, t / 0.0008) * amp


def clap(amp=0.25, seed=0):
    rng = np.random.default_rng(300 + seed)
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    env = sum(np.exp(-np.clip(t - d, 0, None) / 0.006) * (t >= d) for d in (0.0, 0.011, 0.022)) / 3
    env = np.maximum(env, np.exp(-np.clip(t - 0.022, 0, None) / 0.12) * (t >= 0.022) * 0.7)
    return _filt(rng.standard_normal(n), [900, 6000], "bandpass") * env * amp


def open_hat(amp=0.05, seed=0):
    rng = np.random.default_rng(400 + seed)
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    return _filt(rng.standard_normal(n), 6500, "highpass") * np.exp(-t / 0.07) * np.minimum(1, t / 0.002) * amp


def crash(amp=0.1, seed=0):
    rng = np.random.default_rng(500 + seed)
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    return _filt(rng.standard_normal(n), 4500, "highpass") * np.exp(-t / 0.55) * np.minimum(1, t / 0.003) * amp


def riser(dur=1.2, seed=0, amp=0.09):
    """A noise riser whose band sweeps up into the cut."""
    rng = np.random.default_rng(600 + seed)
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out, k = np.zeros(n), 8
    for j in range(k):                                  # the band steps up in k slices, crossfaded by the envelope
        a, b = j * n // k, (j + 1) * n // k
        fc = 600 * (8000 / 600) ** (j / (k - 1))
        out[a:b] = _filt(x, [fc * 0.6, min(fc * 1.6, 20000)], "bandpass")[a:b]
    return out * (np.arange(n) / n) ** 2.2 * amp


def energy(dur, cuts, intro, ending, N):
    """The driving arrangement: returns the tonal layers (sidechained) and the drums."""
    dry, drums = np.zeros((N, 2)), np.zeros((N, 2))
    mid = (intro + ending) / 2
    plan, t, k = [], intro, 0
    while t < ending - 1e-6:
        d = min(BAR, ending - t)
        plan.append((ELOOP[k % 4], t, d)); t += d; k += 1
    tail = [("Am", ending, max(BAR, dur - ending))] if ending < dur else []
    pads = np.zeros((N, 2))
    for name, t0, d in [("Am", 0.0, intro)] + plan + tail:            # pads
        for m in ENERGY[name]:
            add(pads, pad_note(hz(m), d, a=0.05, r=0.5, cutoff=2400, detune=(-0.1, 0.0, 0.1)), t0, gain=0.3)
    if intro > 0.3:                                                    # the hook: pads filtered, opening into the main section
        i0 = int(intro * SR)
        pre = _filt(pads[:i0], 700)
        x = np.linspace(0, 1, i0)[:, None] ** 2
        pads[:i0] = pre * (1 - x) + pads[:i0] * x
    for name, t0, d in plan:                                           # pumping offbeat bass
        for s in range(int(round(d / (BEAT / 2)))):
            if s % 2:
                add(dry, bass_note(hz(EROOT[name] + 12), BEAT / 2 * 0.9, 900, decay=0.14, amp=0.16), t0 + s * BEAT / 2)
    pat = [0, 1, 2, 3, 2, 1, 3, 2, 0, 2, 1, 3, 2, 3, 1, 2]
    for name, t0, d in plan:                                           # bright pluck in sixteenths
        for s in range(int(round(d / (BEAT / 4)))):
            tt, m = t0 + s * BEAT / 4, EARP[name][pat[s % 16]]
            vel = 1.0 if s % 4 == 0 else 0.65
            add(dry, fm(hz(m), 0.5, 2.0, 2.4, 0.06, 0.16, amp=0.045 * vel), tt, pan=0.4 * np.sin(s * 1.3))
            if tt >= mid and s % 2 == 0:
                add(dry, fm(hz(m + 12), 0.4, 3.0, 1.4, 0.05, 0.12, amp=0.02 * vel), tt, pan=-0.35 * np.sin(s * 0.9))
    kicks, x = [], 0.0                                                 # drums from the first second
    end_drums = dur - 1.0
    while x < end_drums:
        kicks.append(x); x += BEAT
    for i, kx in enumerate(kicks):
        add(drums, kick(0.75 if kx >= intro else 0.55), kx)
        if i % 2:
            add(drums, clap(0.26 if kx >= intro else 0.18, seed=i % 5), kx)
        add(drums, open_hat(0.045 if kx >= intro else 0.03, seed=i % 7), kx + BEAT / 2, pan=0.25)
        if kx >= intro:
            for s in (1, 3):
                add(drums, hat(0.035 if kx >= mid else 0.022, seed=s + i % 3), kx + s * BEAT / 4, pan=-0.25)
    pump = np.ones(N)                                                  # the sidechain: pads and bass duck on each kick
    for kx in kicks:
        a = int(kx * SR); n = min(int(BEAT * SR), N - a)
        if n > 0:
            tt = np.arange(n) / SR
            pump[a:a + n] = np.minimum(pump[a:a + n], 1 - 0.65 * np.exp(-tt / 0.09) * np.minimum(1, tt / 0.004 + 0.3))
    dry = (dry + pads) * pump[:, None]
    for i, c in enumerate(cuts):                                       # every cut: riser, boom, crash
        add(dry, riser(1.0, seed=i, amp=0.07), c - 1.0, pan=0.2 if i % 2 else -0.2)
        add(drums, sub_hit(41.2, 1.2, 0.3), c)
        add(drums, crash(0.09, seed=i), c, pan=0.3 if i % 2 else -0.3)
    if ending < dur - 0.5:
        add(drums, crash(0.12, seed=99), ending); add(drums, sub_hit(41.2, 1.6, 0.32), ending)
    return dry, drums


# ---- --mood acoustic -----------------------------------------------------------------------------------------------
GUITAR = {"C": [48, 52, 55, 62, 64], "G": [43, 50, 55, 59, 67], "Am": [45, 52, 57, 60, 67], "F": [41, 48, 57, 60, 67]}
GLOOP = ["C", "G", "Am", "F"]
_STRING = {}


def string(m, dur=2.4, bright=0.5, seed=0):
    """One plucked steel string (Karplus-Strong): a burst of noise going round a loop as long as the note's wave, losing its top as it rings"""
    key = (m, dur, bright, seed % 3)
    if key in _STRING:
        return _STRING[key]
    from scipy.signal import lfilter
    f, n = hz(m), int(dur * SR)
    rng = np.random.default_rng(1000 + m * 7 + seed % 3)
    d = SR / f - 0.5                                         # the averaging filter in the loop is half a sample late
    k = int(d); fr = d - k
    g = 10 ** (-3 * (1 / f) / (3.4 * (110 / f) ** 0.45))     # the ring time: low strings longer
    x = np.zeros(n); b = rng.uniform(-1, 1, k)
    b = _filt(np.tile(b, 3), 1200 + 6500 * bright)[k:2 * k]
    p = max(1, int(k * 0.17)); b = b - np.roll(b, p)         # plucked near the bridge, not in the middle
    x[:k] = b - b.mean()
    a = np.zeros(k + 3); a[0] = 1                            # y[t] = x[t] + g * (y[t-k] and its neighbours, fractional and averaged)
    a[k] -= g * (1 - fr) * 0.5; a[k + 1] -= g * 0.5; a[k + 2] -= g * fr * 0.5
    y = lfilter([1.0], a, x)
    body = _filt(y, [90, 130], "bandpass", 1) * 0.7 + _filt(y, [190, 260], "bandpass", 1) * 0.5      # the wooden box
    y = _filt(y * 0.8 + body, 70, "highpass")
    y *= np.minimum(1, np.arange(n) / (0.0015 * SR)) * np.clip((n - np.arange(n)) / (0.12 * SR), 0, 1)
    y /= np.abs(y).max() + 1e-9
    _STRING[key] = y
    return y


def strum(name, up=False, amp=0.1, seed=0, dur=1.6):
    ms = GUITAR[name][::-1][:4] if up else GUITAR[name]
    n = int((dur + 0.1) * SR); out = np.zeros(n)
    for i, m in enumerate(ms):
        s = string(m, dur, 0.55, seed + i); j = int(i * (0.011 if up else 0.016) * SR)
        out[j:j + len(s)] += s[:n - j] * amp * (0.85 if up else 1)
    return out


def acoustic(dur, cuts, intro, ending, N):
    """Fingerpicking, soft strums, an upright bass and a light cajon. Returns the strings and the drums."""
    dry, drums = np.zeros((N, 2)), np.zeros((N, 2))
    rng = np.random.default_rng(12); mid = (intro + ending) / 2; pick = [0, 2, 3, 4, 1, 3, 2, 4]
    t, k = 0.0, 0
    while t < ending - 1e-6:
        name = GLOOP[k % 4]; c = GUITAR[name]; d = min(BAR, ending - t)
        for s in range(int(round(d / (BEAT / 2)))):
            tt = max(0.0, t + s * BEAT / 2 + rng.normal(0, 0.005)); v = (0.17 if s % 4 == 0 else 0.12) * rng.uniform(0.88, 1.1)      # a hand, not a machine
            add(dry, string(c[pick[s % 8]], 2.4, 0.5 if s % 4 else 0.65, s + k) * v, tt, pan=-0.22)
            if tt >= mid and s % 8 in (0, 3, 6, 7):
                add(dry, strum(name, s % 8 in (3, 7), 0.055, s) * rng.uniform(0.9, 1.1), tt, pan=0.35)
            if t >= intro - 1e-6:
                add(drums, _filt(hat(0.02 if s % 2 else 0.012, seed=s % 5), 9000), tt, pan=0.3)
                if s % 4 == 0:
                    add(drums, sub_hit(62.0, 0.26, 0.17), t + s * BEAT / 2)
                    add(dry, _filt(string(c[0] - 12 if c[0] >= 45 else c[0], 1.0, 0.1, 1), 420) * 0.26, t + s * BEAT / 2)
                if s % 4 == 2:
                    add(drums, _filt(snare(0.05, seed=s % 3), 2600), t + s * BEAT / 2, pan=-0.1)
        t += d; k += 1
    for i, c in enumerate(cuts):
        name = GLOOP[int(c // BAR) % 4]
        add(dry, strum(name, False, 0.09, i, 2.2), c, pan=0.2 if i % 2 else -0.2); add(drums, sub_hit(55.0, 0.4, 0.2), c)
    add(dry, strum("C", False, 0.16, 5, 3.6), ending)
    for i, m in enumerate((60, 64, 67, 72)):
        add(dry, string(m, 3.0, 0.45, i) * 0.11, ending + (i + 2) * BEAT, pan=0.2 * (i - 1.5) / 1.5)
    return dry, drums


def acoustic_drama(dur, cuts, intro, ending, N):
    """A driving minor-key guitar over low strings and big drums. Returns the strings and the drums."""
    dry, drums = np.zeros((N, 2)), np.zeros((N, 2)); rng = np.random.default_rng(5); mid = (intro + ending) / 2; t, k = 0.0, 0
    while t < dur - 1e-6:
        name = DLOOP[k % 4] if t < ending else "Am"; c = DRAMA[name]; d = min(BAR, (ending if t < ending else dur) - t); big = t >= mid; go = t >= intro - 1e-6
        for m in c[:3]:
            add(dry, pad_note(hz(m), d, a=0.3, r=0.7, cutoff=1000), t, gain=0.24 if go else 0.16)
        for s in range(int(round(d / (BEAT / 2)))):
            tt = max(0.0, t + s * BEAT / 2 + rng.normal(0, 0.004)); acc = s % 8 in (0, 3, 6)
            low = string(c[0], 0.9 if acc else 0.30, 0.7 if acc else 0.25, s)          # muted eighths, three accents a bar
            add(dry, low * (0.25 if acc else 0.15), tt, pan=-0.3)
            add(dry, string(c[[2, 3, 4, 3, 2, 4, 3, 4][s % 8]] + (12 if big and s % 2 else 0), 1.6, 0.6, s + k) * 0.10 * rng.uniform(0.9, 1.1), tt, pan=0.3)
            if go and acc:
                for j, m in enumerate(c):
                    add(dry, string(m, 1.3, 0.75, s + j) * (0.075 if big else 0.055), tt + j * 0.012, pan=0.15 - 0.3 * (s % 2))
            if go and s % 8 in ((0, 3, 4, 6) if big else (0, 4)):
                add(drums, taiko(88 if s % 4 == 0 else 118, amp=0.5 if s % 4 == 0 else 0.28, seed=s), tt, pan=0.12 * (s % 3 - 1))
            if go and s % 4 == 2:
                add(drums, _filt(snare(0.13 if big else 0.07, seed=s), 3800), tt)
        t += d; k += 1
    for i, c in enumerate(cuts):
        add(dry, swell(0.9, seed=i, amp=0.09), c - 0.9); add(drums, sub_hit(41.2, 1.4, 0.34), c); add(drums, taiko(70, 1.2, 0.8, seed=10 + i), c)
    return dry, drums


def sub808(m, dur=1.4, amp=0.4):
    """a deep sub note that starts a fifth higher and slides down in 40 ms"""
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m) * (1 + 0.5 * np.exp(-t / 0.04))
    x = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, t / 0.003) * np.exp(-t / (dur * 0.38)) * np.clip((dur - t) / 0.08, 0, 1)
    return x * amp


def neon(dur, cuts, intro, ending, N):
    """A dark synth pulse with a half-time beat. Returns the tonal layers (ducked by the kick) and the drums."""
    dry, drums = np.zeros((N, 2)), np.zeros((N, 2)); mid = (intro + ending) / 2; kicks, t, k = [], 0.0, 0
    while t < dur - 1e-6:
        name = DLOOP[k % 4] if t < ending else "Am"; c = DRAMA[name]; stop = ending if t < ending else dur; d = min(BAR, stop - t); go, big = t >= intro - 1e-6, t >= mid
        for i, m in enumerate(c[1:]):
            add(dry, pad_note(hz(m), d, a=0.12, r=0.5, cutoff=2800 if go else 1500, detune=(-0.12, 0.0, 0.12)), t, pan=(-0.5, 0.5, -0.2, 0.2)[i % 4], gain=0.26)
        cut = 900 + 2100 * float(np.clip((t - intro) / max(ending - intro, 1), 0, 1))
        for s in range(int(round(d / (BEAT / 4)))):
            x = t + s * BEAT / 4
            if s % 2 == 0:
                add(dry, bass_note(hz(DROOT[name]), 0.2, cut, decay=0.1, amp=0.15 if s % 4 else 0.10), x)
            m = c[[4, 2, 3, 4, 3, 2, 4, 3][s % 8]] + 12
            add(dry, fm(hz(m), 0.5, 2.0, 2.4, 0.07, 0.18, amp=(0.085 if s % 4 == 0 else 0.06) * (1.2 if big else 1) * (1 if go else 0.7)), x, pan=0.55 * np.sin(s * 1.3))
            if s % 2 == 0 or (big and s in (13, 15)):                       # hats, a short roll at the end of the bar
                add(drums, hat(0.15 if s % 4 == 2 else 0.09, seed=s), x, pan=0.3)
        for b in ((0, 1.5, 2.5) if go else (0,)):                           # half-time: kick on 1, the "and" of 2, the "and" of 3; clap on 3
            if b * BEAT < d:
                kicks.append(t + b * BEAT); add(drums, kick(0.42 if go else 0.28), t + b * BEAT)
        if d >= 2 * BEAT:
            add(drums, clap(0.42 if go else 0.2, seed=k), t + 2 * BEAT)
        add(drums, sub808(DROOT[name] - 12 if DROOT[name] > 40 else DROOT[name], min(1.5, d), 0.2 if go else 0.13), t)
        t += d; k += 1
    pump = np.ones(N)
    for x in kicks:
        a = int(x * SR); n = min(int(0.4 * SR), N - a)
        if n > 0:
            pump[a:a + n] = np.minimum(pump[a:a + n], 1 - 0.6 * np.exp(-np.arange(n) / SR / 0.1))
    dry *= pump[:, None]
    for i, x in enumerate(cuts):
        add(dry, riser(0.9, seed=i, amp=0.05), x - 0.9, pan=0.2 if i % 2 else -0.2); add(drums, sub_hit(41.2, 1.3, 0.3), x); add(drums, crash(0.07, seed=i), x)
    return dry, drums


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--dur", type=float, default=48.0)
    ap.add_argument("--cuts", default="5,12,19,26,33,40", help="scene changes in seconds (swell into each, bloom on it)")
    ap.add_argument("--ending", type=float, help="when the ending starts (default: the last cut)")
    ap.add_argument("--intro", type=float, help="when the main section starts (default: the first cut)")
    ap.add_argument("--mood", choices=["calm", "drama", "energy", "acoustic", "acoustic-drama", "neon"], default="calm",
                    help="calm bed (default), dark cinematic drama, a bright driving energy beat, or a fingerpicked acoustic guitar")
    ap.add_argument("--punches", default="", help="punch lines in seconds: the bed breathes out, then a braam and stab land")
    a = ap.parse_args()
    cuts = [float(c) for c in a.cuts.split(",") if c.strip()]
    punches = sorted(float(c) for c in a.punches.split(",") if c.strip())
    intro = a.intro if a.intro is not None else (cuts[0] if cuts else 4.0)
    ending = a.ending if a.ending is not None else (cuts[-1] if cuts else a.dur - 8)
    N = int((a.dur + 3) * SR)
    mix = np.zeros((N, 2))
    if a.mood == "acoustic":
        dry, drums = acoustic(a.dur, cuts, intro, ending, N); h = hall(1.3)
        for p in punches:                                      # a big strum on the word
            add(dry, strum(GLOOP[int(p // BAR) % 4], False, 0.13, 3, 2.0), p); add(drums, sub_hit(55.0, 0.5, 0.25), p)
        wet = np.stack([fftconvolve(dry[:, ch] + drums[:, ch] * 0.4, h[:, ch])[:N] * 0.16 for ch in range(2)], 1)
        out = _filt(dry + drums + wet, 45, "highpass")
        return master(a, out / (np.abs(out).max() + 1e-9), cuts, ending, drive=1.1)
    if a.mood in ("acoustic-drama", "neon"):
        dry, drums = (neon if a.mood == "neon" else acoustic_drama)(a.dur, cuts, intro, ending, N); h = hall(2.0)
        out = (dry + drums) * 0.9 + np.stack([fftconvolve(dry[:, ch] + drums[:, ch] * 0.6, h[:, ch])[:N] * 0.22 for ch in range(2)], 1)
        if punches:
            hit, gain = punch_layer(punches, intro, ending, N); gain = np.where(gain < 1, np.maximum(gain - 0.17, 0.05), 1)      # nearly silent: the word drops into a hole
            out = out * gain[:, None] + hit * 0.95
        out = _filt(out, 35, "highpass")
        return master(a, out / (np.abs(out).max() + 1e-9), cuts, ending, drive=1.3)
    if a.mood == "energy":
        dry, drums = energy(a.dur, cuts, intro, ending, N)
        h = hall(1.6)
        wet = np.stack([fftconvolve(dry[:, ch], h[:, ch])[:N] * 0.18 + fftconvolve(drums[:, ch], h[:, ch])[:N] * 0.06
                        for ch in range(2)], 1)
        out = dry + drums + wet
        if punches:
            hit, gain = punch_layer(punches, intro, ending, N, "energy")
            out = out * gain[:, None] + hit
            print(f"punches: {', '.join(f'{p:g}' for p in punches)} s (breath, swell, kick, clap, crash, stab)")
        out = _filt(out, 30, "highpass")
        return master(a, out / (np.abs(out).max() + 1e-9), cuts, ending, drive=1.5)
    if a.mood == "drama":
        dry, drums = drama(a.dur, cuts, intro, ending, N)
        h = hall(2.4)
        wet = np.stack([fftconvolve(dry[:, ch], h[:, ch])[:N] * 0.30 + fftconvolve(drums[:, ch], h[:, ch])[:N] * 0.16
                        for ch in range(2)], 1)
        out = (dry + drums) * 0.85 + wet
        if punches:
            hit, gain = punch_layer(punches, intro, ending, N)
            hw = np.stack([fftconvolve(hit[:, ch], h[:, ch])[:N] * 0.22 for ch in range(2)], 1)
            out = out * gain[:, None] + hit * 0.85 + hw
            print(f"punches: {', '.join(f'{p:g}' for p in punches)} s (breath, swell, braam, stab, sub)")
        out = _filt(out, 35, "highpass")
        return master(a, out / (np.abs(out).max() + 1e-9), cuts, ending, drive=1.3)   # headroom first: keep the hits

    # pad: Am9 through the intro, then the loop, then F · G · C add9 to resolve
    plan = [("Am9", 0.0, intro)]
    t = intro
    k = 0
    while t < ending - 1e-6:
        d = min(BAR, ending - t)
        plan.append((LOOP[k % 4], t, d)); t += d; k += 1
    end_plan = [("Fmaj7", ending, BAR), ("G6", ending + BAR, BAR), ("Cadd9", ending + 2 * BAR, max(BAR, a.dur - ending - 2 * BAR))]
    plan += [p for p in end_plan if p[1] < a.dur]
    for name, t0, d in plan:
        for m in CHORDS[name]:
            add(mix, pad_note(hz(m), d, a=0.9 if t0 == 0 else 0.35, r=1.6 if name == "Cadd9" else 1.0), t0, gain=0.9)

    # pluck arpeggio: eighth notes from the intro to the last bar before the resolve
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for name, t0, d in plan:
        if t0 < intro or t0 >= ending + 2 * BAR:
            continue
        steps = int(round(d / (BEAT / 2)))
        for s in range(steps):
            m = ARP[name][pat[s % 8]]
            tt = t0 + s * BEAT / 2
            vel = 0.75 + 0.25 * (s % 2 == 0)
            add(mix, fm(hz(m), 1.2, 2.0, 2.2, 0.12, 0.45, amp=0.07 * vel), tt, pan=0.35 * np.sin(s * 0.9))
            if tt >= (intro + ending) / 2 and s % 2 == 0:                 # the second half lifts an octave
                add(mix, fm(hz(m + 12), 1.0, 2.0, 1.6, 0.1, 0.35, amp=0.03), tt, pan=-0.3 * np.sin(s * 0.7))

    # bells: intro motif and the ending
    for tt, m in [(0.5, 76), (1.5, 81), (2.5, 83), (3.0, 79), (3.5, 76), (4.25, 74)]:
        if tt < intro:
            add(mix, fm(hz(m), 3.2, 3.5, 2.6, 0.7, 1.6, amp=0.06), tt, pan=0.2 * np.sin(tt * 3))
    for i, m in enumerate([79, 84, 86, 88, 91]):
        tt = ending + 2 * BAR + i * BEAT
        if tt < a.dur - 0.5:
            add(mix, fm(hz(m), 3.5, 3.5, 2.4, 0.8, 1.8, amp=0.055), tt, pan=0.25 * (i - 2) / 2)

    # pulse: soft sub on beats 1 and 3 through the main section
    tt = intro
    while tt < ending + BAR:
        add(mix, sub_hit(55.0, 0.55, 0.16), tt)
        tt += 2 * BEAT

    # scene changes: a swell into the cut and a low bloom on it
    for i, c in enumerate(cuts):
        add(mix, swell(0.7, seed=i, amp=0.06), c - 0.7)
        add(mix, sub_hit(41.2, 1.2, 0.26), c)

    # hall, master
    if punches:
        hit, gain = punch_layer(punches, intro, ending, N, "calm")
        mix = mix * gain[:, None] + hit
    wet = np.stack([fftconvolve(mix[:, ch], hall()[:, ch])[:N] for ch in range(2)], 1)
    master(a, mix * 0.82 + wet * 0.34, cuts, ending)


def master(a, out, cuts, ending, drive=1.4):
    n_end = int(a.dur * SR)
    out = out[:n_end]
    fade = int(2.5 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.6
    out = np.tanh(out * drive) / drive
    rms = np.sqrt((out ** 2).mean())
    out *= 10 ** (-21 / 20) / max(rms, 1e-9)                   # about -20 LUFS for a soft bed
    peak = np.abs(out).max()
    if peak > 0.9:
        out *= 0.9 / peak
    import wave
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f"wrote {a.out}: {a.dur:.1f} s, {BPM} BPM, {a.mood}, cuts {cuts}, ending {ending:.1f} s")


if __name__ == "__main__":
    main()
