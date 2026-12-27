# A tube that is on its way out. The ballast buzzes at twice the mains rate with a tall stack of
# harmonics, the tube sputters when it nearly goes out, and now and then it pings as it restrikes.
# Only a few lamps in the station do this, and you have to be under one to notice.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(120)
    seconds = 7.0; t = t_of(secs(seconds)); x = np.zeros(len(t))
    for m in range(1, 40):
        f = 120 * m
        a = 1 / m ** .9 * (1 + .55 * np.exp(-((np.log(f / 2400)) ** 2) / .5))  # the fixture rings up there
        x += a * np.sin(2 * np.pi * f * t + (m * 1.7) % 6.28)
    # It sputters: the level drops and catches a few times in the loop, never quite going out.
    env = np.ones(len(t))
    for when, deep in [(1.3, .45), (1.42, .7), (3.8, .55), (5.6, .3), (5.74, .8), (5.88, .5)]:
        env -= deep * np.exp(-((t - when) / .035) ** 2)
    x = (x * env)[:, None] + band(noise(seconds), 3000, 10000) * .035
    x = np.repeat(x, 2, axis=1)
    for when in (1.45, 5.92):  # the ping as it restrikes
        ping = tone(.3, 3260, 3180, decay=.07, attack=.001) * .12
        i = secs(when); x[i:i + len(ping)] += np.repeat(ping, 2, axis=1)
    x = level(x, .07)
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]
    return {'lamp_buzz.ogg': x}
