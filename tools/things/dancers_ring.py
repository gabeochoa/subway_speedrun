# A dance crew's kit in the main hall: a scuffed linoleum mat taped at the corners, a boom box working hard, bags and the tip bucket.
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
    slab(m, (-1.7, -1.5, .012), (3.4, 0, 0), (0, 3.0, 0), (0, 0, -.012), 'soft_dance_mat', r=(0, 0, 1, 1))
    # boom box at one edge of the mat, facing the dancers
    soft(m, -.34, .34, 1.62, 1.82, .02, .40, 'flat_boombox', (0, 0, 1, 1), (.0, .75, 1, 1), (.0, .75, .25, 1), .025, .004)
    rod(m, (-.24, 1.72, .40), (-.24, 1.72, .50), .012, 'car_dark', 8); rod(m, (.24, 1.72, .40), (.24, 1.72, .50), .012, 'car_dark', 8)
    rod(m, (-.24, 1.72, .50), (.24, 1.72, .50), .014, 'car_dark', 8)
    rod(m, (.30, 1.78, .38), (.62, 1.95, .92), .004, 'brushed', 6)
    # tip bucket, white, half full of bills
    lathe(m, 1.95, 1.25, [(.13, .02), (.15, .05), (.165, .28), (.175, .30)], 'flat_boombox', (.75, .75, 1, 1), 20)
    for i in range(7):
        a = i * 2.4; slab(m, (1.95 + .07 * math.cos(a) - .07, 1.25 + .07 * math.sin(a), .30 + .008 * i), (.14, .03 * math.sin(a), .01), (-.02 * math.sin(a), .06, .005), (0, 0, -.003), 'soft_tip_bills', r=(0, 0, 1, 1))
    # gym bags and coats dumped behind the boom box
    for x, d, c in ((-.95, 1.85, 0), (.85, 1.90, 1)):
        soft(m, x - .30, x + .30, d - .14, d + .14, .02, .27, 'soft_crew_bags', (c / 2, 0, c / 2 + .5, 1), (c / 2, 0, c / 2 + .5, 1), (c / 2, 0, c / 2 + .5, 1), .09, .02)
        for s in (-1, 1): ribbon(m, [(x + s * .12, d - .12, .24), (x + s * .12, d, .36), (x + s * .12, d + .12, .24)], .03, 'car_dark', (0, 0, 1, 1))
    soft(m, -1.55, -1.05, 1.65, 2.00, .02, .14, 'soft_crew_bags', (0, .6, .5, 1), (0, .6, .5, 1), (0, .6, .5, 1), .07, .03)
def paint():
    mat = np.full((512, 512, 3), (.46, .47, .50), 'f4') * (.82 + .28 * noise(512, 512, [(28, 1), (7, .6), (2, .3)], 6))[..., None]
    pic = Image.fromarray((np.clip(mat, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    r = np.random.default_rng(4)
    for i in range(240):  # years of sneakers
        x, y = r.normal(256, 105), r.normal(256, 95); a = r.random() * 6.3; ln = r.uniform(14, 70)
        d.line((x, y, x + ln * np.cos(a), y + ln * np.sin(a)), fill=(52, 52, 56) if i % 4 else (190, 190, 192), width=int(r.uniform(1, 4)))
    d.rectangle((0, 0, 511, 511), outline=(70, 70, 74), width=8)
    for x, y in ((0, 0), (462, 0), (0, 462), (462, 462)): d.rectangle((x, y, x + 50, y + 50), fill=(150, 148, 138))
    box = Image.new('RGB', (512, 512), (34, 35, 40)); e = ImageDraw.Draw(box)
    e.rectangle((0, 0, 512, 384), fill=(42, 43, 49))
    for cx in (92, 420):
        e.ellipse((cx - 82, 120, cx + 82, 300), fill=(18, 18, 21), outline=(130, 132, 138), width=7)
        e.ellipse((cx - 55, 148, cx + 55, 272), fill=(28, 28, 33)); e.ellipse((cx - 20, 188, cx + 20, 232), fill=(70, 72, 80))
        e.ellipse((cx - 26, 34, cx + 26, 88), fill=(18, 18, 21), outline=(130, 132, 138), width=5)
    e.rectangle((196, 130, 316, 300), fill=(24, 24, 28), outline=(120, 122, 128), width=4)
    e.rectangle((214, 160, 298, 214), fill=(90, 70, 50))
    for x in (232, 280): e.ellipse((x - 13, 174, x + 13, 200), fill=(210, 208, 200))
    e.rectangle((196, 52, 316, 84), fill=(16, 40, 34)); e.text((222, 56), '112.0', font=font(28), fill=(90, 230, 170))
    for i in range(6): e.rectangle((202 + i * 19, 322, 216 + i * 19, 348), fill=(150, 152, 158))
    e.rectangle((0, 384, 512, 512), fill=(30, 30, 34)); e.rectangle((384, 384, 512, 512), fill=(225, 225, 220))
    e.text((402, 420), 'CREW', font=font(30), fill=(180, 40, 34))
    bags = np.zeros((256, 512, 3), 'f4'); bags[:, :256] = (.10, .12, .26); bags[:, 256:] = (.42, .10, .10); bags[150:, :256] = (.16, .16, .17)
    bags *= (.86 + .22 * noise(256, 512, [(12, 1), (3, .5)], 8))[..., None]
    bills = Image.new('RGB', (128, 128), (150, 168, 140)); f = ImageDraw.Draw(bills); f.rectangle((4, 4, 124, 124), outline=(70, 92, 66), width=4); f.ellipse((44, 30, 84, 98), outline=(70, 92, 66), width=3)
    return {'soft_dance_mat': pic, 'flat_boombox': box, 'soft_crew_bags': bags, 'soft_tip_bills': bills}
def hear():
    sr = 48000; bpm = 112; step = 60 / bpm / 4; bars = 8; total = int(step * 16 * bars * sr); x = np.zeros(total + sr, 'f8'); r = np.random.default_rng(12)
    def add(t, y, g=1.):
        i = int(t * sr); x[i:i + len(y)] += y * g
    def tone(f, dur, decay, harm=()):
        t = np.arange(int(dur * sr)) / sr; y = np.sin(2 * np.pi * f * t)
        for k, a in harm: y += a * np.sin(2 * np.pi * f * k * t)
        return y * np.exp(-t * decay) * np.minimum(1, t * 400)
    def noisehit(dur, decay, lo=0):
        y = r.normal(0, 1, int(dur * sr)); y = np.convolve(y, np.ones(1 + lo) / (1 + lo), 'same'); t = np.arange(len(y)) / sr
        return y * np.exp(-t * decay) * np.minimum(1, t * 800)
    bassline = [55, 0, 0, 55, 0, 0, 65.4, 0, 49, 0, 0, 49, 0, 73.4, 0, 65.4,
                55, 0, 0, 55, 0, 0, 82.4, 0, 73.4, 0, 65.4, 0, 61.7, 0, 55, 0]
    for bar in range(bars):
        for s in range(16):
            n = bar * 16 + s; t = n * step + (r.uniform(-.002, .002) if s % 2 else 0)  # a little swing in the sixteenths
            if s in (0, 7, 10) or (bar % 4 == 3 and s == 14):
                tt = np.arange(int(.32 * sr)) / sr; f = 130 * np.exp(-tt * 22) + 46
                add(t, np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 9), .95)
            if s in (4, 12): add(t, noisehit(.20, 24, 2), .8); add(t, tone(190, .12, 30), .45)
            if s % 2 == 0 or s in (15,): add(t, noisehit(.07 if s % 4 else .13, 90), .16 if s % 4 else .24)
            if s in (3, 11): add(t, noisehit(.05, 120), .08)
            f = bassline[(bar % 2) * 16 + s]
            if f: add(t, tone(f, .34, 6, ((2, .35), (3, .12))), .62)
            if bar % 2 == 0 and s in (2, 10):
                for f in (220, 261.6, 329.6): add(t, tone(f, .22, 13, ((2, .2),)), .10)
            if bar % 4 == 1 and s == 14:
                for f in (196, 233.1, 293.7): add(t, tone(f, .30, 9, ((2, .2),)), .11)
        if bar in (3, 7):  # the record gets pulled back at the end of the phrase
            t0 = (bar * 16 + 13) * step; tt = np.arange(int(step * 3 * sr)) / sr
            add(t0, np.sin(2 * np.pi * (700 + 900 * np.sin(2 * np.pi * 7 * tt)) * tt) * np.sin(np.pi * tt / tt[-1]) ** 2, .10)
    x = x[:total] + np.roll(x[:total], int(sr * .09)) * .13 + np.roll(x[:total], int(sr * .21)) * .07  # the hall
    x = np.tanh(x * 1.15); x /= max(np.abs(x).max(), 1e-6); x *= .84
    return {'dance_crew.ogg': np.stack([x, np.roll(x, 41) * .97], 1).astype('f4')}
