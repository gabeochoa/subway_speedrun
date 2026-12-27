# Music leaking out of somebody's earbuds. What escapes is the top of it and nothing else: hats, a
# thin melody, and the kick as a faint tick where the bass should be. You can tell there is a song
# and you could never name it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(128)
    beat = 60 / 122; seconds = beat * 32; parts = []
    melody = [12, 15, 19, 15, 17, 15, 12, 10, 12, 15, 19, 22, 19, 17, 15, 12]
    for i in range(32):
        at = i * beat
        parts.append((at, band(noise(.06), 5000, 14000) * np.exp(-t_of(secs(.06)) / .014)[:, None] * .5))
        parts.append((at + beat / 2, band(noise(.04), 7000, 15000) * np.exp(-t_of(secs(.04)) / .009)[:, None] * .35))
        if i % 2: parts.append((at, band(noise(.1), 2600, 11000) * np.exp(-t_of(secs(.1)) / .03)[:, None] * .7))
        if i % 2 == 0:
            f = 440 * 2 ** (melody[(i // 2) % len(melody)] / 12)
            parts.append((at, sum(tone(beat * 1.8, f * m, decay=.18, attack=.005) * a for m, a in [(1, 1), (2, .3), (3, .08)]) * .7))
    x = mix(*parts)[:secs(seconds)]
    x = shape(x, low=12000, high=1700, order=3)     # everything the earbud was keeping in, gone
    x = level(np.tanh(level(np.repeat(x, 2, axis=1), .3) * 2.0) / 2.0, .11)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'headphone_music.ogg': x}
