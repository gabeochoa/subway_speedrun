# A tenor saxophone in worn brass, hanging from its strap, with the open case that goes with it.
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
def build(m):
    brass = 'steel_sax_brass'; r = (0, 0, 1, 1)
    # main tube running down across the body, then the bow at the bottom and the bell coming back up
    top, bot = (.10, -.26, .18), (-.02, -.30, -.42)
    rod(m, top, bot, .026, brass, 14, rr=r, r2=.030)
    pts = [(-.02 - .10 * math.sin(a), -.30, -.42 - .055 * math.sin(a * .9) + .10 * (1 - math.cos(a)) * .4) for a in np.linspace(0, 1.6, 7)]
    bow = [bot, (-.07, -.31, -.50), (-.15, -.31, -.52), (-.21, -.30, -.47), (-.23, -.29, -.38)]
    for p, q in zip(bow, bow[1:]): rod(m, p, q, .030, brass, 14, rr=r)
    rod(m, (-.23, -.29, -.38), (-.25, -.30, -.24), .032, brass, 14, rr=r, r2=.045)
    # bell, flared and facing forward
    k = len(m.p); lathe(m, -.25, -.30, [(.045, -.26), (.060, -.20), (.085, -.15), (.115, -.115), (.122, -.105)], brass, r, 22)
    disc(m, (-.25, -.30, -.125), .105, 'car_dark', r, 22)
    tilt(m, k, -.30, -.24, -.55)
    # neck curving up to the mouth, and the mouthpiece
    neck = [top, (.13, -.28, .26), (.11, -.30, .33), (.06, -.295, .375), (.015, -.27, .385)]
    for p, q in zip(neck, neck[1:]): rod(m, p, q, .013, brass, 10, rr=r, r2=.010)
    rod(m, (.015, -.27, .385), (-.01, -.235, .375), .009, 'car_dark', 8, r2=.006)
    # keys down the tube, pearl touches and guards
    for i in range(9):
        t = i / 8; x = .085 - .10 * t; h = .10 - .44 * t
        disc(m, (x, -.335, h), .020, brass, r, 12)
        m.box(x - .006, x + .006, -.345, -.335, h - .006, h + .006, 'flat_sax_pearl', r=(0, 0, 1, 1))
        rod(m, (x + .035, -.285, h + .03), (x + .005, -.325, h), .0035, brass, 6, rr=r)
    rod(m, (.135, -.275, .14), (.025, -.285, -.38), .004, brass, 6, rr=r)                # hinge rod
    # neck strap
    ribbon(m, [(-.07, -.16, .34), (.0, -.24, .12), (.05, -.27, -.02)], .030, 'car_dark', (0, 0, 1, 1), (1, 0, 0))
    ribbon(m, [(.09, -.15, .34), (.07, -.23, .12), (.05, -.27, -.02)], .030, 'car_dark', (0, 0, 1, 1), (1, 0, 0))
def case(m):
    # open case on the floor in front, with coins and a few bills in the velvet
    m.box(-.42, .42, -.95, -.58, 0, .07, 'soft_sax_case', r=(0, 0, .5, 1))
    m.box(-.39, .39, -.92, -.61, .07, .085, 'soft_sax_velvet', r=(0, 0, 1, 1))
    k = len(m.p); m.box(-.42, .42, -.60, -.56, 0, .38, 'soft_sax_case', r=(0, 0, .5, 1)); tilt(m, k, -.58, .05, .28)
    m.box(-.08, .08, -.97, -.94, .03, .07, 'car_dark', scale=.1)
    r2 = np.random.default_rng(4)
    for _ in range(18): disc(m, (float(r2.uniform(-.32, .32)), float(r2.uniform(-.88, -.66)), .090), .013, 'brushed', (0, 0, 1, 1), 10)
    for x, d, a in ((-.18, -.76, .4), (.14, -.82, -.3), (.02, -.70, .9)):
        k = len(m.p); m.box(x - .078, x + .078, d - .033, d + .033, .088, .093, 'flat_sax_bill', r=(0, 0, 1, 1)); sway(m, k, x, d, a)
PIECES = {'sax_case': case}
def paint():
    a = np.full((256, 256, 3), (.72, .52, .18), 'f4')
    a *= (.82 + .28 * noise(256, 256, [(30, 1), (7, .6), (3, .3)], 6))[..., None]        # lacquer worn through in places
    r = np.random.default_rng(6)
    for _ in range(60): i, j = r.integers(0, 240), r.integers(0, 250); a[j:j+4, i:i+14] *= (.72, .68, .8)
    case = np.full((256, 256, 3), (.07, .07, .08), 'f4') * (.85 + .25 * noise(256, 256, [(12, 1), (3, .6)], 3))[..., None]
    velvet = np.full((128, 128, 3), (.30, .07, .12), 'f4') * (.8 + .35 * noise(128, 128, [(9, 1)], 7))[..., None]
    bill = Image.new('RGB', (128, 128), (196, 204, 186)); d = ImageDraw.Draw(bill)
    d.rectangle((4, 4, 124, 124), outline=(90, 112, 92), width=3); d.ellipse((44, 34, 84, 94), outline=(90, 112, 92), width=3)
    d.text((10, 10), '5', font=font(22), fill=(70, 92, 74)); d.text((104, 96), '5', font=font(22), fill=(70, 92, 74))
    return {'steel_sax_brass': a, 'soft_sax_case': case, 'soft_sax_velvet': velvet, 'flat_sax_bill': bill, 'flat_sax_pearl': np.full((128, 128, 3), (.88, .86, .82), 'f4')}
def hear():
    # A slow tune of his own in D minor, played with breath and a little vibrato, and the hall answering back.
    sr = 48000; beat = 60 / 72; total = int(sr * beat * 48); x = np.zeros(total, 'f8'); r = np.random.default_rng(31)
    # (semitones from D3, beats)  a sixteen-bar-shaped phrase that comes home
    tune = [(12,2),(15,1),(17,1),(19,3),(17,1),(15,2),(12,2),(10,1),(12,3),(None,1),(12,1),(15,1),(19,2),(22,1),(20,2),(19,1),(17,2),(15,2),(17,1),(15,1),(12,4),(None,2),(8,1),(10,1),(12,2),(15,1),(13,2),(12,4)]
    def note(at, semi, beats, v=.8):
        dur = beats * beat; t = np.arange(int(sr * (dur + .35))) / sr; f0 = 146.83 * 2 ** (semi / 12)
        vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .25) / .4, 0, 1)
        ph = 2 * np.pi * np.cumsum(f0 * vib * (1 - .004 * np.exp(-t * 14))) / sr       # pitch settles as the breath does
        s = sum(np.sin(ph * k + .3 * np.sin(ph)) * a for k, a in ((1,1),(2,.55),(3,.34),(4,.20),(5,.13),(6,.07),(7,.05),(8,.03)))
        breath = np.convolve(r.normal(0, 1, len(t)), np.ones(24) / 24, 'same') * .16
        env = np.clip(t / .07, 0, 1) ** .7 * np.exp(-np.clip(t - dur + .08, 0, None) * 7) * (1 - .18 * np.clip(t / max(dur, .1), 0, 1))
        s = (s * .55 + breath * np.exp(-t * 3)) * env * v
        i = int(at * sr) % total
        while len(s): j = min(len(s), total - i); x[i:i+j] += s[:j]; s, i = s[j:], 0
    at = 0.
    for semi, beats in tune:
        if semi is not None: note(at, semi, beats, .82 if beats >= 2 else .70)
        at += beats * beat
    # the mezzanine: early reflections off tile, then a long quiet tail
    y = x.copy()
    for delay, g in ((.043, .30), (.089, .22), (.17, .15), (.34, .09), (.68, .05), (1.2, .025)): y += np.roll(x, int(sr * delay)) * g
    y = y / max(np.abs(y).max(), 1e-6) * .80
    return {'sax_tune.ogg': np.stack([y, np.roll(y, 211) * .97], 1).astype('f4')}
