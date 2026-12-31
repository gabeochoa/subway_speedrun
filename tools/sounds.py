# Rebuilds resources/sounds. Run from the repo root: python3 tools/sounds.py
# Needs numpy and ffmpeg. Downloads go to dl/sounds and stay there, so a second run is offline.
#
# The recordings are all CC0, checked on their own pages (see CREDITS.md):
#   crowd    eguobyte, about a thousand people chatting in a big space, almost no distinct words
#   train    Bert76, a Desiro train pulling out of a station
#   steps    GboxMikeFozzy recorded walking through a subway, layered with Fantozzi's stone steps
# Everything else is made here. The subway steps on their own are dull thumps with the hiss taken
# out, so each one also gets a real shoe scuff on stone, the way your own feet sound on tile when
# the phone is up at your chest. Loops made here are built in the frequency domain, which means
# they wrap around exactly. Recorded loops crossfade their own tail over their head.
import os, subprocess, urllib.request, wave
import numpy as np

SR = 48000
DL, OUT = 'dl/sounds', 'resources/sounds'
rng = np.random.default_rng(7)

URLS = {
    'crowd.wav': 'https://upload.wikimedia.org/wikipedia/commons/a/a9/360703_eguobyte_large-crowd-medium-distance-stereo.wav',
    'train.ogg': 'https://commons.wikimedia.org/wiki/Special:FilePath/DesiroTrainDeparting.ogg',
    'fantozzi.7z': 'https://opengameart.org/sites/default/files/Fantozzi-footsteps.7z',
    **{f'subway{n}.ogg': 'https://opengameart.org/sites/default/files/' + (f'0{n}-footstep_0.ogg' if n == 1 else f'0{n}-footstep.ogg') for n in range(1, 7)},
}

def fetch():
    os.makedirs(DL, exist_ok=True)
    for name, url in URLS.items():
        path = f'{DL}/{name}'
        if not os.path.exists(path):
            print('get', url)
            req = urllib.request.Request(url, headers={'User-Agent': 'subway-speedrun tools/sounds.py'})
            with urllib.request.urlopen(req, timeout=120) as r, open(path + '.part', 'wb') as f: f.write(r.read())
            os.rename(path + '.part', path)
    if not os.path.exists(f'{DL}/Fantozzi-footsteps'):
        subprocess.run(['bsdtar', '-xf', f'{DL}/fantozzi.7z', '-C', DL], check=True)

def load(path, channels=2):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ar', str(SR), '-ac', str(channels), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).astype(np.float64).reshape(-1, channels)

def shape(x, low=None, high=None, order=2):
    # Zero phase filtering. It rings a little before a sharp hit, so the orders stay low.
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones(len(f))
    if low: g /= np.sqrt(1 + (f / low) ** (2 * order))
    if high: g *= 1 / np.sqrt(1 + (high / np.maximum(f, 1)) ** (2 * order)); g[0] = 0
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g.reshape(-1, *([1] * (x.ndim - 1))), len(x), axis=0)

def band(x, lo, hi, order=2): return shape(x, low=hi, high=lo, order=order)
def less_top(x, hz=1800, keep=.4):
    # Against the walks: rooms and concrete take the top off, without turning a thing into mud.
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 - (1 - keep) / (1 + (hz / np.maximum(f, 1)) ** 2)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g.reshape(-1, *([1] * (x.ndim - 1))), len(x), axis=0)
def rms(x): return float(np.sqrt((x ** 2).mean()))
def level(x, target): return x * (target / max(rms(x), 1e-9))
def peak(x, target): return x * (target / max(np.abs(x).max(), 1e-9))
def secs(s): return int(round(s * SR))
def t_of(n): return np.arange(n) / SR

def fade(x, into=0.005, out=0.05):
    x = x.copy()
    a, b = min(secs(into), len(x)), min(secs(out), len(x))
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5
    return x

def noise_loop(seconds, low, high, channels=2, tilt=0.5):
    # Random phases at whole cycles per loop, so the end joins the start with nothing to hide.
    n = secs(seconds); f = np.fft.rfftfreq(n, 1 / SR)
    g = np.maximum(f, 1) ** -tilt / np.sqrt(1 + (f / low) ** 4) / np.sqrt(1 + (high / np.maximum(f, 1)) ** 4); g[0] = 0
    cols = [np.fft.irfft(g * np.exp(2j * np.pi * rng.random(len(f))), n) for _ in range(channels)]
    return np.stack(cols, axis=1)

def noise(seconds, channels=1): return rng.normal(0, 1, (secs(seconds), channels))

def tone(seconds, start, end=None, decay=None, attack=0.005):
    n = secs(seconds); t = t_of(n)
    freq = np.linspace(start, start if end is None else end, n)
    x = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    env = np.minimum(1, t / attack) * (np.exp(-t / decay) if decay else 1)
    return (x * env)[:, None]

def room(x, wet=0.25, seconds=1.5):
    # A tiled hall made of decaying noise, plus the first few hard bounces off the floor and walls.
    if x.shape[1] == 1: x = np.repeat(x, 2, axis=1)
    n = secs(seconds); t = t_of(n)
    out = np.zeros((len(x) + n, 2))
    for c in range(2):
        ir = rng.normal(0, 1, n) * np.exp(-t / 0.27) * np.minimum(1, t / 0.012)
        ir = band(ir[:, None], 170, 2700)[:, 0]
        for when, how in [(0.017, .5), (0.031, .38), (0.052, .3), (0.079, .22), (0.117, .15), (0.168, .1)]:
            ir[secs(when + c * 0.004)] += how * (1 if c else -0.8)
        size = 1 << int(np.ceil(np.log2(len(x) + n)))
        out[:, c] += np.fft.irfft(np.fft.rfft(x[:, c], size) * np.fft.rfft(ir, size), size)[:len(x) + n] / np.sqrt((ir ** 2).sum())
    out[:len(x)] += x
    out[len(x):] *= wet; out[:len(x)] = x + (out[:len(x)] - x) * wet
    return fade(out, 0.001, 0.25)

def mix(*parts):
    # Each part is (when in seconds, sound). Mono sounds go to both sides.
    n = max(secs(w) + len(x) for w, x in parts)
    wide = max(x.shape[1] for _, x in parts)
    out = np.zeros((n, wide))
    for w, x in parts: out[secs(w):secs(w) + len(x)] += x if x.shape[1] == wide else np.repeat(x, wide, axis=1)
    return out

def loop_from(x, start, length, cross):
    # The first seconds of the loop are the tail fading into the head, so the join is real audio.
    seg = x[secs(start):secs(start + length + cross)]
    L, X = secs(length), secs(cross)
    out = seg[:L].copy(); t = np.linspace(0, np.pi / 2, X)[:, None]
    out[:X] = seg[:X] * np.sin(t) + seg[L:L + X] * np.cos(t)
    return out

def even_out(x, window=0.8):
    # A phone rides its own level. This does the same slowly, so a train loop doesn't swell.
    n = secs(window) | 1
    power = np.convolve(np.pad((x ** 2).mean(1), n // 2, mode='edge'), np.ones(n) / n, 'valid')
    gain = np.clip(np.median(np.sqrt(power)) / np.maximum(np.sqrt(power), 1e-6), 0.55, 1.8)
    return x * gain[:, None]

def save(name, x):
    x = np.clip(x, -0.98, 0.98)
    if name.endswith('.wav'):
        with wave.open(f'{OUT}/{name}', 'wb') as w:
            w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype('<i2').tobytes())
    else:
        # Vorbis encodes the two ends without knowing about each other, so ease the last few
        # milliseconds down. It is far too short to hear as a dip and it stops a seam click.
        x = x.copy(); n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
        x[:n] *= w; x[-n:] *= w[::-1]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-',
                        '-c:a', 'vorbis', '-strict', '-2', '-q:a', '6', f'{OUT}/{name}'], input=x.astype(np.float32).tobytes(), check=True)
    print(f'{name:20s} {len(x)/SR:6.2f}s  {x.shape[1]}ch  rms {rms(x):.3f}  peak {np.abs(x).max():.3f}  {os.path.getsize(f"{OUT}/{name}")//1024} KB')

def trimmed(x, length=0.34, before=0.003):
    # Start every step the same few milliseconds before the shoe lands, or it feels late.
    at = int(np.argmax(np.abs(x[:, 0]) > 0.15 * np.abs(x).max()))
    x = x[max(0, at - secs(before)):]
    return fade(np.pad(x[:secs(length)], ((0, max(0, secs(length) - len(x))), (0, 0))), 0.001, 0.08)

def steps():
    thumps = [trimmed(shape(load(f'{DL}/subway{n}.ogg', 1), low=6500, high=65)) for n in range(1, 7)]
    scuffs = [trimmed(shape(load(f'{DL}/Fantozzi-footsteps/flac/Fantozzi-Stone{s}{n}.flac', 1), low=5600, high=220))
              for s in 'LR' for n in range(1, 4)]
    for i in range(12):
        # Twelve pairings of six thumps and six scuffs, each nudged in pitch, so no two steps match.
        def pitched(x, by):
            at = np.arange(len(x)) * by
            return np.interp(at, np.arange(len(x)), x[:, 0], right=0)[:, None]
        thump = pitched(thumps[i % 6], 0.94 + 0.025 * (i // 6) + 0.008 * i)
        scuff = pitched(scuffs[(i * 5 + i // 6) % 6], 1.04 - 0.012 * i)
        x = peak(thump, .82) + np.roll(peak(fade(scuff, 0.001, 0.13), .30 + .02 * (i % 3)), secs(0.002 * (i % 3)), axis=0)
        x = np.tanh(x * 1.15) / 1.15
        x *= .17 / rms(x[:secs(.12)])  # match what the ear weighs, not the tallest sample
        save(f'step{i}.wav', fade(np.tanh(x * 1.2) / 1.2, 0.0005, 0.06))

def loops():
    crowd = less_top(shape(load(f'{DL}/crowd.wav'), high=75), 1500, .20)
    crowd = loop_from(np.tanh(crowd * 6) / 6, 2.0, 28.0, 3.0)  # steady stretch, avoids a clap near 38s
    save('crowd.ogg', level(crowd, .18))
    # The same loop through a train wall, in step with it, so going inside is a crossfade.
    save('crowd_inside.ogg', level(shape(crowd, low=430, order=3), .18))

    train = load(f'{DL}/train.ogg')
    train = less_top(shape(train, high=32), 1800, .26) + shape(train, low=150) * 1.1  # phones lose the bottom; put some back
    train = loop_from(even_out(train), 12.0, 7.0, 2.0)  # rolling at speed, past the traction whine
    save('train.ogg', level(np.tanh(train * 3) / 3, .22))

    # Station air: vents, the mains hum under them, and a slow swell from somewhere down the tunnel.
    n = secs(16); t = t_of(n)
    air = level(noise_loop(16, 850, 45), .75) + level(noise_loop(16, 2800, 1400), .015) + level(noise_loop(16, 110, 30), .55)
    air *= (1 + .14 * np.sin(2 * np.pi * 2 * t / 16 + 1) + .07 * np.sin(2 * np.pi * 5 * t / 16))[:, None]
    hum = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in [(60, .16, 0), (120, .10, 1.3), (180, .035, 2.1), (240, .02, .6)])
    save('air.ogg', np.roll(level(air + hum[:, None], .13), secs(3.7), axis=0))  # rolled so the seam sits where the hum is quiet

    # Inside a car the air conditioning is most of what you hear, with the electrics under it.
    t = t_of(secs(12))
    car = level(noise_loop(12, 1700, 260), .8) + level(noise_loop(12, 300, 40), .5)
    car *= (1 + .06 * np.sin(2 * np.pi * 3 * t / 12))[:, None]
    hum = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in [(120, .10, 0), (240, .045, 1), (360, .02, 2)])
    save('car.ogg', level(car + hum[:, None], .15))

def hiss(seconds, lo=1800, hi=9000, swell=(0.05, 0.15)):
    x = band(noise(seconds), lo, hi); t = t_of(len(x))
    return x * (np.minimum(1, t / swell[0]) * np.minimum(1, (seconds - t) / swell[1]))[:, None]

def clunk(pitch=1.0, hard=1.0):
    # Metal with something heavy behind it: a few inharmonic partials, none of them lasting.
    parts = [(0, tone(.5, 82 * pitch, 58 * pitch, decay=.09, attack=.002) * .9),
             (0, tone(.4, 187 * pitch, decay=.055, attack=.001) * .45),
             (0, tone(.3, 1240 * pitch, decay=.028, attack=.001) * .18 * hard),
             (0, tone(.25, 2130 * pitch, decay=.016, attack=.001) * .10 * hard),
             (0, tone(.2, 3470 * pitch, decay=.009, attack=.001) * .05 * hard),
             (0, band(noise(.06), 300, 6000) * np.exp(-t_of(secs(.06)) / .012)[:, None] * .5 * hard)]
    return mix(*parts)

def slide(seconds, closing):
    # Rollers in a track: rumble that comes and goes, with little ticks as they pass the joints.
    x = band(noise(seconds), 55, 1400) * 1.0 + band(noise(seconds), 1400, 5200) * .16
    t = t_of(len(x))
    speed = np.sin(np.pi * np.clip(t / seconds, 0, 1) ** (0.8 if closing else 1.15)) ** .65
    x *= (0.15 + speed)[:, None] * (1 + .35 * np.sin(2 * np.pi * 9 * t + 2 * np.sin(2 * np.pi * 2.3 * t)))[:, None]
    ticks = [(float(w), band(noise(.03), 900, 7000) * np.exp(-t_of(secs(.03)) / .006)[:, None] * 1.4)
             for w in np.linspace(.14, seconds - .16, 7) + rng.normal(0, .015, 7)]
    return mix((0, x), *ticks)

def one_shots():
    # Brake squeal: several partials sliding down together and beating, because one sine is a beep.
    seconds = 4.2; t = t_of(secs(seconds))
    env = np.minimum(1, t / .7) ** 1.5 * np.minimum(1, np.maximum(0, (seconds - t) / .9)) ** .7
    env *= .78 + .22 * np.sin(2 * np.pi * (2.1 * t + .5 * np.sin(2 * np.pi * .7 * t)))
    x = sum(tone(seconds, f, f * .72, attack=.01) * a for f, a in [(2860, 1), (2897, .55), (4310, .18), (5740, .09), (1430, .18), (8620, .02)])
    x = x * env[:, None] + band(noise(seconds), 2200, 5200) * env[:, None] * .12
    save('brake.wav', peak(room(mix((0, x), (3.55, hiss(.7, 2500, 10000) * .5)), wet=.4), .72))

    # Our own two notes, a fifth apart, struck softly. No real system's chime.
    def note(f):
        return sum(tone(1.5, f * m, decay=d, attack=.004) * a for m, a, d in [(1, 1, .55), (2, .34, .3), (3, .10, .16), (4.2, .04, .08)])
    save('chime.wav', peak(room(mix((0, note(659.3)), (.34, note(493.9) * 1.05)), wet=.35), .7))

    open_x = mix((0, clunk(1.25, .7) * .6), (.03, hiss(.55) * .8), (.12, slide(1.15, False) * 1.2), (1.26, clunk(.9, .45) * .75))
    save('doors_open.wav', peak(room(open_x, wet=.28), .8))
    shut = mix((0, hiss(.3) * .5), (.05, slide(1.0, True) * 1.25), (1.04, clunk(.78, .8) * 1.15), (1.06, hiss(.35, 500, 3200) * .55))
    save('doors_shut.wav', peak(room(shut, wet=.28), .85))

    for i, (pitch, cloth) in enumerate([(1.0, .8), (.88, 1.0), (1.13, .65)]):
        # A shoulder, not a wall: a low thud with cloth over it and the phone knocked in your hand.
        body = tone(.45, 68 * pitch, 47 * pitch, decay=.075, attack=.004)
        rustle = band(noise(.38), 180, 1500) * (np.exp(-t_of(secs(.38)) / .11) * (1 + .6 * np.sin(2 * np.pi * 23 * t_of(secs(.38)))))[:, None]
        knock = mix((0, tone(.12, 214 * pitch, decay=.03, attack=.001) * .35),
                    (0, band(noise(.05), 400, 3500) * np.exp(-t_of(secs(.05)) / .01)[:, None] * .5))
        save(f'bump{i}.wav', peak(mix((0, body), (0, rustle * cloth * .55), (.004, knock)), .86))
    # A fist, heard from inside the head it landed on: mostly low, no crack and nothing wet.
    body = tone(.6, 58, 38, decay=.11, attack=.002) + tone(.6, 116, 82, decay=.06, attack=.002) * .45
    rustle = band(noise(.3), 140, 900) * np.exp(-t_of(secs(.3)) / .07)[:, None]
    save('punch.wav', peak(mix((0, body), (0, rustle * .5)), .92))
    save('ring.wav', peak(mix((0, tone(1.6, 2630, 2610, decay=.42, attack=.003)),
                               (0, tone(1.6, 157, decay=.5, attack=.005) * .4)), .55))

    beep = lambda f, s: fade(sum(tone(s, f * m, attack=.004) * a for m, a in [(1, 1), (2, .22), (3, .07)]), .004, .02)
    save('beep.wav', peak(room(beep(1318.5, .11), wet=.18, seconds=.8), .62))
    save('refused.wav', peak(room(mix((0, beep(185, .13)), (.17, beep(185, .16))), wet=.18, seconds=.8), .7))
    ratchet = [(float(w), band(noise(.03), 1200, 8000) * np.exp(-t_of(secs(.03)) / .005)[:, None] * 1.2)
               for w in np.linspace(.05, .52, 9)]
    save('clunk.wav', peak(room(mix((0, clunk(1.1, 1.0)), *ratchet, (.58, clunk(.92, .8) * .9)), wet=.25), .82))

    # Making it: a warm chord that arrives rather than strikes, quiet enough to sit under the car.
    chord = sum(tone(2.2, f, decay=1.1, attack=.09) * a + tone(2.2, f * 2, decay=.6, attack=.09) * a * .18
                for f, a in [(146.8, .8), (220, .65), (293.7, .55), (370, .38), (440, .22)])
    save('made_it.wav', peak(room(mix((.06, chord)), wet=.3), .62))

if __name__ == '__main__':
    fetch(); os.makedirs(OUT, exist_ok=True)
    steps(); loops(); one_shots()
    total = sum(os.path.getsize(f'{OUT}/{n}') for n in os.listdir(OUT))
    print(f'{len(os.listdir(OUT))} files, {total/1e6:.2f} MB')
