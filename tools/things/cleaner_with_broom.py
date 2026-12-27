# A station cleaner's orange vest and broom, and the bag and dustpan that go with the job.
def lathe(m, cx, cd, profile, mat, r, n=24, flip=False, rot=0.):
    secs = [[(cx + math.cos(2 * math.pi * j / n + rot) * rad, cd + math.sin(2 * math.pi * j / n + rot) * rad, h) for rad, h in profile] for j in range(n + 1)]
    lo, hi = profile[0][1], profile[-1][1]
    def v(h): t = (h - lo) / max(hi - lo, 1e-6); return r[1] + (t if flip else 1 - t) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][1]), r[2], v(profile[k][1])), None) for k in range(len(profile) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
def ribbon(m, pts, wide, mat, r, across=(1, 0, 0)):
    w = V3(across) * wide / 2
    for p, q in zip(pts, pts[1:]):
        p, q = V3(p), V3(q); a = [p - w, p + w, q + w, q - w]; u = [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])]; m.poly(a, mat, u); m.poly(a[::-1], mat, u[::-1])
def soft(m, x0, x1, d0, d1, h0, h1, mat, front, back=None, side=None, r=.035, bulge=.014):
    back = back or front; side = side or front; n = 5; secs = []
    for i in range(n + 1):
        t = i / n; h = h0 + (h1 - h0) * t; q = min(1, math.sin(math.pi * min(max(t, .04), .96)) * 1.9); c = r * (1.25 - .25 * q); b = bulge * q - .010 * (1 - q)
        secs.append([(x0 - b + c, d0 - b, h), (x1 + b - c, d0 - b, h), (x1 + b, d0 - b + c, h), (x1 + b, d1 + b - c, h), (x1 + b - c, d1 + b, h), (x0 - b + c, d1 + b, h), (x0 - b, d1 + b - c, h), (x0 - b, d0 - b + c, h)])
    P = [[s[j] for s in secs] for j in range(8)]; faces = (front, side, side, side, back, side, side, side)
    for j in range(8):
        a, b = P[j], P[(j + 1) % 8]; R = faces[j]
        for i in range(n):
            v0, v1 = R[3] + (R[1] - R[3]) * i / n, R[3] + (R[1] - R[3]) * (i + 1) / n
            m.poly([a[i], b[i], b[i + 1], a[i + 1]], mat, [(R[0], v0), (R[2], v0), (R[2], v1), (R[0], v1)])
    for sec, rev in ((secs[-1], False), (secs[0][::-1], True)):
        m.poly(sec[:4], mat, corners_uv(side)); m.poly([sec[3], sec[4], sec[7], sec[0]], mat, corners_uv(side)); m.poly(sec[4:], mat, corners_uv(side))
def tilt(m, first, cd, ch, a):
    # rotate everything added since first around the x axis through (cd, ch); positive tips the top toward -d
    for i in range(first, len(m.p)):
        pts, mat, uv, ns = m.p[i]
        def q(p): d, h = p[1] - cd, p[2] - ch; return V3((p[0], cd + d * math.cos(a) - h * math.sin(a), ch + d * math.sin(a) + h * math.cos(a)))
        m.p[i] = ([q(p) for p in pts], mat, uv, None)
def sway(m, first, cx, cd, a):
    for i in range(first, len(m.p)):
        pts, mat, uv, ns = m.p[i]
        def q(p): x, d = p[0] - cx, p[1] - cd; return V3((cx + x * math.cos(a) - d * math.sin(a), cd + x * math.sin(a) + d * math.cos(a), p[2]))
        m.p[i] = ([q(p) for p in pts], mat, uv, None)
def dome(m, cx, cd, profile, mat, r, n=22):
    # profile: (radius x, radius d, height), bottom to top
    secs = [[(cx + math.cos(2 * math.pi * j / n) * a, cd + math.sin(2 * math.pi * j / n) * b, h) for a, b, h in profile] for j in range(n + 1)]
    lo, hi = profile[0][2], profile[-1][2]
    def v(h): return r[1] + (1 - (h - lo) / max(hi - lo, 1e-6)) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][2]), r[2], v(profile[k][2])), None) for k in range(len(profile) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)

FLOOR = False
def build(m):
    r = (0, 0, 1, 1)
    dome(m, 0, -.11, [(.205, .150, -.34), (.218, .160, -.16), (.228, .164, .02), (.222, .158, .14), (.175, .130, .22), (.085, .080, .27)], 'soft_cleaner_vest', r, 24)
    # broom held upright at his side, brush on the floor
    rod(m, (.31, -.12, -1.02), (.285, -.10, .42), .014, 'wood', 9)
    m.box(.20, .42, -.16, -.08, -1.10, -1.01, 'wood', scale=.25)                    # block
    for i in range(17):                                                              # bristles, splayed a little
        x = .205 + i * .013; rod(m, (x, -.12, -1.09), (x + (i - 8) * .003, -.12 + ((i % 3) - 1) * .012, -1.205), .0045, 'soft_cleaner_bristle', 5, rr=(0, 0, 1, 1))
    m.box(-.17, -.05, -.26, -.22, -.05, .08, 'car_dark', scale=.12)                  # radio
def kit(m):
    ball(m, (.55, .18, .20), (.31, .27, .23), 'shiny_cleaner_bag', (0, 0, 1, 1), 16, 10, wobble=.13, seed=12, flat=.75)
    ball(m, (.55, .18, .45), (.07, .06, .08), 'shiny_cleaner_bag', (0, 0, 1, 1), 10, 6, wobble=.25, seed=4)   # tied neck
    # long-handled dustpan leaning on the bag
    slab(m, (-.52, -.28, .012), (.30, 0, 0), (0, .24, .035), (0, 0, -.010), 'car_dark')
    m.box(-.52, -.22, -.06, -.03, .03, .09, 'car_dark', scale=.2)
    rod(m, (-.37, -.05, .07), (-.28, .16, .82), .010, 'brushed', 8)
    rod(m, (-.34, .16, .82), (-.22, .16, .82), .012, 'car_dark', 8)
    lathe(m, (-.62, .22, 0)[:2][0], .22, [(.13, 0), (.145, .03), (.155, .30), (.16, .33)], 'flat_cleaner_bucket', (0, 0, 1, 1), 20)
    disc(m, (-.62, .22, .30), .145, 'shiny_cleaner_bag', (0, 0, 1, 1), 20)
    return None
PIECES = {'cleaner_kit': kit}
def paint():
    a = np.full((256, 512, 3), (.88, .38, .06), 'f4')
    a *= (.90 + .14 * noise(256, 512, [(14, 1), (4, .5)], 7))[..., None]
    for y in (58, 168): a[y:y+26] = (.72, .74, .76); a[y+7:y+19] = (.88, .89, .90)    # reflective stripes
    a[:, 372:382] *= .55                                                            # zip at the front
    a[220:] *= np.linspace(1, .78, 36)[:, None, None]
    r = np.random.default_rng(8)
    for _ in range(80): i, j = r.integers(0, 500), r.integers(0, 250); a[j:j+3, i:i+8] *= r.uniform(.7, .92)
    bag = np.full((128, 128, 3), (.045, .045, .055), 'f4') * (.7 + .7 * noise(128, 128, [(9, 1), (3, .6)], 9))[..., None]
    bucket = np.full((128, 128, 3), (.55, .13, .10), 'f4') * (.88 + .18 * noise(128, 128, [(18, 1)], 2))[..., None]
    return {'soft_cleaner_vest': a, 'shiny_cleaner_bag': bag, 'flat_cleaner_bucket': bucket, 'soft_cleaner_bristle': np.full((128, 128, 3), (.52, .40, .20), 'f4')}
