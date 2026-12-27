# The shuttle stock: about 645 then 516 hertz, most of a second apart.
# Measured from real cars closing their doors, then made here. Cars drift a little in pitch, but
# the interval, the long electronic notes and the spacing stay the same. No struck bar, no bell.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(42)
    def note(f, seconds):
        t = t_of(secs(seconds))
        x = sum(tone(seconds, f * m, attack=.004) * a for m, a in [(1, 1), (2, .16), (3, .22), (4, .06), (5, .035)])
        return x * (np.minimum(1, t / .010) * np.exp(-np.maximum(t - 0.18, 0) / 0.3))[:, None]
    x = mix((0, note(645, 0.9)), (0.85, note(516, 1.05) * 1.05))
    return {'shuttle_chime.wav': peak(room(x, wet=.26, seconds=.9), .72)}
