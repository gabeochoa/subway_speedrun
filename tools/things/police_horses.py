# Mounted police horses at the corner, tall enough that the riders see over everybody.
def _horse(m, x, d, turn, kind, step=0.0):
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, h: (x + a * c - b * s, d + a * s + b * c, h)
    T = 'soft_police_horses'; u = kind / 3
    secs = []
    for b, w, lo, hi in ((-.92, .20, 1.10, 1.58), (-.70, .30, .98, 1.70), (-.30, .35, .92, 1.74), (.15, .36, .92, 1.76), (.58, .32, .98, 1.78), (.92, .22, 1.12, 1.74)):
        ctr = (lo + hi) / 2; r = (hi - lo) / 2
        secs.append([at(w * math.cos(t), b, ctr + r * math.sin(t)) for t in np.linspace(0, math.pi * 2, 13)[:-1]])
    loft(m, secs, [(T, (u, k / 12, u + .33, (k + 1) / 12), None) for k in range(12)], [i / 5 for i in range(6)], closed=True, smooth=True,
         caps=(T, (u, 0, u + .1, .3)))
    # neck up at an angle, head long and low, ears forward
    secs = []
    for b, w, ctr, r in ((.78, .24, 1.62, .34), (1.05, .19, 1.90, .30), (1.30, .15, 2.14, .25), (1.46, .13, 2.30, .20)):
        secs.append([at(w * math.cos(t), b + .10 * math.sin(t), ctr + r * math.sin(t)) for t in np.linspace(0, math.pi * 2, 13)[:-1]])
    loft(m, secs, [(T, (u, k / 12, u + .33, (k + 1) / 12), None) for k in range(12)], [i / 3 for i in range(4)], closed=True, smooth=True)
    secs = []
    for b, w, ctr, r in ((1.40, .14, 2.30, .19), (1.66, .115, 2.22, .16), (1.90, .09, 2.08, .125), (2.06, .085, 1.98, .10)):
        secs.append([at(w * math.cos(t), b, ctr + r * math.sin(t)) for t in np.linspace(0, math.pi * 2, 13)[:-1]])
    loft(m, secs, [(T, (u, k / 12, u + .33, (k + 1) / 12), None) for k in range(12)], [i / 3 for i in range(4)], closed=True, smooth=True,
         caps=(T, (u + .28, .8, u + .33, 1)))
    for q in (-1, 1):
        ball(m, at(q * .13, 1.62, 2.31), (.028, .04, .035), 'car_dark', (0, 0, 1, 1), 10, 8)
        m.poly([at(q * .07 - .035, 1.38, 2.46), at(q * .07 + .035, 1.38, 2.46), at(q * .09, 1.42, 2.74)], T, [(u, 0), (u + .1, 0), (u + .05, .3)])
        m.poly([at(q * .07 + .035, 1.38, 2.46), at(q * .07 - .035, 1.38, 2.46), at(q * .09, 1.42, 2.74)], T, [(u, 0), (u + .1, 0), (u + .05, .3)])
    # mane down the neck, and a tail with weight in it
    for i in range(9):
        t = i / 8; b = .82 + t * .66; h = 1.98 + t * .52
        slab(m, at(-.035, b - .10, h - .42), (.07 * c, .07 * s, 0), (.10 * -s if False else 0, 0, .46), (-.18 * s, .18 * c, 0), 'soft_horse_hair', (0, 0, .3, 1))
    secs = []
    for i in range(7):
        t = i / 6; b = -.94 - .12 * math.sin(t * 2.4); h = 1.72 - t * 1.05; w = .055 + .05 * math.sin(t * math.pi)
        secs.append([at(w * math.cos(q), b + w * math.sin(q) * .6, h + .0) if False else at(w * math.cos(q), b, h) for q in (0, 1.6, 3.1, 4.7)])
    # legs: upper with muscle, knee, cannon, hoof, and white socks
    for q, b, bend in ((-1, .68, step), (1, .72, -step), (-1, -.70, -step * .7), (1, -.66, step * .7)):
        a = q * .22
        knee = (a, b + bend * .5, .66); ankle = (a + q * .02, b + bend, .14)
        for p, r, rr in (((a, b, 1.30), .16, .20), ((a, b + bend * .2, .96), .10, .13)):
            ball(m, at(*p), (r, rr, .26), T, (u, 0, u + .33, 1), 14, 10)
        rod(m, at(a, b, 1.05), at(*knee), .072, T, 11)
        rod(m, at(*knee), at(*ankle), .050, T, 11)
        rod(m, at(a + q * .015, b + bend * .84, .30), at(*ankle), .053, 'soft_horse_socks', 11)
        ball(m, at(ankle[0], ankle[1] + .03, .07), (.075, .095, .07), 'car_dark', (0, 0, 1, 1), 13, 9, flat=.35)
    # saddle, blue blanket with a trim, bridle and reins
    slab(m, at(-.42, -.34, 1.48), (.84 * c, .84 * s, 0), (0, 0, .34), (-.86 * s, .86 * c, 0), 'flat_police_tack', (0, 0, .5, 1))
    ball(m, at(0, .08, 1.86), (.30, .40, .10), 'soft_horse_leather', (0, 0, 1, 1), 16, 10, flat=.5)
    ball(m, at(0, -.22, 1.96), (.26, .10, .14), 'soft_horse_leather', (0, 0, 1, 1), 14, 9)
    for q in (-1, 1):
        rod(m, at(q * .30, .10, 1.78), at(q * .38, .10, 1.30), .018, 'soft_horse_leather', 6)
        rod(m, at(q * .11, 1.46, 2.42), at(q * .10, 1.96, 2.06), .014, 'soft_horse_leather', 6)
        rod(m, at(q * .10, 1.96, 2.06), at(q * .16, .55, 2.02), .009, 'soft_horse_leather', 5)
    rod(m, at(-.10, 1.94, 2.10), at(.10, 1.94, 2.10), .016, 'soft_horse_leather', 6)
    rod(m, at(-.35, -.02, 1.16), at(.35, -.02, 1.16), .035, 'soft_horse_leather', 7)

def build(m):
    m.top(.010, -3.4, 3.4, -2.2, 2.6, 'decal_horse_shade', (0, 0, 1, 1))
    _horse(m, -1.25, 0, .10, 0, .18); _horse(m, 1.35, .35, -.14, 1, -.12)

def paint():
    a = np.zeros((256, 512, 3), 'f4')
    for i, c in enumerate(((.42, .26, .18), (.28, .24, .22), (.38, .24, .15))): a[:, i * 170:(i + 1) * 170] = c
    a *= (.72 + .48 * noise(256, 512, [(38, 1), (8, .7)], 4))[..., None]
    hair = np.ones((256, 256, 3), 'f4') * np.array((.07, .06, .06)); hair *= (.6 + .8 * noise(256, 256, [(8, 1), (3, .6)], 6))[..., None]
    pic = Image.new('RGB', (512, 256), (24, 38, 84)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 196, 256, 256), fill=(240, 200, 90)); d.rectangle((0, 182, 256, 198), fill=(240, 242, 246))
    d.ellipse((86, 52, 170, 136), outline=(240, 200, 90), width=7)
    d.text((104, 78), 'NY', font=font(42), fill=(240, 200, 90))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'soft_police_horses': a, 'soft_horse_hair': hair, 'soft_horse_socks': np.ones((128, 128, 3), 'f4') * np.array((.90, .89, .86)),
            'soft_horse_leather': np.ones((128, 128, 3), 'f4') * np.array((.24, .15, .10)), 'flat_police_tack': pic, 'decal_horse_shade': sh}
