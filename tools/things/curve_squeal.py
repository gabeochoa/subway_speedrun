# The flanges of a 4 5 6 train against the curve. Curve squeal is not brake squeal: the wheels
# themselves ring, so the pitch barely follows the speed. A few narrow tones that are not harmonics
# of each other come and go as different axles take the curve, with dry steel noise under them. The
# game drives the level from how fast the nearest train is really moving, so this is a loop whose
# tones all finish whole cycles in its six seconds.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(456)
    seconds = 6.0; t = t_of(secs(seconds)); x = np.zeros((len(t), 2))
    # Each tone is one ringing wheel. It wanders a few hertz, swells on its own slow cycle, and a
    # faster shiver rides on it, the way a flange grabs and lets go many times a second. The pair
    # near 2700 beats slowly against itself.
    wheels = [(1847, .34, 2, 0.0, 23), (2693, 1.0, 3, 1.7, 31), (2729, .62, 5, 4.1, 27),
              (3617, .48, 4, 2.6, 37), (4619, .26, 7, .8, 41), (5413, .13, 6, 5.3, 29), (7319, .05, 9, 3.4, 43)]
    for c in range(2):
        for f, a, swells, phase, shiver in wheels:
            freq = f * (1 + .0016 * np.sin(2 * np.pi * (swells + 2) * t / seconds + phase + c) + .0007 * np.sin(2 * np.pi * 11 * t / seconds + phase * 2))
            env = .35 + .65 * (.5 + .5 * np.sin(2 * np.pi * swells * t / seconds + phase + c * .7)) ** 1.6
            env *= .82 + .18 * np.sin(2 * np.pi * shiver * t / seconds + phase)
            x[:, c] += a * env * np.sin(2 * np.pi * np.cumsum(freq) / SR + phase)
    # Dry contact noise, swelling when the tones do rather than on its own.
    steel = level(noise_loop(seconds, 8500, 1600), .11) + level(noise_loop(seconds, 2600, 500), .035)
    steel *= (.7 + .3 * np.sin(2 * np.pi * 3 * t / seconds + 1.7))[:, None]
    x = level(x + steel, .15)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]  # the seam of the encoded loop, too short to hear as a dip
    return {'curve_squeal.ogg': x}
