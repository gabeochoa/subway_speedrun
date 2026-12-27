# A blanket of souvenirs with strings at the corners, ready to leave in one pull.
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

def statue(m, x, d):
    m.box(x - .045, x + .045, d - .045, d + .045, .02, .07, 'soft_souvenir_stone', scale=.1)
    lathe(m, x, d, [(.045, .07), (.030, .16), (.022, .26), (.028, .30)], 'soft_souvenir_green', (0, 0, 1, 1), 12)
    ball(m, (x, d, .325), (.020, .020, .024), 'soft_souvenir_green', (0, 0, 1, 1), 10, 8)
    for a in range(7):
        q = (a - 3) * .35; rod(m, (x, d, .34), (x + .055 * math.sin(q), d, .34 + .055 * math.cos(q)), .004, 'soft_souvenir_green', 5)
    rod(m, (x + .02, d, .28), (x + .075, d, .42), .008, 'soft_souvenir_green', 6)
    ball(m, (x + .08, d, .445), (.018, .018, .028), 'flat_souvenir_gold', (0, 0, 1, 1), 8, 7)
def build(m):
    slab(m, (-1.05, -.75, .015), (2.1, 0, 0), (0, 1.5, 0), (0, 0, -.015), 'soft_souvenir_blanket', r=(0, 0, 1, 1))
    for sx in (-1, 1):
        for sd in (-1, 1): rod(m, (sx * 1.05, sd * .75, .02), (sx * .72, .95, .55), .005, 'car_dark', 5)  # corner strings to one hand
    for i in range(6): statue(m, -.88 + i * .17, -.52)
    for i in range(5): statue(m, -.80 + i * .17, -.28)
    for i in range(6):  # snow globes
        x = .25 + (i % 3) * .22; d = -.55 + (i // 3) * .26
        lathe(m, x, d, [(.075, .02), (.080, .06), (.065, .085)], 'flat_souvenir_gold', (0, 0, 1, 1), 16)
        ball(m, (x, d, .15), (.075, .075, .075), 'shiny_snow_globe', (0, 0, 1, 1), 16, 12)
        m.box(x - .015, x + .015, d - .015, d + .015, .07, .19, 'soft_souvenir_stone', scale=.06)
    for i in range(8):  # caps in rows
        x = -.85 + (i % 4) * .34; d = .08 + (i // 4) * .30; c = i % 4
        dome(m, x, d, [(.115, .12, .02), (.118, .123, .07), (.095, .10, .13), (.04, .045, .16), (.005, .005, .17)], 'soft_souvenir_caps', (c / 4, 0, c / 4 + .25, 1), 16)
        slab(m, (x - .085, d - .115, .035), (.17, 0, 0), (0, -.10, -.015), (0, 0, .010), 'soft_souvenir_caps', r=(c / 4, .6, c / 4 + .25, 1))
    for i in range(10):  # postcards and keychains
        x = .20 + (i % 5) * .17; d = .05 + (i // 5) * .24
        slab(m, (x, d, .025 + .002 * i), (.14, .01, 0), (0, .10, .012), (0, 0, .006), 'flat_postcards', r=((i % 3) / 3, 0, (i % 3 + 1) / 3, 1))
    soft(m, .78, 1.02, .55, .78, .02, .20, 'soft_souvenir_caps', (0, 0, .25, 1), (0, 0, .25, 1), (0, 0, .25, 1), .05, .02)
def paint():
    a = np.full((256, 256, 3), (.12, .14, .30), 'f4'); a[::32] = (.55, .16, .16); a[:, ::32] = (.55, .16, .16)
    a *= (.84 + .24 * noise(256, 256, [(16, 1), (3, .6)], 5))[..., None]
    caps = np.zeros((256, 512, 3), 'f4')
    for i, c in enumerate(((.08, .10, .35), (.65, .10, .12), (.10, .10, .12), (.85, .82, .76))): caps[:, i * 128:(i + 1) * 128] = c
    caps[90:150, :] *= 1.25; caps *= (.88 + .16 * noise(256, 512, [(10, 1)], 3))[..., None]
    pic = Image.new('RGB', (512, 256), (240, 238, 230)); d = ImageDraw.Draw(pic)
    for k, (sky, label) in enumerate((((240, 180, 90), 'NEW YORK'), ((90, 130, 190), '42ND ST'), ((40, 44, 90), 'AT NIGHT'))):
        x = k * 171; d.rectangle((x, 0, x + 171, 256), fill=sky)
        for i in range(9): d.rectangle((x + 8 + i * 18, 190 - (i * 37) % 110, x + 22 + i * 18, 220), fill=(45, 48, 70))
        for i in range(60): d.rectangle((x + (i * 29) % 160, 90 + (i * 17) % 120, x + (i * 29) % 160 + 3, 94 + (i * 17) % 120), fill=(250, 220, 140))
        d.text((x + 16, 222), label, font=font(26), fill=(250, 248, 240))
    return {'soft_souvenir_blanket': a, 'soft_souvenir_caps': caps, 'flat_postcards': pic,
            'soft_souvenir_green': np.full((128, 128, 3), (.25, .55, .48), 'f4'), 'soft_souvenir_stone': np.full((128, 128, 3), (.55, .53, .48), 'f4'),
            'flat_souvenir_gold': np.full((128, 128, 3), (.75, .58, .20), 'f4'), 'shiny_snow_globe': np.full((128, 128, 3), (.75, .84, .90), 'f4')}
