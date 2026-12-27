# The three notes a newer train sings pulling out. The drive steps its switching rate up in stages,
# so each note is held steady rather than gliding, and the notes land close enough to a scale that
# everybody who rides these trains can hum them. Under them a real motor glides up without steps.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(142)
    def note(f, seconds):
        t = t_of(secs(seconds))
        # A switched drive, not a flute: strong odd harmonics, a carrier whine far above, and a
        # tremor at the switching rate's slow beat. It arrives fast and is cut by the next note.
        x = sum(tone(seconds, f * m, attack=.012) * a for m, a in [(1, 1), (2, .38), (3, .30), (4, .10), (5, .13), (6, .05), (7, .07), (9, .03)])
        x += tone(seconds, f * 13, f * 13.4, attack=.03) * .035 + tone(seconds, f * 19, attack=.03) * .015
        env = np.minimum(1, t / .05) * np.minimum(1, np.maximum(0, (seconds - t) / .22)) ** .6
        env *= .90 + .10 * np.sin(2 * np.pi * 29 * t)
        return x * env[:, None]
    seconds = 5.6; t = t_of(secs(seconds))
    # The motor under the notes glides the whole way, and the gears with it.
    hum = tone(seconds, 72, 196, attack=.1) * .50 + tone(seconds, 144, 392, attack=.1) * .18
    gear = tone(seconds, 940, 2380, attack=.15) * .055 + tone(seconds, 1880, 4760, attack=.15) * .018
    roll = band(noise(seconds), 45, 700) * .22
    body = (hum + gear + roll) * (np.minimum(1, t / .4) * np.minimum(1, np.maximum(0, (seconds - t) / 1.6)) ** .8)[:, None]
    x = mix((0, body), (.08, note(392.0, 1.45) * .82), (1.38, note(440.0, 1.45) * .92), (2.68, note(493.9, 2.3)))
    return {'motor_notes.wav': peak(room(x, wet=.32), .66)}
