# Only the echo of a step, not the step. A long tiled corridor answers about a tenth of a second
# later, then again and again, each time duller because the tiles keep the top. Platforms full of
# people do not do this, so the game only plays it in the corridors.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(28); r = np.random.default_rng(28); out = {}
    for k in range(3):
        parts = []
        for n, when in enumerate([.085, .19, .31, .47, .68, .95]):
            x = band(r.normal(0, 1, (secs(.12), 1)), 260, 5200 / (1 + n * .8))
            x *= np.exp(-t_of(secs(.12)) / .035)[:, None]
            parts.append((when + r.uniform(-.008, .008), x * (.85 ** n) * .9))
            parts.append((when + .012, tone(.16, 104 - n * 6, decay=.06, attack=.003) * (.3 * .85 ** n)))
        out[f'corridor_echo{k}.wav'] = peak(np.repeat(mix(*parts), 2, axis=1), .52)
    return out
