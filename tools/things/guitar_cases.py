# A guitar in a soft case on somebody's back, neck up over one shoulder the way it always rides. The origin is between the shoulder blades.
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
    r = (0, 0, 1, 1)
    # body of the case: wide and round low, then the long neck
    k = len(m.p)
    ball(m, (0, .10, -.34), (.215, .070, .27), 'soft_guitar_case_worn', r, 18, 11, wobble=.015, seed=3)
    ball(m, (0, .10, -.12), (.165, .065, .14), 'soft_guitar_case_worn', r, 16, 10, wobble=.015, seed=5)
    soft(m, -.075, .075, .045, .145, -.10, .48, 'soft_guitar_case_worn', r, r, r, .045, .008)
    m.box(-.09, .13, .155, .185, -.46, -.16, 'soft_guitar_case_worn', r=(.1, .1, .6, .6))      # front pocket
    for h in (-.16, .466): rod(m, (-.07, .095, h), (.07, .095, h), .008, 'car_dark', 7)  # zip ends
        # lean the whole case so the neck goes over the left shoulder: rotate around d at the hips
    for i in range(k, len(m.p)):
        pts, mat, uv, ns = m.p[i]; a = .16
        m.p[i] = ([V3((p[0] * math.cos(a) - (p[2] + .35) * math.sin(a), p[1], -.35 + p[0] * math.sin(a) + (p[2] + .35) * math.cos(a))) for p in pts], mat, uv, None)
    for s in (-1, 1): ribbon(m, [(s * .10, .04, .10), (s * .12, -.06, .20), (s * .13, -.16, .12)], .055, 'soft_guitar_case_worn', r)
    ribbon(m, [(-.05, .18, -.42), (0, .22, -.34), (.06, .18, -.30)], .03, 'car_dark', r, (0, 1, 0))   # carry handle
def paint():
    a = np.full((512, 512, 3), (.16, .15, .17), 'f4')
    a *= (.86 + .22 * noise(512, 512, [(16, 1), (4, .6)], 5))[..., None]
    for i in range(0, 512, 3): a[:, i] *= .97; a[i] *= .97                               # woven nylon
    a[:, 248:264] *= .55                                                                  # zip
    for j in range(0, 512, 6): a[j:j+2, 250:262] *= 1.7
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rounded_rectangle((180, 60, 332, 110), 8, fill=(150, 40, 34)); d.text((202, 72), 'HUDSON', font=font(30), fill=(238, 232, 222))
    d.ellipse((70, 360, 150, 440), fill=(220, 214, 196)); d.text((88, 388), 'BK', font=font(34), fill=(50, 50, 60))   # sticker
    return {'soft_guitar_case_worn': pic}
