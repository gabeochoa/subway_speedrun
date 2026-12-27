# A card table, a real position in progress, a chess clock, and a sign with the price.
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

def piece(m, x, d, c, kind):
    h = {'p': .055, 'r': .065, 'n': .07, 'b': .085, 'q': .10, 'k': .11}[kind]
    mat = 'soft_chess_light' if c else 'soft_chess_dark'
    lathe(m, x, d, [(.020, .745), (.021, .755), (.012, .765), (.010, .745 + h * .65), (.016, .745 + h * .78), (.008, .745 + h)], mat, (0, 0, 1, 1), 12)
    if kind == 'n': ball(m, (x, d - .008, .745 + h + .012), (.014, .025, .020), mat, (0, 0, 1, 1), 10, 8)
    if kind in 'qk': ball(m, (x, d, .745 + h + .010), (.012, .012, .012), mat, (0, 0, 1, 1), 10, 8)
def build(m):
    slab(m, (-.42, -.42, .72), (.84, 0, 0), (0, .84, 0), (0, 0, -.03), 'flat_chess_table', r=(0, 0, 1, 1))
    for sx in (-1, 1):
        for sd in (-1, 1): rod(m, (sx * .36, sd * .36, .70), (sx * .40, sd * .40, 0), .012, 'car_dark', 8)
    slab(m, (-.24, -.24, .745), (.48, 0, 0), (0, .48, 0), (0, 0, -.012), 'flat_chess_board', r=(0, 0, 1, 1))
    pos = [(0,0,0,'r'),(4,0,0,'k'),(7,0,0,'r'),(2,2,0,'n'),(5,2,0,'b'),(3,1,0,'q'),
           (0,7,1,'r'),(4,7,1,'k'),(7,7,1,'r'),(2,5,1,'n'),(5,5,1,'b'),(3,6,1,'q')]
    pawns = [(0,1,0),(1,1,0),(2,3,0),(4,3,0),(5,1,0),(6,1,0),(7,1,0),(0,6,1),(1,6,1),(3,4,1),(4,4,1),(5,6,1),(6,6,1)]
    for a,b,c,k in pos: piece(m, -.21 + a * .06, -.21 + b * .06, c, k)
    for a,b,c in pawns: piece(m, -.21 + a * .06, -.21 + b * .06, c, 'p')
    for i in range(6): piece(m, .32 + (i % 3) * .05, -.30 + (i // 3) * .08, i % 2, 'pnb'[i % 3])  # taken pieces
    soft(m, -.10, .10, -.52, -.44, .72, .82, 'flat_chess_clock', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .012, .002)
    # two folding chairs
    for sd in (-1, 1):
        slab(m, (-.20, sd * .62 - .18, .46), (.40, 0, 0), (0, .36, 0), (0, 0, -.025), 'flat_chess_table', r=(.6, .6, 1, 1))
        slab(m, (-.20, sd * .80, .48), (.40, 0, 0), (0, sd * .04, .42), (0, sd * .02, 0), 'flat_chess_table', r=(.6, .6, 1, 1))
        for sx in (-1, 1):
            for q in (-1, 1): rod(m, (sx * .17, sd * .62 + q * .15, .46), (sx * .19, sd * .62 + q * .17, 0), .009, 'brushed', 7)
    slab(m, (.48, -.10, 0), (.52, 0, 0), (0, .04, .38), (0, .014, 0), 'flat_chess_sign', r=(0, 0, 1, 1))
    lathe(m, -.34, .34, [(.035, .73), (.045, .84)], 'flat_chess_clock', (.8, .8, 1, 1), 14)
    slab(m, (.26, .28, .73), (.16, .01, 0), (0, .07, .006), (0, 0, .006), 'soft_chess_bill', r=(0, 0, 1, 1))
def paint():
    b = Image.new('RGB', (256, 256), (235, 228, 210)); d = ImageDraw.Draw(b)
    for i in range(8):
        for j in range(8):
            if (i + j) % 2: d.rectangle((i * 32, j * 32, i * 32 + 32, j * 32 + 32), fill=(45, 70, 55))
    sign = Image.new('RGB', (256, 128), (242, 238, 226)); e = ImageDraw.Draw(sign)
    e.text((26, 16), 'CHESS  $5', font=font(44), fill=(25, 25, 35)); e.text((38, 72), 'BLITZ  5 MIN', font=font(28), fill=(170, 35, 35))
    clock = Image.new('RGB', (256, 128), (225, 218, 200)); f = ImageDraw.Draw(clock)
    for cx in (64, 192):
        f.ellipse((cx - 46, 14, cx + 46, 106), fill=(250, 248, 240), outline=(40, 40, 45), width=5)
        f.line((cx, 60, cx + 28, 34), fill=(30, 30, 35), width=5); f.line((cx, 60, cx - 12, 24), fill=(180, 40, 40), width=4)
    return {'flat_chess_board': b, 'flat_chess_sign': sign, 'flat_chess_clock': clock,
            'flat_chess_table': np.full((128, 128, 3), (.22, .24, .28), 'f4'), 'soft_chess_light': np.full((128, 128, 3), (.88, .84, .74), 'f4'),
            'soft_chess_dark': np.full((128, 128, 3), (.10, .10, .12), 'f4'), 'soft_chess_bill': np.full((128, 128, 3), (.58, .66, .54), 'f4')}
