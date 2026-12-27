"""The sounds the menu makes: a soft mechanical click, and something heavier when you pick.

Made here rather than recorded, like the rest of the game's sound. Run it and it writes
resources/sounds/menu_*.wav.
"""
import math, random, struct, wave
from pathlib import Path

RATE = 48000

def write(name, samples):
    out = Path(__file__).resolve().parent.parent / "resources/sounds" / f"{name}.wav"
    peak = max(1e-6, max(abs(s) for s in samples))
    with wave.open(str(out), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes(b"".join(struct.pack("<hh", *(int(max(-1, min(1, s / peak * .86)) * 32767),) * 2) for s in samples))
    print(out.name, len(samples) / RATE)

def make(seconds, parts, seed=7):
    """parts: (start, kind, frequency, length, loud). kind is tone, noise or thump."""
    rng = random.Random(seed); n = int(seconds * RATE); x = [0.0] * n; last = 0.0
    noise = []
    for _ in range(n):
        last = last * .72 + rng.uniform(-1, 1) * .28; noise.append(last)
    for start, kind, hz, length, loud in parts:
        for i in range(int(start * RATE), min(n, int((start + length) * RATE))):
            t = i / RATE - start; env = math.exp(-t * (90 if kind == "noise" else 16 if kind == "thump" else 24))
            env *= min(1, t / .002)
            v = noise[i] * 2.4 if kind == "noise" else math.sin(2 * math.pi * hz * t) + .35 * math.sin(2 * math.pi * hz * 2.01 * t) + .12 * math.sin(2 * math.pi * hz * 3.7 * t)
            if kind == "thump": v = math.sin(2 * math.pi * (hz * (1 - t * 1.8)) * t)
            x[i] += v * env * loud
    return x

write("menu_move", make(.16, [(0, "noise", 0, .03, .5), (0, "tone", 1760, .09, .34), (.002, "tone", 880, .07, .16), (0, "thump", 210, .08, .22)]))
write("menu_pick", make(.55, [(0, "noise", 0, .05, .7), (0, "thump", 96, .3, .9), (.004, "tone", 660, .3, .3), (.004, "tone", 1320, .22, .14), (.055, "noise", 0, .03, .28), (.07, "tone", 990, .34, .2)], 11))
write("menu_back", make(.4, [(0, "noise", 0, .04, .5), (0, "thump", 120, .22, .6), (.003, "tone", 494, .24, .24), (.003, "tone", 988, .14, .08)], 13))
write("menu_denied", make(.22, [(0, "noise", 0, .035, .35), (0, "thump", 82, .16, .7), (.002, "tone", 196, .13, .18)], 17))
