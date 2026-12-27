# A siren a few blocks away, going past. Distance takes the top off it and buildings chop it up, so
# what reaches you is a slow wail that swells and dips as it crosses the cross streets.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(911)
    seconds = 9.0; t = t_of(secs(seconds))
    freq = 760 + 300 * np.sin(2 * np.pi * t / 4.6 - 1.2)          # the long wail
    freq *= 1.035 - .07 / (1 + np.exp(-(t - 4.6) * 1.4))          # and it drops as it goes past
    x = np.sin(2 * np.pi * np.cumsum(freq) / SR) + .28 * np.sin(4 * np.pi * np.cumsum(freq) / SR) + .07 * np.sin(6 * np.pi * np.cumsum(freq) / SR)
    blocks = .55 + .45 * np.sin(2 * np.pi * t / 1.9 + .6) ** 2     # gaps between buildings
    env = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 1.6 * blocks
    x = shape((x * env)[:, None], low=2400, high=300, order=2)
    return {'distant_siren.wav': peak(room(x, wet=.38, seconds=1.4), .58)}
