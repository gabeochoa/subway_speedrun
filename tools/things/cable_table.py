# A folding table of phone cables, chargers and umbrellas, with everything in little packages and a handwritten sign.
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
    # table with a cloth over it, legs folded out underneath
    m.box(-.90, .90, -.98, -.42, .72, .78, 'soft_cable_cloth', r=(0, 0, 1, 1))
    m.box(-.90, .90, -.99, -.96, .01, .76, 'soft_cable_cloth', r=(0, .3, 1, 1))          # cloth hanging at the front
    for s in (-1, 1):
        for d in (-.92, -.48): rod(m, (s * .80, d, .74), (s * .86, d + (.06 if d < -.7 else -.06), 0), .013, 'brushed', 8)
        rod(m, (s * .86, -.86, .02), (s * .86, -.54, .02), .011, 'brushed', 8)
    # rows of packaged cables laid out flat, the display board at the back
    slab(m, (-.82, -.46, .78), (1.05, 0, 0), (0, .14, .52), (0, -.02, 0), 'flat_cable_display', r=(0, 0, 1, .72))
    rng = np.random.default_rng(14)
    for i in range(7):
        for j in range(3):
            x, d = -.76 + i * .17 + rng.uniform(-.012, .012), -.88 + j * .15
            k = len(m.p); m.box(x - .065, x + .065, d - .055, d + .055, .785, .805, 'flat_cable_display', r=(.05 + (i % 4) * .22, .78, .25 + (i % 4) * .22, 1)); sway(m, k, x, d, float(rng.uniform(-.12, .12)))
    for x in (.48, .62, .76):                                                            # chargers in boxes
        m.box(x - .055, x + .055, -.90, -.79, .78, .90, 'flat_cable_display', r=(.72, .78, .95, 1))
    # cables on hooks and in clear bags, plugs and cases: no umbrellas
    for i in range(8):
        x = -.78 + i * .15; rod(m, (x, -.50, 1.24), (x, -.58, 1.24), .004, 'brushed', 6)
        m.box(x - .055, x + .055, -.585, -.565, .96, 1.23, 'flat_cable_display', r=(.05 + (i % 4) * .22, .78, .25 + (i % 4) * .22, 1))
    for i in range(5): m.box(.42 + i * .11, .50 + i * .11, -.72, -.60, .78, .94, 'flat_cable_display', r=(.72, .78, .95, 1))
    m.box(.92, 1.22, -.88, -.58, 0, .42, 'wood', scale=.4)
    # handwritten sign taped to the display
    slab(m, (.34, -.52, .82), (.42, 0, 0), (0, .07, .30), (0, -.008, 0), 'flat_cable_sign', r=(0, 0, 1, 1))
    ball(m, (-.62, .05, .18), (.24, .16, .20), 'soft_cable_cloth', (.5, .5, 1, 1), 13, 8, wobble=.08, seed=6, flat=.7)  # stock bag behind
    m.box(.55, .95, .02, .34, 0, .34, 'wood', scale=.4)                                   # crate he sits on later
def paint():
    pic = Image.new('RGB', (512, 512), (38, 40, 48)); d = ImageDraw.Draw(pic)
    cols = [(226, 228, 232), (40, 90, 170), (220, 120, 30), (30, 30, 36)]
    for i in range(6):
        for j in range(4):
            x, y = 14 + i * 82, 14 + j * 88; c = cols[(i + j) % 4]
            d.rounded_rectangle((x, y, x + 70, y + 78), 6, fill=c, outline=(16, 16, 20), width=2)
            d.rectangle((x + 8, y + 8, x + 62, y + 26), fill=(240, 240, 238))
            d.text((x + 13, y + 10), 'CABLE', font=font(14), fill=(30, 30, 36))
            d.ellipse((x + 16, y + 34, x + 54, y + 72), outline=(20, 20, 24), width=5)   # coiled cable
            d.ellipse((x + 24, y + 42, x + 46, y + 64), outline=(20, 20, 24), width=4)
    for i in range(4):
        x = 20 + i * 112; d.rounded_rectangle((x, 400, x + 92, 500), 6, fill=cols[i], outline=(16, 16, 20), width=2)
        d.text((x + 14, 418), 'CHARGE', font=font(17), fill=(240, 240, 238) if i else (30, 30, 36))
    cloth = np.full((128, 128, 3), (.14, .16, .24), 'f4') * (.86 + .20 * noise(128, 128, [(10, 1), (3, .6)], 5))[..., None]
    sign = Image.new('RGB', (256, 256), (240, 238, 230)); e = ImageDraw.Draw(sign)
    e.text((22, 28), 'CABLES $5', font=font(38), fill=(30, 30, 90)); e.text((22, 86), 'CHARGERS $10', font=font(30), fill=(30, 30, 90))
    e.text((22, 140), 'CASES $8', font=font(30), fill=(170, 30, 30)); e.text((22, 196), 'cash or tap', font=font(24), fill=(70, 70, 76))
    umb = np.zeros((128, 256, 3), 'f4')
    for i, c in enumerate(((.06, .06, .08), (.42, .08, .10), (.07, .10, .24))): umb[:, i * 85:(i + 1) * 86] = c
    umb *= (.85 + .2 * noise(128, 256, [(9, 1)], 4))[..., None]
    return {'flat_cable_display': pic, 'soft_cable_cloth': cloth, 'flat_cable_sign': sign, 'flat_cable_bucket': np.full((128, 128, 3), (.80, .80, .78), 'f4'), 'shiny_cable_umb': umb}
