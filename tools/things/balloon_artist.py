# A pole of finished balloon animals, a pump, and a sign.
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

def dog(m, x, d, h, mat):
    rod(m, (x - .13, d, h), (x + .10, d, h), .035, mat, 10)
    rod(m, (x + .10, d, h), (x + .16, d, h + .08), .030, mat, 10)
    rod(m, (x + .16, d, h + .08), (x + .26, d, h + .08), .026, mat, 10)
    for s in (-1, 1):
        rod(m, (x + .13, d + s * .02, h + .10), (x + .11, d + s * .06, h + .18), .018, mat, 8)
        rod(m, (x - .10, d + s * .03, h), (x - .10, d + s * .05, h - .12), .020, mat, 8)
        rod(m, (x + .07, d + s * .03, h), (x + .07, d + s * .05, h - .12), .020, mat, 8)
    rod(m, (x - .13, d, h), (x - .22, d, h + .10), .016, mat, 8)
def flower(m, x, d, h, mat):
    rod(m, (x, d, h - .28), (x, d, h), .016, 'shiny_balloon_green', 8)
    for a in range(6):
        q = a * math.pi / 3; ball(m, (x + .09 * math.cos(q), d, h + .09 * math.sin(q)), (.055, .035, .055), mat, (0, 0, 1, 1), 10, 8)
    ball(m, (x, d, h), (.045, .04, .045), 'shiny_balloon_yellow', (0, 0, 1, 1), 10, 8)
def build(m):
    rod(m, (0, .25, 0), (0, .25, 2.0), .014, 'brushed', 8)
    lathe(m, 0, .25, [(.24, .02), (.25, .06), (.10, .10)], 'car_dark', (0, 0, 1, 1), 16)
    mats = ['shiny_balloon_red', 'shiny_balloon_blue', 'shiny_balloon_yellow', 'shiny_balloon_pink']
    for i in range(4):
        a = i * 1.7; dog(m, .28 * math.cos(a), .25 + .28 * math.sin(a), 1.72 - i * .08, mats[i])
        flower(m, .30 * math.cos(a + .8), .25 + .30 * math.sin(a + .8), 1.18 - i * .05, mats[(i + 1) % 4])
    # sword and crown
    rod(m, (-.35, .10, .95), (-.10, .18, 1.02), .028, 'shiny_balloon_blue', 10); rod(m, (-.10, .18, 1.02), (.28, .25, 1.10), .020, 'shiny_balloon_blue', 10, r2=.008)
    for a in range(7):
        q = a * .9; ball(m, (.38 + .11 * math.cos(q), .25 + .11 * math.sin(q), .88 + .05 * (a % 2)), (.04, .04, .07), 'shiny_balloon_yellow', (0, 0, 1, 1), 10, 8)
    soft(m, .45, .75, -.25, -.02, .02, .34, 'soft_balloon_bag', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .04, .02)
    rod(m, (.60, -.13, .34), (.60, -.13, .62), .025, 'flat_balloon_pump', 10); rod(m, (.50, -.13, .64), (.70, -.13, .64), .012, 'car_dark', 8)
    slab(m, (-.70, -.35, 0), (.60, 0, 0), (0, .04, .42), (0, .014, 0), 'flat_balloon_sign', r=(0, 0, 1, 1))
    lathe(m, .25, -.45, [(.12, .02), (.14, .22), (.15, .25)], 'shiny_balloon_red', (0, 0, 1, 1), 14)
def paint():
    sign = Image.new('RGB', (256, 128), (250, 246, 235)); d = ImageDraw.Draw(sign)
    d.text((18, 16), 'BALLOONS', font=font(46), fill=(200, 40, 60)); d.text((30, 74), 'ANY ANIMAL', font=font(32), fill=(40, 70, 160))
    def c(x): return np.full((128, 128, 3), x, 'f4')
    return {'flat_balloon_sign': sign, 'shiny_balloon_red': c((.78, .10, .14)), 'shiny_balloon_blue': c((.10, .35, .78)),
            'shiny_balloon_yellow': c((.95, .75, .12)), 'shiny_balloon_pink': c((.92, .45, .65)), 'shiny_balloon_green': c((.12, .55, .25)),
            'soft_balloon_bag': c((.15, .25, .45)), 'flat_balloon_pump': c((.80, .35, .10))}
