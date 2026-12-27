# A dock of rental bikes in the road by the curb, teal and heavy, with a few docks empty. Our own color, no name on them.
def _wheel(m, x, d, r):
    pts = [(x, d + r * math.cos(i * math.pi / 8), r + r * math.sin(i * math.pi / 8)) for i in range(17)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .026, 'prop_rubber', 6)
    for i in range(8):
        a = i * math.pi / 4 + .2; rod(m, (x, d, r), (x, d + (r - .03) * math.cos(a), r + (r - .03) * math.sin(a)), .005, 'steel', 4)

def _bike(m, x, d, T):
    _wheel(m, x, d - .56, .34); _wheel(m, x, d + .56, .34)
    rod(m, (x, d + .02, .34), (x, d - .38, .96), .034, T, 9)     # the low step-through frame
    rod(m, (x, d + .02, .34), (x, d + .24, .90), .028, T, 8)
    rod(m, (x, d + .24, .90), (x, d - .34, .86), .022, T, 8)
    rod(m, (x, d - .38, .96), (x, d - .56, .34), .024, T, 8)
    rod(m, (x, d + .24, .90), (x, d + .56, .34), .020, T, 7)
    rod(m, (x, d + .02, .34), (x, d + .56, .34), .020, T, 7)
    # mudguards, a skirt guard over the back wheel, and the front rack
    for c in (-.56, .56):
        pts = [(x, d + c + .38 * math.cos(a), .34 + .38 * math.sin(a)) for a in np.linspace(.2, 2.7, 9)]
        for a, b in zip(pts, pts[1:]): slab(m, (a[0] - .045, a[1], a[2]), (.09, 0, 0), (0, b[1] - a[1], b[2] - a[2]), (0, 0, .008), T, (0, 0, 1, 1), skip='lru')
    m.poly([(x + .012, d + .20, .86), (x + .012, d + .58, .76), (x + .012, d + .58, .36), (x + .012, d + .26, .40)], T, [(.5, 0), (1, .1), (1, .6), (.5, .55)])
    m.poly([(x - .012, d + .58, .76), (x - .012, d + .20, .86), (x - .012, d + .26, .40), (x - .012, d + .58, .36)], T, [(.5, 0), (1, .1), (1, .6), (.5, .55)])
    for i in range(5): rod(m, (x - .17 + i * .085, d - .72, .82), (x - .17 + i * .085, d - .48, .82), .008, 'dark', 5)
    rod(m, (x - .18, d - .72, .82), (x + .18, d - .72, .82), .009, 'dark', 5); rod(m, (x - .18, d - .48, .82), (x + .18, d - .48, .82), .009, 'dark', 5)
    rod(m, (x, d - .38, .96), (x, d - .34, 1.10), .022, 'dark', 7)
    rod(m, (x - .27, d - .30, 1.12), (x + .27, d - .30, 1.12), .015, 'dark', 7)
    for s in (-1, 1): rod(m, (x + s * .27, d - .30, 1.12), (x + s * .29, d - .16, 1.13), .019, 'prop_rubber', 7)
    ball(m, (x, d + .26, .96), (.12, .15, .05), 'prop_rubber', (0, 0, 1, 1), 12, 7, flat=.4)
    tube(m, (x - .09, d + .02, .34), 'x', .085, .18, 'dark', 12)
    ball(m, (x, d - .47, .92), (.045, .035, .045), 'glow_bike_dock', (0, 0, .3, .4), 8, 6)   # the dock light

def build(m):
    T = 'flat_rental_teal'
    m.top(.010, -3.6, 3.6, -1.1, 1.1, 'decal_dock_shade', (0, 0, 1, 1))
    m.box(-3.5, 3.5, -.98, -.86, 0, .07, 'dark', scale=.4)   # the rail the docks sit on
    for i in range(11):
        x = -3.2 + i * .64
        m.box(x - .07, x + .07, -.96, -.70, .07, .78, 'flat_bike_dock', faces={'d+': (0, 0, .25, 1), 'x+': (.25, 0, .5, 1), 'x-': (.25, 0, .5, 1), 'h+': (0, 0, .2, .2), 'd-': (.25, 0, .5, 1)})
        m.box(x - .045, x + .045, -.72, -.66, .66, .76, 'glow_bike_dock', faces={'d+': (.3 if i in (3, 7) else 0, .4, .3 if i in (3, 7) else 0, .7), 'h+': (0, .4, .2, .6)})
        if i not in (3, 7, 8): _bike(m, x, .02, T)
    # the kiosk at the end, with a map nobody reads
    m.box(3.65, 4.05, -.95, -.62, 0, 1.72, 'flat_bike_dock', faces={'d-': (.5, 0, 1, 1), 'd+': (.5, 0, 1, 1), 'x+': (.25, 0, .5, 1), 'x-': (.25, 0, .5, 1), 'h+': (0, 0, .2, .2)})
    m.box(3.60, 4.10, -1.0, -.58, 1.72, 1.80, T, scale=.3)

def paint():
    t = np.ones((256, 256, 3), 'f4') * np.array((.02, .42, .46))
    t *= (.76 + .40 * noise(256, 256, [(40, 1), (8, .6)], 3))[..., None]
    tp = Image.fromarray((np.clip(t, 0, 1) * 255).astype('u1')); td = ImageDraw.Draw(tp)
    td.ellipse((150, 20, 235, 105), fill=(245, 245, 242)); td.text((176, 42), 'B', font=font(56), fill=(8, 110, 118))
    a = np.ones((512, 512, 3), 'f4') * np.array((.16, .17, .18))
    a *= (.74 + .44 * noise(512, 512, [(50, 1), (9, .6)], 5))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((30, 40, 100, 130), fill=(20, 140, 150)); d.rectangle((38, 300, 92, 360), fill=(200, 200, 195))
    d.rectangle((256, 0, 512, 512), fill=(232, 233, 230))
    d.rectangle((256, 0, 512, 70), fill=(8, 110, 118)); d.text((282, 16), 'BIKES', font=font(40), fill=(245, 245, 242))
    d.rectangle((282, 92, 486, 300), fill=(190, 220, 215))
    rng = np.random.default_rng(4)
    for i in range(9): d.line((282, 110 + i * 22, 486, 100 + i * 24), fill=(245, 245, 242), width=7)
    for i in range(6): d.line((300 + i * 36, 92, 290 + i * 40, 300), fill=(245, 245, 242), width=7)
    for i in range(26):
        x, y = 292 + rng.random() * 185, 100 + rng.random() * 190; d.ellipse((x, y, x + 11, y + 11), fill=(8, 110, 118))
    d.rectangle((282, 326, 400, 392), fill=(30, 34, 38)); d.text((296, 344), 'TAP', font=font(30), fill=(140, 220, 225))
    d.text((282, 420), '30 MIN TRIPS', font=font(26), fill=(40, 42, 45)); d.text((282, 456), 'DOCK IT ANYWHERE', font=font(22), fill=(40, 42, 45))
    g = np.zeros((128, 128, 3), 'f4'); g[:, :40] = (.2, .9, .35); g[:, 40:] = (.9, .2, .15); g[:50, :40] = (.95, .92, .8)
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_rental_teal': tp, 'flat_bike_dock': pic, 'glow_bike_dock': g, 'decal_dock_shade': sh}
