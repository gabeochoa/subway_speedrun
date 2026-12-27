# A paper subway map opened out, with the creases in it, and the suitcase parked beside its owners.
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
    # map held low between two people, folded in panels
    for i in range(5):
        x = -.30 + i * .12; slab(m, (x, -.34 + .025 * (i % 2), .82), (.12, .025 if i % 2 else -.025, .01), (0, -.06, .42), (0, -.004, 0), 'flat_paper_map', r=(i / 5, 0, (i + 1) / 5, 1))
    # spinner suitcase standing beside them, handle up
    soft(m, .48, .84, -.08, .16, .07, .68, 'shiny_tourist_case', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .04, .008)
    for s in (-1, 1):
        rod(m, (.66 + s * .085, .12, .62), (.66 + s * .085, .16, 1.02), .009, 'brushed', 8)
        ball(m, (.66 + s * .13, .02, .035), (.035, .025, .035), 'car_dark', (0, 0, 1, 1), 10, 7)
        ball(m, (.66 + s * .13, .10, .035), (.035, .025, .035), 'car_dark', (0, 0, 1, 1), 10, 7)
    rod(m, (.545, .16, 1.025), (.775, .16, 1.025), .015, 'car_dark', 9)
    ribbon(m, [(.80, .10, .66), (.88, .14, .56), (.85, .18, .48)], .06, 'flat_paper_map', (.8, .8, 1, 1), (0, 1, 0))
def paint():
    pic = Image.new('RGB', (512, 512), (238, 236, 228)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, 512, 54), fill=(20, 40, 90)); d.text((20, 10), 'SUBWAY MAP', font=font(36), fill=(250, 250, 248))
    # rivers first, then the lines everybody is trying to follow
    d.line([(120, 70), (150, 200), (130, 340), (170, 512)], fill=(170, 200, 220), width=42)
    d.line([(360, 70), (330, 220), (380, 380), (340, 512)], fill=(170, 200, 220), width=34)
    lines = [((210, 60), (230, 220), (210, 400), (250, 512), (200, 40, 40)), ((250, 60), (260, 240), (300, 400), (280, 512), (30, 120, 70)),
             ((0, 300), (180, 290), (340, 310), (512, 280), (160, 160, 165)), ((180, 60), (200, 200), (160, 360), (120, 512), (240, 190, 30)),
             ((300, 60), (290, 180), (360, 300), (470, 360), (40, 70, 170)), ((0, 140), (160, 180), (320, 170), (512, 120), (150, 90, 40))]
    for *pts, c in lines:
        d.line(pts, fill=c, width=9)
        for x, y in pts: d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(250, 250, 248), outline=(40, 40, 46), width=3)
    for x, y, t in ((232, 292, '14 St'), (180, 120, 'Times Sq'), (300, 430, 'Brooklyn'), (390, 150, 'Queens')): d.text((x, y), t, font=font(19), fill=(50, 50, 58))
    case = np.full((128, 128, 3), (.10, .16, .34), 'f4') * (.9 + .15 * noise(128, 128, [(16, 1)], 3))[..., None]
    return {'flat_paper_map': pic, 'shiny_tourist_case': case}
