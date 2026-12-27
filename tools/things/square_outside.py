# Times Square at seven in the evening. Traffic never really stops, a hundred voices blur into one
# wash, and horns and buses arrive on their own clocks so the same moment never comes round again.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(4207)
    seconds = 32.0; t = t_of(secs(seconds))
    bed = level(noise_loop(seconds, 900, 38, tilt=.65), .82) + level(noise_loop(seconds, 7000, 650, tilt=.3), .30)
    bed += level(noise_loop(seconds, 140, 28, tilt=.5), .50)  # buses and trucks idling a block away
    bed *= (1 + .10 * np.sin(2 * np.pi * 3 * t / seconds + 2) + .06 * np.sin(2 * np.pi * 7 * t / seconds))[:, None]
    x = bed
    # Six cars past in the loop, some each way. Tires do most of it; the engine note falls about a
    # semitone at the closest point, which is the part your ear uses to place it.
    for when, long, way, size, note in [(2.2, 3.4, 1, 1.0, 92), (6.1, 2.6, -1, .7, 118), (9.4, 4.2, 1, 1.25, 74),
                                        (14.0, 2.2, -1, .55, 132), (17.3, 3.6, 1, .9, 84), (21.2, 2.8, -1, .75, 104)]:
        u = np.linspace(0, 1, secs(long))
        swell = np.sin(np.pi * u) ** 1.7
        car = band(noise(long), 500, 7000)[:, 0] * .85 + band(noise(long), 60, 500)[:, 0] * .8
        freq = note * (1.06 - .12 / (1 + np.exp(-(u - .5) * 14))) * (1 + .25 * u)
        car += .32 * np.sin(2 * np.pi * np.cumsum(freq) / SR) + .13 * np.sin(4 * np.pi * np.cumsum(freq) / SR)
        car *= swell
        left = .5 - way * .38 * (2 * u - 1)
        at = secs(when)
        x[at:at + len(car)] += size * np.stack([car * left, car * (1 - left)], axis=1) * 2
    # A hundred voices with no words left in them: short voiced syllables, too many and too far
    # away to follow any one person, plus feet and bags on the pavement underneath.
    r=np.random.default_rng(77); voices=np.zeros_like(x)
    for i in range(850):
        at=r.uniform(0,seconds-.3); long=r.uniform(.07,.20); f0=r.uniform(85,230); t2=t_of(secs(long))
        buzz=sum(np.sin(2*np.pi*(f0*m+r.uniform(-8,8))*t2+r.uniform(0,6.28))*a for m,a in [(1,.5),(2,1),(3,.75),(4,.4),(6,.18)])
        y=band((buzz+r.normal(0,.45,len(t2)))[:,None],260,3400)[:,0]*np.sin(np.pi*t2/long)**1.5
        pan=r.uniform(.08,.92); voices[secs(at):secs(at)+len(y)] += y[:,None]*np.array([pan,1-pan])*r.uniform(.25,1.0)
    x += level(voices,.16) + level(band(noise_loop(seconds,5200,900,tilt=.2),900,5200),.045)
    x = level(np.tanh(level(x, .30) * 1.6) / 1.6, .20)  # a phone on a street is always riding its level
    n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    x[:n] *= w; x[-n:] *= w[::-1]

    # Two horns a third apart in one housing, which is why a car horn is not a note. Somebody leans
    # on it twice, buildings bounce it back.
    def honk(long):
        t = t_of(secs(long)); y = np.zeros((len(t), 1))
        for f in (370, 466):
            y += sum(tone(long, f * m, f * m * .997, attack=.008) * a for m, a in [(1, 1), (2, .62), (3, .40), (4, .22), (5, .14), (6, .07), (8, .04)])
        return y * (np.minimum(1, t / .015) * np.minimum(1, np.maximum(0, (long - t) / .06)))[:, None]
    horn = peak(room(mix((0, honk(.34)), (.52, honk(.62) * 1.08)), wet=.30, seconds=1.1), .62)

    # A bus stopping: diesel dropping to idle, then the air brakes let go all at once.
    seconds = 2.6; t = t_of(secs(seconds))
    freq = 58 - 16 / (1 + np.exp(-(t - .7) * 5))
    diesel = sum(np.sin(2 * np.pi * np.cumsum(freq * m) / SR) * a for m, a in [(1, 1), (2, .7), (3, .35), (4, .28), (6, .12), (8, .07)])[:, None]
    diesel *= (1 + .35 * np.sin(2 * np.pi * np.cumsum(freq / 2) / SR))[:, None]  # it lopes at idle
    air = band(noise(1.5), 2400, 11000) + band(noise(1.5), 700, 2600) * .5
    u = t_of(len(air)); air *= (np.minimum(1, u / .03) * np.exp(-u / .42))[:, None]
    bus = mix((0, diesel * .30 * (np.minimum(1, t / .2) * np.minimum(1, np.maximum(0, (seconds - t) / .8)))[:, None]),
              (.78, air * 1.15), (.78, band(noise(.12), 180, 1800) * np.exp(-t_of(secs(.12)) / .035)[:, None] * .5))
    return {'square_outside.ogg': x, 'square_horn.wav': horn, 'square_bus.wav': peak(bus, .70)}
