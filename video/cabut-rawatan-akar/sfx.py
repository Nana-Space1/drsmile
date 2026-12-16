"""Synthesised sound effects (pop / whoosh / ding) so every visual has a sound cue.

All sounds are generated here with numpy, so there are no third-party audio files to licence.
"""
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def _env(n, attack, decay):
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1) if attack > 0 else np.ones(n)
    return a * np.exp(-t / decay)


def pop(gain=0.5):
    """Short bubbly 'pop' for cards that scale in."""
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = 260 + 900 * np.exp(-t / 0.018)            # fast downward pitch sweep
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * _env(n, 0.002, 0.045)
    click = rng.standard_normal(n) * _env(n, 0.0005, 0.004) * 0.35
    return (body + click) * gain


def whoosh(dur=0.42, gain=0.38, lo=400, hi=4200):
    """Swept band-pass noise 'whoosh' for slides and transitions."""
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    # time-varying 2-pole resonator, centre frequency swept up then down
    p = np.linspace(0, 1, n)
    fc = lo + (hi - lo) * np.sin(np.pi * p) ** 1.5
    r = 0.985
    y1 = y2 = 0.0
    for i in range(n):
        c = 2 * r * np.cos(2 * np.pi * fc[i] / SR)
        y = x[i] + c * y1 - r * r * y2
        out[i] = y
        y2, y1 = y1, y
    out /= np.max(np.abs(out)) + 1e-9
    env = np.sin(np.pi * p) ** 2
    return out * env * gain


def ding(gain=0.32):
    """Bright two-note chime for the logo / end card."""
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f0, start, g in ((1318.5, 0.0, 1.0), (1975.5, 0.09, 0.8)):
        tt = np.clip(t - start, 0, None)
        e = np.where(t >= start, np.exp(-tt / 0.35) * np.clip(tt / 0.003, 0, 1), 0)
        s += g * e * (np.sin(2 * np.pi * f0 * tt) + 0.25 * np.sin(2 * np.pi * 2 * f0 * tt))
    return s / np.max(np.abs(s)) * gain


def render(events, total, path):
    """events: list of (time_seconds, samples). Writes a stereo 16-bit wav."""
    buf = np.zeros(int((total + 1.5) * SR))
    for t, snd in events:
        i = max(0, int(t * SR))
        j = min(len(buf), i + len(snd))
        buf[i:j] += snd[: j - i]
    buf = buf[: int(total * SR)]
    peak = np.max(np.abs(buf))
    if peak > 0.9:
        buf *= 0.9 / peak
    pcm = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


# ---- Style B (bold kinetic) ----
def slam(gain=0.7):
    """Low thump + short noise burst, for text that slams onto the screen."""
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t / 0.03)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.12)
    noise = rng.standard_normal(n)
    noise = np.convolve(noise, np.ones(12) / 12, mode="same") * _env(n, 0.0005, 0.03) * 1.4
    s = boom + noise
    return s / np.max(np.abs(s)) * gain


def tick(gain=0.5):
    """Bright marker 'tick' for checkboxes."""
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    blip = np.sin(2 * np.pi * (1800 + 1400 * np.exp(-t / 0.02)) * t) * _env(n, 0.001, 0.03)
    click = rng.standard_normal(n) * _env(n, 0.0003, 0.003) * 0.6
    return (blip + click) * gain


def shutter(gain=0.45):
    """Camera-shutter style double click for flash frames."""
    n = int(0.12 * SR)
    s = np.zeros(n)
    for start in (0, int(0.045 * SR)):
        m = n - start
        s[start:] += rng.standard_normal(m) * _env(m, 0.0003, 0.008)
    return s / np.max(np.abs(s)) * gain


# ---- Style C (fun) ----
def boing(gain=0.45):
    """Cartoon spring 'boing': pitch wobble with decay."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 220 + 160 * np.exp(-t / 0.12) * (1 + 0.5 * np.sin(2 * np.pi * 18 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.003, 0.16)
    s += 0.3 * np.sin(2 * 2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.003, 0.08)
    return s / np.max(np.abs(s)) * gain


def bloop(gain=0.45):
    """Bubbly upward 'bloop'."""
    n = int(0.14 * SR)
    t = np.arange(n) / SR
    f = 300 + 1500 * (t / t[-1]) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 0.6
    return s * gain


def sparkle(gain=0.3):
    """Twinkly ascending bell arpeggio."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k, f0 in enumerate((1568, 2093, 2637, 3136, 4186)):
        st = k * 0.055
        tt = np.clip(t - st, 0, None)
        s += np.where(t >= st, np.exp(-tt / 0.18), 0) * np.sin(2 * np.pi * f0 * tt)
    return s / np.max(np.abs(s)) * gain


def slide_whistle(gain=0.35, up=True, dur=0.38):
    """Slide-whistle sweep for the mascot popping up."""
    n = int(dur * SR)
    p = np.linspace(0, 1, n)
    f = 500 + 1100 * (p if up else 1 - p) ** 1.3
    vib = 1 + 0.02 * np.sin(2 * np.pi * 9 * p * dur)
    s = np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * np.sin(np.pi * p) ** 0.5
    s += 0.15 * rng.standard_normal(n) * np.sin(np.pi * p) * 0.2
    return s / np.max(np.abs(s)) * gain
