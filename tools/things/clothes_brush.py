# A coat going past yours. Fabric is filtered noise with no tone in it at all, swelling as the
# person comes level and going away just as fast. A bag strap creaks a little in one of them.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(66); r = np.random.default_rng(66); out = {}
    for k in range(3):
        long = .42 + .08 * k; u = t_of(secs(long))
        x = band(r.normal(0, 1, (secs(long), 1)), 240, 3600) + band(r.normal(0, 1, (secs(long), 1)), 3600, 9000) * .22
        # Cloth does not fade smoothly. It catches.
        env = np.sin(np.pi * np.clip(u / long, 0, 1)) ** 1.7 * (1 + .45 * np.sin(2 * np.pi * 23 * u + k) + .25 * np.sin(2 * np.pi * 61 * u))
        x = x * np.maximum(0, env)[:, None]
        if k == 1: x = mix((0, x), (.14, tone(.16, 310, 240, decay=.06, attack=.01) * .07))
        out[f'clothes_brush{k}.wav'] = peak(x, .55)
    return out
