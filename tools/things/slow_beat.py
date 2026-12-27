# A low pulse to run to. No melody and almost no top, so it sits under the station instead of
# competing with it. Off unless somebody asks for it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(60)
    def pulse(f, size):
        return (tone(.5, f, f * .8, decay=.13, attack=.008) + band(noise(.5), 50, 400) * np.exp(-t_of(secs(.5)) / .07)[:, None] * .35) * size
    return {'slow_beat.wav': peak(pulse(55, 1.0), .78), 'slow_beat_soft.wav': peak(pulse(73, .6), .5)}
