# Real planters by the stairs: a stone box, an evergreen with lights in it, and winter cabbage round the edge.
def build(m):
    m.top(.010, -1.0, 1.0, -.65, .65, 'decal_planter_shade', (0, 0, 1, 1))
    m.box(-.92, .92, -.42, .42, 0, .58, 'flat_planter_stone', faces={'d-': (0, .3, 1, 1), 'd+': (0, .3, 1, 1), 'x+': (0, .3, .5, 1), 'x-': (0, .3, .5, 1), 'h+': (0, 0, 1, .3)})
    m.box(-.98, .98, -.48, .48, .58, .66, 'flat_planter_stone', faces={'h+': (0, 0, 1, .3), 'd-': (0, .3, 1, .45), 'd+': (0, .3, 1, .45)})
    m.box(-.84, .84, -.34, .34, .62, .68, 'dark', scale=.4)     # soil, with snow on it
    for i in range(9): ball(m, (-.75 + i * .18, (i % 3 - 1) * .18, .70), (.13, .12, .045), 'soft_planter_snow', (0, 0, 1, 1), 10, 6, wobble=.3, seed=i + 4, flat=.5)
    # the evergreen, tiers that sag, with lights wound through it
    tube(m, (0, 0, .62), 'h', .035, .5, 'wood', 8)
    for i in range(8):
        t = i / 7; r = .62 - .46 * t
        ball(m, ((i % 3 - 1) * .03, 0, .95 + t * 1.55), (r, r * .92, .30), 'soft_planter_fir', (0, 0, 1, 1), 16, 8, wobble=.30, seed=i * 13 + 2, flat=.38)
    rod(m, (0, 0, 2.55), (.03, 0, 2.86), .014, 'soft_planter_fir', 6, r2=.003)
    for i in range(64):
        t = i / 64; a = t * 34; r = .60 - .44 * t
        ball(m, (math.cos(a) * r, math.sin(a) * r * .92, 1.0 + t * 1.6), (.022, .022, .028), 'glow_planter_lights', (i % 4 / 4, 0, i % 4 / 4 + .25, 1), 8, 6)
    for s in (-1, 1):   # winter cabbage at the ends
        for i in range(5):
            x = s * (.58 + (i % 2) * .18); d = -.22 + (i // 2) * .20
            ball(m, (x, d, .76), (.11, .11, .07), 'soft_planter_cabbage', (i % 2 * .5, 0, i % 2 * .5 + .5, 1), 12, 7, wobble=.42, seed=i * 7 + (0 if s < 0 else 50), flat=.5)

def paint():
    rng = np.random.default_rng(6)
    a = np.ones((256, 512, 3), 'f4') * np.array((.56, .56, .55))
    a *= (.76 + .38 * noise(256, 512, [(44, 1), (9, .6), (3, .4)], 5))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (0, 170, 341, 512): d.line((x, 76, x, 256), fill=(86, 86, 84), width=6)
    d.rectangle((0, 76, 512, 96), fill=(120, 120, 118))
    for i in range(90):
        x, y = rng.random() * 512, 100 + rng.random() * 150; d.ellipse((x, y, x + 22, y + 8), fill=(96, 98, 94))
    f = np.zeros((256, 256, 3), 'f4'); f[:] = (.035, .10, .055); fp = Image.fromarray((f * 255).astype('u1')); fd = ImageDraw.Draw(fp)
    for i in range(3000):
        x, y = rng.random() * 256, rng.random() * 256; t = rng.random()
        fd.line((x, y, x + (rng.random() - .5) * 13, y + 7), fill=(int(18 + t * 40), int(58 + t * 78), int(34 + t * 42)), width=2)
    c = np.zeros((128, 256, 3), 'f4'); c[:, :128] = (.42, .16, .38); c[:, 128:] = (.72, .78, .68)
    c *= (.66 + .58 * noise(128, 256, [(16, 1), (6, .7)], 3))[..., None]
    g = np.zeros((128, 512, 3), 'f4')
    for i, col in enumerate(((1, .84, .55), (.95, .30, .25), (.35, .70, 1), (.40, .95, .55))): g[:, i * 128:(i + 1) * 128] = col
    sn = np.ones((128, 128, 3), 'f4') * .93; sn *= (.88 + .16 * noise(128, 128, [(28, 1), (7, .5)], 2))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_planter_stone': pic, 'soft_planter_fir': fp, 'soft_planter_cabbage': c, 'glow_planter_lights': g, 'soft_planter_snow': sn, 'decal_planter_shade': sh}
