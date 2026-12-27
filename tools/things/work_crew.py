# A work crew's vests and helmets, and the lamps, cones and toolbox at the end of the L platform.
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
def worker(m):
    dome(m, 0, -.11, [(.205, .150, -.34), (.218, .160, -.16), (.228, .164, .02), (.222, .158, .14), (.175, .130, .22), (.085, .080, .27)], 'soft_work_vest', (0, 0, 1, 1), 24)
    dome(m, 0, -.125, [(.128, .138, .395), (.122, .132, .425), (.108, .118, .50), (.075, .082, .55), (.030, .034, .575), (.004, .004, .580)], 'shiny_hard_hat', (0, 0, 1, 1), 22)  # helmet
    disc(m, (0, -.125, .398), .135, 'shiny_hard_hat', (0, 0, 1, 1), 22)
    m.box(-.018, .018, -.24, -.01, .545, .590, 'shiny_hard_hat', r=(0, 0, .3, .3))       # ridge
    m.box(.07, .14, -.27, -.23, -.02, .10, 'car_dark', scale=.12)                        # radio
def build(m): worker(m)
def kit(m):
    # tripod work lamp, on
    for a in (0, 2.1, 4.2): rod(m, (1.15, .35, .95), (1.15 + math.cos(a) * .42, .35 + math.sin(a) * .42, 0), .014, 'car_dark', 8)
    rod(m, (1.15, .35, .75), (1.15, .35, 1.55), .016, 'brushed', 9)
    k = len(m.p); m.box(.92, 1.38, .28, .38, 1.42, 1.72, 'ochre', scale=.4); m.front(.275, .96, 1.34, 1.46, 1.68, 'glow_work_lamp', (0, 0, 1, 1), -1); tilt(m, k, .33, 1.55, -.22)
    for x, d in ((-1.5, -.7), (-.8, -1.0), (.2, -1.1), (1.2, -.8), (1.8, -.2)):          # cones
        lathe(m, x, d, [(.16, .005), (.15, .025), (.085, .06), (.035, .46), (.028, .52)], 'flat_work_cone', (0, 0, 1, 1), 18)
        m.box(x - .18, x + .18, d - .18, d + .18, 0, .018, 'car_dark', scale=.3)
    m.box(-.75, -.25, .25, .52, 0, .24, 'flat_work_cone', r=(.6, 0, 1, .5))              # toolbox
    rod(m, (-.65, .38, .24), (-.50, .38, .34), .012, 'car_dark', 8); rod(m, (-.50, .38, .34), (-.35, .38, .24), .012, 'car_dark', 8)
    lathe(m, (-1.05, .38, 0)[:2][0], .38, [(.14, 0), (.155, .03), (.165, .32), (.17, .35)], 'flat_work_cone', (0, 0, 1, 1), 18)  # bucket
    # cable snaking from the lamp to the wall
    pts = [(1.15 - i * .16, .38 + .28 * math.sin(i * 1.4), .018) for i in range(9)]
    for p, q in zip(pts, pts[1:]): rod(m, p, q, .011, 'car_dark', 7)
    # an open floor hatch with its cover leaning beside it
    m.box(-.15, .55, -.15, .45, .004, .012, 'car_dark', scale=.5)
    k = len(m.p); m.box(.58, 1.15, .35, .40, 0, .62, 'iron', scale=.5); tilt(m, k, .38, 0, .5)
PIECES = {'work_crew_kit': kit}
def paint():
    a = np.full((256, 512, 3), (.78, .72, .10), 'f4')
    a *= (.90 + .14 * noise(256, 512, [(14, 1), (4, .5)], 7))[..., None]
    for y in (58, 168): a[y:y+26] = (.75, .77, .79); a[y+7:y+19] = (.90, .91, .92)
    for x in (120, 372): a[:, x:x+22] = (.80, .82, .84)                                  # over the shoulders
    a[220:] *= np.linspace(1, .76, 36)[:, None, None]
    cone = np.full((256, 256, 3), (.88, .36, .06), 'f4')
    cone *= (.88 + .16 * noise(256, 256, [(16, 1)], 3))[..., None]; cone[90:140] = (.88, .88, .86); cone[225:] *= .7
    return {'soft_work_vest': a, 'shiny_hard_hat': np.full((128, 128, 3), (.88, .86, .82), 'f4') * (.92 + .12 * noise(128, 128, [(18, 1)], 2))[..., None],
            'flat_work_cone': cone, 'glow_work_lamp': np.full((128, 128, 3), (1.0, .94, .82), 'f4')}
