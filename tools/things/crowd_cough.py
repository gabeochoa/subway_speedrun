# Coughs measured from real men and women, close and across a room. A cough is not one burst
# of noise: the throat opens with a sharp burst, air tears through for a tenth of a second, and
# then the voice itself catches for a short falling tail. Most of the strength stays between
# 250 and 700 hertz, in the shape of that person's throat. Usually a breath first, and usually
# two or three close together, each one less than the one before.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def throat(x, formants):
    f = np.fft.rfftfreq(len(x), 1 / SR); g = np.full(len(f), .05)
    for at, how, wide in formants: g += how * np.exp(-.5 * (np.log2(np.maximum(f, 20) / at) / wide) ** 2)
    g /= np.sqrt(1 + (75 / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], len(x), axis=0)

def voice(r, long, f0, formants, creak=0):
    t = t_of(secs(long))
    wobble = np.convolve(r.normal(0, 1, len(t) + 1200), np.ones(1200) / 1200, 'valid')[:len(t)] * 22
    f = f0 * (1.10 - .24 * t / long + (.05 + creak * .16) * wobble)
    phase = np.cumsum(f) / SR; x = np.zeros(len(t))
    for n in range(1, 34): x += np.sin(2 * np.pi * n * phase + r.uniform(0, 6.3)) / n ** .82
    if creak: x *= np.maximum(0, np.sin(2 * np.pi * phase)) ** 3 * 2.2  # pulses that only just catch
    shimmer = 1 + .18 * np.convolve(r.normal(0, 1, len(t) + 500), np.ones(500) / 500, 'valid')[:len(t)] * 14
    return throat((x * shimmer)[:, None], formants)

def one(r, f0, formants, size=1.0):
    long = .38; t = t_of(secs(long)); noise = r.normal(0, 1, (len(t), 1))
    burst = throat(noise, formants) * (np.minimum(1, t / .004) * np.exp(-t / .021))[:, None] * 2.6
    burst += shape(r.normal(0, 1, (len(t), 1)), low=6500, high=900) * (np.minimum(1, t / .003) * np.exp(-t / .012))[:, None] * .30
    tear_at = np.maximum(t - .030, 0)
    tear = (throat(r.normal(0, 1, (len(t), 1)), formants) + shape(r.normal(0, 1, (len(t), 1)), low=7600, high=1200) * .22)
    tear = tear * (np.minimum(1, tear_at / .018) * np.exp(-tear_at / .048) * (t > .030))[:, None] * .85
    tail_at = np.maximum(t - .105, 0)
    tail = (voice(r, long, f0, formants) * .72 + throat(r.normal(0, 1, (len(t), 1)), formants) * .35)
    tail = tail * (np.minimum(1, tail_at / .025) * np.exp(-tail_at / .068) * (t > .105))[:, None]
    return (burst + tear + tail) * size

def clear(r, f0, formants):
    # No burst. A rough low voice pushing air past whatever is there, twice.
    parts = []
    for at, long, size in ((0, .26, 1.0), (.36, .20, .72)):
        t = t_of(secs(long))
        x = voice(r, long, f0, formants, creak=1) * 1.2 + throat(r.normal(0, 1, (len(t), 1)), formants) * .55
        x += shape(r.normal(0, 1, (len(t), 1)), low=5200, high=900) * .16
        parts.append((at, x * (np.sin(np.pi * np.clip(t / long, 0, 1)) ** .7)[:, None] * size))
    return mix(*parts)

def hear():
    sounds.rng = np.random.default_rng(19); out = {}
    people = [
        (118, [(430, 1, .34), (1050, .42, .30), (2500, .16, .28)], [(.34, 1.0), (.72, .72)]),
        (205, [(520, 1, .32), (1250, .30, .28), (3000, .14, .26)], [(.30, 1.0), (.55, .82), (.79, .55)]),
        (96, [(380, 1, .36), (920, .36, .30), (2300, .12, .28)], [(.38, 1.0)]),
        (242, [(560, 1, .30), (1400, .28, .27), (3300, .12, .25)], [(.28, 1.0), (.52, .68)]),
        (78, [(400, 1, .34), (980, .30, .30), (2400, .10, .28)], None),
        (150, [(520, 1, .32), (1250, .36, .29), (2800, .13, .27)], [(.32, 1.0), (.66, .78), (.94, .46)]),
    ]
    for k, (f0, formants, coughs) in enumerate(people):
        r = np.random.default_rng(400 + k * 17)
        if coughs is None: x = clear(r, f0, formants)
        else:
            t = t_of(secs(.30))  # the breath they take first
            breath = (throat(r.normal(0, 1, (len(t), 1)), formants) + shape(r.normal(0, 1, (len(t), 1)), low=6500, high=700) * .35)
            breath = breath * ((t / .30) ** 1.7 * np.minimum(1, np.maximum(0, (.30 - t) / .035)))[:, None] * .16
            x = mix((0, breath), *[(at, one(r, f0 * (1 - i * .04), formants, size)) for i, (at, size) in enumerate(coughs)])
        near = room(x, wet=.08, seconds=.8)
        far = room(shape(x, low=2400, high=110, order=2) * .48, wet=.62, seconds=1.7)
        how = .68 / max(np.abs(near).max(), 1e-9)
        out[f'crowd_cough{k}.wav'] = near * how
        out[f'crowd_cough{k}_far.wav'] = far * how
    return out
