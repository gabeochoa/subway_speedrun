# Three costume animals of our own, worn and grubby: an orange cat, a grey pigeon, and a green turtle whose head is off.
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
def torso(m, mat, belly):
    dome(m, 0, -.115, [(.205, .175, -.58), (.225, .195, -.38), (.235, .205, -.10), (.225, .195, .08), (.20, .17, .20), (.14, .12, .27), (.08, .07, .30)], mat, (0, 0, 1, 1), 24)
    ball(m, (0, -.285, -.18), (.145, .065, .26), belly, (0, 0, 1, 1), 18, 12)
def eyes(m, x, d, h, r=.035):
    for s in (-1, 1):
        ball(m, (x + s * .085, d, h), (r, .018, r * 1.25), 'soft_costume_white', (0, 0, 1, 1), 12, 9)
        ball(m, (x + s * .085, d - .014, h), (.018, .010, .024), 'car_dark', (0, 0, 1, 1), 10, 8)
def cat(m):
    torso(m, 'soft_costume_cat', 'soft_costume_cream')
    ball(m, (0, -.13, .50), (.235, .21, .215), 'soft_costume_cat', (0, 0, 1, 1), 22, 15)
    for s in (-1, 1):  # ears, muzzle, tail
        rod(m, (s * .15, -.10, .64), (s * .18, -.09, .82), .085, 'soft_costume_cat', 10, r2=.012)
        rod(m, (s * .145, -.15, .68), (s * .185, -.14, .84), .042, 'soft_costume_pink', 8, r2=.008)
    ball(m, (0, -.33, .42), (.13, .07, .085), 'soft_costume_cream', (0, 0, 1, 1), 16, 11)
    ball(m, (0, -.39, .46), (.035, .02, .025), 'soft_costume_pink', (0, 0, 1, 1), 10, 8)
    eyes(m, 0, -.325, .57)
    ribbon(m, [(.10, .10, -.48), (.30, .22, -.55), (.38, .20, -.28), (.34, .16, -.05)], .07, 'soft_costume_cat', (0, 0, 1, 1))
def pigeon(m):
    torso(m, 'soft_costume_pigeon', 'soft_costume_pigeon')
    ball(m, (0, -.28, .05), (.19, .09, .18), 'soft_costume_neck', (0, 0, 1, 1), 18, 12)  # green neck
    ball(m, (0, -.14, .50), (.19, .19, .20), 'soft_costume_pigeon', (0, 0, 1, 1), 22, 15)
    rod(m, (0, -.31, .47), (0, -.46, .44), .045, 'soft_costume_beak', 10, r2=.012)
    eyes(m, 0, -.305, .58, .030)
    for s in (-1, 1): slab(m, (s * .20, .02, .12), (s * .13, .10, 0), (.02 * s, .08, -.62), (s * .025, 0, 0), 'soft_costume_pigeon', r=(.4, 0, 1, 1))
    slab(m, (-.13, .12, -.42), (.26, 0, 0), (0, .22, -.20), (0, 0, .025), 'soft_costume_pigeon', r=(.4, 0, 1, 1))
def turtle(m):
    torso(m, 'soft_costume_turtle', 'soft_costume_cream')
    ball(m, (0, .10, -.12), (.235, .13, .34), 'soft_costume_shell', (0, 0, 1, 1), 22, 15)
    # the head, under one arm, looking at the floor
    ball(m, (.38, -.18, -.18), (.18, .17, .17), 'soft_costume_turtle', (0, 0, 1, 1), 20, 14)
    ball(m, (.38, -.33, -.24), (.10, .06, .07), 'soft_costume_cream', (0, 0, 1, 1), 14, 10)
    eyes(m, .38, -.325, -.13, .028)
def build(m): cat(m)
PIECES = {'costume_pigeon': pigeon, 'costume_turtle': turtle}
def fur(c, seed=3, stripe=None):
    a = np.full((256, 256, 3), c, 'f4') * (.80 + .32 * noise(256, 256, [(18, 1), (4, .8), (1, .5)], seed))[..., None]
    if stripe:
        for i in range(7): a[:, 14 + i * 36:27 + i * 36] = np.array(stripe) * (.85 + .2 * noise(256, 13, [(4, 1)], seed + i))[..., None]
    a[220:] *= .78  # street grime at the hem
    return a
def paint():
    shell = fur((.16, .28, .16), 9); shell[::42, :] *= .45; shell[:, ::42] *= .45
    return {'soft_costume_cat': fur((.78, .42, .16), 3, (.62, .28, .10)), 'soft_costume_pigeon': fur((.42, .46, .54), 5),
            'soft_costume_neck': fur((.10, .42, .34), 6), 'soft_costume_turtle': fur((.30, .52, .28), 7), 'soft_costume_shell': shell,
            'soft_costume_cream': fur((.88, .83, .72), 8), 'soft_costume_white': fur((.94, .94, .92), 2),
            'soft_costume_pink': fur((.84, .48, .48), 4), 'soft_costume_beak': fur((.86, .52, .20), 4)}
