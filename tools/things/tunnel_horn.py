# The real horns, measured from recordings of each kind of car. They are not chords: every one
# is a single note just under or over 400 hertz, and what tells them apart is what rides on it.
# The old cars are rough, with the octave nearly as strong as the note. The newer ones are
# cleaner, and the R160 has a strong third harmonic. All of them scoop up as the air gets in,
# spit a little at the attack, and fall off at the end. No recording is used, only the notes.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(370); out = {}
    cars = {
        'r62': (401, [1, .82, .50, .22, .11, .08], .16),
        'r68': (398, [1, .65, .42, .35, .18, .10], .13),
        'r142': (393, [1, .45, .30, .25, .20, .10], .08),
        'r160': (390, [1, .55, .75, .38, .30, .16], .07),
    }
    for name, (f0, harmonics, rough) in cars.items():
        r = np.random.default_rng(370 + len(name) * 13 + int(f0))
        def blast(long):
            t = t_of(secs(long))
            # Air getting in: the note starts flat and is itself in about a tenth of a second.
            f = f0 * (1 - .028 * np.exp(-t / .045) - .012 * np.clip((t - long + .14) / .14, 0, 1) ** 2)
            f = f * (1 + .0018 * np.sin(2 * np.pi * 13 * t) + .0012 * np.convolve(r.normal(0, 1, len(t) + 900), np.ones(900) / 900, 'valid')[:len(t)] * 18)
            phase = np.cumsum(f) / SR; x = np.zeros(len(t))
            for n, how in enumerate(harmonics, 1): x += np.sin(2 * np.pi * n * phase + n * .7) * how
            x = x[:, None] + band(r.normal(0, 1, (len(t), 1)), 500, 4200) * (rough * (.35 + np.exp(-t / .07)))[:, None]
            env = np.minimum(1, t / .075) ** 1.3 * np.minimum(1, np.maximum(0, (long - t) / .13) ** .8)
            return x * env[:, None]
        x = shape(mix((0, blast(.62)), (.96, blast(1.15) * 1.05)), low=2500, high=120, order=2)
        out[f'tunnel_horn_{name}.wav'] = peak(room(x, wet=.58, seconds=2.3), .72)
    return out
