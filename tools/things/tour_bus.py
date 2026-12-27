# An open-top tour bus, two decks of people looking up at the screens.
def build(m):
    F = 'flat_tour_bus'; G = 'glow_tour_bus'
    m.top(.010, -6.2, 6.2, -1.5, 1.5, 'decal_tour_shade', (0, 0, 1, 1))
    m.box(-5.6, 5.6, -1.28, 1.28, .45, 2.85, F, faces={'d-': (0, 0, 1, .72), 'd+': (0, 0, 1, .72), 'x+': (.82, .72, 1, 1), 'x-': (.0, .72, .18, 1), 'h+': (.4, .72, .6, .85)})
    m.box(-5.6, 5.6, -1.30, -1.20, 2.85, 3.72, F, faces={'d-': (0, .55, 1, .72), 'h+': (0, .7, .3, .78)})
    m.box(-5.6, 5.6, 1.20, 1.30, 2.85, 3.72, F, faces={'d+': (0, .55, 1, .72), 'h+': (0, .7, .3, .78)})
    m.box(-5.6, -5.48, -1.30, 1.30, 2.85, 3.95, G, faces={'x-': (0, 0, .4, .6), 'h+': (0, .6, .2, .7)})
    m.box(5.48, 5.6, -1.30, 1.30, 2.85, 3.72, F, scale=.6)
    for i in range(9):
        x = -4.6 + i * 1.08
        for s in (-1, 1):
            m.box(x - .42, x + .42, s * .68 - .48, s * .68 + .48, 2.88, 3.28, 'soft_tour_seats', scale=.4)
            m.box(x + .34, x + .48, s * .68 - .48, s * .68 + .48, 3.28, 3.86, 'soft_tour_seats', scale=.4)
    for x in (-3.9, 3.9):
        for s in (-1, 1):
            tube(m, (x, s * 1.22 - (.12 if s > 0 else 0), .53), 'd', .53, .24, 'prop_rubber', 22)
            tube(m, (x, s * 1.30 - (.03 if s > 0 else 0), .53), 'd', .27, .05, 'steel', 18)
    for s in (-1, 1):
        ball(m, (-5.66, s * .88, 1.02), (.06, .16, .12), G, (.8, .8, 1, 1), 12, 9)
        ball(m, (5.66, s * .95, 1.10), (.05, .10, .18), G, (.6, .8, .8, 1), 10, 8)
        rod(m, (-5.6, s * 1.28, 2.55), (-5.95, s * 1.55, 2.55), .018, 'dark', 6)
        m.box(-6.02, -5.92, s * 1.55 - .12, s * 1.55 + .12, 2.28, 2.72, 'dark', scale=.3)
    m.box(-5.72, -5.56, -1.1, 1.1, 3.98, 4.34, G, faces={'x-': (0, .62, .8, 1), 'h+': (0, .9, .2, 1)})

def paint():
    rng = np.random.default_rng(8)
    pic = Image.new('RGB', (1024, 256), (196, 30, 44)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, 1024, 118), fill=(24, 34, 56))
    for i in range(10):
        x = 30 + i * 100; d.rectangle((x, 14, x + 82, 104), fill=(238, 214, 170) if i % 3 else (52, 68, 96))
        if i % 3: d.ellipse((x + 28, 42, x + 56, 76), fill=(96, 76, 66)); d.polygon([(x + 18, 104), (x + 28, 76), (x + 56, 76), (x + 66, 104)], fill=(50, 80, 140))
    d.rectangle((0, 118, 1024, 136), fill=(250, 206, 80))
    d.text((150, 148), 'CITY SIGHTS', font=font(72), fill=(255, 250, 238)); d.text((640, 168), 'HOP ON', font=font(42), fill=(255, 220, 140))
    g = Image.new('RGB', (512, 256), (20, 28, 44)); e = ImageDraw.Draw(g)
    e.rectangle((0, 0, 205, 154), fill=(120, 180, 215)); e.rectangle((0, 159, 410, 256), fill=(16, 18, 30)); e.text((34, 178), 'DOWNTOWN TOUR', font=font(44), fill=(255, 206, 90))
    e.rectangle((307, 205, 410, 256), fill=(220, 40, 40)); e.rectangle((410, 205, 512, 256), fill=(255, 244, 200))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_tour_bus': pic, 'glow_tour_bus': g, 'soft_tour_seats': np.ones((128, 128, 3), 'f4') * np.array((.14, .30, .52)), 'decal_tour_shade': sh}
