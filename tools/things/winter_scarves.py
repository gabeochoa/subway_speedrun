# A scarf wound round the neck with one end down the chest. The origin is the middle of the head.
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
def scarf(q):
    def build(m):
        r = ((q % 2) / 2, (q // 2) / 2, (q % 2) / 2 + .5, (q // 2) / 2 + .5)
        dome(m, 0, .01, [(.105, .115, -.14), (.125, .135, -.09), (.128, .138, -.03), (.112, .122, .015), (.085, .095, .035)], 'soft_scarf', r, 22)
        slab(m, (.02, -.12, -.05), (.105, 0, 0), (.01, -.025, -.18), (0, -.018, 0), 'soft_scarf', r=r)
        slab(m, (.03, -.145, -.23), (.10, 0, 0), (.005, .008, -.17), (0, -.016, 0), 'soft_scarf', r=r)  # end down the chest, following it
        for i in range(7): rod(m, (.035 + i * .015, -.14, -.40), (.035 + i * .015, -.14, -.455), .0035, 'soft_scarf', 5, rr=r)   # fringe
    return build
def build(m): scarf(0)(m)
PIECES = {'scarf_mustard': scarf(1), 'scarf_plaid': scarf(2), 'scarf_grey': scarf(3)}
def paint():
    a = np.zeros((512, 512, 3), 'f4')
    for q, c in enumerate(((.52, .10, .13), (.78, .56, .14), (.20, .24, .34), (.42, .43, .46))):
        x, y = (q % 2) * 256, (q // 2) * 256; a[y:y+256, x:x+256] = c
        for i in range(256): a[y:y+256, x+i] *= .90 + .10 * abs(np.sin(i * 1.4))
        if q in (0, 2):
            for i in range(5): a[y:y+256, x + i * 56:x + i * 56 + 18] = (.16, .20, .28) if q == 0 else (.55, .14, .14)
            for j in range(5): a[y + j * 56:y + j * 56 + 12, x:x+256] *= .72
        a[y:y+256, x:x+256] *= (.90 + .16 * noise(256, 256, [(12, 1), (3, .7)], q + 4))[..., None]
    return {'soft_scarf': a}
