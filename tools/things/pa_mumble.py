# A loudspeaker nobody can make out. There are no words here at all: syllables with the shape of a
# voice, formants moving the way vowels move them, consonants as short bursts, and the cadence of
# somebody reading an announcement. Then a bad speaker takes everything above 2400 hertz, which is
# where the words were, and the tiles bounce the rest around until it is soup.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

VOWELS = [(730, 1090), (440, 1800), (270, 2290), (570, 840), (300, 870), (640, 1190), (400, 1000)]

def say(r, base, phrases):
    parts = []; at = .42
    for p, syllables in enumerate(phrases):
        for i in range(syllables):
            long = r.uniform(.13, .24) * (1.5 if i == syllables - 1 else 1)
            # Pitch starts up, sags through the phrase, and lifts a little if more is coming.
            f0 = base * (1.10 - .16 * i / max(1, syllables - 1) + r.uniform(-.03, .05))
            if i == syllables - 1 and p < len(phrases) - 1: f0 *= 1.07
            f1, f2 = VOWELS[r.integers(len(VOWELS))]
            t = t_of(secs(long)); x = np.zeros(len(t))
            freq = f0 * (1 + .012 * np.sin(2 * np.pi * 5.2 * t + r.uniform(0, 6)) + r.uniform(-.01, .01))
            phase = 2 * np.pi * np.cumsum(freq) / SR
            for m in range(1, 26):
                f = f0 * m
                a = (np.exp(-((np.log(f / f1)) ** 2) / .18) + .55 * np.exp(-((np.log(f / f2)) ** 2) / .12) + .06) / m ** .35
                x += a * np.sin(m * phase + r.uniform(0, .2))
            env = np.minimum(1, t / .025) * np.minimum(1, np.maximum(0, (long - t) / .05))
            parts.append((at, (x * env)[:, None] * r.uniform(.75, 1.05)))
            if r.random() < .75:  # a consonant in front of it
                c = band(r.normal(0, 1, (secs(.07), 1)), r.uniform(900, 2000), 5000)
                parts.append((max(.3, at - .035), c * np.exp(-t_of(len(c)) / .018)[:, None] * .35))
            at += long + r.uniform(.015, .07)
        at += r.uniform(.34, .55)
    return mix(*parts), at

def hear():
    sounds.rng = np.random.default_rng(77); out = {}
    for k, (base, phrases) in enumerate([(112, [6, 8, 5]), (168, [5, 7, 7, 4])]):
        r = np.random.default_rng(300 + k)
        voice, long = say(r, base, phrases)
        voice = shape(voice, low=2400, high=340, order=3)  # the speaker. The words do not survive it
        voice = np.tanh(voice * 2.2) / 2.2                 # and it is being driven too hard
        t = t_of(len(voice))
        voice += (np.sin(2 * np.pi * 120 * t) * .012 + np.sin(2 * np.pi * 240 * t) * .006)[:, None]
        click = lambda: band(noise(.05), 700, 9000) * np.exp(-t_of(secs(.05)) / .008)[:, None]
        x = mix((0, click() * .8), (.06, voice), (long + .18, click() * .65))
        out[f'pa_mumble{k}.wav'] = peak(room(x, wet=.58, seconds=1.8), .60)
    return out
