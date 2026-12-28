# The traction motors of a newer car: an inverter tone that climbs as the train gets going,
# with the gear noise under it. The game plays the loop slower or faster with the speed.
def hear():
    r = np.random.default_rng(31); n = 48000 * 3; t = np.arange(n) / 48000
    # carrier and its sidebands, beating a little because no two trucks agree exactly
    x = np.sin(2 * np.pi * 920 * t) * .34 + np.sin(2 * np.pi * 927 * t + 1.3) * .20
    # Against the walks: this whine was the whole top of a quiet L platform, six decibels at 8 kHz.
    x += np.sin(2 * np.pi * 1840 * t) * .045
    x += np.sin(2 * np.pi * 460 * t) * .16 + np.sin(2 * np.pi * 1380 * t) * .07
    x *= .82 + .18 * np.sin(2 * np.pi * 31 * t)          # the warble
    # gear mesh and rolling noise under the tone
    noise = np.convolve(r.normal(0, 1, n + 60), np.ones(60) / 60, 'valid')[:n]
    x += noise * .55 + np.sin(2 * np.pi * 124 * t) * .10 * (1 + .5 * np.sin(2 * np.pi * 31 * t))
    k = 7200; x[:k] = x[:k] * np.linspace(0, 1, k) + x[-k:] * np.linspace(1, 0, k)
    # the air coming off the brakes as a train starts
    m = int(48000 * 1.1); u = np.arange(m) / 48000
    hiss = r.normal(0, 1, m + 24); hiss = hiss[12:m + 12] - np.convolve(hiss, np.ones(24) / 24, 'valid')[:m]
    air = hiss * (np.exp(-u * 3.2) - np.exp(-u * 26)) * 1.15 + np.sin(2 * np.pi * 92 * u) * np.exp(-u * 9) * .25
    return {'traction_whine.ogg': np.column_stack([x, x]) * .42, 'brake_release.wav': air * .30}
