# The cleaning crew's carts, bins and brooms, working the plaza all night.
def build(m):
    m.top(.010, -2.0, 2.0, -1.0, 1.0, 'decal_cleaner_shade', (0, 0, 1, 1))
    for x, d, turn in ((-1.1, 0, .2), (1.0, .25, -.35)):
        tube(m, (x, d, .08), 'h', .34, .92, 'flat_cleaner_bins', 18, r2=.38)
        tube(m, (x, d, 1.0), 'h', .39, .07, 'dark', 18)
        ball(m, (x, d, 1.08), (.34, .34, .12), 'soft_cleaner_bags', (0, 0, 1, 1), 16, 10, flat=.3)
        for s in (-1, 1): tube(m, (x + s * .30, d + .30, .11), 'x', .11, .05, 'prop_rubber', 14)
        rod(m, (x + .35, d + .3, 1.0), (x + .72, d + .62, 1.18), .018, 'steel', 8)
        rod(m, (x + .72, d + .62, 1.18), (x + .72, d + .10, 1.18), .018, 'steel', 8)
        rod(m, (x - .25, d - .3, .05), (x + .15, d + .15, 1.55), .016, 'flat_broom_wood', 8)
        slab(m, (x - .45, d - .38, .02), (.42, .12, 0), (0, 0, .20), (-.06, .10, 0), 'soft_broom_heads', (0, 0, 1, 1))
        slab(m, (x + .42, d - .48, .02), (.38, 0, 0), (0, .30, .06), (0, 0, .025), 'dark', (0, 0, 1, 1))
        rod(m, (x + .58, d - .20, .08), (x + .42, d + .1, .95), .013, 'steel', 7)
    ball(m, (0, -.55, .28), (.38, .30, .30), 'soft_cleaner_bags', (0, 0, 1, 1), 16, 12, flat=.25)
    ball(m, (.45, -.65, .22), (.30, .25, .24), 'soft_cleaner_bags', (.5, 0, 1, 1), 15, 11, flat=.25)

def paint():
    pic = Image.new('RGB', (512, 256), (30, 110, 70)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 190, 512, 256), fill=(22, 80, 52)); d.text((150, 84), 'KEEP IT CLEAN', font=font(44), fill=(255, 250, 238))
    a = np.ones((256, 256, 3), 'f4') * np.array((.10, .10, .12)); a *= (.55 + .9 * noise(256, 256, [(24, 1), (7, .7)], 4))[..., None]
    h = np.ones((128, 128, 3), 'f4') * np.array((.72, .58, .30)); h *= (.6 + .7 * noise(128, 128, [(6, 1), (3, .6)], 3))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_cleaner_bins': pic, 'soft_cleaner_bags': a, 'soft_broom_heads': h, 'flat_broom_wood': np.ones((128, 128, 3), 'f4') * np.array((.66, .52, .34)), 'decal_cleaner_shade': sh}
