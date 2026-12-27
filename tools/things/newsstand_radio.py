# A small radio behind the newsstand counter, playing something with a tune. The song is ours and
# it is not much of one, which is right for the radio: four chords, a bass, a cheap drum machine and
# a melody. A two inch speaker takes the bottom and the top off it, and the station does the rest.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(101)
    beat = 60 / 96; bars = 8; seconds = beat * 4 * bars
    roots = [110.0, 87.3, 130.8, 98.0]           # A, F, C, G, the four chords every song on the radio uses
    melody = [4, 7, 9, 7, 5, 4, 2, 4, 0, 2, 4, 7, 9, 12, 9, 7,
              9, 7, 5, 7, 4, 2, 0, 2, 4, 4, 2, 0, -3, 0, 2, 0]
    parts = []
    def add(at, x):
        if at < seconds: parts.append((at, x))
    for bar in range(bars):
        root = roots[bar % 4]; at = bar * beat * 4
        for step in range(4):
            b = at + step * beat
            add(b, tone(beat * .92, root if step % 2 == 0 else root * 1.5, decay=.22, attack=.006) * .85)   # bass
            add(b, tone(.16, 64, 46, decay=.055, attack=.002) * .9)                                          # kick
            if step % 2: add(b, band(noise(.14), 1400, 8000) * np.exp(-t_of(secs(.14)) / .04)[:, None] * .42)  # snare
            for half in (0, .5):
                add(b + half * beat, band(noise(.05), 6000, 13000) * np.exp(-t_of(secs(.05)) / .012)[:, None] * .10)
            for m, a in [(2, .16), (2.52, .12), (3, .12), (4, .07)]:                                          # a pad holding the chord
                add(b, tone(beat, root * m, decay=.5, attack=.04) * a)
        for i in range(4):
            note = melody[(bar * 4 + i) % len(melody)]
            f = 440 * 2 ** (note / 12)
            x = sum(tone(beat * .95, f * m, decay=d, attack=.008) * a for m, a, d in [(1, 1, .42), (2, .28, .22), (3, .08, .1)])
            u = t_of(len(x)); x *= (1 + .10 * np.sin(2 * np.pi * 5.5 * u) * np.minimum(1, u / .2))[:, None]
            add(at + i * beat, x * .62)
    x = mix(*parts)[:secs(seconds)]
    x = shape(x, low=3600, high=380, order=3)      # the speaker
    x = np.tanh(x * 1.5) / 1.5 + band(noise(seconds), 2000, 9000) * .012  # and a little hiss of its own
    x = level(np.repeat(x, 2, axis=1), .16)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'newsstand_radio.ogg': x}
