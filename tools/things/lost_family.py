# A map held upside down, suitcases, and a child who has the best view in the station.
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
    for i in range(5):
        x = -.30 + i * .12; slab(m, (x, -.34 + .025 * (i % 2), 1.28), (.12, .025 if i % 2 else -.025, -.01), (0, -.06, -.42), (0, -.004, 0), 'flat_family_map', r=(i / 5, 0, (i + 1) / 5, 1))
    for x, c in ((.65, 0), (-.70, 1)):
        soft(m, x - .18, x + .18, .02, .18, .07, .68, 'shiny_family_cases', (c / 2, 0, c / 2 + .5, 1), (c / 2, 0, c / 2 + .5, 1), (c / 2, 0, c / 2 + .5, 1), .04, .008)
        for s in (-1, 1):
            rod(m, (x + s * .085, .16, .62), (x + s * .085, .19, 1.02), .009, 'brushed', 8)
            ball(m, (x + s * .13, .05, .035), (.035, .025, .035), 'car_dark', (0, 0, 1, 1), 10, 7)
        rod(m, (x - .12, .19, 1.025), (x + .12, .19, 1.025), .015, 'car_dark', 9)
    soft(m, .15, .55, .25, .48, .02, .24, 'soft_child_backpack', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .07, .02)
def child(m):
    # origin is the adult's back; the child sits high, legs down the front, holding on to a hat
    dome(m, 0, -.10, [(.15, .12, .34), (.165, .13, .52), (.155, .125, .68), (.12, .10, .78), (.07, .06, .82)], 'soft_child_coat', (0, 0, 1, 1), 20)
    ball(m, (0, -.12, .94), (.105, .10, .11), 'soft_child_skin', (0, 0, 1, 1), 18, 13)
    dome(m, 0, -.12, [(.112, .108, .96), (.115, .11, 1.02), (.09, .086, 1.10), (.04, .04, 1.14)], 'soft_child_hat', (0, 0, 1, 1), 18)
    ball(m, (0, -.12, 1.17), (.045, .045, .045), 'soft_child_hat', (0, 0, 1, 1), 10, 8)
    for s in (-1, 1):
        rod(m, (s * .14, -.12, .70), (s * .20, -.22, .48), .045, 'soft_child_coat', 10, r2=.035)   # arms holding on
        ball(m, (s * .20, -.23, .46), (.04, .04, .045), 'soft_child_hat', (0, 0, 1, 1), 10, 8)     # mittens
        rod(m, (s * .13, -.16, .38), (s * .17, -.30, .30), .055, 'soft_child_jeans', 10)           # thighs over the shoulders
        rod(m, (s * .17, -.30, .30), (s * .18, -.32, .08), .052, 'soft_child_jeans', 10, r2=.035) # shins
        ball(m, (s * .18, -.37, .04), (.055, .10, .04), 'soft_child_hat', (0, 0, 1, 1), 10, 8)     # boots
    ribbon(m, [(-.08, -.20, .80), (0, -.26, .72), (.08, -.20, .80)], .07, 'soft_child_hat', (0, 0, 1, 1))
PIECES = {'child_shoulders': child}
def paint():
    pic = Image.new('RGB', (512, 512), (238, 236, 228)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, 512, 54), fill=(20, 40, 90)); d.text((20, 10), 'SUBWAY MAP', font=font(36), fill=(250, 250, 248))
    d.line([(120, 70), (150, 200), (130, 340), (170, 512)], fill=(170, 200, 220), width=42)
    d.line([(360, 70), (330, 220), (380, 380), (340, 512)], fill=(170, 200, 220), width=34)
    for *pts, c in [((210, 60), (230, 220), (210, 400), (200, 40, 40)), ((250, 60), (260, 240), (300, 400), (30, 120, 70)), ((0, 300), (180, 290), (512, 280), (160, 160, 165)), ((300, 60), (290, 180), (470, 360), (40, 70, 170))]:
        d.line(pts, fill=c, width=9)
        for x, y in pts: d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(250, 250, 248), outline=(40, 40, 46), width=3)
    d.text((232, 292), '42 St', font=font(22), fill=(50, 50, 58))
    cases = np.zeros((128, 256, 3), 'f4'); cases[:, :128] = (.12, .18, .38); cases[:, 128:] = (.45, .12, .16)
    cases *= (.88 + .18 * noise(128, 256, [(12, 1)], 3))[..., None]
    def cloth(c, seed=4): return np.full((128, 128, 3), c, 'f4') * (.86 + .2 * noise(128, 128, [(10, 1), (2, .6)], seed))[..., None]
    return {'flat_family_map': pic, 'shiny_family_cases': cases, 'soft_child_coat': cloth((.70, .16, .20)), 'soft_child_hat': cloth((.12, .20, .45), 5),
            'soft_child_jeans': cloth((.16, .22, .40), 6), 'soft_child_skin': cloth((.72, .54, .42), 7), 'soft_child_backpack': cloth((.15, .45, .40), 8)}
