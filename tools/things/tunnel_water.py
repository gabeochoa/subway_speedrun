# Water at the far end of a platform. A drip is a bubble ringing, so it chirps down in pitch in a
# few hundredths of a second, and no two are the same size. A thin trickle runs behind them, and the
# tunnel gives every drip a long dark echo.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(23); r = np.random.default_rng(23)
    seconds = 12.0
    trickle = level(noise_loop(seconds, 7000, 1200, tilt=.15), .05)
    t = t_of(secs(seconds)); trickle *= (1 + .4 * np.sin(2 * np.pi * 17 * t / seconds) + .25 * np.sin(2 * np.pi * 43 * t / seconds))[:, None]
    parts = []
    when = .4
    while when < seconds - .6:
        f = r.uniform(700, 1650); long = r.uniform(.09, .2); u = t_of(secs(long))
        drip = np.sin(2 * np.pi * np.cumsum(f * (1 - .38 * u / long)) / SR) * np.exp(-u / (long / 4)) * np.minimum(1, u / .004)
        drip = drip[:, None] * r.uniform(.5, 1.0) + band(r.normal(0, 1, (len(u), 1)), 2000, 9000) * np.exp(-u / .008)[:, None] * .25
        parts.append((when, drip))
        if r.random() < .3: parts.append((when + r.uniform(.12, .3), drip * .5))   # a second, off the same pipe
        when += r.uniform(.7, 2.4)
    x = room(mix(*parts), wet=.62, seconds=2.2)
    # Fold the echo that ran past the end back over the start, so the loop has no seam in it.
    n = secs(seconds); y = trickle.copy(); y[:min(n, len(x))] += x[:n]
    if len(x) > n: y[:len(x) - n] += x[n:]
    y = level(np.tanh(level(y, .30) * 1.8) / 1.8, .10)
    m = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, m)))[:, None]
    y[:m] *= w; y[-m:] *= w[::-1]
    return {'tunnel_water.ogg': y}
