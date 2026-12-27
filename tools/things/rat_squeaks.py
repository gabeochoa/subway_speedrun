# A rat down on the tracks, mostly claws and gravel. The squeak is two short chirps and then
# nothing, quiet because a rat is not trying to be heard.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(4); r = np.random.default_rng(4); out = {}
    for k in range(2):
        parts = []; at = .05
        while at < 1.25:
            # Little runs of claws, then a stop to listen.
            for _ in range(r.integers(4, 10)):
                n = secs(.025); y = band(r.normal(0, 1, (n, 1)), 1100, 8500) * np.exp(-t_of(n) / .006)[:, None]
                parts.append((at, y * r.uniform(.35, 1.0))); at += r.uniform(.035, .085)
            at += r.uniform(.18, .42)
        out[f'rat_scrabble{k}.wav'] = peak(room(mix(*parts), wet=.22, seconds=.7), .42)
    parts = []
    for at, f in ((0, 3150), (.24, 2860)):
        long = .085; u = t_of(secs(long))
        chirp = np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * u / long) - .08 * u / long)) / SR)
        parts.append((at, (chirp * np.sin(np.pi * u / long) ** 1.4)[:, None]))
    out['rat_squeak.wav'] = peak(room(mix(*parts), wet=.20, seconds=.7), .38)
    return out
