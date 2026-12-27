# Wrapped gifts in late December: a box with a ribbon carried flat, and the long tube that is always a poster or a bottle.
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
def gift(q):
    def build(m):
        r = ((q % 2) / 2, (q // 2) / 2, (q % 2) / 2 + .5, (q // 2) / 2 + .5)
        if q == 3:
            k = len(m.p); lathe(m, 0, 0, [(.045, -.42), (.048, -.40), (.048, .30), (.045, .33)], 'flat_gift_wrap', r, 16)
            disc(m, (0, 0, .33), .045, 'flat_gift_wrap', r, 16); tilt(m, k, 0, 0, -.30); return
        m.box(-.16, .16, -.12, .12, -.02, .14, 'flat_gift_wrap', r=r)
        m.box(-.165, .165, -.022, .022, -.025, .145, 'flat_gift_ribbon', r=(q / 4, 0, q / 4 + .25, 1))
        m.box(-.022, .022, -.125, .125, -.025, .145, 'flat_gift_ribbon', r=(q / 4, 0, q / 4 + .25, 1))
        for s in (-1, 1): ball(m, (s * .045, 0, .165), (.055, .030, .022), 'flat_gift_ribbon', (q / 4, 0, q / 4 + .25, 1), 10, 7, wobble=.12, seed=q + s + 3)
    return build
def build(m): gift(0)(m)
PIECES = {'gift_green': gift(1), 'gift_gold': gift(2), 'gift_tube': gift(3)}
def paint():
    pic = Image.new('RGB', (512, 512), (200, 200, 200)); d = ImageDraw.Draw(pic)
    for q, (c, pat) in enumerate((((150, 30, 36), (232, 200, 140)), ((24, 74, 54), (220, 226, 210)), ((196, 164, 104), (140, 40, 36)), ((36, 46, 92), (220, 220, 230)))):
        x, y = (q % 2) * 256, (q // 2) * 256; d.rectangle((x, y, x + 256, y + 256), fill=c)
        for i in range(9):
            for j in range(9):
                cx, cy = x + 16 + i * 29 + (14 if j % 2 else 0), y + 16 + j * 29
                d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=pat) if q % 2 else d.polygon([(cx, cy - 7), (cx + 6, cy + 5), (cx - 6, cy + 5)], fill=pat)
    rib = np.zeros((128, 256, 3), 'f4')
    for i, c in enumerate(((.85, .72, .38), (.80, .16, .14), (.16, .34, .26), (.85, .85, .86))): rib[:, i * 64:(i + 1) * 64] = c
    return {'flat_gift_wrap': pic, 'flat_gift_ribbon': rib}
