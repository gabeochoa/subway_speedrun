# A rail joint under two axles, and the squeal a flange makes on a curve.
def hear():
    r = np.random.default_rng(23)
    out = np.zeros(int(48000 * .55), 'f4')
    for at, loud in ((0, 1),):  # one axle; the game places the other by distance, so speed sets the gap
        n = int(48000 * .18); t = np.arange(n) / 48000
        x = np.sin(2 * np.pi * (64 - 18 * t) * t) * np.exp(-t * 30) * 1.1
        x += np.sin(2 * np.pi * 173 * t) * np.exp(-t * 70) * .35
        x += np.convolve(r.normal(0, 1, n + 40), np.ones(40) / 40, 'valid')[:n] * np.exp(-t * 90) * 1.4  # through the floor, so no sharp top
        out[int(at * 48000):int(at * 48000) + n] += x * loud
    # a loop of flange squeal: two close tones that beat against each other, over rail noise
    n = 48000 * 2; t = np.arange(n) / 48000
    def tone(f, wobble):
        phase = 2 * np.pi * (f * t + wobble * np.sin(2 * np.pi * .5 * t) / (2 * np.pi * .5))
        return np.sin(phase)
    squeal = tone(2760, 26) * .34 + tone(2915, 19) * .22 + tone(5530, 40) * .07
    noise = np.convolve(r.normal(0, 1, n + 200), np.ones(200) / 200, 'valid')[:n] * 2.2
    squeal = squeal * (.82 + .18 * np.sin(2 * np.pi * .5 * t)) + noise * .10
    # make the ends meet
    k = 4800; squeal[:k] = squeal[:k] * np.linspace(0, 1, k) + squeal[-k:] * np.linspace(1, 0, k)
    return {'joints_in_car.wav': out * .5, 'joints_squeal.ogg': np.column_stack([squeal, squeal]) * .32}
