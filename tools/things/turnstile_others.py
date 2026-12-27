# Somebody else tapping in, measured from a real reader and turnstile: one plain beep near
# 2,820 hertz for about half a second, the bar unlocking, a few ratchet clicks and the lock
# behind them. No refused-card beeps, because I could not find a real one to measure.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(41); r = np.random.default_rng(41); out = {}
    for k in range(3):
        t = t_of(secs(.52))
        beep = (tone(.52, 2820, attack=.003) + tone(.52, 5640, attack=.003) * .035) * (np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, (.52 - t) / .04)))[:, None]
        clicks = [(float(w), band(r.normal(0, 1, (secs(.03), 1)), 1400, 9000) * np.exp(-t_of(secs(.03)) / .005)[:, None])
                  for w in np.linspace(.34, .72, 5) + r.normal(0, .012, 5)]
        def clunk(pitch):
            return mix((0, tone(.35, 92 * pitch, 66 * pitch, decay=.08, attack=.002)),
                       (0, tone(.2, 1960 * pitch, decay=.014, attack=.001) * .10),
                       (0, band(r.normal(0, 1, (secs(.05), 1)), 300, 7000) * np.exp(-t_of(secs(.05)) / .010)[:, None] * .55))
        x = mix((0, band(r.normal(0, 1, (secs(.04), 1)), 500, 7000) * np.exp(-t_of(secs(.04)) / .008)[:, None] * .7),
                (.018, beep * .42), (.05, clunk(1.12) * .7), *clicks, (.80, clunk(.94)))
        out[f'turnstile_others{k}.wav'] = peak(room(x, wet=.24, seconds=.8), .68)
    return out
