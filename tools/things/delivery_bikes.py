# Delivery e-bikes chained to a sign pole, big square bags on the back. No app names, just the colors.
def _wheel(m, x, d, r, turn=0.):
    pts = [(x + .0, d + r * math.cos(i * math.pi / 8), r + r * math.sin(i * math.pi / 8)) for i in range(17)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .028, 'prop_rubber', 6)
    for i in range(8):
        a = i * math.pi / 4; rod(m, (x, d, r), (x, d + (r - .03) * math.cos(a), r + (r - .03) * math.sin(a)), .005, 'steel', 4)
    tube(m, (x - .04, d, r), 'x', .055, .08, 'dark', 10)

def _bike(m, x, d, bag, lean):
    # it runs along d, front toward -d, leaning on its stand
    X = lambda h: x + lean * h
    _wheel(m, X(0), d - .58, .30); _wheel(m, X(0), d + .58, .30)
    F = 'dark'
    rod(m, (X(.3), d + .58, .30), (X(.38), d + .05, .38), .035, F, 8)      # the thick down tube with the battery in it
    m.box(X(.42) - .06, X(.42) + .06, d - .02, d + .34, .30, .52, 'car_dark', scale=.3)
    rod(m, (X(.38), d + .05, .38), (X(.95), d - .42, .98), .030, F, 8)
    rod(m, (X(.38), d + .05, .38), (X(.92), d + .28, .94), .026, F, 8)
    rod(m, (X(.95), d - .42, .98), (X(.30), d - .58, .30), .022, F, 7)
    rod(m, (X(.92), d + .28, .94), (X(.30), d + .58, .30), .020, F, 7)
    rod(m, (X(.95), d - .42, .98), (X(1.05), d - .38, 1.10), .022, F, 7)
    rod(m, (X(1.08) - .30, d - .34, 1.10), (X(1.08) + .30, d - .34, 1.10), .016, 'dark', 7)
    for s in (-1, 1): rod(m, (X(1.08) + s * .30, d - .34, 1.10), (X(1.08) + s * .32, d - .20, 1.12), .020, 'prop_rubber', 7)   # fat grips, and a phone on the bars
    m.box(X(1.08) - .045, X(1.08) + .045, d - .40, d - .37, 1.08, 1.24, 'glow_delivery', faces={'d+': (0, .75, .2, 1), 'd-': (0, .9, .1, 1)})
    ball(m, (X(.98), d + .30, .98), (.11, .15, .045), 'prop_rubber', (0, 0, 1, 1), 12, 7, flat=.4)   # the saddle
    tube(m, (X(.38) - .10, d + .05, .38), 'x', .09, .20, 'dark', 12)
    for s in (-1, 1): rod(m, (X(.38) + s * .10, d + .05, .38), (X(.38) + s * .16, d + .05 + s * .16, .38 - s * .14), .012, 'steel', 6)
    # the backpack, strapped to a rack: a cube that has been sat on
    m.box(X(.7) - .27, X(.7) + .27, d + .34, d + .82, .62, 1.18, 'soft_delivery_bags', faces={'d+': (bag, 0, bag + .25, 1), 'x+': (bag + .25, 0, bag + .5, 1), 'x-': (bag + .25, 0, bag + .5, 1), 'h+': (bag, .8, bag + .25, 1), 'd-': (bag, 0, bag + .25, 1)})
    m.box(X(.7) - .29, X(.7) + .29, d + .32, d + .84, 1.16, 1.21, 'soft_delivery_bags', faces={'h+': (bag, .8, bag + .25, 1), 'd-': (bag, 0, bag + .25, .12), 'd+': (bag, 0, bag + .25, .12), 'x+': (bag, 0, bag + .25, .12), 'x-': (bag, 0, bag + .25, .12)})
    rod(m, (X(.3), d + .58, .30), (X(0) - .22, d + .72, 0), .013, 'steel', 6)   # the stand

def build(m):
    m.top(.010, -1.1, 1.1, -1.1, 1.1, 'decal_bike_shade', (0, 0, 1, 1))
    tube(m, (0, 0, 0), 'h', .045, 3.1, 'grass', 12)   # the sign pole they are chained to
    tube(m, (0, 0, 0), 'h', .11, .10, 'iron', 12, r2=.07)
    m.box(-.30, .30, -.018, .018, 2.55, 2.95, 'flat_delivery_sign', faces={'d-': (0, 0, .5, 1), 'd+': (.5, 0, 1, 1), 'h+': (0, .9, .1, 1)})
    _bike(m, .42, .05, 0, -.10); _bike(m, -.48, -.15, .5, .13)
    for s, x in ((1, .42), (-1, -.48)):   # chains to the pole, sagging
        pts = [(x * (1 - i / 8), .1 * s, .72 - .22 * math.sin(math.pi * i / 8) + i * .012) for i in range(9)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .013, 'dark', 6)

def paint():
    a = np.zeros((512, 1024, 3), 'f4')
    a[:, :512] = (.72, .10, .10); a[:, 512:] = (.06, .10, .13)
    a *= (.68 + .48 * noise(512, 1024, [(56, 1), (11, .6), (4, .4)], 6))[..., None]
    a[430:] *= np.linspace(1, .55, 82)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (0, 256, 512, 768):
        d.rectangle((x + 10, 10, x + 246, 502), outline=(40, 40, 44), width=7)   # piping
        d.line((x + 128, 10, x + 128, 502), fill=(40, 40, 44), width=6)          # the zip
        for y in (90, 400): d.rectangle((x + 8, y, x + 248, y + 26), fill=(240, 240, 238))   # reflective bands
        d.rectangle((x + 58, 200, x + 198, 300), fill=(245, 245, 242))
    d.text((86, 232), 'HOT', font=font(46), fill=(180, 30, 28)); d.text((598, 232), 'EATS', font=font(44), fill=(24, 30, 36))
    rng = np.random.default_rng(2)
    for i in range(200):
        x, y = rng.random() * 1024, 360 + rng.random() * 150; d.ellipse((x, y, x + 12, y + 5), fill=(70, 62, 55))
    s = Image.new('RGB', (512, 256), (240, 240, 238)); e = ImageDraw.Draw(s)
    for x in (0, 256):
        e.rectangle((x + 6, 6, x + 250, 250), outline=(180, 30, 28), width=7)
        e.text((x + 42, 30), 'NO', font=font(72), fill=(180, 30, 28)); e.text((x + 30, 112), 'STANDING', font=font(38), fill=(180, 30, 28))
        e.text((x + 44, 172), 'ANY TIME', font=font(32), fill=(180, 30, 28))
    g = np.zeros((128, 128, 3), 'f4'); g[:] = (.75, .85, .95); g[96:] = (.15, .5, .3)
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'soft_delivery_bags': pic, 'flat_delivery_sign': s, 'glow_delivery': g, 'decal_bike_shade': sh}
