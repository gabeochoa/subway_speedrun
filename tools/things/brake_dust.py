# Brake dust and tunnel dirt low on the sides, heaviest around the wheels and under the doors.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10)), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75)), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70))}
def car(kind, which):
    def build(m):
        pitch, half, doors = CARS[kind]; length = pitch - .35
        edges = [0] + [q for d in doors for q in (d - .66, d + .66)] + [length]
        for side in (1, -1):
            for a, b in zip(edges[::2], edges[1::2]):
                m.side(side * (half + .007), a, b, -.12, .74, 'decal_brake_dust', (a / length, which / 4, b / length, (which + 1) / 4), side)
        return []
    return build
def leaf(m):
    m.side(0, -.325, .325, -.02, .74, 'decal_brake_dust', (.06, .75, .22, 1), 1)
    return []
PIECES = {f'brake_dust_{kind}_{i}': car(kind, i) for kind in CARS for i in range(3)}
PIECES['brake_dust_leaf'] = leaf
def paint():
    W, H = 1024, 128; rows = []
    for which in range(4):
        r = np.random.default_rng(300 + which)
        y, x = np.mgrid[0:H, 0:W].astype('f4'); down = y / H  # 0 at the top of the picture, 1 at the bottom of the car
        grain = noise(H, W, [(180, 1), (36, .7), (7, .5), (2, .35)], 20 + which)
        streak = noise(4, W, [(90, 1), (14, .8), (3, .5)], 60 + which)[:1].repeat(H, 0)
        a = np.clip((down - .34) / .66, 0, 1) ** 1.5 * (.42 + .30 * grain)
        a += np.clip(streak - .62, 0, 1) * np.clip((down - .12) / .5, 0, 1) * .55
        for cx in (150, 880):  # thrown up by the wheels
            a += np.exp(-((x - cx - which * 24) / 120) ** 2) * np.clip((down - .22) / .6, 0, 1) * (.35 + .35 * grain)
        for _ in range(2600):  # pitting and splatter
            px, py = r.integers(0, W), int(H * (0.35 + 0.65 * r.random() ** .6)); s = int(r.integers(1, 4)); a[py:py + s, px:px + s] += r.uniform(.06, .24)
        for _ in range(46):  # a weep from a seam or a rivet
            px = r.integers(0, W); top = r.integers(6, 54); long = r.integers(30, 110)
            a[top:top + long, px:px + 2] += np.linspace(.5, .05, min(long, H - top))[:, None]
        a[-16:] += .14
        im = np.zeros((H, W, 4), 'f4')
        rust = np.clip(noise(H, W, [(120, 1), (20, .6)], 90 + which) - .48, 0, 1)
        im[..., 0] = .10 + .20 * rust; im[..., 1] = .085 + .08 * rust; im[..., 2] = .07
        im[..., 3] = np.clip(a * .82, 0, .80)
        rows.append(im)
    return {'decal_brake_dust': np.vstack(rows)}
