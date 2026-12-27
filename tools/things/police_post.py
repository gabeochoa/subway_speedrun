# A folding table, a thermos, paperwork, and a working dog asleep underneath. The sign says only POLICE.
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

def build(m):
    slab(m, (-.90, -.35, .74), (1.8, 0, 0), (0, .70, 0), (0, 0, -.035), 'flat_police_table', r=(0, 0, 1, 1))
    for sx in (-1, 1):
        for sd in (-1, 1): rod(m, (sx * .82, sd * .28, .72), (sx * .88, sd * .32, 0), .014, 'brushed', 8)
    slab(m, (-.95, -.37, .28), (.95, 0, 0), (0, 0, .42), (0, -.015, 0), 'flat_police_sign', r=(0, 0, 1, 1))
    for i, x in enumerate((-.65, -.25, .35)):
        slab(m, (x, -.18, .76 + .006 * i), (.30, .02, 0), (0, .22, .008), (0, 0, .008), 'flat_police_papers', r=(0, 0, 1, 1))
    lathe(m, .68, .10, [(.05, .76), (.055, .80), (.05, .98), (.035, 1.02)], 'shiny_thermos', (0, 0, 1, 1), 16)
    lathe(m, .52, -.12, [(.035, .76), (.045, .86)], 'flat_police_papers', (.7, .7, 1, 1), 14)
    # dog lying under the far half, chin on paws
    ball(m, (.35, .05, .20), (.42, .17, .17), 'soft_police_dog', (0, 0, 1, 1), 20, 13, flat=.85)
    ball(m, (-.08, -.02, .16), (.16, .12, .11), 'soft_police_dog', (.4, 0, 1, 1), 16, 12)
    ball(m, (-.24, -.05, .12), (.11, .07, .06), 'soft_police_dog_dark', (0, 0, 1, 1), 12, 9)
    ball(m, (-.34, -.06, .13), (.035, .035, .03), 'car_dark', (0, 0, 1, 1), 10, 8)
    for s in (-1, 1):
        rod(m, (-.02, s * .07, .24), (-.06, s * .10, .40), .045, 'soft_police_dog_dark', 8, r2=.010)  # ears up, asleep anyway
        rod(m, (-.05, s * .12, .07), (-.38, s * .14, .05), .045, 'soft_police_dog', 10, r2=.035)
        ball(m, (-.42, s * .14, .05), (.07, .05, .035), 'soft_police_dog_dark', (0, 0, 1, 1), 10, 8)
    ribbon(m, [(.75, .08, .18), (.95, .18, .10), (1.02, .05, .04)], .07, 'soft_police_dog_dark', (0, 0, 1, 1))
    dome(m, .08, .03, [(.10, .15, .10), (.11, .16, .24), (.08, .12, .31)], 'soft_police_dog_dark', (0, 0, 1, 1), 16)  # harness, roughly
def officer(m):
    dome(m, 0, -.115, [(.215, .16, -.42), (.23, .17, -.10), (.235, .17, .08), (.22, .16, .20), (.15, .12, .27)], 'soft_police_navy', (0, 0, 1, 1), 24)
    dome(m, 0, -.115, [(.225, .17, -.44), (.225, .17, -.34)], 'car_dark', (0, 0, 1, 1), 24)
    for x in (-.16, .13): m.box(x, x + .07, -.29, -.24, -.42, -.28, 'car_dark', scale=.1)
    m.box(.10, .165, -.27, -.225, .05, .16, 'car_dark', scale=.1); rod(m, (.15, -.25, .16), (.16, -.24, .28), .004, 'car_dark', 6)
    ball(m, (-.09, -.27, .10), (.022, .008, .028), 'brushed', (0, 0, 1, 1), 10, 7)
    dome(m, 0, -.125, [(.115, .122, .41), (.12, .128, .48), (.125, .132, .53), (.10, .105, .58), (.04, .045, .60)], 'soft_police_navy', (.5, .5, 1, 1), 22)
    slab(m, (-.09, -.24, .425), (.18, 0, 0), (0, -.085, -.025), (0, 0, .008), 'car_dark', r=(0, 0, 1, 1))
PIECES = {'police_officer': officer}
def paint():
    sign = Image.new('RGB', (256, 128), (18, 28, 70)); d = ImageDraw.Draw(sign)
    d.text((38, 24), 'POLICE', font=font(54), fill=(245, 245, 240)); d.text((58, 86), 'Transit Bureau', font=font(22), fill=(200, 210, 235))
    papers = Image.new('RGB', (256, 256), (238, 237, 232)); e = ImageDraw.Draw(papers)
    for j in range(12): e.rectangle((20, 24 + j * 18, 236 - (j % 4) * 20, 29 + j * 18), fill=(170, 170, 168))
    def cloth(c, seed=4): return np.full((256, 256, 3), c, 'f4') * (.84 + .24 * noise(256, 256, [(14, 1), (2, .7)], seed))[..., None]
    dog = cloth((.48, .34, .20), 6); dog[:, 150:] *= .55
    return {'flat_police_sign': sign, 'flat_police_papers': papers, 'flat_police_table': cloth((.78, .79, .80), 3),
            'soft_police_dog': dog, 'soft_police_dog_dark': cloth((.16, .12, .09), 7), 'soft_police_navy': cloth((.07, .10, .22), 5),
            'shiny_thermos': cloth((.12, .35, .38), 8)}
