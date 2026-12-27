# Big stiff department-store bags for December, with rope handles and tissue paper showing at the top. The shops are made up.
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
def bag(q):
    def build(m):
        x, y = (q % 2) / 2, (q // 2) / 2; front = (x, y, x + .42, y + .5); side = (x + .43, y, x + .5, y + .5)
        soft(m, -.085, .085, -.205, .205, -.64, -.20, 'flat_shopping_bag', side, side, front, .012, .004)
        m.box(-.075, .075, -.19, .19, -.205, -.185, 'soft_shopping_tissue', r=(0, 0, 1, 1))
        for i in range(5): ball(m, (0, -.14 + i * .07, -.175), (.055, .045, .035), 'soft_shopping_tissue', (0, 0, 1, 1), 9, 6, wobble=.3, seed=q * 9 + i)
        for s in (-1, 1):
            for d in (-.11, .11): rod(m, (s * .088, d, -.21), (s * .030, d * .55, -.06), .006, 'car_dark', 7)
            rod(m, (s * .030, -.06, -.06), (s * .012, 0, -.005), .006, 'car_dark', 7); rod(m, (s * .030, .06, -.06), (s * .012, 0, -.005), .006, 'car_dark', 7)
    return build
def build(m): bag(0)(m)
PIECES = {'shopping_bag_green': bag(1), 'shopping_bag_cream': bag(2), 'shopping_bag_red': bag(3)}
def paint():
    pic = Image.new('RGB', (1024, 512), (240, 240, 238)); d = ImageDraw.Draw(pic)
    shops = [('HARGREAVES', (24, 28, 46), (220, 196, 140)), ('FENWICK', (18, 58, 44), (232, 228, 210)), ('M. LORNE', (232, 224, 206), (60, 52, 44)), ('CASTELLAN', (122, 24, 28), (240, 226, 200))]
    for q, (name, c, ink) in enumerate(shops):
        x, y = (q % 2) * 512, (q // 2) * 256; d.rectangle((x, y, x + 512, y + 256), fill=c)
        d.rectangle((x + 18, y + 16, x + 412, y + 240), outline=ink, width=3)
        d.text((x + 215 - d.textlength(name, font=font(42)) / 2, y + 92), name, font=font(42), fill=ink)
        d.text((x + 215 - d.textlength('NEW YORK', font=font(18)) / 2, y + 148), 'NEW YORK', font=font(18), fill=ink)
        d.rectangle((x, y + 232, x + 512, y + 256), fill=tuple(int(v * .78) for v in c))
        for i in range(9): d.line((x + 30 + i * 52, y, x + 18 + i * 52, y + 256), fill=tuple(int(v * .92) for v in c), width=5)   # creases
    tissue = np.full((128, 128, 3), (.92, .91, .88), 'f4') * (.82 + .25 * noise(128, 128, [(7, 1), (3, .7)], 4))[..., None]
    return {'flat_shopping_bag': pic, 'soft_shopping_tissue': tissue}
