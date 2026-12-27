# An older Broadway car: about 498 then 398 hertz, half a second apart.
# Measured from real cars closing their doors, then made here. Cars drift a little in pitch, but
# the interval, the long electronic notes and the spacing stay the same. No struck bar, no bell.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(68)
    def note(f, seconds):
        t = t_of(secs(seconds))
        x = sum(tone(seconds, f * m, attack=.004) * a for m, a in [(1, 1), (2, .16), (3, .22), (4, .06), (5, .035)])
        return x * (np.minimum(1, t / .010) * np.exp(-np.maximum(t - 0.08, 0) / 0.16))[:, None]
    x = mix((0, note(498, 0.55)), (0.52, note(398, 0.65) * 1.05))
    return {'older_chime.wav': peak(room(x, wet=.26, seconds=.9), .72)}
