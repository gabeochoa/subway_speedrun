# The security planters that make the plaza: concrete blocks with evergreens, and steel bollards between them.
def build(m):
    rng = np.random.default_rng(21)
    for i in range(6):
        x = -7.5 + i * 3.0
        m.box(x - 1.15, x + 1.15, -.55, .55, 0, .92, 'flat_plaza_planters', faces={'d-': (0, 0, 1, .8), 'd+': (0, 0, 1, .8), 'x+': (0, .8, .4, 1), 'x-': (0, .8, .4, 1), 'h+': (.5, .8, 1, 1)})
        m.box(x - 1.02, x + 1.02, -.44, .44, .92, .98, 'flat_planter_soil', scale=.4)
        for k in range(3):
            cx = x - .68 + k * .68; h = 1.55 + ((i * 3 + k) % 3) * .22
            tube(m, (cx, 0, .95), 'h', .035, .28, 'dark', 8)
            for j in range(7):
                t = j / 6; r = .46 * (1 - t * .78) + .05
                ball(m, (cx + (rng.random() - .5) * .08, (rng.random() - .5) * .08, 1.12 + (h - 1.12) * t), (r, r, .24), 'soft_planter_greens', ((i + k) % 3 / 3, 0, (i + k) % 3 / 3 + .33, 1), 15, 10, flat=.25)
            for j in range(14):
                a = rng.random() * 6.28; t = rng.random(); r = .44 * (1 - t * .75)
                ball(m, (cx + r * math.cos(a), r * math.sin(a), 1.15 + (h - 1.15) * t), (.028, .028, .028), 'glow_plaza_lights', (j % 4 / 4, 0, j % 4 / 4 + .25, 1), 8, 6)
    for i in range(16):
        x = -9.0 + i * 1.2
        if any(abs(x - (-7.5 + k * 3)) < 1.4 for k in range(6)): continue
        tube(m, (x, 0, 0), 'h', .14, .06, 'dark', 16)
        tube(m, (x, 0, .06), 'h', .105, .88, 'steel', 18)
        ball(m, (x, 0, .96), (.105, .105, .06), 'steel', (0, 0, 1, 1), 16, 9, flat=.2)
        tube(m, (x, 0, .78), 'h', .112, .07, 'glow_plaza_lights', 18, rr=(.75, 0, 1, 1))

def paint():
    a = np.ones((256, 512, 3), 'f4') * np.array((.62, .63, .64)); a *= (.76 + .40 * noise(256, 512, [(46, 1), (9, .6)], 3))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (128, 256, 384): d.line((x, 0, x, 205), fill=(96, 97, 100), width=6)
    g = np.zeros((256, 512, 3), 'f4')
    for i, c in enumerate(((.08, .24, .13), (.10, .30, .16), (.06, .20, .15))): g[:, i * 170:(i + 1) * 170] = c
    g *= (.55 + .90 * noise(256, 512, [(12, 1), (5, .8)], 7))[..., None]
    l = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((1, .30, .30), (.35, .75, 1), (1, .84, .36), (.45, 1, .55))): l[:, i * 128:(i + 1) * 128] = c
    return {'flat_plaza_planters': pic, 'soft_planter_greens': g, 'glow_plaza_lights': l, 'flat_planter_soil': np.ones((128, 128, 3), 'f4') * np.array((.16, .13, .10))}
