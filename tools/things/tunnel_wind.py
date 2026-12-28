# Air pushed ahead of a train. In a tunnel the train is a piston and the platform feels it before
# anything is in sight: a low rumble that is more pressure than sound, gusts over it, and paper and
# dust hissing along the tiles. The game raises it over the seconds before a train arrives.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(31)
    seconds = 8.0; t = t_of(secs(seconds))
    gusts = .72 + .28 * np.sin(2 * np.pi * 5 * t / seconds + 1.2) + .14 * np.sin(2 * np.pi * 13 * t / seconds)
    x = level(noise_loop(seconds, 240, 24, tilt=.8), .95) * gusts[:, None]
    x += level(noise_loop(seconds, 1100, 180, tilt=.5), .34) * (gusts ** 2)[:, None]
    x += level(noise_loop(seconds, 3800, 1600, tilt=.2), .025) * (np.maximum(0, np.sin(2 * np.pi * 5 * t / seconds + 1.6)) ** 3)[:, None]  # grit along the floor, only in the gusts
    x = level(np.tanh(level(x, .30) * 1.8) / 1.8, .20)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'tunnel_wind.ogg': x}
