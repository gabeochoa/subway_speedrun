# A long wool coat, a scarf, and a folded program. The origin is the back.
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
def coat(m, mat, scarf, prog=True):
    dome(m, 0, -.125, [(.12, .11, .17), (.13, .12, .23), (.115, .105, .28)], scarf, (0, 0, 1, 1), 20)
    slab(m, (-.035, -.27, .20), (.07, 0, 0), (.01, .02, -.30), (0, -.014, 0), scarf, r=(0, 0, 1, 1))
    if prog:
        slab(m, (.20, -.30, -.28), (.15, .03, .02), (-.02, .02, .22), (0, -.010, 0), 'flat_program', r=(0, 0, .5, 1))
        slab(m, (.205, -.315, -.27), (.14, .03, .02), (-.02, .02, .20), (0, -.006, 0), 'flat_program', r=(0, 0, .5, 1))
def build(m): coat(m, 'soft_coat_black', 'soft_scarf_red')
PIECES = {'theater_navy': lambda m: coat(m, 'soft_coat_navy', 'soft_scarf_cream'),
          'theater_camel': lambda m: coat(m, 'soft_coat_camel', 'soft_scarf_red'),
          'theater_grey': lambda m: coat(m, 'soft_coat_grey', 'soft_scarf_cream', False)}
def wool(c, seed):
    a = np.full((256, 256, 3), c, 'f4') * (.86 + .22 * noise(256, 256, [(14, 1), (2, .7)], seed))[..., None]
    a[:, 124:132] *= .55  # the front opening, roughly where the wrap puts it
    for y in (70, 110, 150): a[y:y+7, 112:119] *= .35
    return a
def paint():
    pic = Image.new('RGB', (256, 256), (24, 24, 60)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, 128, 256), fill=(28, 30, 86)); d.rectangle((10, 14, 118, 58), fill=(240, 196, 70))
    d.text((24, 22), 'TONIGHT', font=font(22), fill=(24, 24, 60))
    for i in range(26): d.ellipse((16 + (i * 37) % 96, 76 + (i * 23) % 130, 20 + (i * 37) % 96, 80 + (i * 23) % 130), fill=(250, 225, 150))
    d.text((16, 196), 'THE LONG', font=font(24), fill=(245, 240, 225)); d.text((16, 222), 'INTERMISSION', font=font(19), fill=(245, 240, 225))
    d.rectangle((128, 0, 256, 256), fill=(238, 235, 228))
    for j in range(12): d.rectangle((142, 24 + j * 18, 242 - (j % 4) * 12, 29 + j * 18), fill=(165, 163, 158))
    return {'flat_program': pic, 'soft_coat_black': wool((.07, .07, .09), 3), 'soft_coat_navy': wool((.08, .11, .24), 5),
            'soft_coat_camel': wool((.55, .40, .25), 7), 'soft_coat_grey': wool((.34, .34, .37), 9),
            'soft_scarf_red': wool((.55, .10, .12), 4), 'soft_scarf_cream': wool((.82, .76, .64), 6)}
