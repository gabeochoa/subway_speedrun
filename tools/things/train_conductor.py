# A conductor's uniform: navy vest, radio, and a cap with a plain badge.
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
    dome(m, 0, -.115, [(.205, .148, -.36), (.215, .156, -.20), (.225, .160, -.02), (.230, .158, .10), (.215, .148, .18), (.155, .115, .235), (.075, .070, .265)], 'soft_conductor', (0, 0, 1, 1), 24)
    m.box(.10, .165, -.27, -.225, .055, .155, 'car_dark', scale=.12)
    rod(m, (.145, -.25, .155), (.155, -.235, .26), .004, 'car_dark', 6)
    ball(m, (-.09, -.262, .09), (.020, .008, .026), 'brushed', (0, 0, 1, 1), 10, 7)
    dome(m, 0, -.125, [(.112, .121, .405), (.114, .123, .445), (.118, .126, .50), (.100, .108, .55), (.055, .062, .58), (.004, .004, .586)], 'soft_conductor', (.6, .5, 1, 1), 22)
    rows = []
    for i in range(5):
        t = i / 4; rows.append([(u * (.088 - .014 * t), -.225 - .068 * t + .020 * u * u * t, .428 - .020 * u * u - .028 * t * t) for u in [j / 8 * 2 - 1 for j in range(9)]])
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            m.poly([a[j], a[j+1], b[j+1], b[j]], 'car_dark', [(0, 1), (.2, 1), (.2, 0), (0, 0)])
            m.poly([(x, d, h - .004) for x, d, h in [a[j], a[j+1], b[j+1], b[j]][::-1]], 'car_dark', [(0, 0)] * 4)
def paint():
    a = np.full((256, 512, 3), (.08, .10, .18), 'f4') * (.92 + .13 * noise(256, 512, [(10, 1), (3, .5)], 4))[..., None]
    a[30:225, 150:235] *= .70; a[:, 190:195] *= .5
    return {'soft_conductor': a}
