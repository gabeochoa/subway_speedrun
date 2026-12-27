# A mechanical key, close up: the switch, then the cap bottoming out a few milliseconds later.
# Backspace is lower and enter is the only one with any weight.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(48); r = np.random.default_rng(48); out = {}
    for k in range(4):
        p = 1 + r.uniform(-.09, .09)
        x = mix((0, band(r.normal(0, 1, (secs(.03), 1)), 2400, 13000) * np.exp(-t_of(secs(.03)) / .005)[:, None] * .8),
                (.006, tone(.09, 520 * p, decay=.028, attack=.001) * .5),
                (.006, band(r.normal(0, 1, (secs(.06), 1)), 500, 5000) * np.exp(-t_of(secs(.06)) / .014)[:, None] * .9))
        out[f'typing_clicks{k}.wav'] = peak(x, .58)
    out['typing_back.wav'] = peak(mix((0, band(noise(.05), 400, 6000) * np.exp(-t_of(secs(.05)) / .012)[:, None]),
                                      (0, tone(.12, 340, decay=.04, attack=.001) * .6)), .58)
    out['typing_enter.wav'] = peak(room(mix((0, band(noise(.06), 300, 7000) * np.exp(-t_of(secs(.06)) / .016)[:, None]),
                                            (0, tone(.24, 220, decay=.07, attack=.002) * .8),
                                            (.02, tone(.5, 659.3, decay=.22, attack=.004) * .22)), wet=.24, seconds=.7), .66)
    return out
