# A cardboard box table, three cards, and money that is about to change hands.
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
    soft(m, -.45, .45, -.32, .32, 0, .82, 'flat_card_box', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .02, .006)
    slab(m, (-.48, -.35, .82), (.96, 0, 0), (0, .70, 0), (0, 0, .018), 'flat_card_box', r=(.5, .5, 1, 1))
    for i, (x, a) in enumerate(((-.26, .2), (0, -.1), (.26, .35))):
        slab(m, (x - .065, -.10, .845), (.13, a * .1, 0), (-a * .1, .19, .006), (0, 0, .006), 'flat_playing_cards', r=(i / 3, 0, (i + 1) / 3, 1))
    for i in range(5): slab(m, (.28 + .01 * i, .18, .845 + .005 * i), (.15, .01, 0), (0, .07, 0), (0, 0, .004), 'soft_card_bills', r=(0, 0, 1, 1))
    soft(m, -.75, -.52, .10, .32, .02, .28, 'soft_card_bag', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .04, .02)
def paint():
    box = np.full((256, 256, 3), (.62, .50, .36), 'f4') * (.84 + .24 * noise(256, 256, [(20, 1), (3, .6)], 5))[..., None]
    box[120:136] *= .72; box[:, 124:132] *= .88
    pic = Image.new('RGB', (512, 256), (250, 248, 244)); d = ImageDraw.Draw(pic)
    for i in range(3):
        x = i * 171; d.rounded_rectangle((x + 8, 8, x + 163, 248), 18, outline=(180, 180, 180), width=4)
        if i == 1:
            d.text((x + 22, 18), 'Q', font=font(48), fill=(190, 35, 45)); d.polygon((x + 85, 70, x + 125, 128, x + 85, 190, x + 45, 128), fill=(190, 35, 45))
        else:
            d.rectangle((x + 18, 18, x + 153, 238), fill=(35, 60, 140))
            for a in range(10):
                for b in range(14): d.ellipse((x + 28 + a * 12, 28 + b * 15, x + 34 + a * 12, 34 + b * 15), fill=(220, 225, 245))
    return {'flat_card_box': box, 'flat_playing_cards': pic, 'soft_card_bills': np.full((128, 128, 3), (.58, .66, .54), 'f4'),
            'soft_card_bag': np.full((128, 128, 3), (.14, .14, .16), 'f4')}
