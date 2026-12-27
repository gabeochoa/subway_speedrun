# Grey PA horns in pairs, aimed both ways down the corridor. Nobody has understood one in years.
FLOOR = False
def build(m):
    # a mounting box on the wall, conduit along it, and two horns splayed apart
    m.box(-.09, .09, -.09, 0, 2.28, 2.52, 'steel', scale=.25)
    tube(m, (-1.6, -.045, 2.56), 'x', .016, 3.2, 'steel', 8)
    for x in (-1.2, -.4, .4, 1.2): m.box(x - .02, x + .02, -.06, 0, 2.50, 2.62, 'steel', scale=.12)
    rod(m, (0, -.045, 2.56), (0, -.06, 2.52), .013, 'steel', 7)
    for s in (-1, 1):
        base = (s * .08, -.10, 2.40); neck = (s * .20, -.24, 2.36); mouth = (s * .42, -.42, 2.30)
        rod(m, base, neck, .018, 'steel', 8)
        tube(m, (s * .14, -.17, 2.38), 'h', .045, .07, 'flat_horn_speakers', 10)
        # the horn itself: a flare swept in rings, rolled lip, dark throat with the driver in it
        axis = np.array(mouth) - np.array(neck); axis = axis / np.linalg.norm(axis)
        e = np.cross(axis, np.array((0, 0, 1.0))); e /= np.linalg.norm(e); f = np.cross(axis, e)
        secs = []; n = 18
        profile = [(0, .045), (.10, .052), (.20, .075), (.30, .120), (.38, .180), (.43, .225), (.45, .238)]
        for j in range(n + 1):
            a = j / n * 2 * math.pi; sec = []
            for t, r in profile:
                c = np.array(neck) + axis * t
                sec.append(tuple(c + (e * math.cos(a) + f * math.sin(a)) * r * (1 + .012 * math.sin(3 * a))))
            secs.append(sec)
        edges = [('flat_horn_speakers', (0, k / 6, 1, (k + 1) / 6), None) for k in range(6)]
        loft(m, secs, edges, [j / n for j in range(n + 1)], closed=False)
        loft(m, [[tuple(np.array(q) * .995 + np.array(neck) * .005) for q in sec] for sec in secs], edges, [j / n for j in range(n + 1)], closed=False, away=False)
        c = np.array(neck) + axis * .30
        rod(m, tuple(np.array(neck) + axis * .05), tuple(c), .035, 'car_dark', 10, r2=.055)
    # a cable that sags between the pair because its clip broke
    pts = [(-.14, -.17, 2.36), (-.05, -.20, 2.20), (.06, -.20, 2.19), (.14, -.17, 2.36)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .006, 'prop_rubber', 6)
def paint():
    rng = np.random.default_rng(73); a = np.full((256, 256, 3), (.56, .58, .60), 'f4')
    a *= (.68 + .32 * noise(256, 256, [(46, 1), (9, .6)], 13))[..., None]
    pic = Image.fromarray((a * 255).astype('u1')); q = ImageDraw.Draw(pic)
    for i in range(240): x, y = rng.random() * 256, rng.random() * 256; q.ellipse((x, y, x + rng.random() * 20 + 3, y + rng.random() * 7 + 2), fill=(96, 94, 88))
    for i in range(60): x = rng.random() * 256; q.line((x, rng.random() * 80, x + rng.normal(0, 5), 180 + rng.random() * 76), fill=(112, 108, 98), width=3)
    return {'flat_horn_speakers': np.asarray(pic, 'f4') / 255}
