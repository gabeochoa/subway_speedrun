# Breathing hard through an open mouth, from real recordings after running and from a camera
# on a runner's chest. The in-breath is shorter, sharper and higher; the out-breath is longer,
# lower and broader. Mostly air shaped by one mouth and throat, with no voice in it. A phone at
# the chest adds dull wind and a little cloth and takes the top off both.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def mouth(x, formants):
    f = np.fft.rfftfreq(len(x), 1 / SR); g = np.full(len(f), .06)
    for at, how, wide in formants: g += how * np.exp(-.5 * (np.log2(np.maximum(f, 20) / at) / wide) ** 2)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], len(x), axis=0)

def air(r, long, into, size=1.0):
    t = t_of(secs(long)); u = t / long
    formants = [(690, 1, .42), (1750, .55, .38), (3200, .22, .34)] if into else [(500, 1, .44), (1180, .46, .40), (2600, .15, .36)]
    x = mouth(r.normal(0, 1, (len(t), 1)), formants)
    x += shape(r.normal(0, 1, (len(t), 1)), low=6800 if into else 4600, high=900 if into else 600) * (.16 if into else .09)
    # Air catches and flutters irregularly; it never hisses at one steady level.
    flutter = 1 + .22 * np.convolve(r.normal(0, 1, len(t) + 1800), np.ones(1800) / 1800, 'valid')[:len(t)] * 20
    flutter += .10 * np.convolve(r.normal(0, 1, len(t) + 260), np.ones(260) / 260, 'valid')[:len(t)] * 8
    if into: env = np.minimum(1, u / .13) ** .7 * (1 - .58 * np.clip((u - .13) / .87, 0, 1) ** 1.4) * np.minimum(1, (1 - u) / .10)
    else: env = np.minimum(1, u / .19) ** .8 * (1 - .66 * np.clip((u - .19) / .81, 0, 1) ** 1.2) * np.minimum(1, (1 - u) / .14)
    wind = shape(r.normal(0, 1, (len(t), 1)), low=190, high=35) * .55
    cloth = shape(r.normal(0, 1, (len(t), 1)), low=3800, high=500) * np.maximum(0, np.sin(2 * np.pi * (2.1 + r.uniform(-.2, .2)) * t + r.uniform(0, 6)))[:, None] ** 6 * .10
    return shape((x * flutter[:, None] + wind + cloth) * env[:, None], low=4400, high=38, order=2) * size

def hear():
    sounds.rng = np.random.default_rng(37); out = {}
    for k in range(8):
        r = np.random.default_rng(700 + k * 31)
        into, out_long = r.uniform(.50, .60), r.uniform(.74, .86)
        x = mix((0, air(r, into, True, 1.0)), (into + r.uniform(.05, .11), air(r, out_long, False, r.uniform(.82, .96))))
        out[f'breath_cycle{k}.wav'] = peak(x, .58)
    r = np.random.default_rng(991)
    out['breath_deep.wav'] = peak(mix((0, air(r, .82, True, 1.08)), (.92, air(r, 1.18, False, .94))), .60)
    return out
