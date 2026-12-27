# The buzzer between conductor and train operator: two harsh buzzes that mean the doors are clear.
# It is an old electromechanical buzzer, so it is mostly harmonics and it rattles its own housing.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(2)
    def buzz(long):
        t = t_of(secs(long)); x = np.zeros(len(t))
        for m in range(1, 24): x += np.sin(2 * np.pi * 117 * m * t + (m * 2.3) % 6.28) / m ** .72
        x = x[:, None] + band(noise(long), 900, 7000) * .35
        return x * (np.minimum(1, t / .012) * np.minimum(1, np.maximum(0, (long - t) / .025)))[:, None]
    return {'conductor_buzzer.wav': peak(room(mix((0, buzz(.38)), (.56, buzz(.38))), wet=.30, seconds=.9), .62)}
