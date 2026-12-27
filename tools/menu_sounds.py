"""The menu, with sounds from the real subway.

Measured from footage of a newer train closing its doors, a tap reader accepting a card, and
turnstiles being pushed through, then made here rather than cut out of anybody's recording. The
door chime is two electronic notes, about 555 and 440 hertz, the second a little under four
tenths of a second after the first. A tap is one plain high beep near 2,820 hertz. Moving is
only the turnstile's metal, and going back is doors sliding shut. Run it from the repo root.
"""
import sounds
from sounds import *

sounds.rng = np.random.default_rng(268)

def click(at=0, hard=1.0):
    # A pawl dropping into a ratchet, with the hollow arm behind it. No note of its own.
    return mix((at, band(noise(.035), 1400, 9000) * np.exp(-t_of(secs(.035)) / .005)[:, None] * hard),
               (at, tone(.09, 238, 205, decay=.025, attack=.001) * .32 * hard),
               (at + .004, tone(.06, 1960, decay=.012, attack=.001) * .10 * hard))

def chime_note(f, seconds):
    # A small loudspeaker, so the fourth harmonic is nearly as present as the note itself.
    t = t_of(secs(seconds))
    x = sum(tone(seconds, f * m, attack=.004) * a for m, a in [(1, 1), (2, .10), (3, .16), (4, .34), (6, .10)])
    return x * (np.minimum(1, t / .008) * np.exp(-np.maximum(t - .10, 0) / .24))[:, None]

# One push on the arm: two close clicks, the second softer.
save("menu_move.wav", peak(room(mix((0, click()), (.055, click(hard=.55))), wet=.16, seconds=.5), .62))

# The reader takes the card. The plastic tap comes first, then its one high beep, cut shorter
# than the reader's own half second so going through the menu fast stays pleasant.
t = t_of(secs(.17))
beep = tone(.17, 2820, attack=.003) + tone(.17, 5640, attack=.003) * .035
beep *= (np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, (.17 - t) / .035)))[:, None]
tap = mix((0, band(noise(.04), 500, 7000) * np.exp(-t_of(secs(.04)) / .008)[:, None] * .8),
          (0, tone(.07, 310, 260, decay=.018, attack=.001) * .35), (.018, beep * .38), (.03, click(hard=.45)))
save("menu_pick.wav", peak(room(tap, wet=.14, seconds=.6), .66))

# Play gets the door chime everybody waits for, at the pitches and spacing the newer cars use.
save("menu_start.wav", peak(room(mix((0, chime_note(555, .48)), (.38, chime_note(440, .85) * 1.08)), wet=.24, seconds=1.0), .72))

# Back is the doors themselves: rollers and air for most of a second, then the leaves meet.
seconds = .82; t = t_of(secs(seconds))
slide = band(noise(seconds), 60, 1300) + band(noise(seconds), 1500, 6500) * .20
slide *= (np.minimum(1, t / .08) * (.35 + .65 * np.sin(np.pi * np.clip(t / seconds, 0, 1) ** .85)) *
          np.minimum(1, np.maximum(0, (seconds - t) / .05)))[:, None]
ticks = [(float(w), band(noise(.025), 1000, 7500) * np.exp(-t_of(secs(.025)) / .005)[:, None]) for w in (.12, .25, .38, .50, .62, .72)]
thunk = mix((0, tone(.42, 76, 54, decay=.085, attack=.002)),
            (0, tone(.25, 183, decay=.045, attack=.001) * .42),
            (0, band(noise(.07), 250, 6500) * np.exp(-t_of(secs(.07)) / .014)[:, None] * .8),
            (.025, band(noise(.18), 2200, 9000) * np.exp(-t_of(secs(.18)) / .06)[:, None] * .22))
save("menu_back.wav", peak(room(mix((0, slide * .55), *ticks, (.79, thunk * 1.15)), wet=.24, seconds=.8), .78))

# An arm that will not move, hit once. There is no scolding beep to invent.
save("menu_denied.wav", peak(room(mix((0, click(hard=1.2)), (0, tone(.18, 112, 88, decay=.05, attack=.001) * .7)), wet=.15, seconds=.5), .66))
