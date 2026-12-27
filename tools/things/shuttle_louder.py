# An old IRT train in a low, short station, measured next to the 1 2 3 in real platform
# footage. The shuttle stands about 8 to 11 dB over its quiet platform where the others stand
# 5 or 6, and a phone has already squashed both. Most of it is under 600 hertz, with brake
# screech over the top when it is stopping.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(42); r = np.random.default_rng(42)
    # Dense, not peaky: rumble under 200, steady wheel roar over it, then a soft limiter.
    roll = level(noise_loop(8, 210, 38, tilt=.15), .34) + level(noise_loop(8, 1500, 400, tilt=.35), .22) + level(noise_loop(8, 520, 160, tilt=.3), .18)
    t = t_of(len(roll))
    # Cars and trucks passing, not one smooth wash.
    roll *= (1 + .22 * np.sin(2 * np.pi * 1.25 * t) + .12 * np.sin(2 * np.pi * 5.0 * t + 1))[:, None]
    for at in np.arange(0, 8, .8):
        for axle in (0, .13):
            k = secs(float(at + axle)); n = secs(.16); u = t_of(n)
            thump = np.repeat((np.sin(2 * np.pi * (68 - 20 * u) * u) * np.exp(-u / .045))[:, None] * .5, 2, axis=1)
            thump += shape(r.normal(0, 1, (n, 2)), low=900, high=90) * np.exp(-u / .025)[:, None] * .22
            roll[k:k + n] += thump[:len(roll) - k]
    # Brake screech: two close tones beating, over torn air, never quite steady.
    long = 3; t = t_of(secs(long)); brake = np.zeros((len(t), 1))
    for f, how in ((3180, 1.0), (3430, .62), (6420, .18)):
        brake += np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * .7 * t + f) + .006 * np.sin(2 * np.pi * 3.1 * t))) / SR)[:, None] * how
    brake = brake * (.78 + .22 * np.sin(2 * np.pi * 1.7 * t))[:, None] + level(noise_loop(long, 7000, 1200, channels=1, tilt=.2), .25)
    # Couplers and the end of the line taking the stop.
    u = t_of(secs(.8))
    bump = (np.sin(2 * np.pi * (58 - 16 * u) * u) * np.exp(-u / .13))[:, None]
    bump += shape(r.normal(0, 1, (len(u), 1)), low=1400, high=70) * np.exp(-u / .05)[:, None] * .7
    bump = mix((0, bump), (.17, shape(r.normal(0, 1, (secs(.4), 1)), low=2200, high=250) * np.exp(-t_of(secs(.4)) / .07)[:, None] * .35))
    roll = np.tanh(roll * 2.1) / np.tanh(2.1)
    return {'shuttle_roll.ogg': peak(roll, .88), 'shuttle_brake.ogg': peak(np.repeat(brake, 2, axis=1), .58),
            'shuttle_bump.wav': peak(room(bump, wet=.42, seconds=1.4), .82)}
