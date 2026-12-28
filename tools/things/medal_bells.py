# Medals on struck steel, the same family as the chime and the elevator, so the game keeps one
# voice. Inharmonic partials are what make a bell a bell rather than a note on a synthesizer.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def bell(f, long=2.8):
    return sum(tone(long, f * m, decay=d, attack=.002) * a
               for m, a, d in [(1, 1, 1.3), (2.01, .55, .8), (2.74, .30, .45), (3.76, .16, .26), (5.43, .07, .14), (8.1, .03, .07)])

def hear():
    sounds.rng = np.random.default_rng(89)
    figure = [587.3, 740.0, 880.0, 1174.7, 1480.0]
    out = {}
    for medal in range(1, 5):
        parts = [(i * .24, bell(f) * (.8 + .07 * i)) for i, f in enumerate(figure[:medal + 1])]
        if medal >= 3: parts.append((0, bell(293.7, 3.4) * .75))
        if medal == 4: parts += [(1.2, bell(880.0) * .5), (0, bell(146.8, 3.6) * .5)]
        out[f'medal_bells{medal}.wav'] = peak(room(mix(*parts), wet=.38, seconds=1.6), .66)
    return out
