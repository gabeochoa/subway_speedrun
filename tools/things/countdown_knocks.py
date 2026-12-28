# Three knocks on wood instead of beeps. A knuckle on a railing, really: a short low thock with the
# room round it, and a brighter one when it is time to go.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def knock(f, size):
    return mix((0, tone(.34, f, f * .82, decay=.075, attack=.002)),
               (0, tone(.22, f * 2.7, decay=.04, attack=.001) * .35),
               (0, tone(.16, f * 5.1, decay=.018, attack=.001) * .12),
               (0, band(noise(.05), 400, 7000) * np.exp(-t_of(secs(.05)) / .009)[:, None] * .6)) * size

def note(f):
    return sum(tone(1.5, f * m, decay=d, attack=.004) * a for m, a, d in [(1, 1, .55), (2, .34, .3), (3, .10, .16), (4.2, .04, .08)])

def hear():
    sounds.rng = np.random.default_rng(3)
    out = {'countdown_knock.wav': peak(room(knock(196, 1.0), wet=.30, seconds=.9), .72),
           'countdown_go.wav': peak(room(mix((0, knock(294, 1.1)), (.09, knock(294, .5))), wet=.32, seconds=1.0), .78)}
    # Or the real door chime, 555 then 440, from three distances.
    for k, (cut, wet, second) in enumerate([(900, .72, .25), (1800, .52, .7), (6000, .34, 1.05)]):
        x = shape(mix((0, note(555)), (.34, note(440) * second)), low=cut, order=2)
        out[f'countdown_near{k}.wav'] = peak(room(x, wet=wet, seconds=1.6), .58 + .1 * k)
    return out
