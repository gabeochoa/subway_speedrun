# One heartbeat heard through a chest, which is where the phone is. Two thumps, the second smaller
# and a little higher, with nothing above a couple of hundred hertz worth mentioning.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(72)
    def thump(f, size):
        return (tone(.34, f, f * .72, decay=.075, attack=.006) + tone(.34, f * 2.1, decay=.045, attack=.005) * .28 +
                band(noise(.34), 45, 260) * np.exp(-t_of(secs(.34)) / .05)[:, None] * .5) * size
    return {'last_seconds_heart.wav': peak(mix((0, thump(58, 1.0)), (.27, thump(68, .62))), .80)}
