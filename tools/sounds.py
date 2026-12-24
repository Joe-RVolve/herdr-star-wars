"""Synthesizes the alert sounds as MP3, all original:
a hyperspace jump for done, blaster bolts for blocked (a permission stop),
and a saber ignition for a question.

Needs lame. Run: python3 tools/sounds.py
"""
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RATE = 44100
random.seed(7)


def save(samples, name):
    path = os.path.join(ROOT, "mods", "hangar", "sounds", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    peak = max(1e-6, max(abs(s) for s in samples))
    samples = [s / peak * 0.85 for s in samples]
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "x.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32000)) for s in samples))
        subprocess.run(["lame", "--quiet", "-b", "160", wav, path], check=True)


def lowpass(xs, a):
    y, out = 0.0, []
    for x in xs:
        y += a * (x - y)
        out.append(y)
    return out


def hyperspace(ms=1500):
    """A rising whoosh of noise and tone that snaps into a deep boom."""
    n = int(RATE * ms / 1000)
    noise = [random.uniform(-1, 1) for _ in range(n)]
    out, phase, y = [], 0.0, 0.0
    jump = int(n * 0.72)
    for i in range(n):
        t = i / n
        if i < jump:
            u = i / jump
            f = 70 * (18 ** (u ** 2))          # sweeps from 70 Hz to about 1.3 kHz
            phase += 2 * math.pi * f / RATE
            a = 0.02 + 0.5 * u ** 2.2
            y += a * (noise[i] - y)             # noise brightens as it rises
            s = (0.55 * math.sin(phase) + 0.35 * math.sin(2.01 * phase)) * u ** 1.5 + y * 1.4 * u
            env = u ** 1.2
        else:
            v = (i - jump) / (n - jump)
            phase += 2 * math.pi * (55 - 25 * v) / RATE
            s = math.sin(phase) * 1.2 + noise[i] * 0.25 * (1 - v)
            env = (1 - v) ** 2.5
        out.append(s * env)
    return out


def saber(ms=1300):
    """A snap-hiss into a buzzing, slowly wavering hum."""
    n = int(RATE * ms / 1000)
    out, p1, p2, p3 = [], 0.0, 0.0, 0.0
    hiss = lowpass([random.uniform(-1, 1) for _ in range(n)], 0.35)
    for i in range(n):
        t = i / RATE
        rise = min(1.0, t / 0.18)
        f = 72 + 40 * rise + 3 * math.sin(2 * math.pi * 1.7 * t)
        p1 += 2 * math.pi * f / RATE
        p2 += 2 * math.pi * f * 1.5 / RATE
        p3 += 2 * math.pi * f * 2.02 / RATE
        saw = (p1 / math.pi) % 2 - 1
        hum = 0.45 * saw + 0.35 * math.sin(p2) + 0.25 * math.sin(p3)
        hum *= 0.85 + 0.15 * math.sin(2 * math.pi * 6 * t)
        snap = hiss[i] * max(0.0, 1 - t / 0.25) * 1.3
        env = min(1.0, t / 0.03) * min(1.0, (n - i) / (RATE * 0.35))
        out.append((hum * rise + snap) * env)
    return out



def silence(ms):
    return [0.0] * int(RATE * ms / 1000)


def blaster(shots=2, gap=110):
    """Laser-blaster bolts: a bright tone diving fast in pitch, with a metallic ring."""
    out = []
    for k in range(shots):
        ms = 260
        n = int(RATE * ms / 1000)
        p1 = p2 = 0.0
        for i in range(n):
            u = i / n
            f = 2600 * (0.07 ** u) + 140          # a steep dive from ~2.7 kHz
            p1 += 2 * math.pi * f / RATE
            p2 += 2 * math.pi * f * 1.48 / RATE
            ring = math.sin(2 * math.pi * 3100 * i / RATE) * 0.18 * (1 - u) ** 4
            s = math.sin(p1) + 0.45 * math.sin(p2) + ring + random.uniform(-0.08, 0.08) * (1 - u)
            env = min(1.0, i / (RATE * 0.002)) * (1 - u) ** 1.6
            out.append(s * env)
        if k < shots - 1:
            out += silence(gap)
    return out + silence(120)



save(hyperspace(), "done-hyperspace.mp3")
save(blaster(), "blocked-blaster.mp3")
save(saber(), "ask-saber.mp3")
print("ok sounds")
