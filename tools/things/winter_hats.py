# Knit hats measured off these heads: hair is about 20 cm across and 24 front to back, the top is 21 to 24 cm above the
# head point, eyes near 11. So the cuff rides above the brows in front, drops over the ears at the sides, and the crown
# slouches a little at the back instead of standing up like a helmet. The folded cuff has an underside.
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
def ring(m, rings, mat, r, n=36):
    # rings: (radius x, radius d, centre d, height or function of angle, wrinkle)
    secs = []
    for rx, rd, cd, h, w in rings:
        rx, rd = rx * .90, rd * .92   # about 1 cm out from the skull, measured: hair 9 to 11 cm half width, hat 10
        h = (lambda f: lambda a: .085 + (f(a) - .085) * .80)(h) if callable(h) else .085 + (h - .085) * .80
        sec = []
        for j in range(n + 1):
            a = 2 * math.pi * j / n
            fold = 1 + w * (math.sin(a * 9 + 1.3) * .6 + math.sin(a * 17) * .4)
            sec.append((math.cos(a) * rx * fold, cd + math.sin(a) * rd * fold, h(a) if callable(h) else h))
        secs.append(sec)
    secs = [[secs[i][j] for i in range(len(secs))] for j in range(n + 1)]
    loft(m, secs, [(mat, (r[0], r[3] + (r[1] - r[3]) * (k + 1) / (len(rings) - 1), r[2], r[3] + (r[1] - r[3]) * k / (len(rings) - 1)), None) for k in range(len(rings) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
def edge(front, side, back):
    # angle: -pi/2 is the face (-d), pi/2 the back of the head
    return lambda a: side + (front - side) * max(0., -math.sin(a)) ** 1.5 + (back - side) * max(0., math.sin(a)) ** 1.5
def hat(q, kind='cuff'):
    def build(m):
        x, y = (q % 3) / 3, (q // 3) / 2; r = (x, y, x + 1/3, y + .5)
        lo = edge(.152, .078, .068)
        if kind == 'slouch':
            ring(m, [(.098, .118, -.022, lambda a: lo(a) + .018, .012), (.106, .126, -.022, lo, .014), (.108, .128, -.020, lambda a: lo(a) + .035, .016),
                     (.102, .122, -.012, .180, .020), (.092, .112, .006, .205, .032), (.068, .086, .028, .222, .048), (.046, .062, .048, .226, .06), (.018, .028, .064, .228, .05), (.003, .003, .071, .222, 0)], 'soft_winter_hat', r)
        else:
            # underside of the fold, the cuff standing proud, then a crown that gathers at the top
            ring(m, [(.096, .116, -.022, lambda a: lo(a) + .030, .010), (.107, .127, -.022, lo, .012), (.110, .130, -.022, lambda a: lo(a) + .052, .014),
                     (.103, .123, -.020, lambda a: lo(a) + .066, .016)], 'soft_winter_hat', r)
            ring(m, [(.103, .123, -.020, lambda a: lo(a) + .060, .016), (.100, .120, -.016, .182, .020), (.090, .108, -.008, .210, .034),
                     (.070, .086, -.002, .230, .058), (.040, .052, .004, .242, .09), (.012, .016, .008, .248, .06), (.003, .003, .010, .250, 0)], 'soft_winter_hat', r)
            if kind == 'pom':
                ball(m, (0, .012, .238), (.032, .032, .030), 'soft_winter_hat', r, 18, 12, wobble=.22, seed=q + 3)
    return build
def build(m): hat(0)(m)
PIECES = {'winter_hat_grey': hat(1, 'slouch'), 'winter_hat_red': hat(2, 'pom'), 'winter_hat_cream': hat(3, 'pom'),
          'winter_hat_black': hat(4), 'winter_hat_olive': hat(5, 'slouch')}
def paint():
    a = np.zeros((1024, 1024, 3), 'f4')
    cols = [((.13, .16, .27), None), ((.32, .33, .35), (.55, .14, .12)), ((.42, .10, .12), None), ((.74, .70, .62), (.22, .30, .42)), ((.13, .13, .14), None), ((.24, .28, .18), None)]
    for q, (c, stripe) in enumerate(cols):
        x, y = (q % 3) * 341, (q // 3) * 512; w = 341 if q % 3 < 2 else 342
        a[y:y+512, x:x+w] = c
        for i in range(w): a[y:y+512, x+i] *= .42 + .58 * abs(np.sin(i * 1.55))                 # knit ribs, about 40 round a head
        for j in range(512): a[y+j, x:x+w] *= .82 + .18 * np.sin(j * 2.4)                       # rows of stitches
        a[y:y+512, x:x+w] *= (.90 + .16 * noise(512, w, [(24, 1), (4, .6), (1, .4)], q + 8))[..., None]
        a[y+400:y+416, x:x+w] *= .68                                                            # shadow under the fold
        if stripe: a[y+330:y+368, x:x+w] = np.array(stripe) * (.78 + .22 * np.abs(np.sin(np.arange(w) * 1.05)))[None, :, None]
    return {'soft_winter_hat': a}
