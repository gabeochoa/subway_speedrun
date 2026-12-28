# A transit police uniform worn over a dark suit body: vest, duty belt, radio, and a peaked cap. No agency marks anywhere.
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
    r = (0, 0, .5, 1); plain = (.55, 0, .75, .4)
    # shirt and vest as one shell, from the belt to the shoulders, tapering the way a torso does
    dome(m, 0, -.115, [(.205, .148, -.36), (.215, .156, -.20), (.225, .160, -.02), (.230, .158, .10), (.215, .148, .18), (.155, .115, .235), (.075, .070, .265)], 'soft_police', r, 24)
    dome(m, 0, -.115, [(.205, .150, -.405), (.208, .152, -.345)], 'soft_police', (.8, 0, 1, .25), 24)    # duty belt
    for x, d, w in ((-.16, -.225, .055), (.17, -.20, .045), (.05, -.265, .07), (-.05, -.268, .035)):       # pouches, cuffs, buckle
        m.box(x - w/2, x + w/2, d - .022, d + .022, -.42, -.32, 'car_dark', scale=.15)
    m.box(-.205, -.145, -.20, -.13, -.30, -.12, 'car_dark', scale=.15)                                     # holstered shape at the hip, plain
    m.box(.10, .165, -.27, -.225, .055, .155, 'car_dark', scale=.12)                                       # radio on the chest
    rod(m, (.145, -.25, .155), (.155, -.235, .26), .004, 'car_dark', 6)
    ball(m, (-.09, -.262, .09), (.022, .008, .028), 'brushed', (0, 0, 1, 1), 10, 7)                        # badge, blank
    # peaked cap: band, crown that rises at the front, shiny peak
    dome(m, 0, -.125, [(.112, .121, .405), (.114, .123, .445), (.120, .128, .50), (.105, .112, .555), (.060, .066, .585), (.004, .004, .592)], 'soft_police', (.55, .45, .8, 1), 22)
    rows = []
    for i in range(5):
        t = i / 4; row = []
        for j in range(9):
            u = j / 8 * 2 - 1; row.append((u * (.088 - .014 * t), -.225 - .070 * t + .020 * u * u * t, .428 - .020 * u * u - .030 * t * t))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            m.poly([a[j], a[j+1], b[j+1], b[j]], 'shiny_police', [(0, 1), (.2, 1), (.2, 0), (0, 0)])
            m.poly([(x, d, h - .004) for x, d, h in [a[j], a[j+1], b[j+1], b[j]][::-1]], 'shiny_police', [(0, 0)] * 4)
    ball(m, (0, -.245, .470), (.020, .008, .024), 'brushed', (0, 0, 1, 1), 10, 7)
def paint():
    a = np.zeros((256, 512, 3), 'f4'); a[:] = (.07, .09, .16)
    a *= (.92 + .13 * noise(256, 512, [(10, 1), (3, .5)], 4))[..., None]
    # front is around u .75 in the wrap: a darker vest panel with a zip and pockets there, plain shirt at the sides
    a[30:225, 150:235] *= .62
    a[30:225, 190:195] *= .45
    for y in (70, 120, 170): a[y:y+34, 158:184] *= .82; a[y:y+34, 202:228] *= .82; a[y:y+4, 158:228] *= 1.25
    a[0:64, 410:512] = (.04, .04, .05)          # belt leather
    a[115:256, 282:410] = (.06, .08, .15)       # cap
    a[215:256, 282:410] *= .65                  # cap band
    return {'soft_police': a, 'shiny_police': np.full((128, 128, 3), (.035, .035, .045), 'f4')}
