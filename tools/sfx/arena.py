"""The arena abilities' own sounds, made from noise and tones here (user 2026-12-29: the assault "hoert sich voll
lame an", a blade needs a whoosh, the steady beam a better sound). Writes game/assets/sounds/arena/*.ogg.

    python tools/sfx/arena.py            (needs numpy, and ffmpeg as tools/voice/robot.py finds it)
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "voice")]
import godot_import
from robot import find_ffmpeg

OUT = os.path.join(HERE, "..", "..", "game", "assets", "sounds", "arena")
SR = 44100
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def noise(sec):
    return rng.standard_normal(int(sec * SR))


def band(x, lo, hi, steep=4):
    """A fixed band of x, with soft shoulders."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt((1 + (lo / f) ** (2 * steep)) * (1 + (f / hi) ** (2 * steep))), len(x))


def sweep(x, centre, width=0.5):
    """x through a band whose middle (Hz over time) wanders: a state variable filter."""
    low = bp = 0.0
    out = np.empty_like(x)
    g = np.tan(np.pi * np.clip(centre, 20, SR * 0.45) / SR)
    for i in range(len(x)):
        a = g[i]
        h = (x[i] - low - (width + a) * bp) / (1 + a * (a + width))
        bp += a * h
        out[i] = bp
        b = bp
        low += a * b
        bp += a * h
    return out


def env(sec, points):
    """Straight lines between (second, level) points."""
    return np.interp(t(sec), [p[0] for p in points], [p[1] for p in points])


def tone(freq, shape="sine"):
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) if shape == "sine" else 2 * ((phase / (2 * np.pi)) % 1) - 1


def const(sec, hz):
    return np.full(int(sec * SR), float(hz))


def drive(x, much):
    return np.tanh(x * much) / np.tanh(much)


def unit(x):
    return x / max(1e-9, np.abs(x).max())


def tail(x, sec=0.35, level=0.18):
    """A little of the open air round it."""
    decay = noise(sec) * np.exp(-t(sec) * 11)
    n = len(x) + len(decay)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(band(decay, 200, 5000), n), n)
    return unit(np.pad(x, (0, len(decay)))) + level * unit(wet)


def blade():
    s = 0.5
    air = sweep(noise(s), env(s, [(0, 350), (0.1, 700), (0.2, 3600), (0.3, 1500), (s, 400)]), 0.55) * env(s, [(0, 0), (0.08, .15), (0.19, 1), (0.26, .5), (s, 0)])
    edge = sum(np.sin(2 * np.pi * f * t(s)) * a for f, a in [(2130, 1), (3370, .7), (5210, .5)]) * env(s, [(0, 0), (0.16, 0), (0.19, 1), (0.3, .25), (s, 0)])
    body = band(noise(s), 60, 190) * env(s, [(0, 0), (0.12, .3), (0.2, 1), (0.3, 0), (s, 0)])
    return tail(unit(air) + 0.07 * unit(edge) + 0.45 * unit(body), level=0.1)


def charge():
    s = 1.35
    up = env(s, [(0, 38), (0.12, 62), (0.75, 118), (s, 70)])
    engine = drive(tone(up, "saw") + 0.8 * tone(up * 1.503, "saw") + 0.6 * tone(up * 0.5), 2.2)
    engine = band(engine, 35, 1500) * env(s, [(0, 0), (0.03, 1), (0.8, .9), (s, 0)])
    jet = sweep(noise(s), env(s, [(0, 300), (0.18, 1900), (0.8, 1100), (s, 300)]), 0.8) * env(s, [(0, 0), (0.05, 1), (0.8, .7), (s, 0)])
    thump = np.sin(2 * np.pi * np.cumsum(env(s, [(0, 130), (0.12, 42), (s, 30)])) / SR) * np.exp(-t(s) * 9)
    rattle = band(noise(s), 1800, 5200) * (0.5 + 0.5 * tone(const(s, 27), "saw")) ** 3 * env(s, [(0, 0), (0.1, .6), (0.8, .5), (s, 0)])
    return tail(0.9 * unit(engine) + 0.75 * unit(jet) + 1.1 * thump + 0.22 * unit(rattle))


def step():
    s = 0.5
    jet = sweep(noise(s), env(s, [(0, 2600), (0.12, 1300), (s, 350)]), 0.6) * env(s, [(0, 0), (0.012, 1), (0.18, .55), (s, 0)])
    thump = np.sin(2 * np.pi * np.cumsum(env(s, [(0, 170), (0.1, 60), (s, 40)])) / SR) * np.exp(-t(s) * 16)
    return tail(unit(jet) + 0.8 * thump, level=0.12)


def leap():
    s = 1.0
    springs = np.sin(2 * np.pi * np.cumsum(env(s, [(0, 70), (0.09, 210), (0.2, 90), (s, 50)])) / SR) * env(s, [(0, 0), (0.02, 1), (0.25, .2), (0.4, 0), (s, 0)])
    jet = sweep(noise(s), env(s, [(0, 500), (0.12, 2400), (0.5, 1200), (s, 500)]), 0.6) * env(s, [(0, 0), (0.05, 1), (0.4, .5), (s, 0)])
    clank = sum(np.sin(2 * np.pi * f * t(s)) * a for f, a in [(431, 1), (977, .6), (1613, .4)]) * np.exp(-t(s) * 26)
    return tail(unit(jet) + 0.9 * springs + 0.35 * unit(clank))


def wall():
    s = 1.0
    grind = band(noise(s), 90, 900) * (0.6 + 0.4 * tone(const(s, 34), "saw")) * env(s, [(0, 0), (0.03, 1), (0.3, .8), (0.36, 0), (s, 0)])
    slam_t = np.maximum(0, t(s) - 0.31)
    slam = np.where(t(s) >= 0.31, (np.sin(2 * np.pi * 52 * slam_t) + 0.5 * np.sin(2 * np.pi * 173 * slam_t) + 0.3 * np.sin(2 * np.pi * 611 * slam_t)) * np.exp(-slam_t * 9), 0)
    crack = np.where(t(s) >= 0.31, noise(s) * np.exp(-slam_t * 45), 0)
    return tail(0.7 * unit(grind) + 1.1 * unit(slam) + 0.4 * unit(crack), level=0.25)


def alarm():
    s = 1.8
    pitch = np.where((t(s) % 0.6) < 0.3, 620.0, 465.0)
    horn = drive(tone(pitch, "saw") + tone(pitch * 1.007, "saw"), 1.6)
    return tail(unit(band(horn, 300, 2600)) * env(s, [(0, 0), (0.02, 1), (1.65, 1), (s, 0)]), 0.6, 0.3)


def armed():
    s = 0.55
    rise = tone(env(s, [(0, 180), (0.32, 760), (s, 760)]), "saw")
    hum = band(rise + tone(env(s, [(0, 181.5), (0.32, 768), (s, 768)]), "saw"), 120, 3200) * env(s, [(0, 0), (0.05, .4), (0.32, 1), (0.36, .25), (s, 0)])
    clack = np.where(t(s) >= 0.32, noise(s) * np.exp(-np.maximum(0, t(s) - 0.32) * 120), 0)
    return tail(unit(hum) + 0.5 * unit(band(clack, 700, 7000)), level=0.1)


def beam_start():
    s = 0.9
    crack = band(noise(s), 500, 9000) * np.exp(-t(s) * 22)
    fall = tone(env(s, [(0, 1900), (0.18, 240), (s, 95)]), "saw") * env(s, [(0, 1), (0.2, .6), (s, 0)])
    boom = np.sin(2 * np.pi * np.cumsum(env(s, [(0, 150), (0.2, 45), (s, 32)])) / SR) * np.exp(-t(s) * 5)
    return tail(0.8 * unit(crack) + 0.7 * unit(band(fall, 60, 5000)) + 1.2 * boom, level=0.2)


def beam():
    """One second that runs on without a seam: every tone goes round a whole number of times."""
    s = 1.0
    core = sum(tone(const(s, f), "saw") * a for f, a in [(55, 1), (56, .9), (110, .6), (165, .4), (331, .25)])
    core = drive(unit(core), 3)
    # Noise as many turning tones is periodic by itself, being made in the frequencies of one second.
    f = np.fft.rfftfreq(SR, 1 / SR)
    spectrum = rng.standard_normal(len(f)) * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f))) * np.exp(-((np.log2(np.maximum(f, 1) / 2400)) ** 2) / 0.9)
    fizz = np.fft.irfft(spectrum, SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 31 * t(s)))
    core = np.fft.irfft(np.fft.rfft(core) / np.sqrt(1 + (f / 1500) ** 4), SR)
    return unit(core) * (0.85 + 0.15 * np.sin(2 * np.pi * 8 * t(s))) + 0.4 * unit(fizz)


SOUNDS = {"blade": blade, "charge": charge, "step": step, "leap": leap, "wall": wall, "alarm": alarm, "armed": armed, "beam_start": beam_start, "beam": beam}


def main():
    os.makedirs(OUT, exist_ok=True)
    ffmpeg = find_ffmpeg()
    for name, make in SOUNDS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        x = unit(make())
        loop = name == "beam"
        # A short crack alone would hold the rest down: as loud as the original's guns, its peaks rounded off.
        rms = np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2))
        if not loop and rms < 0.24:
            x = unit(np.tanh(x * 0.24 / rms * 1.15))
        if not loop:
            fade = int(0.02 * SR)
            x[-fade:] *= np.linspace(1, 0, fade)
        path = os.path.abspath(os.path.join(OUT, name + ".ogg"))
        pcm = (x * 0.89 * 32767).astype("<i2").tobytes()
        subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "6", path], input=pcm, check=True)
        godot_import.write(path, loop=loop)
        print(f"{name}: {len(x) / SR:.2f} s, rms {np.sqrt(np.mean(x ** 2)):.2f}")


main()
