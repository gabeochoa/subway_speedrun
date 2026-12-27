# A folded umbrella, still wet, hanging from a hand by its crook handle. It drips where it swings.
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
def umbrella(q):
    def build(m):
        r = ((q % 2) / 2, (q // 2) / 2, (q % 2) / 2 + .5, (q // 2) / 2 + .5)
        # folded canopy: slim, ribbed, banded shut, ferrule at the bottom
        lathe(m, .012, 0, [(.005, -.72), (.014, -.68), (.028, -.60), (.046, -.42), (.050, -.26), (.038, -.16), (.014, -.10)], 'shiny_umbrella', r, 18)
        lathe(m, .012, 0, [(.052, -.34), (.053, -.30)], 'car_dark', (0, 0, 1, 1), 18)          # tie band
        rod(m, (.012, 0, -.70), (.012, 0, -.76), .004, 'brushed', 8)                            # ferrule
        rod(m, (.012, 0, -.12), (.012, 0, .015), .006, 'car_dark', 8)                           # shaft up to the hand
        pts = [(.012 + .055 * math.sin(a), 0, .015 + .055 * (1 - math.cos(a))) for a in np.linspace(0, 2.6, 9)]   # crook
        for p, q2 in zip(pts, pts[1:]): rod(m, p, q2, .009, 'wood', 8)
    return build
def build(m): umbrella(0)(m)
PIECES = {'umbrella_navy': umbrella(1), 'umbrella_red': umbrella(2), 'umbrella_clear': umbrella(3)}
def paint():
    a = np.zeros((256, 256, 3), 'f4')
    for q, c in enumerate(((.05, .05, .07), (.07, .10, .24), (.42, .08, .10), (.55, .60, .64))):
        x, y = (q % 2) * 128, (q // 2) * 128; a[y:y+128, x:x+128] = c
        for i in range(128): a[y:y+128, x+i] *= .72 + .28 * abs(np.sin(i * .39))                 # folds
        a[y:y+128, x:x+128] *= (.88 + .20 * noise(128, 128, [(9, 1), (3, .6)], q + 3))[..., None]
        r = np.random.default_rng(q + 9)
        for _ in range(120): i, j = r.integers(0, 126), r.integers(0, 126); a[y+j, x+i] += .25   # wet beads
    return {'shiny_umbrella': a}
