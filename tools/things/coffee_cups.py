# A coffee in the hand, lid on and sleeve round it, the size of a real twelve ounce one. The origin is the hand, so the cup sits in the grip rather than hanging from it.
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
def cup(q):
    def build(m):
        x = (q % 2) / 2; y = (q // 2) / 2; r = (x, y, x + .5, y + .5)
        lathe(m, 0, 0, [(.027, -.056), (.0285, -.052), (.0375, .040), (.039, .046)], 'flat_coffee_cup', r, 20)
        lathe(m, 0, 0, [(.0325, -.028), (.0385, .020)], 'soft_coffee_sleeve', (0, 0, 1, 1), 20)      # cardboard sleeve
        lathe(m, 0, 0, [(.0415, .043), (.0425, .052), (.037, .057), (.036, .062)], 'flat_coffee_lid', (0, 0, 1, 1), 20)
        disc(m, (0, 0, .062), .036, 'flat_coffee_lid', (0, 0, 1, 1), 20)
        m.box(-.012, .012, -.031, -.016, .062, .068, 'flat_coffee_lid', r=(0, 0, .3, .3))           # the drinking lip
    return build
def build(m): cup(0)(m)
PIECES = {'coffee_cup_navy': cup(1), 'coffee_cup_kraft': cup(2)}
def paint():
    a = np.zeros((256, 256, 3), 'f4')
    for q, (c, band) in enumerate((((.90, .89, .86), (.16, .30, .24)), ((.10, .16, .30), (.86, .86, .84)), ((.62, .47, .32), (.30, .20, .13)), ((.9, .9, .9), (.9, .9, .9)))):
        x, y = (q % 2) * 128, (q // 2) * 128; a[y:y+128, x:x+128] = c
        a[y:y+128, x:x+128] *= (.94 + .09 * noise(128, 128, [(20, 1), (4, .4)], q + 2))[..., None]
        a[y+16:y+24, x:x+128] = band
        a[y+108:y+128, x:x+128] *= np.linspace(1, .82, 20)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for q, word in enumerate(('CORNER', 'DELI', 'ROAST')):
        x, y = (q % 2) * 128, (q // 2) * 128
        d.ellipse((x + 42, y + 34, x + 86, y + 78), outline=(70, 72, 76) if q != 1 else (230, 230, 228), width=3)
        d.text((x + 64 - d.textlength(word, font=font(13)) / 2, y + 50), word, font=font(13), fill=(70, 72, 76) if q != 1 else (230, 230, 228))
    sleeve = np.full((128, 128, 3), (.55, .41, .28), 'f4')
    for i in range(128): sleeve[:, i] *= .86 + .14 * abs(np.sin(i * 1.9))
    sleeve *= (.92 + .12 * noise(128, 128, [(14, 1)], 5))[..., None]
    return {'flat_coffee_cup': pic, 'soft_coffee_sleeve': sleeve, 'flat_coffee_lid': np.full((128, 128, 3), (.88, .88, .87), 'f4') * (.95 + .07 * noise(128, 128, [(16, 1)], 3))[..., None]}
