# Water that has been getting in over the mezzanine walls for years. Each leak starts as a
# broad damp patch where the wall meets the ceiling, then finds a few straight ways down.
# The grout inside the wet part goes darker than the glaze, the drying edge leaves a
# broken tide line, and most of them give out well above the floor. Four kinds, and only
# the first one is the sort nobody has got round to fixing.
FLOOR = False
# Placements sit on a tile joint, so the grout painted here is the grout that is really
# there: courses 101.7 mm apart, joints every 300 mm and offset by half a tile each course.
def piece(k):
    def build(m):
        m.front(-.003, -.45, .45, 0, 3.15, 'decal_wall_leak', (k / 4, 0, (k + 1) / 4, 1))
        return []
    return build
PIECES = {f'wall_leak_{c}': piece(i) for i, c in enumerate('abcd')}

def paint():
    H, W = 512, 128
    z = (1 - (np.arange(H) + .5) / H) * 3.15          # metres off the floor, top first
    x = ((np.arange(W) + .5) / W - .5) * .9
    Z, X = z[:, None], x[None, :]
    # the real grout, as a soft mask
    row = np.floor(Z / .1017)
    dh = np.abs(Z / .1017 - np.round(Z / .1017)) * .1017
    jo = np.where(row % 2, .15, 0.)
    dv = np.abs((X - jo) / .30 - np.round((X - jo) / .30)) * .30
    grout = np.clip(np.exp(-(dh / .007) ** 2) + np.exp(-(dv / .007) ** 2) * np.clip(dh / .02, 0, 1), 0, 1)
    grout *= (Z > .17) & ~((Z > 2.24) & (Z < 2.56))    # not on the base or the molded border
    def wander(r, much, n=9):
        k = np.cumsum(r.normal(0, much, n)); k -= np.linspace(0, k[-1], n) * .7
        return np.interp(np.linspace(0, 1, H), np.linspace(0, 1, n), k)
    def leak(seed, damp, runs):
        r = np.random.default_rng(seed); E = np.zeros((H, W), 'f4')
        cx, wide, strong = damp
        E = np.maximum(E, strong * np.exp(-np.abs((X - cx) / wide) ** 3) * np.exp(-np.clip(3.15 - Z, 0, 9) / .17))
        for x0, w0, w1, ends, strength in runs:
            path = x0 + wander(r, .010)[:, None]
            width = (w1 + (w0 - w1) * np.clip((Z - ends) / 1.6, 0, 1))
            width = width * (1 + .35 * wander(r, .35, 13)[:, None])
            width *= np.clip((Z - ends) / .30, .55, 1)          # it narrows as it gives out
            down = np.clip((Z - ends) / .55, 0, 1) ** .8        # and fades, rather than stopping
            up = .45 + .55 * np.clip((Z - ends) / 2.2, 0, 1)    # darkest where the water gets in
            E = np.maximum(E, strength * down * up * np.exp(-np.abs((X - path) / np.maximum(width, .008)) ** 3))
        n1 = noise(H, W, [(90, 1), (34, .7), (12, .45)], seed + 1)
        n2 = noise(H, W, [(16, 1), (6, .7)], seed + 2)
        # glaze resists it tile by tile, and inside the damp are finer dribblets
        col = np.floor((X - jo + .45) / .30).astype(int)
        pertile = r.uniform(.62, 1.12, (40, 8))[np.clip(row.astype(int), 0, 39), np.clip(col, 0, 7)]
        streak = np.asarray(Image.fromarray(r.random((26, 42)).astype('f4')).resize((W, H), Image.BICUBIC))
        E = np.clip(E * (.70 + .48 * n1) * (.86 + .24 * n2) * pertile * (.78 + .38 * streak), 0, 1.15)
        tide = np.exp(-((E - .16) / .055) ** 2) * np.clip(n1 * 2.2 - .85, 0, 1)
        tide += .5 * np.exp(-((E - .42) / .06) ** 2) * np.clip(n2 * 2.0 - .85, 0, 1)
        a = np.clip(.42 * np.clip(E, 0, 1) ** .95 + .20 * tide * np.clip(E * 3, 0, 1)
                    + .36 * grout * np.clip(E * 1.6, 0, 1), 0, .78)
        a *= np.clip((Z - .02) / .1, 0, 1)
        pale, deep, rim = np.array((.60, .53, .42)), np.array((.30, .25, .19)), np.array((.36, .27, .16))
        k = np.clip(E * 1.2, 0, 1)[..., None]
        c = pale * (1 - k) + deep * k
        t = np.clip(tide, 0, 1)[..., None]
        c = c * (1 - .75 * t) + rim * .75 * t
        c *= (.92 + .14 * n2)[..., None]
        return np.dstack([c, a]).astype('f4')
    kinds = [
        # the bad one: wide at the top, one run reaches the base, the others don't
        (11, (-.02, .30, 1.0), [(-.03, .155, .085, .10, 1.0), (.13, .060, .028, .95, .55), (-.20, .045, .020, 1.55, .42)]),
        # barely there, and it stops high up
        (23, (.06, .20, .55), [(.05, .080, .035, 1.85, .52), (-.08, .035, .018, 2.20, .34)]),
        # one long thin run beside a shorter, wider one
        (37, (-.08, .24, .78), [(-.12, .050, .024, .55, .74), (.07, .105, .050, 1.35, .64), (.21, .028, .015, 2.05, .36)]),
        # damp along the joint more than a leak, with one faint tongue
        (51, (.02, .34, .65), [(.00, .130, .075, 1.45, .47), (.18, .032, .016, 1.95, .32)]),
    ]
    return {'decal_wall_leak': np.hstack([leak(*k) for k in kinds])}
