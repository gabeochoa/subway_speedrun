# A dumpster in the parking lane, full past the rim, with barriers and a portable toilet keeping it company.
def build(m):
    F = 'flat_dumpster'
    m.top(.012, -3.4, 3.4, -1.8, 1.8, 'decal_dumpster_shade', (0, 0, 1, 1))
    # the tub, wider at the top, with ribs and a rolled rim
    secs = []
    for h, w, d in ((.12, 2.55, 1.02), (.75, 2.72, 1.12), (1.55, 2.92, 1.22)):
        secs.append([(-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)])
    loft(m, secs, [(F, (0, 0, 1, .72), None), (F, (.72, 0, 1, .72), None), (F, (0, 0, 1, .72), None), (F, (.72, 0, 1, .72), None)], [0, .5, 1])
    m.box(-3.0, 3.0, -1.30, -1.18, 1.55, 1.66, 'dark', scale=.4); m.box(-3.0, 3.0, 1.18, 1.30, 1.55, 1.66, 'dark', scale=.4)
    for s in (-1, 1): m.box(s * 2.94 - .06, s * 2.94 + .06, -1.30, 1.30, 1.55, 1.66, 'dark', scale=.4)
    for x in range(-2, 3): m.box(x * 1.1 - .06, x * 1.1 + .06, -1.24, -1.16, .2, 1.55, F, faces={'d-': (0, .72, .2, 1)})
    m.box(-2.6, 2.6, -1.0, 1.0, 0, .14, 'dark', scale=.5)
    # what's in it: broken plaster, lath, a door, a mattress nobody wants to think about
    rng = np.random.default_rng(21)
    for i in range(34):
        x = -2.6 + rng.random() * 5.2; d = -.9 + rng.random() * 1.8
        ball(m, (x, d, 1.62 + rng.random() * .22), (.22 + rng.random() * .2, .18, .12), 'flat_dumpster_rubble', (0, 0, 1, 1), 9, 6, wobble=.55, seed=i + 40)
    for i in range(14):
        x = -2.4 + rng.random() * 4.8; a = rng.random() * 3.14
        rod(m, (x, -.7 + rng.random() * 1.4, 1.70), (x + math.cos(a) * 1.3, -.7 + rng.random() * 1.4, 1.86 + rng.random() * .3), .035, 'wood', 6)
    slab(m, (-1.9, -.4, 1.72), (1.9, .3, 0), (0, .8, .42), (0, 0, .07), 'cream', (0, 0, 1, 1))          # a door
    slab(m, (.7, .75, 1.70), (1.8, -.25, 0), (0, -.95, .30), (0, 0, .18), 'soft_dumpster_mattress', (0, 0, 1, 1))
    tube(m, (2.4, -.7, 1.78), 'x', .09, .8, 'steel', 10)
    # barriers with lights, and the toilet
    for x in (-3.3, 3.3):
        for d in (-1.25, 1.25):
            m.box(x - .55, x + .55, d - .05, d + .05, .55, 1.02, 'flat_dumpster_barrier', faces={'d-': (0, 0, 1, 1), 'd+': (0, 0, 1, 1), 'h+': (0, .8, 1, 1)})
            for s in (-1, 1): rod(m, (x + s * .48, d, 0), (x + s * .48, d, .60), .025, 'dark', 7); m.box(x + s * .48 - .18, x + s * .48 + .18, d - .24, d + .24, 0, .04, 'dark', scale=.2)
            ball(m, (x, d, 1.12), (.09, .05, .09), 'glow_dumpster_lights', (0, 0, 1, 1), 10, 8)
    T = 'flat_dumpster_toilet'
    m.box(3.65, 4.85, -.62, .62, 0, 2.32, T, faces={'d-': (0, 0, .5, 1), 'x+': (.5, 0, 1, 1), 'x-': (.5, 0, 1, 1), 'd+': (.5, 0, 1, 1), 'h+': (.5, .85, 1, 1)})
    m.box(3.60, 4.90, -.67, .67, 2.32, 2.42, 'cream', scale=.4)
    tube(m, (4.65, .42, 2.42), 'h', .055, .42, 'dark', 10)

def paint():
    rng = np.random.default_rng(6)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.10, .26, .20))
    a *= (.70 + .52 * noise(512, 1024, [(60, 1), (11, .6), (4, .4)], 5))[..., None]
    a[400:] *= np.linspace(1, .55, 112)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.text((80, 90), 'UNION CARTING', font=font(76), fill=(232, 236, 230)); d.text((80, 190), '30 YD   -   NO PARKING', font=font(46), fill=(250, 210, 90))
    for i in range(160):
        x, y = rng.random() * 1024, rng.random() * 512
        d.ellipse((x, y, x + 34, y + 10), fill=(122, 82, 56) if i % 3 else (60, 66, 64))
    for i in range(24): d.line((rng.random() * 1024, 0, rng.random() * 1024, 512), fill=(86, 66, 50), width=5)
    # somebody's tag, in white over the green
    for k in range(5):
        pts = [(560 + k * 66 + 30 * np.sin(t * 2 + k), 300 + t * 26) for t in range(6)]
        d.line(pts, fill=(240, 242, 240), width=10)
    r = np.ones((128, 128, 3), 'f4') * np.array((.66, .62, .58)); r *= (.66 + .6 * noise(128, 128, [(22, 1), (7, .7)], 3))[..., None]
    mt = np.ones((128, 128, 3), 'f4') * np.array((.70, .72, .78)); mt *= (.74 + .42 * noise(128, 128, [(26, 1), (8, .6)], 8))[..., None]
    b = Image.new('RGB', (256, 128), (240, 240, 238)); bd = ImageDraw.Draw(b)
    for i in range(6): bd.polygon([(i * 64, 128), (i * 64 + 32, 128), (i * 64 + 96, 0), (i * 64 + 64, 0)], fill=(235, 110, 24))
    t = Image.new('RGB', (512, 512), (40, 90, 130)); td = ImageDraw.Draw(t)
    td.rectangle((34, 44, 222, 500), outline=(24, 58, 86), width=8)
    for y in range(70, 150, 14): td.line((60, y, 196, y), fill=(24, 58, 86), width=6)
    td.ellipse((176, 250, 208, 282), fill=(200, 204, 208)); td.rectangle((70, 180, 190, 222), fill=(240, 240, 238)); td.text((88, 190), 'RENTAL', font=font(28), fill=(30, 40, 60))
    a2 = np.asarray(t).astype('f4') / 255; a2 *= (.78 + .36 * noise(512, 512, [(50, 1), (9, .5)], 7))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .6
    return {'flat_dumpster': pic, 'flat_dumpster_rubble': r, 'soft_dumpster_mattress': mt, 'flat_dumpster_barrier': b, 'flat_dumpster_toilet': np.clip(a2, 0, 1), 'glow_dumpster_lights': np.ones((128, 128, 3), 'f4') * np.array((1, .55, .12)), 'decal_dumpster_shade': sh}
