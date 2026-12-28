# Medals on a felt piano. Every medal is the start of the same figure, so bronze is not a different
# tune from a top time, it just stops sooner and lower. Felt over the strings keeps it round enough
# to sit under a train.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def note(f, long=2.4):
    # A piano note is a hammer noise, then strings that are very slightly out with each other.
    x = sum(tone(long, f * m * (1 + .00018 * m * m), decay=d, attack=.004) * a
            for m, a, d in [(1, 1, 1.1), (2, .42, .6), (3, .16, .34), (4, .07, .18), (5, .03, .1)])
    x += tone(long, f * 1.0012, decay=1.0, attack=.004) * .5
    return mix((0, x), (0, band(noise(.05), 500, 5000) * np.exp(-t_of(secs(.05)) / .012)[:, None] * .16))

def hear():
    sounds.rng = np.random.default_rng(88)
    figure = [293.7, 370.0, 440.0, 587.3, 740.0]      # D, F sharp, A, D, F sharp
    out = {}
    for medal in range(1, 5):
        parts = [(i * .21, note(f) * (.8 + .07 * i)) for i, f in enumerate(figure[:medal + 1])]
        if medal >= 3: parts.append((0, note(146.8, 3.0) * .8))
        if medal == 4: parts += [(1.05, note(440.0) * .55), (1.05, note(587.3) * .5), (0, note(73.4, 3.2) * .55)]
        out[f'medal_piano{medal}.wav'] = peak(room(mix(*parts), wet=.30, seconds=1.4), .68)
    return out
