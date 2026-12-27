# Paper hats and 2027 glasses, four days early. The origin is the middle of the head.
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
def glasses(m):
    slab(m, (-.13, -.145, -.015), (.26, 0, 0), (0, 0, .075), (0, -.008, 0), 'flat_new_year_glasses', r=(0, 0, 1, 1))
    for s in (-1, 1): rod(m, (s * .13, -.14, .035), (s * .115, .02, .035), .005, 'flat_new_year_gold', 6)
def cone(m, mat):
    f = len(m.p); dome(m, 0, 0, [(.105, .105, .07), (.082, .082, .16), (.045, .045, .27), (.008, .008, .37)], mat, (0, 0, 1, 1), 18); tilt(m, f, 0, .07, .10)
    ball(m, (0, -.03, .39), (.032, .032, .032), 'flat_new_year_gold', (0, 0, 1, 1), 10, 8)
def build(m): cone(m, 'shiny_party_hat_gold'); glasses(m)
def silver(m): cone(m, 'shiny_party_hat_silver')
def tiara(m):
    slab(m, (-.11, -.10, .08), (.22, .02, 0), (0, -.02, .09), (0, -.008, 0), 'flat_new_year_tiara', r=(0, 0, 1, 1)); glasses(m)
PIECES = {'new_year_silver': silver, 'new_year_tiara': tiara}
def paint():
    pic = Image.new('RGB', (256, 128), (0, 0, 0)); d = ImageDraw.Draw(pic)
    d.text((8, 18), '2027', font=font(92), fill=(235, 190, 60), stroke_width=3, stroke_fill=(120, 90, 20))
    t = Image.new('RGB', (256, 128), (30, 30, 40)); e = ImageDraw.Draw(t)
    for i in range(9): e.polygon((i * 30, 128, i * 30 + 15, 18 + (i % 2) * 28, i * 30 + 30, 128), fill=(225, 225, 235))
    e.text((62, 78), 'HAPPY NEW YEAR', font=font(19), fill=(40, 40, 90))
    def foil(c, seed):
        a = np.full((256, 256, 3), c, 'f4'); a[:, ::28] *= 1.35; a[::36] *= .7
        return a * (.82 + .3 * noise(256, 256, [(8, 1), (2, .7)], seed))[..., None]
    return {'flat_new_year_glasses': pic, 'flat_new_year_tiara': t, 'flat_new_year_gold': np.full((128, 128, 3), (.85, .68, .22), 'f4'),
            'shiny_party_hat_gold': foil((.78, .58, .16), 3), 'shiny_party_hat_silver': foil((.68, .70, .76), 5)}
