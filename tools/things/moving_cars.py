# The sound of the street: a low rumble with cars swelling past, tires on wet asphalt. The cars themselves are in src/more.
def hear():
    r = np.random.default_rng(14); n = 48000 * 14; t = np.arange(n) / 48000
    def shaped(x, lo, hi):
        f = np.fft.rfftfreq(len(x), 1 / 48000); spec = np.fft.rfft(x)
        gain = np.clip(f / lo, 0, 1) * np.clip(1 - (f - hi) / hi, 0, 1)
        y = np.fft.irfft(spec * gain, len(x)); return y / np.abs(y).max()
    out = shaped(r.normal(0, 1, n), 40, 320) * .34          # the rumble that never stops
    hiss = shaped(r.normal(0, 1, n), 500, 4500)
    body = shaped(r.normal(0, 1, n), 90, 700)
    for at, loud, fast in ((1.2, .8, 1.5), (3.6, .55, 1.9), (5.4, .95, 1.3), (7.8, .6, 1.7), (9.7, .85, 1.4), (12.2, .7, 1.6)):
        # one car: it grows, goes past with the pitch dropping, and leaves the hiss behind
        age = (t - at) / fast
        env = np.exp(-age ** 2 * 1.7) * loud
        out += (body * .75 + hiss * (.55 - .3 * np.clip(age, -1, 1))) * env
        out += np.sin(2 * np.pi * (74 - 14 * np.clip(age, -1, 1)) * t) * env * .10
    k = 16000; out[:k] = out[:k] * np.linspace(0, 1, k) + out[-k:] * np.linspace(1, 0, k)
    return {'traffic_pass.ogg': out[:-k] * .8}
