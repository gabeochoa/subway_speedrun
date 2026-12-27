# A pizza box carried flat on one hand, the way you carry a pizza if you mean it. The pizzerias are made up.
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
def pizza(q, stack=1):
    def build(m):
        r = ((q % 2) / 2, (q // 2) / 2, (q % 2) / 2 + .5, (q // 2) / 2 + .5)
        for i in range(stack):
            h = .015 + i * .048; k = len(m.p)
            m.box(-.205, .205, -.205, .205, h, h + .045, 'flat_pizza_box', r=(r[0], r[3] - .06, r[2], r[3]), faces={'h+': r, 'h-': (r[0], r[3] - .06, r[2], r[3])})
            if i: sway(m, k, 0, 0, .07)
    return build
def build(m): pizza(0)(m)
PIECES = {'pizza_box_red': pizza(1), 'pizza_boxes_two': pizza(2, 2)}
def paint():
    pic = Image.new('RGB', (1024, 1024), (238, 232, 222)); d = ImageDraw.Draw(pic)
    shops = [('SALVATORE', 'PIZZERIA', (170, 36, 30)), ('NONNA ROSA', 'PIZZA', (30, 90, 60)), ('FOURTH AVE', 'SLICES', (36, 44, 90)), ('', '', (0, 0, 0))]
    for q, (name, what, ink) in enumerate(shops[:3]):
        x, y = (q % 2) * 512, (q // 2) * 512
        d.rectangle((x, y, x + 512, y + 512), fill=(240, 234, 224))
        for i in range(12): d.rectangle((x + i * 46, y, x + i * 46 + 22, y + 26), fill=ink); d.rectangle((x + i * 46, y + 486, x + i * 46 + 22, y + 512), fill=ink)
        d.ellipse((x + 156, y + 90, x + 356, y + 290), outline=ink, width=7)
        d.ellipse((x + 176, y + 110, x + 336, y + 270), fill=(232, 190, 120))
        import random; rng = random.Random(q)
        for _ in range(14):
            cx, cy = x + 256 + rng.uniform(-62, 62), y + 190 + rng.uniform(-52, 52); d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), fill=(168, 52, 40))
        d.text((x + 256 - d.textlength(name, font=font(52)) / 2, y + 316), name, font=font(52), fill=ink)
        d.text((x + 256 - d.textlength(what, font=font(30)) / 2, y + 382), what, font=font(30), fill=ink)
        d.text((x + 256 - d.textlength('HOT  -  KEEP FLAT', font=font(20)) / 2, y + 436), 'HOT  -  KEEP FLAT', font=font(20), fill=(110, 100, 90))
        for _ in range(26):   # grease
            cx, cy = x + rng.uniform(30, 480), y + rng.uniform(30, 480); d.ellipse((cx - 22, cy - 12, cx + 22, cy + 12), fill=(228, 216, 196))
    return {'flat_pizza_box': pic.resize((512, 512), Image.LANCZOS)}
