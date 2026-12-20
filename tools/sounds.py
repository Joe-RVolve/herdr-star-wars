"""Synthesizes the two alert sounds (droid chirps for done, a two-tone alarm for blocked) as MP3.

Needs lame. Run: python3 tools/sounds.py
"""
import math
import os
import struct
import subprocess
import tempfile
import wave

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RATE = 44100


def tone(f0, f1, ms, vol=0.35, wobble=0.0, square=0.0):
    n = int(RATE * ms / 1000)
    out, phase = [], 0.0
    for i in range(n):
        t = i / n
        f = f0 + (f1 - f0) * t + wobble * math.sin(2 * math.pi * 28 * i / RATE)
        phase += 2 * math.pi * f / RATE
        s = math.sin(phase)
        s = (1 - square) * s + square * (1 if s >= 0 else -1) * 0.6
        env = min(1.0, i / (RATE * 0.004)) * min(1.0, (n - i) / (RATE * 0.012))
        out.append(s * vol * env)
    return out


def silence(ms):
    return [0.0] * int(RATE * ms / 1000)


def save(samples, name):
    path = os.path.join(ROOT, "mods", "hangar", "sounds", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "x.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32000)) for s in samples))
        subprocess.run(["lame", "--quiet", "-b", "128", wav, path], check=True)


done = (tone(900, 1700, 90, wobble=120) + silence(25) + tone(1300, 2300, 80, wobble=160) + silence(25)
        + tone(1100, 900, 60) + tone(1500, 2800, 140, wobble=260) + silence(120))
blocked = []
for _ in range(3):
    blocked += tone(880, 880, 130, vol=0.3, square=0.4) + tone(660, 660, 130, vol=0.3, square=0.4)
blocked += silence(120)
save(done, "done.mp3")
save(blocked, "blocked.mp3")
print("ok sounds")
