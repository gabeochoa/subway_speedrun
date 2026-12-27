# One bogie over a joint. Steel on steel with a car behind it: a hard click, a ringing rail, and a
# low thump through the slab. The game fires it by distance travelled, so the rhythm slows down as
# the train does, which is the whole point.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(39); out = {}
    for k, pitch in enumerate([1.0, .92, 1.08]):
        click = band(noise(.05), 900, 11000) * np.exp(-t_of(secs(.05)) / .006)[:, None]
        x = mix((0, click * 1.1),
                (0, tone(.35, 2380 * pitch, decay=.045, attack=.001) * .20),
                (0, tone(.3, 3470 * pitch, decay=.028, attack=.001) * .12),
                (0, tone(.5, 78 * pitch, 54 * pitch, decay=.10, attack=.002) * .95),
                (0, tone(.35, 164 * pitch, decay=.06, attack=.002) * .42),
                (.012, band(noise(.16), 120, 900) * np.exp(-t_of(secs(.16)) / .05)[:, None] * .45))
        out[f'rail_joints{k}.wav'] = peak(room(x, wet=.30, seconds=.9), .80)
    return out
