# A chair, a cape, a rack of braiding hair, and a sign.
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
    slab(m, (-.24, -.20, .48), (.48, 0, 0), (0, .42, 0), (0, 0, -.05), 'soft_braider_chair', r=(0, 0, 1, 1))
    slab(m, (-.24, .20, .50), (.48, 0, 0), (0, .06, .52), (0, .04, 0), 'soft_braider_chair', r=(0, 0, 1, 1))
    for sx in (-1, 1):
        for sd in (-1, 1): rod(m, (sx * .20, sd * .18, .48), (sx * .23, sd * .20, 0), .012, 'brushed', 8)
    dome(m, 0, .02, [(.34, .30, .42), (.28, .25, .72), (.20, .18, 1.02), (.10, .09, 1.18)], 'soft_braider_cape', (0, 0, 1, 1), 20)
    # rack of hair in colours
    for s in (-1, 1): rod(m, (.75 + s * .42, .25, 0), (.75 + s * .42, .25, 1.55), .012, 'brushed', 8)
    rod(m, (.33, .25, 1.52), (1.17, .25, 1.52), .012, 'brushed', 8)
    for i in range(9):
        x = .40 + i * .09
        ribbon(m, [(x, .25, 1.52), (x + .02, .20, 1.10), (x - .01, .23, .68)], .065, 'soft_braiding_hair', ((i % 5) / 5, 0, (i % 5 + 1) / 5, 1))
        m.box(x - .035, x + .035, .21, .29, 1.46, 1.56, 'soft_braider_cape', scale=.1)
    soft(m, -.85, -.45, .05, .35, .02, .42, 'soft_artist_case2', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .02, .004)
    slab(m, (-.85, -.30, 0), (.58, 0, 0), (0, .04, .42), (0, .014, 0), 'flat_braider_sign', r=(0, 0, 1, 1))
    lathe(m, -.38, -.28, [(.04, .42), (.05, .54)], 'flat_braider_sign', (.8, .8, 1, 1), 12)
def paint():
    sign = Image.new('RGB', (256, 128), (30, 22, 45)); d = ImageDraw.Draw(sign)
    d.text((22, 16), 'BRAIDS', font=font(52), fill=(245, 215, 150)); d.text((22, 78), 'WALK-INS', font=font(34), fill=(230, 130, 180))
    hair = np.zeros((256, 512, 3), 'f4')
    for i, c in enumerate(((.08, .06, .05), (.25, .12, .07), (.55, .35, .16), (.60, .12, .28), (.10, .20, .55))): hair[:, i * 102:(i + 1) * 102 + 10] = c
    hair *= (.75 + .4 * np.abs(np.sin(np.arange(512)[None, :] * 2.2)))[..., None]
    cape = np.full((128, 128, 3), (.12, .10, .24), 'f4') * (.88 + .18 * noise(128, 128, [(10, 1)], 3))[..., None]
    return {'flat_braider_sign': sign, 'soft_braiding_hair': hair, 'soft_braider_cape': cape,
            'soft_braider_chair': np.full((128, 128, 3), (.14, .12, .14), 'f4'), 'soft_artist_case2': np.full((128, 128, 3), (.35, .18, .35), 'f4')}
