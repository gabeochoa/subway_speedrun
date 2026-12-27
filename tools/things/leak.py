# The ceiling leaks, so somebody put a bucket under it. It is in the way of the puddle, not of the leak.
def build(m):
    C = (0, 0, .5, 1); D = (.5, 0, 1, 1); n = 20
    a, b, c = (ring((0, 0, h), r, n) for h, r in ((0, .125), (.29, .165), (.29, .152)))
    loft(m, [[a[j], b[j]] for j in range(n)] + [[a[0], b[0]]], [('flat_leak', C, None)], [j / n for j in range(n + 1)], closed=False)
    loft(m, [[c[j], (*np.array(a[j])[:2] * .92, .02)] for j in range(n)] + [[c[0], (*np.array(a[0])[:2] * .92, .02)]], [('flat_leak', D, None)], [j / n for j in range(n + 1)], closed=False, away=False)
    for i in range(n): m.poly([b[i], b[(i + 1) % n], c[(i + 1) % n], c[i]], 'flat_leak', [(.1, .02), (.2, .02), (.2, .05), (.1, .05)])
    disc(m, (0, 0, .17), .135, 'wet_bucket', (0, 0, 1, 1), 20)
    for t0, t1 in zip(np.linspace(0, math.pi, 9), np.linspace(0, math.pi, 9)[1:]): rod(m, (-.168 * math.cos(t0), -.02 - .15 * math.sin(t0), .27 - .06 * math.sin(t0)), (-.168 * math.cos(t1), -.02 - .15 * math.sin(t1), .27 - .06 * math.sin(t1)), .004, 'steel', 6)
def puddle(m): m.top(.005, -.75, .75, -.6, .6, 'wet_leak', (0, 0, 1, 1)); return []
def stain(m): m.top(0, -.7, .7, -.55, .55, 'decal_leak', (0, 0, 1, 1), -1); return []
PIECES = {'leak_puddle': puddle, 'leak_stain': stain}
def blob(size, seed, edge, much):
    y, x = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]; r = np.hypot(x, y) + much * (noise(size, size, [(size // 3, 1), (size // 9, .4)], seed) - .5); return r, np.clip((.70 - r) / edge, 0, 1)
def paint():
    b = np.zeros((128, 256, 3), 'f4'); b[:, :128] = (.80, .80, .76); b[:, 128:] = (.55, .55, .52); b[40:78, 10:118] = (.20, .32, .48); b *= (.82 + .18 * noise(128, 256, [(50, 1), (9, .5)], 3))[..., None]
    pic = Image.fromarray((b * 255).astype('u1')); d = ImageDraw.Draw(pic); d.text((22, 46), 'FLOOR WAX', font=font(17), fill=(235, 235, 230))
    r, a = blob(256, 5, .035, .55)
    wet = np.zeros((256, 256, 4), 'f4')
    # A thin film, not a stain: it darkens the tile a little, the edge where it has been drying all day is
    # darker and hard, and drips that missed sit apart from it. The shader does the mirror.
    drying = np.exp(-((r - .70) / .022) ** 2) * (.55 + .45 * noise(256, 256, [(18, 1), (6, .5)], 7))
    wet[..., :3] = np.array((.045, .050, .055)) * (1 - .75 * drying)[..., None]
    wet[..., 3] = np.clip(a * (.52 + .06 * noise(256, 256, [(40, 1), (9, .5)], 6)) + drying * .42, 0, .82)
    drops = np.random.default_rng(8)
    for _ in range(90):
        cx, cy = drops.normal(128, 72), drops.normal(128, 60); rad = drops.uniform(1.5, 6)
        y, x = np.mgrid[:256, :256]; spot = np.exp(-(((x - cx) / rad) ** 2 + ((y - cy) / (rad * .75)) ** 2))
        wet[..., 3] = np.maximum(wet[..., 3], spot * drops.uniform(.25, .55))
    r, a = blob(256, 9, .5, .7); old = np.zeros((256, 256, 4), 'f4'); old[..., :3] = np.array((.30, .19, .08)) * (.7 + .5 * noise(256, 256, [(20, 1)], 4))[..., None]; old[..., 3] = np.clip(a * .55 + np.exp(-((r - .62) / .035) ** 2) * .5, 0, .85)
    return {'flat_leak': pic, 'wet_bucket': np.full((128, 128, 3), .035, 'f4') * np.array((.8, .95, 1.15)), 'wet_leak': wet, 'decal_leak': old}
def hear():
    t = np.arange(int(48000 * .28)) / 48000; r = np.random.default_rng(4)   # a drop rings the water in the bucket, going up as the bubble shrinks
    f = 620 + 900 * (1 - np.exp(-t * 26)); x = np.sin(2 * np.pi * np.cumsum(f) / 48000) * np.exp(-t * 24) * .55 + np.sin(2 * np.pi * 212 * t) * np.exp(-t * 15) * .16 + r.normal(0, 1, len(t)) * np.exp(-t * 420) * .25
    return {'leak_drop.wav': x * .8}
