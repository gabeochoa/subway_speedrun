# An open newspaper and a paperback, held in the lap of somebody sitting on a bench.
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

def news(m):
    for s in (-1, 1):
        slab(m, (0, -.20, .62), (s * .28, .045, .015), (0, -.10, .38), (0, -.005, 0), 'flat_bench_paper', r=(0 if s < 0 else .5, 0, .5 if s < 0 else 1, 1))
def book(m):
    for s in (-1, 1):
        slab(m, (0, -.24, .60), (s * .115, .02, .01), (0, -.07, .20), (0, -.008, 0), 'flat_bench_book', r=(0, 0, 1, 1))
    slab(m, (-.01, -.235, .595), (.02, 0, 0), (0, -.07, .20), (0, -.012, 0), 'flat_bench_cover', r=(0, 0, 1, 1))
def build(m): news(m)
PIECES = {'bench_book': book}
def paint():
    pic = Image.new('RGB', (512, 512), (236, 234, 228)); d = ImageDraw.Draw(pic)
    d.text((24, 18), 'THE DAILY RIDE', font=font(34), fill=(24, 24, 28)); d.rectangle((0, 70, 512, 76), fill=(24, 24, 28))
    d.text((24, 92), 'City digs out', font=font(42), fill=(24, 24, 28)); d.rectangle((24, 152, 230, 280), fill=(150, 164, 178))
    for i in range(7): d.rectangle((38 + i * 26, 210 - (i % 3) * 20, 58 + i * 26, 280), fill=(92, 106, 124))
    for x in (24, 140, 280, 396):
        for j in range(26): d.rectangle((x, 300 + j * 8 if x < 200 else 96 + j * 15, x + 102, 304 + j * 8 if x < 200 else 102 + j * 15), fill=(168, 168, 170))
    book = Image.new('RGB', (256, 256), (242, 238, 228)); e = ImageDraw.Draw(book)
    for j in range(22): e.rectangle((18, 22 + j * 10, 238 - (j % 5) * 12, 27 + j * 10), fill=(150, 148, 142))
    return {'flat_bench_paper': pic, 'flat_bench_book': book, 'flat_bench_cover': np.full((128, 128, 3), (.14, .28, .30), 'f4')}
