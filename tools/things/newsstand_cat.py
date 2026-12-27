# The newsstand cat, asleep curled on the stack of papers on the counter. Every bodega cat sleeps in exactly this shape.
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

def build(m):
    r = (0, 0, 1, 1)
    ball(m, (0, .02, .085), (.20, .17, .095), 'soft_cat', r, 20, 11, wobble=.04, seed=6, flat=.72)          # curled body
    ball(m, (-.13, -.10, .075), (.085, .080, .070), 'soft_cat', r, 16, 10, wobble=.02, seed=3, flat=.65)    # head tucked in
    for s in (-1, 1):                                                                                        # ears
        c = (-.13 + s * .055, -.085, .135)
        m.poly([(c[0] - .028, c[1], c[2] - .01), (c[0] + .028, c[1], c[2] - .01), (c[0] + s * .006, c[1] + .012, c[2] + .055)], 'soft_cat', [(.2, .8), (.4, .8), (.3, .2)])
        m.poly([(c[0] + .028, c[1], c[2] - .01), (c[0] - .028, c[1], c[2] - .01), (c[0] + s * .006, c[1] + .012, c[2] + .055)], 'soft_cat', [(.2, .8), (.4, .8), (.3, .2)])
    pts = [(.18 * math.cos(a), .02 + .155 * math.sin(a), .035) for a in np.linspace(-.4, 2.6, 12)]          # tail wrapped round
    for p, q in zip(pts, pts[1:]): rod(m, p, q, .024, 'soft_cat', 9, rr=(0, .75, 1, 1), r2=.022)
    ball(m, (-.05, -.165, .028), (.042, .028, .018), 'soft_cat_white', r, 12, 7, flat=.6)                    # white paws out front
    ball(m, (.045, -.155, .028), (.042, .028, .018), 'soft_cat_white', r, 12, 7, flat=.6)
    ball(m, (-.13, -.165, .060), (.036, .024, .030), 'soft_cat_white', r, 12, 8, flat=.6)                    # muzzle
def paint():
    a = np.full((256, 256, 3), (.42, .38, .34), 'f4')
    a *= (.90 + .16 * noise(256, 256, [(12, 1), (3, .6)], 6))[..., None]
    for i in range(256): a[:, i] *= .78 + .22 * abs(np.sin(i * .22 + 2 * np.sin(i * .05)))                   # tabby stripes
    for i in range(0, 256, 3): a[:, i] *= .96                                                                  # fur
    a[190:] *= .82
    return {'soft_cat': a, 'soft_cat_white': np.full((128, 128, 3), (.82, .80, .76), 'f4') * (.92 + .12 * noise(128, 128, [(8, 1)], 3))[..., None]}
