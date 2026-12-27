# Hard wheels over tile. The case is a hollow box, so every joint between tiles gets a knock out of
# it, and between the knocks there is the rattle of the handle and whatever is loose inside.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(23); r = np.random.default_rng(23)
    seconds = 4.0
    x = level(noise_loop(seconds, 3600, 240, tilt=.4), .22)
    for k in range(16):      # a tile joint four times a second at a walking pace
        knock = mix((0, tone(.18, 174 + r.uniform(-14, 14), decay=.05, attack=.002) * .9),
                    (0, tone(.14, 620 + r.uniform(-60, 60), decay=.032, attack=.001) * .35),
                    (0, band(r.normal(0, 1, (secs(.06), 1)), 600, 8000) * np.exp(-t_of(secs(.06)) / .014)[:, None] * .8))
        knock = np.repeat(knock, 2, axis=1)
        for at, size in [(k * .25 + .05, 1.0), (k * .25 + .13, .55)]:   # front wheels, then the back ones
            i = secs(at); x[i:i + len(knock)] += knock[:len(x) - i] * size * r.uniform(.8, 1.1)
    x = level(np.tanh(level(x, .3) * 1.7) / 1.7, .17)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'suitcase_wheels.ogg': x}
