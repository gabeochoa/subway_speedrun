# Other people's shoes. Heels are a hard click with almost nothing under it, sneakers are a soft
# scuff, and boots land with some weight. Two of each, because one sample repeated is a metronome.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(8); r = np.random.default_rng(8); out = {}
    for k in range(2):
        p = 1 + r.uniform(-.07, .07)
        heel = mix((0, band(r.normal(0, 1, (secs(.04), 1)), 1600, 12000) * np.exp(-t_of(secs(.04)) / .006)[:, None] * 1.2),
                   (0, tone(.1, 2740 * p, decay=.018, attack=.001) * .35),
                   (0, tone(.14, 188 * p, decay=.04, attack=.002) * .30))
        out[f'nearby_heels{k}.wav'] = peak(room(heel, wet=.30, seconds=.7), .62)
        u = t_of(secs(.17))
        sneaker = band(r.normal(0, 1, (secs(.17), 1)), 300, 4200) * (np.sin(np.pi * np.clip(u / .17, 0, 1)) ** 2.2)[:, None]
        sneaker = mix((0, sneaker * .8), (0, tone(.16, 86 * p, 66, decay=.05, attack=.004) * .55))
        out[f'nearby_sneakers{k}.wav'] = peak(room(sneaker, wet=.24, seconds=.7), .58)
        boot = mix((0, tone(.22, 74 * p, 54, decay=.07, attack=.002)),
                   (0, band(r.normal(0, 1, (secs(.12), 1)), 120, 2600) * np.exp(-t_of(secs(.12)) / .035)[:, None] * .7),
                   (.01, band(r.normal(0, 1, (secs(.05), 1)), 900, 6000) * np.exp(-t_of(secs(.05)) / .012)[:, None] * .3))
        out[f'nearby_boots{k}.wav'] = peak(room(boot, wet=.28, seconds=.7), .68)
    return out
