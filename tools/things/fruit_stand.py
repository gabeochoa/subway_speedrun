# The fruit outside a deli: tilted crates under bare bulbs, handwritten prices, and a scale hanging over it.
def _crate(m, x, d, h, tilt, kind, seed):
    rng = np.random.default_rng(seed)
    # the box, tilted toward the sidewalk
    c, s = math.cos(tilt), math.sin(tilt)
    def at(a, b, u): return (x + a, d + b * c - u * s, h + b * s + u * c)
    slab(m, at(-.30, -.22, 0), (.60, 0, 0), (0, .44 * c, .44 * s), (0, -.16 * s, .16 * c), 'flat_fruit_crate', (0, 0, 1, 1), skip='t')
    # the fruit itself, heaped
    cols = [(0, 0), (.25, 0), (.5, 0), (.75, 0), (0, .5), (.25, .5), (.5, .5), (.75, .5)][kind % 8]
    for i in range(20):
        a = -.24 + (i % 6) * .096 + (rng.random() - .5) * .03; b = -.16 + (i // 6) * .10 + (rng.random() - .5) * .03
        u = .15 + .05 * math.cos(a * 3) + (rng.random() - .5) * .03
        p = at(a, b, u)
        ball(m, p, (.048, .048, .046), 'shiny_fruit', (cols[0], cols[1], cols[0] + .25, cols[1] + .5), 7, 5, wobble=.10, seed=seed + i)
    # a price card stuck in it
    p = at(.10, -.05, .20)
    slab(m, (p[0] - .085, p[1], p[2]), (.17, 0, 0), (0, -.03, .115), (0, .006, 0), 'flat_fruit_prices', (kind % 4 / 4, 0, kind % 4 / 4 + .25, 1), skip='lrtu')

def build(m):
    m.top(.010, -2.0, 2.0, -1.0, 1.0, 'decal_fruit_shade', (0, 0, 1, 1))
    # a stepped stand of crates, three rows deep
    for row, (d, h) in enumerate(((-.62, .52), (-.18, .86), (.26, 1.20))):
        m.box(-1.85, 1.85, d - .24, d + .28, 0, h - .06, 'flat_fruit_crate', faces={'d-': (0, .5, 1, 1), 'h+': (0, .5, 1, .7), 'x+': (0, .5, 1, 1), 'x-': (0, .5, 1, 1)})
        for i in range(6): _crate(m, -1.55 + i * .62, d, h, .32, i + row * 3, 30 + row * 40 + i * 7)
    # bulbs on a wire over it, from two poles
    for s in (-1, 1):
        tube(m, (s * 1.95, .30, 0), 'h', .026, 2.55, 'steel', 10); rod(m, (s * 1.95, .30, 2.55), (s * 1.95, -.55, 2.42), .020, 'steel', 7)
    for d in (-.55, .05):
        pts = [(-1.95 + i * .325, d, 2.42 - .13 * math.sin(math.pi * i / 12)) for i in range(13)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .006, 'dark', 5)
        for i, p in enumerate(pts[1:-1]):
            tube(m, (p[0], p[1], p[2] - .07), 'h', .016, .07, 'dark', 7)
            ball(m, (p[0], p[1], p[2] - .115), (.038, .038, .048), 'glow_fruit_bulbs', (0, 0, 1, 1), 10, 7)
            slab(m, (p[0] - .09, p[1] - .09, p[2] - .035), (.18, 0, 0), (0, .18, 0), (0, 0, .012), 'steel', (0, 0, 1, 1))
    # the scale, and paper bags
    rod(m, (1.95, .30, 2.30), (1.45, -.25, 2.30), .016, 'steel', 7)
    tube(m, (1.45, -.25, 2.02), 'h', .008, .28, 'dark', 6)
    tube(m, (1.45, -.32, 1.88), 'd', .14, .07, 'flat_fruit_prices', 18, rr=(.75, 0, 1, 1))
    for a in range(3):
        t = a * 2.1; rod(m, (1.45, -.25, 1.80), (1.45 + .17 * math.cos(t), -.25 + .17 * math.sin(t), 1.52), .005, 'steel', 5)
    tube(m, (1.45, -.25, 1.46), 'h', .18, .05, 'steel', 16, r2=.10)
    m.box(-2.25, -1.95, -.75, -.45, 0, .44, 'flat_fruit_crate', scale=.3)
    for i in range(5): m.box(-2.20 + i * .012, -2.0 + i * .012, -.70, -.50, .44, .72, 'cream', scale=.2)

def paint():
    rng = np.random.default_rng(6)
    c = Image.new('RGB', (512, 512), (150, 116, 78)); d = ImageDraw.Draw(c)
    for y in range(0, 512, 64):
        d.rectangle((0, y, 512, y + 52), fill=(168 - (y // 64 % 3) * 14, 130 - (y // 64 % 3) * 10, 88))
        for i in range(40):
            yy = y + rng.random() * 50; d.line((0, yy, 512, yy + (rng.random() - .5) * 8), fill=(122, 94, 62), width=2)
        d.rectangle((0, y + 52, 512, y + 64), fill=(58, 46, 34))
    for x in (8, 480): d.rectangle((x, 0, x + 26, 512), fill=(132, 102, 68))
    f = np.zeros((256, 512, 3), 'f4')
    cols = [(.85, .45, .06), (.75, .10, .10), (.95, .78, .15), (.35, .62, .18), (.55, .10, .28), (.95, .60, .25), (.20, .45, .16), (.88, .30, .22)]
    for i, col in enumerate(cols): f[(i // 4) * 128:(i // 4 + 1) * 128, (i % 4) * 128:(i % 4 + 1) * 128] = col
    f *= (.78 + .36 * noise(256, 512, [(24, 1), (6, .6)], 3))[..., None]
    p = Image.new('RGB', (1024, 256), (246, 244, 236)); e = ImageDraw.Draw(p)
    for i, t in enumerate(['ORANGES\n3 FOR $2', 'APPLES\n$1.99 LB', 'LEMONS\n5 FOR $3', 'AVOCADO\n2 FOR $3']):
        x = i * 256; e.rectangle((x + 8, 8, x + 248, 248), outline=(200, 60, 50), width=6)
        for j, line in enumerate(t.split('\n')): e.text((x + 28, 44 + j * 84), line, font=font(52 if j else 44), fill=(30, 40, 90) if j else (36, 38, 42))
    g = np.ones((128, 128, 3), 'f4') * np.array((1.0, .86, .60))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_fruit_crate': c, 'shiny_fruit': f, 'flat_fruit_prices': p, 'glow_fruit_bulbs': g, 'decal_fruit_shade': sh}
