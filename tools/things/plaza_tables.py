# The little tables and chairs in the plaza, close enough together to be a room outside.
def build(m):
    m.top(.010, -5.0, 5.0, -2.4, 2.4, 'decal_plaza_shade', (0, 0, 1, 1))
    spots = [(-4.0, -1.2, .3), (-2.1, .9, 1.2), (-.3, -1.1, 2.4), (1.5, .8, .8), (3.4, -1.0, 1.7), (4.3, 1.0, 2.9), (-3.6, 1.4, 2.0)]
    for i, (x, d, turn) in enumerate(spots):
        tube(m, (x, d, 0), 'h', .30, .04, 'dark', 16); tube(m, (x, d, .04), 'h', .035, .68, 'steel', 10)
        tube(m, (x, d, .72), 'h', .48, .035, 'flat_plaza_tables', 22, rr=(0, 0, 1, 1))
        if i % 2 == 0:
            tube(m, (x + .18, d + .10, .76), 'h', .045, .13, 'cream', 12)
            m.box(x - .22, x + .02, d - .16, d - .02, .76, .80, 'flat_plaza_tables', faces={'h+': (.6, .6, 1, 1)})
        for k in range(3):
            a = turn + k * 2.1; cx, cd = x + math.cos(a) * .82, d + math.sin(a) * .82
            c, s = math.cos(a + math.pi), math.sin(a + math.pi)
            for q in (-1, 1):
                for r in (-1, 1): rod(m, (cx + q * .19 * c - r * .19 * s, cd + q * .19 * s + r * .19 * c, .45), (cx + q * .21 * c - r * .21 * s, cd + q * .21 * s + r * .21 * c, 0), .012, 'dark', 6)
            slab(m, (cx - .21 * c + .21 * s, cd - .21 * s - .21 * c, .45), (.42 * c, .42 * s, 0), (0, 0, .035), (-.42 * s, .42 * c, 0), 'flat_plaza_chairs', (i % 3 / 3, 0, i % 3 / 3 + .33, 1))
            for j in range(3):
                h = .62 + j * .14
                slab(m, (cx - .21 * c - .20 * s, cd - .21 * s + .20 * c, h), (.42 * c, .42 * s, 0), (0, 0, .09), (-.03 * s, .03 * c, 0), 'flat_plaza_chairs', (i % 3 / 3, 0, i % 3 / 3 + .33, 1))
    # umbrellas over two of them
    for x, d in ((-2.1, .9), (3.4, -1.0)):
        tube(m, (x, d, .7), 'h', .025, 1.7, 'dark', 9)
        rim = [(x + 1.35 * math.cos(i * math.pi / 6), d + 1.35 * math.sin(i * math.pi / 6), 2.22) for i in range(12)]
        for i in range(12):
            m.poly([(x, d, 2.52), rim[i], rim[(i + 1) % 12]], 'soft_plaza_umbrellas', [(.5, 0), (i / 12, 1), ((i + 1) / 12, 1)])
            m.poly([(x, d, 2.50), rim[(i + 1) % 12], rim[i]], 'soft_plaza_umbrellas', [(.5, 0), ((i + 1) / 12, 1), (i / 12, 1)])

def paint():
    a = np.ones((256, 256, 3), 'f4') * np.array((.78, .80, .82)); a *= (.82 + .28 * noise(256, 256, [(40, 1), (9, .5)], 2))[..., None]
    c = np.zeros((128, 512, 3), 'f4')
    for i, q in enumerate(((.80, .12, .18), (.10, .45, .55), (.92, .70, .16))): c[:, i * 170:(i + 1) * 170] = q
    u = np.zeros((256, 512, 3), 'f4')
    for i in range(12): u[:, i * 42:(i + 1) * 42] = (.86, .14, .20) if i % 2 == 0 else (.94, .92, .88)
    u *= (.80 + .32 * noise(256, 512, [(40, 1), (9, .5)], 5))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .42
    return {'flat_plaza_tables': a, 'flat_plaza_chairs': c, 'soft_plaza_umbrellas': u, 'decal_plaza_shade': sh}
