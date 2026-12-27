# What your shoes are on. The game's own step stays as the thump, and these are the part that tells
# you where you are: a steel stair tread rings, the yellow edge crunches under the bumps, pavement
# is gritty and dry, and a train floor is hollow and gives a little.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(12); r = np.random.default_rng(12); out = {}
    for k in range(3):
        p = 1 + r.uniform(-.05, .05)
        stair = mix((0, tone(.4, 412 * p, decay=.09, attack=.001) * .5), (0, tone(.3, 1247 * p, decay=.055, attack=.001) * .28),
                    (0, tone(.25, 2670 * p, decay=.03, attack=.001) * .14), (0, tone(.2, 4180 * p, decay=.016, attack=.001) * .06),
                    (0, band(r.normal(0, 1, (secs(.09), 1)), 500, 9000) * np.exp(-t_of(secs(.09)) / .02)[:, None] * .8))
        out[f'step_stairs{k}.wav'] = peak(room(stair, wet=.30, seconds=.8), .66)
        # Bumps: the shoe lands on several at once, so it is a little cluster rather than one hit.
        parts = [(float(w), band(r.normal(0, 1, (secs(.035), 1)), 700, 6500) * np.exp(-t_of(secs(.035)) / .008)[:, None] * r.uniform(.5, 1.0))
                 for w in np.sort(r.uniform(0, .055, 7))]
        out[f'step_edge{k}.wav'] = peak(room(mix(*parts, (0, tone(.14, 132 * p, decay=.045, attack=.002) * .35)), wet=.26, seconds=.7), .62)
        u = t_of(secs(.15))
        street = band(r.normal(0, 1, (secs(.15), 1)), 900, 11000) * (np.exp(-u / .045) * (1 + .6 * np.sin(2 * np.pi * 90 * u)))[:, None]
        out[f'step_street{k}.wav'] = peak(mix((0, street), (0, tone(.12, 98 * p, decay=.04, attack=.002) * .3)), .58)  # no room out here
        car = mix((0, tone(.3, 118 * p, 92, decay=.09, attack=.003) * .9), (0, tone(.22, 236 * p, decay=.06, attack=.003) * .35),
                  (0, band(r.normal(0, 1, (secs(.12), 1)), 160, 2000) * np.exp(-t_of(secs(.12)) / .04)[:, None] * .55),
                  (.02, tone(.2, 890 * p, decay=.05, attack=.002) * .07))
        out[f'step_train{k}.wav'] = peak(room(car, wet=.14, seconds=.5), .64)
    return out
