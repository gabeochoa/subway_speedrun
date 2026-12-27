def hear():
    r = np.random.default_rng(27)
    n = 48000 * 5
    base = np.convolve(r.standard_normal(n), np.ones(18) / 18, 'same')
    base = (base - np.convolve(base, np.ones(1200) / 1200, 'same')) * .7
    drops = np.zeros(n)
    for _ in range(2600):
        at = r.integers(0, n - 900); length = int(r.integers(90, 700))
        drops[at:at+length] += r.standard_normal(length) * np.exp(-np.arange(length) / (length / 5)) * r.uniform(.02, .16)
    x = np.stack([base + drops, np.roll(base + drops, 41033)], 1)
    fade = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / 8000)
    return {'night_rain.ogg': (x * fade[:, None] + np.roll(x, n//2, 0) * (1-fade[:, None])) * .8}
