# Buckets, a real snare on a stand, a bass bucket, sticks, and the tip bucket they all share.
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

def bucket(m, x, d, c, h=.38, r=.16):
    lathe(m, x, d, [(r * .88, .01), (r, .04), (r * 1.05, h - .04), (r * 1.10, h)], 'flat_drum_buckets', (c / 4, 0, c / 4 + .25, 1), 20)
    lathe(m, x, d, [(r * 1.10, h), (.01, h + .006)], 'soft_drum_heads', (0, 0, 1, 1), 20)
def build(m):
    bucket(m, -1.25, 0, 0); bucket(m, -.88, .18, 1, .34, .15); bucket(m, -1.55, .30, 2, .30, .14)
    # crate the bucket player sits on
    soft(m, -1.45, -1.05, .55, .90, 0, .34, 'flat_drum_crate', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .02, .002)
    # snare on a stand
    for a in (0, 2.1, 4.2): rod(m, (0, .12, .48), (.30 * math.cos(a), .12 + .30 * math.sin(a), .01), .010, 'brushed', 7)
    rod(m, (0, .12, .40), (0, .12, .68), .014, 'brushed', 8)
    lathe(m, 0, .12, [(.19, .68), (.20, .70), (.20, .84), (.19, .86)], 'shiny_snare', (0, 0, 1, 1), 24)
    lathe(m, 0, .12, [(.19, .865), (.01, .872)], 'soft_drum_heads', (0, 0, 1, 1), 24)
    # bass bucket on its side, and sticks everywhere
    f = len(m.p); bucket(m, 1.15, .10, 3, .48, .21); tilt(m, f, .10, .24, 1.35)
    for x, d, h, a in ((-1.2, -.05, .40, .4), (-.05, .05, .88, -.5), (.08, .18, .88, .9), (1.0, -.18, .03, .2)):
        rod(m, (x, d, h), (x + .34 * math.cos(a), d + .34 * math.sin(a), h + .02), .008, 'wood', 7, r2=.005)
    bucket(m, .55, -.42, 1, .30, .15)
    for i in range(6):
        a = i * 2.2; slab(m, (.55 + .06 * math.cos(a) - .07, -.42 + .06 * math.sin(a), .30 + .007 * i), (.14, .03, .008), (0, .06, 0), (0, 0, -.003), 'soft_drum_bills', r=(0, 0, 1, 1))
    slab(m, (-.42, -.48, 0), (.84, 0, 0), (0, .04, .46), (0, .015, 0), 'flat_drum_sign', r=(0, 0, 1, 1))
def paint():
    a = np.zeros((256, 512, 3), 'f4')
    for i, c in enumerate(((.85, .35, .08), (.90, .90, .88), (.10, .25, .60), (.15, .15, .17))): a[:, i * 128:(i + 1) * 128] = c
    a *= (.82 + .26 * noise(256, 512, [(18, 1), (3, .6)], 5))[..., None]; a[30:44] *= .7; a[200:] *= .75
    heads = np.full((128, 128, 3), (.88, .86, .80), 'f4') * (.82 + .2 * noise(128, 128, [(10, 1)], 4))[..., None]
    crate = Image.new('RGB', (128, 128), (30, 50, 90)); d = ImageDraw.Draw(crate)
    for i in range(5): d.rectangle((8 + i * 24, 14, 22 + i * 24, 114), fill=(16, 28, 55)); d.rectangle((8, 14 + i * 24, 120, 28 + i * 24), fill=(42, 68, 120))
    sign = Image.new('RGB', (256, 128), (176, 142, 100)); e = ImageDraw.Draw(sign)
    e.text((22, 22), '42ND ST', font=font(38), fill=(35, 30, 28)); e.text((22, 68), 'DRUMLINE', font=font(38), fill=(35, 30, 28))
    bills = Image.new('RGB', (128, 128), (150, 168, 140)); f = ImageDraw.Draw(bills); f.rectangle((4, 4, 124, 124), outline=(70, 92, 66), width=4)
    snare = np.full((128, 256, 3), (.65, .68, .72), 'f4'); snare[:, ::32] *= .45; snare[:14] *= .5; snare[-14:] *= .5
    return {'flat_drum_buckets': a, 'soft_drum_heads': heads, 'flat_drum_crate': crate, 'flat_drum_sign': sign, 'soft_drum_bills': bills, 'shiny_snare': snare}
def hear():
    sr = 48000; bpm = 120; step = 60 / bpm / 4; bars = 8; total = int(step * 16 * bars * sr); x = np.zeros(total + sr, 'f8'); r = np.random.default_rng(21)
    def add(t, y, g=1.):
        i = int(t * sr); x[i:i + len(y)] += y * g
    def hit(dur, decay, lo=0, tone=0):
        y = r.normal(0, 1, int(dur * sr)); y = np.convolve(y, np.ones(1 + lo) / (1 + lo), 'same'); t = np.arange(len(y)) / sr
        if tone: y = y * .6 + np.sin(2 * np.pi * tone * t) * np.exp(-t * decay * .7)
        return y * np.exp(-t * decay) * np.minimum(1, t * 900)
    snare = lambda: hit(.18, 26, 1, 185); bucket = lambda f: hit(.16, 20, 5, f)
    for bar in range(bars):
        for s in range(16):
            n = bar * 16 + s; t = n * step
            if s in (0, 6, 8, 14): add(t, bucket(72), .9)                       # bass bucket
            if s in (4, 12) or (bar % 2 and s in (11, 15)): add(t, snare(), .8)
            if s % 2 == 0: add(t, bucket(150 if s % 8 < 4 else 118), .42)
            if s in (3, 7, 11, 15): add(t + step * .08, bucket(190), .22)
            if bar in (3, 7) and s >= 8:                                         # the roll everybody waits for
                for k in range(3): add(t + k * step / 3, snare(), .25 + .05 * (s - 8))
            if bar % 4 == 2 and s in (2, 10): add(t, hit(.10, 60), .3)           # rim
    x = x[:total] + np.roll(x[:total], int(sr * .08)) * .16 + np.roll(x[:total], int(sr * .19)) * .08
    x = np.tanh(x * 1.1); x /= max(np.abs(x).max(), 1e-6); x *= .85
    return {'drum_line.ogg': np.stack([x, np.roll(x, 53) * .97], 1).astype('f4')}
