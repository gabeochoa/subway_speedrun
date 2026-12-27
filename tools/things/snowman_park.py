# Somebody built a snowman in the park, and it is already leaning. The scarf is real, which means somebody is cold.
def build(m):
    S = 'soft_snowman'
    m.top(.010, -1.3, 1.3, -1.0, 1.0, 'decal_snowman_shade', (0, 0, 1, 1))
    for i in range(16):   # trampled snow round it
        a = i * 2.4; ball(m, (math.cos(a) * (.7 + (i % 3) * .22), math.sin(a) * (.6 + (i % 4) * .16), .02), (.22, .18, .07), S, (0, 0, 1, 1), 10, 6, wobble=.35, seed=i + 30, flat=.6)
    ball(m, (0, 0, .42), (.52, .48, .46), S, (0, 0, 1, 1), 20, 13, wobble=.10, seed=3, flat=.55)
    ball(m, (.05, 0, 1.06), (.38, .35, .36), S, (0, 0, 1, 1), 18, 12, wobble=.10, seed=7)
    ball(m, (.13, 0, 1.58), (.27, .25, .27), S, (0, 0, 1, 1), 18, 12, wobble=.09, seed=11)
    for s in (-1, 1): ball(m, (.13 + s * .09, -.235, 1.66), (.028, .018, .028), 'dark', (0, 0, 1, 1), 9, 7, seed=s + 20)
    rod(m, (.13, -.23, 1.57), (.16, -.50, 1.52), .030, 'flat_snowman_carrot', 10, r2=.004)
    for i in range(5):
        a = -.7 + i * .35; ball(m, (.13 + math.sin(a) * .13, -.24 + abs(math.sin(a)) * .03, 1.45 - math.cos(a) * .045), (.014, .010, .014), 'dark', (0, 0, 1, 1), 8, 6, seed=i)
    for h in (1.22, 1.06, .90): ball(m, (.08, -.345, h), (.030, .018, .030), 'dark', (0, 0, 1, 1), 9, 7, seed=int(h * 20))
    tube(m, (.10, 0, 1.30), 'h', .24, .13, 'soft_snowman_scarf', 18, r2=.21)    # the scarf
    slab(m, (.22, -.20, 1.34), (.14, 0, 0), (0, -.10, -.48), (0, .025, 0), 'soft_snowman_scarf', (0, 0, 1, 1))
    # a knit hat, slipping
    ball(m, (.10, .02, 1.80), (.25, .23, .17), 'soft_snowman_scarf', (.5, 0, 1, 1), 16, 10, wobble=.14, seed=17, flat=.35)
    tube(m, (.11, .01, 1.72), 'h', .25, .08, 'soft_snowman_scarf', 16, rr=(.5, .7, 1, 1))
    ball(m, (.08, .03, 2.0), (.075, .075, .075), 'soft_snowman_scarf', (.5, 0, 1, 1), 12, 9, wobble=.4, seed=19)
    for s in (-1, 1):   # stick arms, with fingers
        rod(m, (s * .30, 0, 1.18), (s * .86, -.08, 1.42 + (s > 0) * .16), .018, 'wood', 7, r2=.008)
        for k in range(3): rod(m, (s * .80, -.08, 1.40 + (s > 0) * .15), (s * (1.0 + k * .04), -.12 + k * .08, 1.52 + (s > 0) * .16 + k * .07), .007, 'wood', 6, r2=.003)
    ball(m, (.82, .55, .16), (.20, .18, .18), S, (0, 0, 1, 1), 14, 10, wobble=.16, seed=23, flat=.5)   # a head that didn't work out
    m.box(-1.05, -.78, .48, .72, .02, .09, 'red_steel', scale=.2)   # a dropped mitten, more or less

def paint():
    a = np.ones((256, 256, 3), 'f4') * np.array((.93, .94, .97))
    n = noise(256, 256, [(36, 1), (10, .6), (4, .4)], 5)
    a *= (.84 + .24 * n)[..., None]
    a[200:] *= np.linspace(1, .78, 56)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic); rng = np.random.default_rng(2)
    for i in range(180):
        x, y = rng.random() * 256, 150 + rng.random() * 106; d.ellipse((x, y, x + 5, y + 3), fill=(110, 108, 104))
    s = np.zeros((128, 512, 3), 'f4')
    for i in range(16): s[:, i * 16:(i + 1) * 16] = (.72, .14, .16) if i % 2 == 0 else (.90, .86, .78)
    s[:, 256:] = (.16, .30, .52); s[90:, 256:] = (.85, .80, .70)
    s *= (.74 + .42 * noise(128, 512, [(18, 1), (5, .7)], 3))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'soft_snowman': pic, 'soft_snowman_scarf': s, 'flat_snowman_carrot': np.ones((128, 128, 3), 'f4') * np.array((.90, .42, .10)), 'decal_snowman_shade': sh}
