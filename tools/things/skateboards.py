# A skateboard carried by the trucks, grip tape out and the graphic scratched half off.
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
    # deck with the kick at both ends, hanging down from the hand
    rows = []
    for i in range(13):
        t = i / 12; h = .06 - .82 * t; bend = .05 * (max(0, abs(t - .5) * 2 - .78) / .22) ** 2
        w = .105 * (1 - .35 * (max(0, abs(t - .5) * 2 - .85) / .15) ** 2)
        rows.append([(-bend, -w, h), (-bend, w, h)])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        m.poly([a[0], a[1], b[1], b[0]], 'flat_skate_deck', [(0, i / 12), (1, i / 12), (1, (i + 1) / 12), (0, (i + 1) / 12)])
        m.poly([(x + .010, d, h) for x, d, h in [a[1], a[0], b[0], b[1]]], 'soft_skate_grip', [(0, 0), (1, 0), (1, 1), (0, 1)])
        for j in range(2): m.poly([a[j], b[j], (b[j][0] + .010, b[j][1], b[j][2]), (a[j][0] + .010, a[j][1], a[j][2])], 'wood', [(0, 0), (1, 0), (1, .1), (0, .1)])
    for h in (-.10, -.60):                                                                 # trucks and wheels
        m.box(-.035, 0, -.045, .045, h - .035, h + .035, 'brushed', scale=.15)
        rod(m, (-.045, -.11, h), (-.045, .11, h), .006, 'brushed', 8)
        for s in (-1, 1):
            k = len(m.p); lathe(m, -.045, s * .105, [(.027, -.012), (.029, 0), (.027, .012)], 'flat_skate_wheel', (0, 0, 1, 1), 14)
            for i in range(k, len(m.p)):   # turn the wheel so it rolls along the deck
                pts, mat, uv, ns = m.p[i]; m.p[i] = ([V3((p[0], s * .105 + p[2], h + (p[1] - s * .105))) for p in pts], mat, uv, None)
def paint():
    pic = Image.new('RGB', (256, 512), (36, 62, 88)); d = ImageDraw.Draw(pic)
    for i in range(7): d.rectangle((0, i * 76, 256, i * 76 + 34), fill=(200, 70, 40) if i % 2 else (232, 196, 90))
    d.ellipse((48, 176, 208, 336), fill=(240, 238, 230)); d.text((74, 232), 'UNION', font=font(38), fill=(30, 40, 70))
    import random; rng = random.Random(8)
    for _ in range(240):   # scratches through to the wood
        x, y = rng.uniform(0, 256), rng.uniform(0, 512); d.line((x, y, x + rng.uniform(-50, 50), y + rng.uniform(-14, 14)), fill=(196, 168, 128), width=2)
    grip = np.full((128, 128, 3), (.06, .06, .07), 'f4') * (.75 + .5 * noise(128, 128, [(3, 1)], 4))[..., None]
    return {'flat_skate_deck': pic, 'soft_skate_grip': grip, 'flat_skate_wheel': np.full((128, 128, 3), (.86, .84, .78), 'f4')}
