# The roar of the square: a very large crowd, traffic under it, horns far away, and a siren going past somewhere.
def hear():
    r = np.random.default_rng(31); n = 48000 * 20; t = np.arange(n) / 48000
    def shaped(x, lo, hi):
        f = np.fft.rfftfreq(len(x), 1 / 48000); spec = np.fft.rfft(x)
        gain = np.clip(f / lo, 0, 1) * np.clip(1 - (f - hi) / hi, 0, 1)
        y = np.fft.irfft(spec * gain, len(x)); return y / np.abs(y).max()
    out = shaped(r.normal(0, 1, n), 300, 2600) * .50          # ten thousand voices, none of them a word
    for i in range(260):                                        # and the syllables inside it
        k = int(r.random() * (n - 9000)); m = int(2600 + r.random() * 5200); tt = np.arange(m) / 48000
        f = 105 + r.random() * 150
        v = sum(np.sin(2 * np.pi * f * q * tt + r.random() * 6) * a for q, a in ((1, .5), (2, .34), (3, .22), (4.4, .14), (6.1, .08)))
        out[k:k + m] += v * np.sin(np.pi * np.arange(m) / m) ** 2 * (.05 + r.random() * .10)
    out += shaped(r.normal(0, 1, n), 30, 240) * .55 + shaped(r.normal(0, 1, n), 700, 5000) * .13
    for i in range(7):
        f = 48 + i * 5.3; out += np.sin(2 * np.pi * f * t + i * 2) * .05 * (.7 + .3 * np.sin(2 * np.pi * t / (4 + i)))
    def horn(at, long, f, loud):
        k = int(at * 48000); m = int(long * 48000); tt = np.arange(m) / 48000
        v = sum(np.sin(2 * np.pi * f * q * tt) * a for q, a in ((1, .6), (1.26, .5), (2, .24), (3, .10)))
        v = v * np.minimum(1, tt * 35) * np.minimum(1, (long - tt) * 22) * loud
        for delay, gain in ((0, 1), (.16, .38), (.34, .20), (.58, .10)):
            j = k + int(delay * 48000); out[j:j + m] += (v * gain)[:max(0, n - j)]
    for at, long, f, loud in ((1.2,.5,392,.34),(4.4,1.2,370,.42),(7.8,.35,440,.30),(10.5,.9,349,.38),(13.6,.4,415,.32),(16.8,1.5,370,.45),(18.4,.4,466,.28)):
        horn(at, long, f, loud)
    k = int(8.0 * 48000); m = int(7.0 * 48000); tt = np.arange(m) / 48000     # a siren, streets away
    f = 760 + 340 * np.sin(2 * np.pi * tt / 3.6)
    out[k:k + m] += np.sin(2 * np.pi * np.cumsum(f) / 48000) * np.sin(np.pi * tt / 7) ** 2 * .13
    out *= .88 + .12 * np.sin(2 * np.pi * t / 6.3)
    k = 20000; out[:k] = out[:k] * np.linspace(0, 1, k) + out[-k:] * np.linspace(1, 0, k)
    return {'square_roar.ogg': out[:-k] / np.abs(out).max() * .88}
