# The air a train lets out once it has stopped. A reservoir emptying is not a fade: the hiss comes
# up hard, wavers as the pressure falls, and is cut off by a valve rather than dying away. A second
# smaller sigh follows from further down the train.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hiss(long, size):
    t = t_of(secs(long))
    x = band(noise(long), 1500, 11500) + band(noise(long), 380, 1600) * .55 + band(noise(long), 90, 380) * .25
    env = np.minimum(1, t / .07) ** .7 * (1 - .35 * t / long) * np.minimum(1, np.maximum(0, (long - t) / .09)) ** 2.2
    env *= 1 + .16 * np.sin(2 * np.pi * 13 * t + 1) + .09 * np.sin(2 * np.pi * 31 * t)  # turbulence, not a smooth pipe
    return x * env[:, None] * size

def hear():
    sounds.rng = np.random.default_rng(51)
    valve = band(noise(.06), 500, 7000) * np.exp(-t_of(secs(.06)) / .012)[:, None]
    x = mix((0, valve * .5), (.02, hiss(1.55, 1.0)), (1.72, valve * .35), (2.05, hiss(.85, .38)))
    return {'brake_air.wav': peak(room(x, wet=.34), .74)}
