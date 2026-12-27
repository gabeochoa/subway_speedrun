# An elevator arriving. The machinery stops first, then the ding, then doors that are heavier and
# slower than a train's, with the sill scraping. A second, lower ding says it is going down.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(44)
    def ding(f):
        return sum(tone(1.6, f * m, decay=d, attack=.003) * a for m, a, d in [(1, 1, .7), (2, .42, .4), (3.01, .16, .22), (4.2, .06, .1), (5.4, .03, .05)])
    t = t_of(secs(.8))
    machine = (tone(.8, 96, 62, attack=.02) * .5 + band(noise(.8), 60, 700) * .35) * (np.minimum(1, t / .1) * (1 - t / .8) ** 1.4)[:, None]
    def doors(long):
        u = t_of(secs(long)); speed = np.sin(np.pi * np.clip(u / long, 0, 1)) ** .8
        x = band(noise(long), 55, 1200) + band(noise(long), 1400, 5200) * .13
        return x * (.12 + speed)[:, None] * (1 + .3 * np.sin(2 * np.pi * 7 * u))[:, None]
    x = mix((0, machine), (.82, ding(1046.5) * .85), (1.28, ding(783.99) * .8),
            (1.35, doors(1.7) * .9), (3.08, band(noise(.1), 200, 4000) * np.exp(-t_of(secs(.1)) / .03)[:, None] * .5),
            (3.08, tone(.4, 74, 56, decay=.1, attack=.003) * .6))
    return {'elevator_ding.wav': peak(room(x, wet=.36), .72)}
