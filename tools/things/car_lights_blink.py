# The pop a contactor makes when a car crosses a gap in the third rail.
def hear():
    r = np.random.default_rng(19); out = np.zeros(int(48000 * .5), 'f4')
    for at, loud in ((0, 1), (.035, .55), (.16, .3)):
        n = int(48000 * .12); t = np.arange(n) / 48000
        x = r.normal(0, 1, n) * np.exp(-t * 160) + np.sin(2 * np.pi * (92 - 30 * t) * t) * np.exp(-t * 34) * .8 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300) * .18
        out[int(at * 48000):int(at * 48000) + n] += x * loud
    return {'car_lights_blink.wav': out * .30}
