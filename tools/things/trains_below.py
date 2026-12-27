# A train on another level, heard through concrete. Concrete keeps the bottom and nothing else, so
# this is pressure under 120 hertz with the joints arriving as dull thumps you feel in the floor.
# The game only plays it for trains you cannot see.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(63)
    seconds = 10.0; t = t_of(secs(seconds))
    x = level(noise_loop(seconds, 120, 22, tilt=.9), 1.0) + level(noise_loop(seconds, 340, 80, tilt=.7), .14)
    x *= (1 + .18 * np.sin(2 * np.pi * 4 * t / seconds + .5) + .10 * np.sin(2 * np.pi * 9 * t / seconds))[:, None]
    # Joints through a slab: no click survives, only the thump and a little rattle in the ceiling.
    for k in range(9):
        at = k * seconds / 9 + .31
        thump = tone(.5, 54, 38, decay=.11, attack=.006) * .8 + tone(.5, 86, 64, decay=.07, attack=.005) * .35
        thump = np.repeat(thump, 2, axis=1)
        i = secs(at); x[i:i + len(thump)] += thump[:len(x) - i]
    x = level(np.tanh(level(x, .30) * 1.8) / 1.8, .22)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'trains_below.ogg': x}
