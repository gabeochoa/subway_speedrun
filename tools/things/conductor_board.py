# The black and white board the conductor points at before the doors close.
FLOOR = False
def build(m):
    m.box(-.50, .50, -.028, .028, 2.24, 2.58, 'car_dark', scale=.5)
    for s in (-1, 1): m.front(s * .032, -.47, .47, 2.27, 2.55, 'flat_conductor_board', (0, 0, 1, 1), s)
    for h in (2.24, 2.565): m.box(-.52, .52, -.036, .036, h, h + .018, 'brushed', scale=.4)
    for x in (-.52, .52): m.box(x - .009, x + .009, -.036, .036, 2.24, 2.583, 'brushed', scale=.4)
    for x in (-.34, .34):
        tube(m, (x, 0, 2.56), 'h', .013, .82, 'steel', 8)
        m.box(x - .035, x + .035, -.045, .045, 2.56, 2.63, 'steel', scale=.3)
        for h in (2.30, 2.52): tube(m, (x, -.040, h), 'd', .009, -.008, 'brushed', 8)
def paint():
    h, w = 128, 512; y, x = np.mgrid[:h, :w]
    stripe = (((x + y * 1.15) // 52) % 2).astype('f4')
    a = np.where(stripe[..., None] > 0, np.array((.78, .77, .72)), np.array((.045, .045, .05))).astype('f4')
    a *= (.78 + .22 * noise(h, w, [(60, 1), (11, .5), (3, .25)], 7))[..., None]
    a[:10] *= .72; a[-14:] *= np.linspace(1, .55, 14)[:, None, None]  # dust settles along the bottom edge
    r = np.random.default_rng(7)
    for i in range(260):  # chips and scuffs
        cy, cx = r.integers(0, h), r.integers(0, w); s = r.integers(1, 5)
        a[max(0, cy - s):cy + s, max(0, cx - s * 2):cx + s * 2] *= r.uniform(.45, .85)
    for i in range(26):  # grime runs down from the rods
        cx = int(r.normal(w * (.16 if i % 2 else .84), 22)) % w; ln = r.integers(25, h)
        a[:ln, cx:cx + 2] *= np.linspace(.55, 1, ln)[:, None, None]
    return {'flat_conductor_board': a}
