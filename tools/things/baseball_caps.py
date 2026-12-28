# Baseball caps with a curved brim, panels, a button and vents. No team on them, just colors. The origin is the middle of the head.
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
def cap(q):
    def build(m):
        r = ((q % 2) / 2, (q // 2) / 2, (q % 2) / 2 + .5, (q // 2) / 2 + .5)
        dome(m, 0, -.018, [(.099, .111, .095), (.101, .113, .118), (.097, .109, .165), (.084, .094, .198), (.058, .065, .220), (.024, .027, .232), (.004, .004, .235)], 'soft_baseball_cap', r, 36)   # 1 cm out from a 9 to 11 cm half head, low over the forehead
        ball(m, (0, -.018, .237), (.013, .013, .007), 'soft_baseball_cap', r, 10, 5)              # button
        # brim: wider at the head, curving down at the sides and a little at the front
        rows = []
        for i in range(6):
            t = i / 5; d = -.115 - .105 * t; w = .088 - .024 * t * t; row = []
            for j in range(9):
                u = j / 8 * 2 - 1; row.append((u * w, d + .022 * u * u * t, .122 - .038 * u * u - .034 * t * t))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for j in range(8):
                q2 = [a[j], a[j+1], b[j+1], b[j]]; uv = [(r[0] + .1, r[1] + .1)] * 4
                m.poly(q2, 'soft_baseball_cap', [(r[0] + j * .05, r[3]), (r[0] + (j+1) * .05, r[3]), (r[0] + (j+1) * .05, r[1]), (r[0] + j * .05, r[1])])
                m.poly([(x, d, h - .005) for x, d, h in q2[::-1]], 'soft_baseball_cap', uv)        # underside
    return build
def build(m): cap(0)(m)
PIECES = {'baseball_cap_black': cap(1), 'baseball_cap_red': cap(2), 'baseball_cap_tan': cap(3)}
def paint():
    a = np.zeros((512, 512, 3), 'f4')
    for q, c in enumerate(((.08, .11, .24), (.06, .06, .07), (.46, .10, .11), (.58, .50, .38))):
        x, y = (q % 2) * 256, (q // 2) * 256; a[y:y+256, x:x+256] = c
        a[y:y+256, x:x+256] *= (.92 + .13 * noise(256, 256, [(10, 1), (3, .5)], q + 4))[..., None]
        for i in range(6): a[y:y+256, x + i * 43:x + i * 43 + 3] *= .76                            # panel seams
        a[y+232:y+256, x:x+256] *= .88
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for q in range(4):
        x, y = (q % 2) * 256, (q // 2) * 256
        for i in range(6): d.ellipse((x + 18 + i * 43, y + 58, x + 26 + i * 43, y + 66), fill=(28, 28, 32))   # vents
        d.rectangle((x + 112, y + 218, x + 144, y + 244), fill=(30, 30, 34))   # strap at the back
    return {'soft_baseball_cap': pic}
