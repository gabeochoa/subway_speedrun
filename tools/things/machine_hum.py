# The fan inside a fare machine, and the lit ads beside the turnstiles. A small fan is mostly air
# with a blade tone in it, and the power supply hums underneath. You only hear any of it with your
# shoulder against the machine.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(60)
    seconds = 6.0; t = t_of(secs(seconds))
    fan = level(noise_loop(seconds, 2400, 220, tilt=.4), .80) + level(noise_loop(seconds, 8000, 2400, tilt=.1), .16)
    fan *= (1 + .07 * np.sin(2 * np.pi * 3 * t / seconds + 1))[:, None]           # it hunts a little
    tones = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in
                [(120, .20, 0), (240, .10, 1.2), (360, .035, 2), (1173, .05, .5), (2347, .018, 1.9)])  # hum, and blades
    x = level(fan + np.repeat(tones[:, None], 2, axis=1), .15)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'machine_hum.ogg': x}
