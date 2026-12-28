# A rolling suitcase, and the noise its wheels make on tile.
def build(m):
    # leaning back on its wheels, handle up toward the hand that pulls it
    m.box(-.21, .21, -.10, .10, .07, .72, 'soft_with_a_suitcase')
    m.box(-.215, .215, -.025, .025, .10, .70, 'prop_rubber', scale=.4)
    for x in (-.15, .15):
        tube(m, (x - .035, .10, .07), 'x', .070, .07, 'prop_rubber', 14)
        rod(m, (x * .7, .08, .68), (x * .7, .34, 1.02), .011, 'steel', 8)
    rod(m, (-.105, .34, 1.02), (.105, .34, 1.02), .016, 'prop_rubber', 8)
    m.box(-.07, .07, -.13, -.10, .62, .70, 'prop_rubber', scale=.3)
    for z in (.22, .46): m.box(-.218, .218, -.105, .105, z, z + .035, 'prop_rubber', scale=.4)
    return []
def paint():
    a = np.zeros((256, 256, 3), 'f4'); a[:] = np.array((.10, .13, .22))
    a *= (.72 + .38 * noise(256, 256, [(50, 1), (7, .7)], 4))[..., None]
    a[::3] *= .88; a[:, ::3] *= .92
    return {'soft_with_a_suitcase': a}
def hear():
    r = np.random.default_rng(8); n = 48000 * 2; out = np.zeros(n, 'f4')
    for t in np.arange(0, 2, .125):  # a tile joint under each wheel
        for off, loud in ((0, 1), (.035, .7)):
            m = 3600; u = np.arange(m) / 48000
            out[int((t + off) * 48000):int((t + off) * 48000) + m] += (r.normal(0, 1, m) * np.exp(-u * 180) + np.sin(2 * np.pi * 190 * u) * np.exp(-u * 70) * .5) * loud
    out += np.convolve(r.normal(0, 1, n + 80), np.ones(80) / 80, 'valid')[:n] * .35
    return {'with_a_suitcase.ogg': np.column_stack([out, out]) * .42}
