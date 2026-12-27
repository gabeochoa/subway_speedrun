# Drops measured from real tunnel recordings. They are low, mostly 160 to 500 hertz, not the
# bright falling whistle a cartoon makes. Standing water gives a short plip whose bubble rises
# in pitch as it closes, wet concrete slaps, and a tie or rail only ticks. The tunnel answers
# afterward, darker every time; the far versions arrive later and with the top already gone.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(302); out = {}
    for k in range(3):
        r = np.random.default_rng(900 + k)
        def water():
            f = (330, 430, 380)[k]; long = .16; t = t_of(secs(long))
            chirp = np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * (t / long) ** 1.6)) / SR)[:, None]
            chirp *= (np.minimum(1, t / .006) * np.exp(-t / .045))[:, None]
            splash = band(r.normal(0, 1, (secs(.09), 1)), 500, 4200) * np.exp(-t_of(secs(.09)) / .022)[:, None]
            drops = [(float(w), band(r.normal(0, 1, (secs(.035), 1)), 900, 6000) * np.exp(-t_of(secs(.035)) / .009)[:, None] * .35) for w in (.055, .105, .16)]
            return mix((0, chirp), (0, splash * .45), (0, tone(.12, 150, 118, decay=.035, attack=.002) * .35), *drops)
        def concrete():
            slap = band(r.normal(0, 1, (secs(.13), 1)), 260, 3600) * np.exp(-t_of(secs(.13)) / .032)[:, None]
            return mix((0, slap), (0, tone(.16, 138 + k * 17, 105, decay=.04, attack=.001) * .55),
                       (.045, band(r.normal(0, 1, (secs(.05), 1)), 700, 5000) * np.exp(-t_of(secs(.05)) / .012)[:, None] * .3))
        def tick():
            dry = band(r.normal(0, 1, (secs(.045), 1)), 1500, 8500) * np.exp(-t_of(secs(.045)) / .007)[:, None]
            body = tone(.14, (410, 2350, 520)[k], decay=.025 if k == 1 else .04, attack=.001) * (.18 if k == 1 else .42)
            return mix((0, dry * .9), (0, body))
        for name, make in (('w', water), ('c', concrete), ('t', tick)):
            x = make()
            # Early answers off the walls, each one lower and softer, then the tunnel's own tail.
            echoes = [(w, shape(x, low=hi, high=90) * how) for w, hi, how in ((.09, 2600, .34), (.20, 1700, .22), (.38, 1050, .13), (.68, 650, .07))]
            near = room(mix((0, x), *echoes), wet=.34, seconds=1.7)
            far = room(mix((.055, shape(x, low=850, high=70) * .55), *[(w + .05, shape(x, low=hi * .55, high=70) * how) for w, hi, how in ((.09, 2600, .34), (.20, 1700, .22), (.38, 1050, .13), (.68, 650, .07))]), wet=.38, seconds=2.1)
            how = .58 / max(np.abs(near).max(), 1e-9)  # one gain for both, or the far one comes back louder
            out[f'tunnel_drip_{name}{k}.wav'] = near * how
            out[f'tunnel_drip_{name}{k}_far.wav'] = far * how
    return out
