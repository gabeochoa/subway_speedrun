# The long escalator to the L. The steps move half a metre a second and one goes over the comb
# every 0.8 seconds, so the clacks in this loop are at the real rate. Under them: the drive motor,
# the chain, the handrail rollers, and one step that squeaks every time round.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(90)
    seconds = 8.0; t = t_of(secs(seconds))
    motor = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in [(90, .30, 0), (120, .16, 1), (180, .12, 2), (240, .05, .4), (360, .025, 1.7)])
    x = np.repeat(motor[:, None], 2, axis=1) + level(noise_loop(seconds, 500, 60, tilt=.6), .42) + level(noise_loop(seconds, 2600, 900, tilt=.2), .035)
    r = np.random.default_rng(7)
    for k in range(10):  # a step over the comb, 1.25 a second
        clack = band(r.normal(0, 1, (secs(.09), 2)), 300, 3600) * np.exp(-t_of(secs(.09)) / .018)[:, None]
        clack += np.repeat(tone(.12, 146 + r.uniform(-8, 8), decay=.035, attack=.002), 2, axis=1)[:len(clack)] * .5
        i = secs(k * .8 + .17); x[i:i + len(clack)] += clack * r.uniform(.35, .55)
        # the chain rollers between steps
        for j in range(3):
            i = secs(k * .8 + .35 + j * .17); tick = band(r.normal(0, 1, (secs(.035), 2)), 1200, 4200) * np.exp(-t_of(secs(.035)) / .007)[:, None]
            x[i:i + len(tick)] += tick * .13
    # One squeaky step: a dry roller, a short falling chirp with grit in it.
    u = t_of(secs(.34)); squeak = np.sin(2 * np.pi * np.cumsum(2150 - 620 * u / .34 + 90 * np.sin(2 * np.pi * 23 * u)) / SR)
    squeak = (squeak * np.sin(np.pi * u / .34) ** 1.4)[:, None] * .16 + band(noise(.34), 1600, 6000) * (np.sin(np.pi * u / .34) ** 2)[:, None] * .05
    i = secs(5.3); x[i:i + len(squeak)] += np.repeat(squeak, 2, axis=1)
    x = level(np.tanh(level(x, .30) * 1.8) / 1.8, .19)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'escalator_sound.ogg': x}
