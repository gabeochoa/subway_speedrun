# A bucket drummer's kit in the corridor east: three five-gallon buckets turned over, the crate he sits on, and a cup for tips.
def lathe(m, cx, cd, profile, mat, r, n=24, flip=False, rot=0.):
    secs = [[(cx + math.cos(2 * math.pi * j / n + rot) * rad, cd + math.sin(2 * math.pi * j / n + rot) * rad, h) for rad, h in profile] for j in range(n + 1)]
    lo, hi = profile[0][1], profile[-1][1]
    def v(h): t = (h - lo) / max(hi - lo, 1e-6); return r[1] + (t if flip else 1 - t) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][1]), r[2], v(profile[k][1])), None) for k in range(len(profile) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
def bucket(m, cx, cd, r, top, h=.37, rot=0.):
    lathe(m, cx, cd, [(.157, .004), (.162, .018), (.158, .034), (.146, .055), (.133, h - .025), (.128, h - .008), (.121, h)] , 'flat_bucket_drums', r, flip=True, rot=rot)
    disc(m, (cx, cd, h), .121, 'flat_bucket_drums', top, 24)
    disc(m, (cx, cd, h + .002), .095, 'flat_bucket_drums', top, 24)
def build(m):
    Q = lambda i, j: (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2)
    # the crate he sits on, with a board over the top where the plastic has given up
    m.box(-.19, .19, -.12, .26, .015, .40, 'flat_bucket_drums', r=Q(1, 1))
    for x in (-.19, .19):
        for d in (-.12, .26): m.box(x - .018, x + .018, d - .018, d + .018, 0, .415, 'car_dark', scale=.3)
    m.box(-.205, .205, -.135, .275, .40, .435, 'car_dark', scale=.4)
    m.box(-.19, .20, -.10, .25, .435, .458, 'wood', scale=.5)
    # buckets in a semicircle, close enough to reach and far enough that his feet have somewhere to go
    bucket(m, -.47, -.48, Q(0, 0), (.40, .03, .48, .11), rot=2.4)
    bucket(m, .47, -.44, Q(1, 0), (.90, .03, .98, .11), .355, rot=1.7)
    bucket(m, .02, -.86, Q(0, 1), (.40, .53, .48, .61), .34, rot=3.0)
    # a paint can for the high sound, on its side against the far bucket
    lathe(m, -.32, -.82, [(.082, .005), (.086, .02), (.082, .17), (.078, .19)], 'steel', (0, 0, 1, 1), 18)
    disc(m, (-.32, -.82, .19), .078, 'brushed', (0, 0, 1, 1), 18)
    # sticks, one resting on each near bucket
    rod(m, (-.16, -.34, .60), (-.45, -.50, .39), .008, 'wood', 7, r2=.005)
    rod(m, (.17, -.34, .61), (.46, -.46, .375), .008, 'wood', 7, r2=.005)
    # tip cup out front, heavy enough with coins that it does not blow over
    lathe(m, .58, -.92, [(.052, 0), (.058, .012), (.075, .15), (.079, .165)], 'flat_bucket_sign', (.52, .05, .95, .48), 18)
    disc(m, (.58, -.92, .145), .068, 'car_dark', (0, 0, 1, 1), 18)
    for x, d in ((.56, -.90), (.60, -.94), (.58, -.88), (.545, -.94)): disc(m, (x, d, .150), .013, 'steel', (0, 0, 1, 1), 10)
    # cardboard leaning on the crate, and his bag behind him against the wall
    slab(m, (-.52, -.06, .01), (.34, -.03, 0), (.02, .10, .26), (0, -.008, 0), 'flat_bucket_sign', r=(0, 0, .5, .5))
    ball(m, (-.58, .20, .13), (.23, .14, .14), 'soft_bucket_drums', (0, 0, 1, 1), 14, 8, wobble=.05, seed=7, flat=.7)
    rod(m, (-.68, .16, .30), (-.42, .18, .34), .014, 'car_dark', 6)
def paint():
    a = np.zeros((512, 512, 3), 'f4')
    def fill(x, y, w, h, c): a[y:y+h, x:x+w] = c
    # three buckets: white paint bucket, blue, and the orange one everybody has
    for (x, y, c) in ((0, 0, (.82, .81, .78)), (256, 0, (.10, .22, .48)), (0, 256, (.78, .32, .07))):
        fill(x, y, 256, 256, c)
        a[y:y+256, x:x+256] *= (.86 + .18 * noise(256, 256, [(60, 1), (11, .5), (3, .25)], x + y + 3))[..., None]
        a[y:y+80, x:x+256] *= np.linspace(.70, 1, 80)[:, None, None]          # kicked and dirty at the bottom
        r = np.random.default_rng(x + 9)
        for _ in range(90):                                                            # scuffs and stick marks
            i, j, l = r.integers(0, 240), r.integers(0, 250), int(r.integers(3, 26)); a[y+j:y+j+2, x+i:x+i+l] *= r.uniform(.45, .8)
        a[y+18:y+24, x:x+256] *= .82; a[y+30:y+34, x:x+256] *= .9                      # moulded rings
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((28, 78, 150, 148), fill=(38, 74, 130)); d.text((40, 88), 'FLAT', font=font(30), fill=(238, 238, 232)); d.text((40, 122), 'WHITE  5 GAL', font=font(14), fill=(210, 220, 232))
    d.rectangle((286, 84, 398, 138), fill=(225, 228, 230)); d.text((298, 96), 'JOINT', font=font(24), fill=(30, 60, 110)); d.text((298, 122), 'COMPOUND', font=font(12), fill=(90, 100, 115))
    # crate: dark plastic grid with the holes actually dark
    d.rectangle((256, 256, 512, 512), fill=(40, 44, 54))
    for i in range(7):
        for j in range(7): d.rounded_rectangle((266 + i * 35, 266 + j * 35, 292 + i * 35, 292 + j * 35), 5, fill=(8, 9, 12), outline=(74, 80, 94), width=3)
    sign = Image.new('RGB', (256, 256), (158, 122, 82)); e = ImageDraw.Draw(sign)
    for k in range(46): e.line((0, k * 3, 128, k * 3 - 2), fill=(146, 112, 74), width=1)
    e.rectangle((0, 0, 128, 128), outline=(120, 92, 60), width=4)
    e.text((14, 28), 'THANK', font=font(30), fill=(42, 36, 30)); e.text((34, 68), 'YOU', font=font(30), fill=(42, 36, 30))
    e.rectangle((133, 13, 243, 123), fill=(232, 230, 224)); e.rectangle((133, 52, 243, 84), fill=(150, 48, 36))
    bag = np.full((128, 128, 3), (.16, .20, .16), 'f4') * (.8 + .35 * noise(128, 128, [(24, 1), (5, .4)], 6))[..., None]
    return {'flat_bucket_drums': pic, 'flat_bucket_sign': sign, 'soft_bucket_drums': bag}
def hear():
    # Eight bars on plastic at 104, played like a kit: the far bucket is the kick, the rim is the snare, the can keeps time.
    sr, beat = 48000, 60 / 104; bars = 8; total = int(sr * beat * 4 * bars); x = np.zeros(total + sr, 'f8'); r = np.random.default_rng(19)
    def hit(at, kind, v):
        t = np.arange(int(sr * .45)) / sr; n = r.normal(0, 1, len(t))
        if kind == 'kick': s = np.sin(2 * np.pi * np.cumsum(118 * np.exp(-t * 9) + 62) / sr) * np.exp(-t * 13) + np.sin(2 * np.pi * 214 * t) * np.exp(-t * 42) * .35 + n * np.exp(-t * 260) * .5
        elif kind == 'snare': s = (n - np.roll(n, 3)) * np.exp(-t * 46) * .8 + np.sin(2 * np.pi * 1860 * t) * np.exp(-t * 90) * .55 + np.sin(2 * np.pi * 2730 * t) * np.exp(-t * 140) * .35 + np.sin(2 * np.pi * 330 * t) * np.exp(-t * 55) * .4
        elif kind == 'can': s = (n - np.roll(n, 1)) * np.exp(-t * 190) * .45 + np.sin(2 * np.pi * 4300 * t) * np.exp(-t * 220) * .25 + np.sin(2 * np.pi * 6100 * t) * np.exp(-t * 300) * .14
        elif kind == 'side': s = np.sin(2 * np.pi * (296 if r.random() < .5 else 248) * t) * np.exp(-t * 34) * .8 + n * np.exp(-t * 300) * .45 + np.sin(2 * np.pi * 920 * t) * np.exp(-t * 90) * .25
        else: s = n * np.exp(-t * 500) * .7 + np.sin(2 * np.pi * 1240 * t) * np.exp(-t * 160) * .4   # a ghost note with the stick tip
        i = int(at * sr) % total; s = s * v
        for k in range(0, len(s), total - i if total - i else total):
            j = min(len(s) - k, total - i); x[i:i+j] += s[k:k+j]; i = 0
    for bar in range(bars):
        b = bar * 4 * beat; fill_bar = bar in (3, 7)
        for s16 in range(16):
            t = b + s16 * beat / 4 + (beat * .035 if s16 % 2 else 0) + r.normal(0, .002)
            hit(t, 'can', (.34 if s16 % 4 == 0 else .20 if s16 % 2 == 0 else .11) * r.uniform(.85, 1.1))
            if s16 in (0, 7, 10) or (bar % 2 and s16 == 6) or (fill_bar and s16 in (12, 14)): hit(t, 'kick', r.uniform(.85, 1.0))
            if s16 in (4, 12) and not (fill_bar and s16 == 12): hit(t, 'snare', r.uniform(.9, 1.05))
            if s16 in (3, 11, 15): hit(t, 'ghost', .22)
            if s16 == 14 and not fill_bar: hit(t, 'side', .45)
            if fill_bar and s16 >= 12: hit(t, 'side' if s16 % 2 else 'snare', .45 + (s16 - 12) * .13)
            if bar == 5 and s16 in (8, 9, 10, 11): hit(t, 'side', .38 + (s16 - 8) * .08)
    x = x[:total]
    for delay, g in ((.071, .16), (.143, .10), (.31, .05)): x += np.roll(x, int(sr * delay)) * g   # the corridor answers back
    x = x / max(np.abs(x).max(), 1e-6) * .82; return {'bucket_drums.ogg': np.stack([x, np.roll(x, 37) * .96], 1).astype('f4')}
