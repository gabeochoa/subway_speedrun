# A traffic jam: idling engines, and horns in waves. Our own noise, layered.
def hear():
    r = np.random.default_rng(23); n = 48000 * 16; t = np.arange(n) / 48000
    def shaped(x, lo, hi):
        f = np.fft.rfftfreq(len(x), 1 / 48000); spec = np.fft.rfft(x)
        gain = np.clip(f / lo, 0, 1) * np.clip(1 - (f - hi) / hi, 0, 1)
        y = np.fft.irfft(spec * gain, len(x)); return y / np.abs(y).max()
    out = shaped(r.normal(0, 1, n), 35, 300) * .42 + shaped(r.normal(0, 1, n), 400, 2400) * .10
    for i in range(9):   # idling, each engine a little out of tune with the others
        f = 52 + i * 4.7
        out += (np.sin(2 * np.pi * f * t + i) + .5 * np.sin(4 * np.pi * f * t)) * .045 * (0.7 + .3 * np.sin(2 * np.pi * t / (3 + i)))
    def horn(at, long, f, loud):
        k = int(at * 48000); m = int(long * 48000); tt = np.arange(m) / 48000
        env = np.minimum(1, tt * 40) * np.minimum(1, (long - tt) * 25)
        # two notes a little apart, with the rasp on top
        v = sum(np.sin(2 * np.pi * f * q * tt) * a for q, a in ((1, .6), (1.26, .5), (2, .28), (2.52, .2), (3, .12), (4, .07)))
        v = v * env * loud
        out[k:k + m] += v[:max(0, n - k)]
        for delay, gain in ((.13, .3), (.29, .17)):   # off the buildings
            j = k + int(delay * 48000); out[j:j + m] += (v * gain)[:max(0, n - j)]
    for at, long, f, loud in ((.6,.35,370,.5),(1.1,.8,415,.7),(1.3,.3,330,.4),(3.2,1.4,392,.8),(3.5,.5,440,.5),(5.8,.4,349,.6),(6.1,.35,370,.5),(6.4,1.0,415,.75),
                              (8.6,.3,330,.45),(9.4,1.8,370,.85),(9.8,.6,466,.5),(10.2,.4,392,.6),(12.4,.5,415,.6),(13.0,1.1,349,.7),(14.8,.4,440,.5)):
        horn(at, long, f, loud)
    k = 16000; out[:k] = out[:k] * np.linspace(0, 1, k) + out[-k:] * np.linspace(1, 0, k)
    return {'cab_jam.ogg': out[:-k] / np.abs(out).max() * .86}
