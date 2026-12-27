# An electric violin held low between phrases, a small amp, and a case.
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
    soft(m, -.28, .28, .05, .30, .02, .48, 'flat_violin_amp', (0, 0, 1, 1), (.7, 0, 1, 1), (.7, 0, 1, 1), .025, .004)
    for i in range(5): ball(m, (-.16 + i * .08, .04, .44), (.018, .012, .018), 'brushed', (0, 0, 1, 1), 8, 7)
    soft(m, -.85, -.35, -.35, -.05, .02, .14, 'soft_busker_case', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .06, .01)
    for i in range(6):
        a = i * 2.2; slab(m, (-.60 + .08 * math.cos(a) - .07, -.20 + .06 * math.sin(a), .14 + .006 * i), (.14, .02, 0), (0, .06, 0), (0, 0, .004), 'soft_violin_bills', r=(0, 0, 1, 1))
    ribbon(m, [(0, .10, .45), (.25, -.10, .08), (.05, -.35, .03), (-.20, -.15, .05)], .018, 'car_dark', (0, 0, 1, 1))
def violin(m):
    # origin back; skeletal electric violin across the front, bow down
    ball(m, (-.12, -.30, -.05), (.16, .045, .20), 'shiny_electric_violin', (0, 0, 1, 1), 18, 12)
    rod(m, (-.05, -.30, .08), (.28, -.32, .34), .025, 'shiny_electric_violin', 10, r2=.018)
    ball(m, (.32, -.32, .38), (.045, .035, .055), 'car_dark', (0, 0, 1, 1), 10, 8)
    for s in (-1, 1): rod(m, (-.12 + s * .025, -.35, -.18), (.30 + s * .012, -.35, .37), .003, 'brushed', 5)
    rod(m, (.25, -.28, -.35), (-.05, -.38, .18), .006, 'wood', 7)
PIECES = {'violin_held': violin}
def paint():
    amp = Image.new('RGB', (256, 256), (25, 25, 30)); d = ImageDraw.Draw(amp)
    d.rectangle((15, 55, 165, 240), fill=(55, 52, 48))
    for i in range(18): d.line((20, 62 + i * 10, 160, 62 + i * 10), fill=(30, 29, 27), width=3); d.line((24 + i * 8, 58, 24 + i * 8, 238), fill=(72, 68, 62), width=2)
    d.rectangle((180, 0, 256, 256), fill=(20, 20, 24))
    return {'flat_violin_amp': amp, 'soft_busker_case': np.full((128, 128, 3), (.12, .10, .14), 'f4'),
            'shiny_electric_violin': np.full((128, 128, 3), (.65, .10, .18), 'f4'), 'soft_violin_bills': np.full((128, 128, 3), (.58, .66, .54), 'f4')}
def hear():
    sr = 48000; total = int(20 * sr); x = np.zeros(total + sr, 'f8')
    notes = [293.7, 349.2, 440, 587.3, 523.3, 440, 349.2, 293.7, 261.6, 293.7, 349.2, 440, 392, 349.2, 293.7, 220]
    durs = [1.2, .7, .7, 1.6, 1.0, .7, .7, 1.6, 1.0, .6, .6, 1.4, 1.0, .7, 1.2, 2.0]
    t = 0.
    for f, dur in zip(notes, durs):
        tt = np.arange(int((dur + .25) * sr)) / sr
        vib = 1 + .008 * np.sin(2 * np.pi * 5.6 * tt) * np.minimum(1, np.maximum(0, tt - .25) * 2)
        ph = 2 * np.pi * np.cumsum(f * vib) / sr; y = np.zeros(len(tt))
        for k in range(1, 16): y += np.sin(k * ph + k) / k ** 1.15 * np.exp(-k / 18)
        y *= np.minimum(1, tt * 9) * np.exp(-np.maximum(0, tt - dur + .18) * 5)
        # amp reverb is part of the instrument down here
        for delay, g in ((0, 1), (.18, .30), (.36, .16), (.54, .08)):
            i = int((t + delay) * sr); x[i:i + len(y)] += y * g * .32
        t += dur
    x = x[:total]
    for delay, g in ((.09, .18), (.22, .10)): x += np.roll(x, int(sr * delay)) * g
    x /= max(np.abs(x).max(), 1e-6); x *= .82
    return {'electric_violin.ogg': np.stack([x, np.roll(x, 61) * .97], 1).astype('f4')}
