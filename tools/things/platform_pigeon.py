# A pigeon: blue-grey, iridescent neck, red feet. One piece walks, two more are the same bird with its wings up and down.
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

def bird(m, flying=0):
    r = (0, 0, 1, 1)
    # body in one sweep, breast full and tail flat
    profile = [(.16, .012, .17), (.10, .045, .165), (.02, .068, .155), (-.06, .072, .145), (-.12, .058, .15), (-.16, .038, .175)]
    n = 14; secs = []
    for j in range(n + 1):
        a = 2 * math.pi * j / n; secs.append([(math.cos(a) * rad, d, h + math.sin(a) * rad * .92) for d, rad, h in profile])
    loft(m, secs, [('soft_pigeon', (0, k / 5, 1, (k + 1) / 5), None) for k in range(5)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
    ball(m, (0, -.175, .225), (.038, .042, .040), 'soft_pigeon_head', r, 14, 10)                 # head
    rod(m, (0, -.205, .220), (0, -.245, .212), .007, 'car_dark', 7, r2=.002)                      # beak
    slab(m, (-.040, .10, .165), (.08, 0, 0), (0, .12, -.030), (0, 0, -.006), 'soft_pigeon', r=(0, 0, 1, .15))   # tail
    if not flying:
        for s in (-1, 1):
            slab(m, (s * .055, -.09, .20), (s * .018, .02, -.05), (0, .20, -.055), (s * .008, 0, 0), 'soft_pigeon', r=(0, .35, 1, .8))  # folded wing
            rod(m, (s * .025, -.02, .09), (s * .028, -.02, .012), .004, 'flat_pigeon_feet', 6, rr=r)
            for a in (-.5, 0, .5): rod(m, (s * .028, -.02, .008), (s * .028 + math.sin(a) * .035, -.02 - math.cos(a) * .038, .004), .0035, 'flat_pigeon_feet', 5, rr=r)
    else:
        lift = .30 if flying > 0 else -.16
        for s in (-1, 1):
            rows = []
            for i in range(5):
                t = i / 4; rows.append([(s * (.04 + .30 * t), -.10 + .05 * t + .16 * (j / 3) ** 1.4 - .03 * t * (j / 3), .19 + lift * t - .03 * (j / 3)) for j in range(4)])
            for a, b in zip(rows, rows[1:]):
                for j in range(3):
                    q = [a[j], a[j+1], b[j+1], b[j]] if s > 0 else [a[j+1], a[j], b[j], b[j+1]]
                    m.poly(q, 'soft_pigeon', [(0, .3), (1, .3), (1, .9), (0, .9)]); m.poly(q[::-1], 'soft_pigeon', [(0, .3), (1, .3), (1, .9), (0, .9)])
            rod(m, (s * .025, .0, .09), (s * .028, .05, .05), .004, 'flat_pigeon_feet', 6, rr=r)
def build(m): bird(m)
PIECES = {'pigeon_wings_up': lambda m: bird(m, 1), 'pigeon_wings_down': lambda m: bird(m, -1)}
def paint():
    a = np.full((256, 256, 3), (.48, .50, .55), 'f4')
    a *= (.90 + .15 * noise(256, 256, [(10, 1), (3, .6)], 5))[..., None]
    for j in range(256): a[j] *= .94 + .06 * np.sin(j * 1.7)                                     # feather rows
    a[:40] *= .55                                                                                 # tail band
    a[150:172] *= .62; a[182:200] *= .62                                                           # wing bars
    a[218:] = (.16, .34, .30)                                                                       # iridescent neck
    a[218:] *= (.8 + .5 * noise(38, 256, [(8, 1)], 2))[..., None]
    head = np.full((128, 128, 3), (.30, .33, .40), 'f4') * (.9 + .15 * noise(128, 128, [(8, 1)], 4))[..., None]
    pic = Image.fromarray((np.clip(head, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (28, 92): d.ellipse((x - 6, 48, x + 6, 60), fill=(180, 60, 30)); d.ellipse((x - 3, 51, x + 3, 57), fill=(10, 10, 12))
    return {'soft_pigeon': a, 'soft_pigeon_head': pic, 'flat_pigeon_feet': np.full((128, 128, 3), (.62, .22, .18), 'f4')}
