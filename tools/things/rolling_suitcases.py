# Carry-ons at real size: 56 x 36 x 23 cm with the wheels, a zip round the middle, corner guards, dual spinner wheels and a
# two-tube handle. The origin is the axle line on the floor, and the front of the case looks toward -d. Three ways of standing:
# pulled behind on two wheels, upright on four, and carried by the top handle.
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

W, D, H = .36, .23, .50      # shell, before the wheels
TILT = .62                     # 40 degrees toward the hand (-d); the handle side wheels stay down, the far ones lift
def wheel(m, x, d, double=True):
    # a dual spinner: two thin wheels on one axle, a fork and a swivel
    for s in (-1, 1) if double else (0,):
        c = x + s * .016
        rod(m, (c - .008, d, .030), (c + .008, d, .030), .030, 'car_dark', 18)
        rod(m, (c - .010, d, .030), (c + .010, d, .030), .013, 'brushed', 12)
    m.box(x - .030, x + .030, d - .012, d + .012, .048, .075, 'car_dark', scale=.1)
    rod(m, (x, d, .070), (x, d, .095), .011, 'brushed', 10)
def shell(m, q, handle_up=True):
    x, y = (q % 2) / 2, (q // 2) / 2; front = (x, y, x + .40, y + .5); side = (x + .41, y, x + .5, y + .5)
    k = len(m.p)
    soft(m, -W/2, W/2, -D/2, D/2, .065, .065 + H, 'shiny_suitcase', front, front, side, .055, .006)
    # the zip, standing proud all the way round the middle
    for s in (-1, 1):
        m.box(s * (W/2 - .004), s * (W/2 + .008), -.018, .018, .09, .54, 'car_dark', scale=.3)
    m.box(-W/2 + .02, W/2 - .02, -.018, .018, .555, .575, 'car_dark', scale=.3)
    for s in (-1, 1):        # corner guards and zip pulls
        for e in (-1, 1):
            ball(m, (s * .165, e * .100, .10), (.035, .030, .055), 'car_dark', (0, 0, 1, 1), 12, 9)
            m.box(s*.165-.035, s*.165+.035, e*.100-.018, e*.100+.018, .50, .565, 'car_dark', scale=.1)  # flat corner, not a wheel
        ribbon(m, [(s * .185, .0, .50), (s * .205, .01, .44), (s * .20, .02, .40)], .018, 'brushed', (0, 0, 1, 1))
    # carry handles, top and side, with their mounts
    for s in (-1, 1): m.box(s * .075 - .018, s * .075 + .018, -.035, .035, .565, .59, 'car_dark', scale=.12)
    rod(m, (-.075, 0, .585), (-.055, 0, .625), .013, 'car_dark', 10); rod(m, (-.055, 0, .625), (.055, 0, .625), .015, 'car_dark', 12); rod(m, (.055, 0, .625), (.075, 0, .585), .013, 'car_dark', 10)
    rod(m, (.185, 0, .24), (.215, 0, .30), .012, 'car_dark', 10); rod(m, (.215, 0, .30), (.215, 0, .40), .014, 'car_dark', 10); rod(m, (.215, 0, .40), (.185, 0, .46), .012, 'car_dark', 10)
    m.box(-.035, .035, -.125, -.112, .47, .54, 'brushed', scale=.1)      # lock
    if handle_up:
        for s in (-1, 1):
            rod(m, (s * .085, -.085, .50), (s * .085, -.085, .80), .010, 'brushed', 10)
            rod(m, (s * .085, -.085, .80), (s * .085, -.085, .96), .008, 'brushed', 10)
            m.box(s * .085 - .016, s * .085 + .016, -.105, -.068, .54, .60, 'car_dark', scale=.1)
        rod(m, (-.085, -.085, .96), (-.06, -.085, .995), .013, 'car_dark', 10); rod(m, (-.06, -.085, .995), (.06, -.085, .995), .017, 'car_dark', 12); rod(m, (.06, -.085, .995), (.085, -.085, .96), .013, 'car_dark', 10)
        ribbon(m, [(.10, -.09, .58), (.16, -.13, .50), (.14, -.17, .43)], .06, 'flat_suitcase_tag', (0, 0, 1, 1), (0, 1, 0))
    return k
def shadow(m):
    slab(m, (-.26, -.14, .006), (.52, 0, 0), (0, .34, 0), (0, 0, -.003), 'decal_suitcase_shadow', r=(0, 0, 1, 1))
def pulled(q):
    def build(m):
        shadow(m)
        k = shell(m, q)
        tilt(m, k, -.085, .030, TILT)          # everything tips about the handle-side axle, handle and all
        for s in (-1, 1): wheel(m, s * .145, -.085)
        for s in (-1, 1):                      # front spinners, off the floor with the case
            f = len(m.p); wheel(m, s * .145, .085); tilt(m, f, -.085, .030, TILT)
    return build
def upright(q):
    def build(m):
        shadow(m); shell(m, q)
        for s in (-1, 1):
            for e in (-1, 1): wheel(m, s * .145, e * .085)
    return build
def carried(q):
    def build(m):
        k = shell(m, q, handle_up=False)
        for s in (-1, 1):
            for e in (-1, 1): wheel(m, s * .145, e * .085)
        # hang it from the top handle: origin at the grip, case below
        for i in range(k, len(m.p)):
            pts, mat, uv, ns = m.p[i]; m.p[i] = ([V3((p[0], p[1], p[2] - .625)) for p in pts], mat, uv, ns)
    return build
def build(m): pulled(0)(m)
PIECES = {}
for q, name in enumerate(('black', 'navy', 'red', 'grey')):
    if q: PIECES[f'suitcase_{name}'] = pulled(q)
    PIECES[f'suitcase_up_{name}'] = upright(q)
    PIECES[f'suitcase_carry_{name}'] = carried(q)
def paint():
    a = np.zeros((512, 512, 3), 'f4')
    for q, c in enumerate(((.07, .07, .08), (.08, .13, .30), (.42, .09, .10), (.38, .39, .41))):
        x, y = (q % 2) * 256, (q // 2) * 256; a[y:y+256, x:x+256] = c
        a[y:y+256, x:x+256] *= (.90 + .16 * noise(256, 256, [(40, 1), (6, .4)], q + 4))[..., None]
        for i in range(13):
            u = x + 10 + i * 16; a[y+6:y+250, u:u+3] *= .66; a[y+6:y+250, u+3:u+7] *= 1.24
        r = np.random.default_rng(q + 20)
        for _ in range(130):
            i, j, l = r.integers(0, 240), r.integers(0, 250), int(r.integers(2, 30)); a[y+j:y+j+1, x+i:x+i+l] += r.uniform(.04, .15)
        a[y+228:y+256, x:x+256] *= np.linspace(1, .70, 28)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for q in range(4):
        x, y = (q % 2) * 256, (q // 2) * 256
        d.rectangle((x + 24, y + 192, x + 74, y + 226), fill=(232, 230, 222))
        d.polygon([(x + 74, y + 192), (x + 74, y + 210), (x + 58, y + 192)], fill=(198, 196, 188))
        for k in range(5): d.line((x + 29, y + 199 + k * 5, x + 68, y + 199 + k * 5), fill=(90, 92, 98), width=2)
    tag = Image.new('RGB', (128, 128), (238, 236, 230)); e = ImageDraw.Draw(tag)
    e.rectangle((0, 0, 128, 30), fill=(190, 60, 44))
    for k in range(9): e.line((10 + k * 4, 48, 10 + k * 4, 96), fill=(30, 30, 34), width=2 if k % 3 else 4)
    e.text((58, 52), 'NYC', font=font(28), fill=(30, 30, 34))
    yy, xx = np.mgrid[0:128, 0:128]; r = np.sqrt(((xx-64)/64)**2 + ((yy-64)/64)**2)
    alpha = (np.clip(1-r, 0, 1)**1.6 * 190).astype('u1')
    shade = Image.fromarray(np.dstack([np.full((128,128),12,'u1')]*3+[alpha]), 'RGBA')
    return {'shiny_suitcase': pic, 'flat_suitcase_tag': tag, 'decal_suitcase_shadow': shade}
