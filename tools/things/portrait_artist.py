# An easel, a half-finished portrait, finished samples, and two stools.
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

def stool(m, x, d):
    lathe(m, x, d, [(.02, .545), (.18, .53), (.17, .48)], 'wood', (0, 0, 1, 1), 16)
    for a in (0, 1.6, 3.1, 4.7): rod(m, (x + .13 * math.cos(a), d + .13 * math.sin(a), .50), (x + .17 * math.cos(a), d + .17 * math.sin(a), 0), .011, 'wood', 7)
def build(m):
    for s in (-1, 1): rod(m, (s * .34, 0, 0), (s * .06, .06, 1.72), .016, 'wood', 8)
    rod(m, (0, .48, 0), (0, .06, 1.68), .016, 'wood', 8); rod(m, (-.38, -.02, .62), (.38, -.02, .62), .014, 'wood', 8)
    slab(m, (-.30, -.035, .66), (.60, 0, 0), (0, .055, .78), (0, -.018, 0), 'flat_portrait_now', r=(0, 0, 1, 1))
    # samples leaning on the floor
    for i, x in enumerate((-.95, -.55, .62)):
        slab(m, (x, .28, 0), (.36, 0, 0), (0, .10, .48), (0, .014, 0), 'flat_portrait_samples', r=(i / 3, 0, (i + 1) / 3, 1))
    stool(m, 0, -.62); stool(m, .15, 1.65)
    soft(m, .42, .70, -.25, -.02, .02, .16, 'soft_artist_case', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .02, .004)
    for i in range(6): rod(m, (.48 + i * .035, -.13, .16), (.50 + i * .035, -.18, .30), .005, 'car_dark', 6)
    slab(m, (-.72, -.45, 0), (.52, 0, 0), (0, .04, .36), (0, .014, 0), 'flat_portrait_sign', r=(0, 0, 1, 1))
def face(d, x, y, s, skin, hair, done=True):
    d.ellipse((x - 55 * s, y - 75 * s, x + 55 * s, y + 75 * s), fill=skin)
    d.pieslice((x - 62 * s, y - 88 * s, x + 62 * s, y + 45 * s), 180, 360, fill=hair)
    d.rectangle((x - 62 * s, y - 30 * s, x - 48 * s, y + 70 * s), fill=hair); d.rectangle((x + 48 * s, y - 30 * s, x + 62 * s, y + 70 * s), fill=hair)
    if not done: return
    for q in (-1, 1):
        d.ellipse((x + q * 24 * s - 9 * s, y - 12 * s, x + q * 24 * s + 9 * s, y + 2 * s), fill=(250, 248, 245))
        d.ellipse((x + q * 24 * s - 4 * s, y - 10 * s, x + q * 24 * s + 4 * s, y), fill=(35, 28, 25))
        d.arc((x + q * 24 * s - 14 * s, y - 34 * s, x + q * 24 * s + 14 * s, y - 8 * s), 200, 340, fill=(50, 38, 30), width=int(4 * s) + 1)
    d.line((x, y, x - 6 * s, y + 28 * s), fill=(150, 110, 90), width=int(3 * s) + 1)
    d.arc((x - 24 * s, y + 28 * s, x + 24 * s, y + 62 * s), 15, 165, fill=(150, 70, 70), width=int(5 * s) + 1)
def paint():
    now = Image.new('RGB', (256, 256), (240, 236, 226)); d = ImageDraw.Draw(now)
    face(d, 128, 118, 1.15, (214, 172, 140), (45, 32, 26), False)
    d.ellipse((92, 96, 112, 112), fill=(250, 248, 245)); d.ellipse((98, 99, 106, 109), fill=(35, 28, 25))
    for i in range(30): d.line((40 + i * 3, 230, 70 + i * 2, 190 - (i % 5) * 4), fill=(180, 175, 165), width=2)
    samples = Image.new('RGB', (512, 256), (238, 234, 224)); e = ImageDraw.Draw(samples)
    for i, (skin, hair, bg) in enumerate((((150, 105, 80), (20, 18, 16), (90, 120, 140)), ((225, 190, 160), (190, 160, 90), (170, 90, 80)), ((190, 145, 115), (60, 40, 28), (80, 110, 85)))):
        e.rectangle((i * 171, 0, i * 171 + 171, 256), fill=bg); face(e, i * 171 + 85, 118, .92, skin, hair)
        e.polygon((i * 171 + 25, 256, i * 171 + 85, 190, i * 171 + 146, 256), fill=(40, 44, 70))
    sign = Image.new('RGB', (256, 128), (242, 238, 226)); f = ImageDraw.Draw(sign)
    f.text((20, 16), 'YOUR PORTRAIT', font=font(30), fill=(30, 30, 60)); f.text((34, 62), '10 MINUTES', font=font(36), fill=(170, 35, 40))
    return {'flat_portrait_now': now, 'flat_portrait_samples': samples, 'flat_portrait_sign': sign, 'soft_artist_case': np.full((128, 128, 3), (.25, .16, .10), 'f4')}
