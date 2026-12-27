# A phone through a coat or a bag. The motor itself is down around 150 hertz and what you
# really hear is it rattling against something hard in the pocket, with the cloth taking the
# top off. Sometimes there is one short plain tone instead, also through the coat. No tune.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(55); r = np.random.default_rng(55)
    def buzz(long, f):
        t = t_of(secs(long))
        motor = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2 * t + .7))[:, None]
        # Rattle: the case knocking once a turn or so, not a smooth band of noise.
        knocks = np.zeros((secs(long), 1))
        for at in np.arange(0, long, 1 / f):
            k = max(0, secs(float(at) + r.normal(0, .0004))); n = min(secs(.006), len(knocks) - k)
            if n > 0: knocks[k:k + n] += (r.normal(0, 1, n) * np.exp(-t_of(n) / .0015))[:, None] * r.uniform(.4, 1)
        x = motor * .75 + shape(knocks, low=1800, high=250) * .9
        x *= (np.minimum(1, t / .018) * np.minimum(1, np.maximum(0, (long - t) / .025)))[:, None]
        return shape(x, low=720, high=65, order=3)  # coat, bag, pocket
    out = {'phone_buzz.wav': peak(room(mix((0, buzz(.30, 148)), (.48, buzz(.30, 154))), wet=.07, seconds=.45), .52)}
    t = t_of(secs(.20))
    tone_x = (np.sin(2 * np.pi * 880 * t) + .12 * np.sin(2 * np.pi * 1760 * t))[:, None]
    tone_x *= (np.minimum(1, t / .012) * np.minimum(1, np.maximum(0, (.20 - t) / .05)))[:, None]
    muffled = shape(tone_x, low=1250, high=300, order=3)
    out['phone_tone.wav'] = peak(room(mix((0, muffled), (.34, muffled * .9)), wet=.09, seconds=.5), .46)
    return out
