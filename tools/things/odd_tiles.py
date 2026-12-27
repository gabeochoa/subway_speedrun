# Repairs done with whatever was on the truck. The new tiles are the right size and
# nearly the right color, which is worse than not trying: one batch is too white, one
# went yellow, and the grout round all of them is still pale.
FLOOR = False
LO, HI, WIDE = .2034, 1.4238, 1.8
def piece(i, j):
    def build(m):
        m.front(-.004, -WIDE / 2, WIDE / 2, LO, HI, 'decal_odd_tiles', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'odd_tiles_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    H = W = 256
    def one(seed, jobs):
        r = np.random.default_rng(seed)
        z = HI - (np.arange(H) + .5) / H * (HI - LO); x = ((np.arange(W) + .5) / W - .5) * WIDE
        Z, X = z[:, None].repeat(W, 1), x[None, :].repeat(H, 0)
        out = np.zeros((H, W, 4), 'f4')
        n1 = noise(H, W, [(60, 1), (18, .6)], seed + 1)
        for row, a, tone, slip in jobs:
            z0, z1 = row * .1017 + slip, (row + 1) * .1017 + slip
            grout = (Z >= z0 - .004) & (Z < z1 + .004) & (X >= a - .004) & (X < a + .304)
            out[..., :3][grout] = np.array((.72, .69, .62)) * (.88 + .18 * n1[grout])[:, None]; out[..., 3][grout] = 1
            tile = (Z >= z0 + .0016) & (Z < z1 - .0016) & (X >= a + .0016) & (X < a + .2984)
            edge = np.minimum(np.minimum(X - a, a + .30 - X), np.minimum(Z - z0, z1 - Z))
            roll = np.clip(edge / .006, 0, 1)                      # the glaze rolls over the edge
            shade = (.80 + .20 * roll) * (1 + .10 * np.clip((Z - (z1 - .012)) / .012, 0, 1))
            shade *= 1 - .13 * np.clip(((z0 + .010) - Z) / .010, 0, 1)
            c = np.array(tone) * float(r.uniform(.985, 1.015))
            out[..., :3][tile] = c * shade[tile][:, None] * (.97 + .05 * n1[tile])[:, None]
            out[..., 3][tile] = 1
            if r.random() < .35:                                   # one corner already chipped
                cx = a + (0 if r.random() < .5 else .30); cz = z0 if r.random() < .5 else z1
                chip = tile & (np.hypot((X - cx) * 1.4, Z - cz) < float(r.uniform(.012, .026)))
                out[..., :3][chip] = np.array((.58, .50, .42)) * (.85 + .25 * n1[chip])[:, None]
        return out
    white, yellow, gray = (.905, .905, .875), (.820, .770, .655), (.745, .755, .735)
    kinds = [
        (11, [(7, -.30, white, .003), (7, 0., white, .003), (8, -.15, white, 0.), (8, .15, white, 0.), (11, .45, white, -.002)]),
        (23, [(5, -.15, yellow, 0.), (6, 0., yellow, .002), (6, -.30, yellow, .002), (10, -.60, gray, 0.)]),
        (37, [(8, .15, gray, -.003), (9, 0., gray, 0.), (9, .30, gray, 0.), (12, -.45, white, .002), (4, .60, yellow, 0.)]),
        (51, [(6, -.60, white, 0.), (10, -.15, yellow, .003), (10, .15, yellow, .003), (11, 0., yellow, 0.)]),
    ]
    q = [one(*k) for k in kinds]
    return {'decal_odd_tiles': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}
