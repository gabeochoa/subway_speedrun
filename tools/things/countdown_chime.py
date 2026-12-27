# The door chime heard from three distances. Far away it is only the top note through a lot of room,
# then both notes, then all of it, so the countdown sounds like the train getting nearer.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def note(f):
    return sum(tone(1.5, f * m, decay=d, attack=.004) * a for m, a, d in [(1, 1, .55), (2, .34, .3), (3, .10, .16), (4.2, .04, .08)])

def hear():
    sounds.rng = np.random.default_rng(4); out = {}
    for k, (cut, wet, second) in enumerate([(900, .72, .25), (1800, .52, .7), (6000, .34, 1.05)]):
        x = shape(mix((0, note(659.3)), (.34, note(493.9) * second)), low=cut, order=2)
        out[f'countdown_chime{k}.wav'] = peak(room(x, wet=wet, seconds=1.6), .58 + .1 * k)
    return out
