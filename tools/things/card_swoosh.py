# A paper card sliding in and being put down. Paper is high, dry and full of little catches, and
# the tap at the end is what tells you it has arrived.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(5)
    long = .58; u = t_of(secs(long))
    x = band(noise(long), 1400, 13000) + band(noise(long), 500, 1600) * .35
    # Fast, then settling: the level follows how fast the card is moving.
    speed = np.sin(np.pi * np.clip(u / long, 0, 1) ** .72) ** 1.3
    x *= (speed * (1 + .4 * np.sin(2 * np.pi * 47 * u) + .22 * np.sin(2 * np.pi * 113 * u)))[:, None]
    tap = mix((0, band(noise(.05), 700, 8000) * np.exp(-t_of(secs(.05)) / .01)[:, None] * .9),
              (0, tone(.16, 188, decay=.04, attack=.002) * .45))
    return {'card_swoosh.wav': peak(mix((0, x), (long - .02, tap)), .62)}
