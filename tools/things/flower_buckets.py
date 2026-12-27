# Buckets of flowers in plastic outside a shop, sunflowers and roses and lilies, each bunch wrapped.
def _bucket(m, x, d, kind, seed, h=.42):
    rng = np.random.default_rng(seed)
    tube(m, (x, d, 0), 'h', .15, h, 'flat_flower_buckets', 14, rr=(kind % 2 * .5, 0, kind % 2 * .5 + .5, 1), r2=.19)
    disc(m, (x, d, h - .02), .17, 'dark', (0, 0, 1, 1), 14)
    for i in range(9):
        a = rng.random() * 6.28; r = rng.random() ** .6 * .13
        px, pd = x + math.cos(a) * r, d + math.sin(a) * r; top = h + .42 + rng.random() * .22
        rod(m, (x, d, h - .05), (px * 1.4 - x * .4, pd * 1.4 - d * .4, top), .007, 'soft_flower_stems', 5)
        p = (px * 1.4 - x * .4, pd * 1.4 - d * .4, top)
        if kind % 4 == 0:      # a sunflower: dark centre, petals round it
            for k in range(10):
                t = k * math.pi / 5
                ball(m, (p[0] + .065 * math.cos(t), p[1] - .02, p[2] + .065 * math.sin(t)), (.045, .012, .022), 'soft_flowers', (0, 0, .25, .5), 6, 4, seed=seed + i * 10 + k)
            ball(m, p, (.052, .03, .052), 'soft_flowers', (.75, .5, 1, 1), 8, 5, wobble=.2, seed=seed + i)
        elif kind % 4 == 3:    # lilies, still mostly shut
            ball(m, p, (.030, .030, .11), 'soft_flowers', (.5, 0, .75, .5), 7, 5, wobble=.25, seed=seed + i, squash_top=.6)
        else:
            ball(m, p, (.052, .052, .058), 'soft_flowers', ((kind % 4) / 4, 0, (kind % 4) / 4 + .25, .5), 8, 6, wobble=.38, seed=seed + i)
        for k in range(2):     # leaves up the stem
            ball(m, ((x + p[0]) / 2 + (rng.random() - .5) * .12, (d + p[1]) / 2 + (rng.random() - .5) * .12, h + .14 + k * .16), (.07, .03, .025), 'soft_flower_stems', (0, 0, 1, 1), 6, 4, wobble=.4, seed=seed + i * 3 + k)
    # the plastic wrap round the bunch, caught at the neck
    tube(m, (x, d, h + .02), 'h', .085, .30, 'decal_flower_wrap', 14, r2=.20)

def build(m):
    m.top(.010, -1.9, 1.9, -.8, .8, 'decal_flower_shade', (0, 0, 1, 1))
    m.box(-1.75, 1.75, .18, .72, 0, .34, 'wood', scale=.5)     # the back row stands on pallets
    for i in range(7): _bucket(m, -1.5 + i * .5, -.35, i, 20 + i * 11)
    for i in range(6):
        x = -1.25 + i * .5
        # on the pallet
        import types
        _bucket(_Lift(m, .34), x, .42, i + 2, 90 + i * 13, .40)
    m.box(-.55, .55, -.82, -.77, .18, .62, 'flat_flower_sign', faces={'d-': (0, 0, 1, 1), 'd+': (0, .85, .2, 1), 'h+': (0, .85, .2, 1)})
    for s in (-1, 1): rod(m, (s * .45, -.80, 0), (s * .45, -.80, .22), .018, 'wood', 6)
    tube(m, (1.95, -.30, 0), 'h', .17, .40, 'flat_flower_buckets', 12, rr=(0, 0, .5, 1), r2=.20)   # an empty one

class _Lift:
    """The same mesh, standing a little higher."""
    def __init__(self, m, h): self.m, self.h = m, h
    def poly(self, pts, mat, uv, normals=None): self.m.poly([(p[0], p[1], p[2] + self.h) for p in pts], mat, uv, normals)
    def __getattr__(self, n):
        f = getattr(self.m, n)
        return f

def paint():
    rng = np.random.default_rng(9)
    f = np.zeros((256, 512, 3), 'f4')
    cols = [(.95, .72, .12), (.72, .10, .18), (.95, .55, .62), (.92, .90, .84), (.85, .35, .55), (.95, .45, .15), (.55, .35, .75), (.16, .10, .07)]
    for i, c in enumerate(cols): f[(i // 4) * 128:(i // 4 + 1) * 128, (i % 4) * 128:(i % 4 + 1) * 128] = c
    f *= (.70 + .50 * noise(256, 512, [(16, 1), (5, .7)], 4))[..., None]
    s = np.zeros((128, 128, 3), 'f4'); s[:] = (.08, .22, .10); s *= (.7 + .55 * noise(128, 128, [(20, 1), (6, .6)], 2))[..., None]
    b = np.ones((256, 512, 3), 'f4'); b[:, :256] = (.10, .10, .12); b[:, 256:] = (.55, .58, .60)
    b *= (.72 + .44 * noise(256, 512, [(44, 1), (9, .6)], 6))[..., None]; b[210:] *= .6
    wrap = np.ones((128, 128, 4), 'f4'); wrap[..., :3] = (.85, .90, .95); wrap[..., 3] = .16 + .30 * noise(128, 128, [(18, 1), (5, .7)], 8)
    pic = Image.new('RGB', (512, 256), (28, 34, 36)); d = ImageDraw.Draw(pic)
    d.text((52, 34), 'FRESH FLOWERS', font=font(46), fill=(245, 242, 230))
    d.text((90, 110), 'ROSES  $15', font=font(40), fill=(250, 200, 210)); d.text((70, 172), 'SUNFLOWERS  $12', font=font(36), fill=(250, 214, 120))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'soft_flowers': f, 'soft_flower_stems': s, 'flat_flower_buckets': b, 'decal_flower_wrap': wrap, 'flat_flower_sign': pic, 'decal_flower_shade': sh}
