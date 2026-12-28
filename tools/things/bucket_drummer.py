# A bucket drummer's kit in the corridor east, gathered tight round a man who is actually playing it.
# He sits low on a milk crate with real holes in it, bent over buckets that are all within a stick's
# length, and each stick is a piece of its own in one of his hands. The header moves a stick exactly
# as far as tools/people_playing.py moves that wrist, so it lands on a bucket and comes back up.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from imported_model import imported
FULL = (0, 0, 1, 1)
def u3(a):
    a = np.array(a, 'f8'); return a / max(np.linalg.norm(a), 1e-9)
def pp(a): return (float(a[0]), float(-a[2]), float(a[1]))   # a person (x their left, y up, z in front) into a thing (x, d, h)
def cat(pts, per=6):
    P = [np.array(p, 'f8') for p in pts]; P = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(per):
            t = i / per; out.append(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return out + [P[-2]]
def sweep(m, pts, radii, mat, n=12, per=6, caps=True, r=FULL, tile=2.0):
    # One tapered tube through the points, in the player's axes, with no joints showing anywhere.
    q = cat([(*p, rad) for p, rad in zip(pts, radii)], per) if per > 1 else [np.array((*p, rad), 'f8') for p, rad in zip(pts, radii)]
    C = [x[:3] for x in q]; rings = []; e = None; us = [0.]
    for i, c in enumerate(C):
        if i: us.append(us[-1] + np.linalg.norm(c - C[i - 1]) * tile)
        way = u3(C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)])
        if e is None: e = u3(np.cross(way, (0, 1, 0)) if abs(way[1]) < .9 else np.cross(way, (1, 0, 0)))
        e = u3(e - way * np.dot(e, way)); f = np.cross(way, e)
        rings.append([pp(c + (e * math.cos(2 * math.pi * j / n) + f * math.sin(2 * math.pi * j / n)) * max(q[i][3], .0005)) for j in range(n)])
    loft(m, rings, [(mat, (r[0], r[1] + j / n * (r[3] - r[1]), r[2], r[1] + (j + 1) / n * (r[3] - r[1])), None) for j in range(n)], us,
         caps=(mat, r) if caps else None, smooth=True)
    return C
def bar(m, a, b, r, mat, n=8, r2=None): rod(m, pp(np.array(a, 'f8')), pp(np.array(b, 'f8')), r, mat, n, r2=r2)
def bases(way):
    way = u3(way); e = u3(np.cross(way, (0, 1, 0)) if abs(way[1]) < .9 else np.cross(way, (1, 0, 0))); return way, e, np.cross(way, e)
def face_disc(m, c, way, rad, mat, n=16, dome=0., r=FULL, both=True):
    c = np.array(c, 'f8'); way, e, f = bases(way)
    ring = [c + (e * math.cos(2 * math.pi * j / n) + f * math.sin(2 * math.pi * j / n)) * rad for j in range(n)]
    mid = c + way * dome; uv = lambda a, b: (r[0] + (a * .5 + .5) * (r[2] - r[0]), r[1] + (.5 - b * .5) * (r[3] - r[1]))
    for j in range(n):
        a, b = ring[j], ring[(j + 1) % n]
        pts = [pp(mid), pp(a), pp(b)]; uvs = [uv(0, 0), uv(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)), uv(math.cos(2 * math.pi * (j + 1) / n), math.sin(2 * math.pi * (j + 1) / n))]
        m.poly(pts, mat, uvs)
        if both: m.poly(pts[::-1], mat, uvs[::-1])
    return ring
def obox(m, c, axes, sizes, mat, r=FULL, faces=None, skip=''):
    c = np.array(c, 'f8'); A = [u3(a) * s for a, s in zip(axes, sizes)]
    slab(m, pp(c - sum(A) / 2), pp(A[0]), pp(A[1]), pp(A[2]), mat, r=r, faces=faces, skip=skip)
def grid(m, rows, mat, r=FULL, both=True):
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            a = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
            u = lambda k, q: (r[0] + (r[2] - r[0]) * k / (len(rows[0]) - 1), r[1] + (r[3] - r[1]) * q / (len(rows) - 1))
            uv = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]; m.poly(a, mat, uv)
            if both: m.poly(a[::-1], mat, uv[::-1])
def bills(m, cx, cz, h, mat, n=4, seed=4, spread=(.20, .08)):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, z = cx + r.uniform(-spread[0], spread[0]), cz + r.uniform(-spread[1], spread[1]); a = r.uniform(-.7, .7)
        obox(m, (x, h + i * .0015, z), ((math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)), (.156, .067, .002), mat)
    for i in range(14): face_disc(m, (cx + r.uniform(-spread[0], spread[0]), h + .002, cz + r.uniform(-spread[1], spread[1])), (0, 1, 0), .012, 'brushed', 10, .001)
def bill_picture():
    pic = Image.new('RGB', (128, 128), (196, 204, 186)); d = ImageDraw.Draw(pic)
    d.rectangle((4, 20, 124, 108), outline=(90, 112, 92), width=3); d.ellipse((46, 38, 82, 90), outline=(90, 112, 92), width=3)
    d.text((10, 26), '5', font=font(22), fill=(70, 92, 74)); d.text((104, 78), '5', font=font(22), fill=(70, 92, 74))
    return pic
def bottle(m, x, z, mat='brushed'):
    sweep(m, [(x, 0, z), (x, .16, z), (x, .20, z), (x, .225, z)], [.033, .033, .014, .013], mat, 12, 3)
    sweep(m, [(x, .22, z), (x, .245, z)], [.014, .014], 'navy', 12, 1)
def lathe(m, cx, cd, profile, mat, r, n=26, flip=False, rot=0., dent=0.):
    secs = []
    for j in range(n + 1):
        a = 2 * math.pi * j / n + rot; sec = []
        for rad, h in profile:
            k = 1 - dent * max(0, math.cos(a - 1.1)) ** 3 * math.sin(math.pi * min(h / .37, 1))
            sec.append((cx + math.cos(a) * rad * k, cd + math.sin(a) * rad * k, h))
        secs.append(sec)
    lo, hi = profile[0][1], profile[-1][1]
    def v(h): t = (h - lo) / max(hi - lo, 1e-6); return r[1] + (t if flip else 1 - t) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][1]), r[2], v(profile[k][1])), None) for k in range(len(profile) - 1)],
         [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
def bucket(m, x, z, r, top, h=.368, rot=0., dent=0., open_top=False):
    # A five-gallon bucket turned over: rolled rim on the tiles, skirt and ribs, a long taper, and
    # a recessed panel on top where the sticks have been landing for years.
    cd = -z
    if open_top:
        lathe(m, x, cd, [(.122, 0), (.130, .012), (.133, .08), (.142, .24), (.150, .33), (.157, .360), (.155, h)], 'flat_bucket_drums', r, rot=rot, dent=dent)
        lathe(m, x, cd, [(.148, h), (.140, .30)], 'flat_bucket_dark', FULL, rot=rot)
        disc(m, (x, cd, .295), .140, 'flat_bucket_dark', FULL, 24)
    else:
        lathe(m, x, cd, [(.155, 0), (.157, .008), (.150, .016), (.152, .030), (.147, .042), (.145, .070),
                         (.138, .180), (.133, .300), (.130, h - .023), (.131, h - .008), (.123, h)], 'flat_bucket_drums', r, flip=True, rot=rot, dent=dent)
        disc(m, (x, cd, h - .002), .123, 'flat_bucket_tops', top, 26)
    for s in (1, -1):                                                                # handle lugs, and the wire hanging down one side
        m.box(x + s * .150 - .012, x + s * .150 + .012, cd - .018, cd + .018, .030 if not open_top else h - .060, .075 if not open_top else h - .015, 'flat_bucket_dark', scale=.2)
    y = .055 if not open_top else h - .040
    sweep(m, [(x - .155, y, z), (x - .175, y - .035 if not open_top else y - .12, z + .05),
              (x - .10, .012 if not open_top else y - .20, z + .13), (x + .02, .010 if not open_top else y - .22, z + .155)],
          [.0035] * 4, 'steel', 7, 6)
    bar(m, (x - .085, .012 if not open_top else y - .205, z + .135), (x + .015, .010 if not open_top else y - .22, z + .155), .011, 'car_dark', 9)
def crate(m):
    # A milk crate is mostly holes, so this one is bars and rims with the light coming through it,
    # and a board and a cushion over the top where he sits.
    W, H, cz = .165, .345, .02
    for h in (.018, H - .035):
        for s in (1, -1):
            m.box(-W, W, -(cz + s * W) - .014, -(cz + s * W) + .014, h, h + .035, 'flat_bucket_crate', scale=.3)
            m.box(s * W - .014, s * W + .014, -(cz + W), -(cz - W), h, h + .035, 'flat_bucket_crate', scale=.3)
    for sx in (1, -1):
        for sz in (1, -1): m.box(sx * W - .016, sx * W + .016, -(cz + sz * W) - .016, -(cz + sz * W) + .016, 0, H, 'flat_bucket_crate', scale=.3)
    for side in range(4):
        for i in range(6):
            t = -.125 + i * .05
            if side < 2: m.box(t - .008, t + .008, -(cz + (W if side == 0 else -W)) - .007, -(cz + (W if side == 0 else -W)) + .007, .035, H - .035, 'flat_bucket_crate', scale=.2)
            else: m.box((W if side == 2 else -W) - .007, (W if side == 2 else -W) + .007, -(cz + t) - .008, -(cz + t) + .008, .035, H - .035, 'flat_bucket_crate', scale=.2)
        for h in (.115, .195, .265):
            if side < 2: m.box(-W, W, -(cz + (W if side == 0 else -W)) - .007, -(cz + (W if side == 0 else -W)) + .007, h, h + .022, 'flat_bucket_crate', scale=.3)
            else: m.box((W if side == 2 else -W) - .007, (W if side == 2 else -W) + .007, -(cz + W), -(cz - W), h, h + .022, 'flat_bucket_crate', scale=.3)
    m.box(-.185, .185, -(cz + .185), -(cz - .185), H, H + .018, 'wood', scale=.5)
    ball(m, pp((0, H + .030, cz)), (.165, .165, .022), 'soft_bucket_drums', FULL, 16, 8, wobble=.04, seed=3)
def build(m):
    Q = lambda i, j: (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2)
    # Cardboard under the kit, because plastic on tile walks away while you play it.
    for x, z, a, w in ((0, .52, .08, .95), (.18, .30, -.22, .70), (-.25, .72, .30, .62)):
        obox(m, (x, .006, z), ((math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)),
             (w, .62, .008), 'flat_bucket_sign', r=(0, .5, .5, 1))
    crate(m)
    bucket(m, 0, .56, Q(0, 0), (0, 0, .5, 1), rot=2.4, dent=.05)                     # between his knees, the centre of it
    bucket(m, .38, .50, Q(1, 0), (.5, 0, 1, 1), .360, rot=1.2, dent=.03)
    bucket(m, .58, 1.02, Q(0, 1), (0, 0, .5, 1), .368, rot=.5, dent=.04, open_top=True)   # the tip bucket, out front
    bills(m, .58, 1.02, .310, 'flat_bucket_bill', 3, 19, (.055, .055))
    # A gallon paint can for the high sound, and a pot lid on a stand to keep time on.
    lathe(m, -.36, -.60, [(.080, .004), (.085, .018), (.082, .16), (.078, .185), (.072, .190)], 'flat_bucket_drums', Q(1, 1), 22, rot=1.0, dent=.06)
    disc(m, (-.36, -.60, .190), .072, 'flat_bucket_tops', (.5, 0, 1, 1), 22)
    bar(m, (-.55, .02, .66), (-.55, .53, .66), .007, 'steel', 8)
    for a in (.4, 2.5, 4.6): bar(m, (-.55, .16, .66), (-.55 + .17 * math.sin(a), .012, .66 + .17 * math.cos(a)), .006, 'steel', 7)
    # A little crash cymbal, not a pot lid on a stick: a bell in the middle, a bow that falls away
    # from it, turned grooves, a felt and a wing nut. It is ours because the free drum kits are
    # toys at a metre.
    c, way = np.array((-.55, .555, .66)), u3((.18, 1, .28)); _, e, f = bases(way)
    rings = []
    for rad, lift in ((.004, .030), (.035, .029), (.058, .020), (.075, .009), (.105, .004), (.140, -.002), (.165, -.010)):
        rings.append([pp(c + way * lift + (e * math.cos(2 * math.pi * j / 30) + f * math.sin(2 * math.pi * j / 30)) * rad) for j in range(30)])
    for n, (A, B) in enumerate(zip(rings, rings[1:])):
        for j in range(30):
            k = (j + 1) % 30; pts = [A[j], A[k], B[k], B[j]]; a, b = n / 6, (n + 1) / 6
            m.poly(pts, 'steel_cymbal', [(j / 30, a), ((j + 1) / 30, a), ((j + 1) / 30, b), (j / 30, b)])
            m.poly(pts[::-1], 'steel_cymbal', [(j / 30, b), ((j + 1) / 30, b), ((j + 1) / 30, a), (j / 30, a)])
    sweep(m, [tuple(c + way * .026), tuple(c + way * .042)], [.018, .018], 'prop_rubber', 12, 1)
    ball(m, pp(tuple(c + way * .052)), (.013, .013, .010), 'brushed', FULL, 9, 7)
    # And a real cowbell clamped to the same stand, scanned in a museum and given away (CREDITS.md),
    # its handle left off and its mouth turned toward him. The red is the scan's own paint, worn.
    bar(m, (-.55, .43, .66), (-.42, .50, .72), .006, 'steel', 7)
    imported(m, 'musicians/cowbell.obj',
             lambda q: np.stack([-.40 - q[:, 0], .50 + q[:, 2], .74 + q[:, 1]], 1),
             lambda group, material, middle, facing, points: None if middle[1] > .012 else 'steel_cowbell')
    # His sign against the crate, his bag and spare sticks behind him, and water where he can reach it.
    slab(m, pp((-.46, .01, .10)), pp((.34, 0, -.05)), pp((.02, .27, -.09)), pp((0, 0, -.008)), 'flat_bucket_sign', r=(0, 0, .5, .5))
    for i in range(3): bar(m, (.34 + i * .018, .014, -.02), (.48 + i * .018, .014, .30), .006, 'wood', 7, r2=.004)
    # His bag behind the crate, half unzipped, half unzipped.
    ball(m, pp((.42, .14, -.18)), (.26, .15, .14), 'soft_bucket_drums', FULL, 16, 9, wobble=.10, seed=7, flat=.55)
    for x in (.30, .54):
        sweep(m, [(x, .24, -.24), (x, .34, -.18), (x, .24, -.11)], [.012] * 3, 'car_dark', 8, 6)
    obox(m, (.42, .275, -.18), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (.34, .055, .012), 'car_dark')
    bottle(m, .50, .08)
def stick(palm, tip):
    def make(m):
        palm_, tip_ = np.array(palm, 'f8'), np.array(tip, 'f8'); way = u3(tip_ - palm_)
        sweep(m, [tuple(palm_ - way * .135), tuple(palm_), tuple(tip_ - way * .035)], [.0090, .0085, .0055], 'wood_bucket_stick', 10, 4)
        ball(m, pp(tuple(tip_ - way * .012)), (.011, .011, .011), 'wood_bucket_stick', FULL, 10, 7)   # the acorn, chewed
        sweep(m, [tuple(palm_ - way * .075), tuple(palm_ + way * .045)], [.0085, .0085], 'car_dark', 10, 1)   # tape where he grips it
        return []
    return make
# Each stick at the middle of its stroke, in the hand that holds it. Down, the right tip is at
# (-.040, .380, .545) on the main bucket and the left at (.345, .380, .495) on the other one.
PIECES = {'bucket_stick_r': stick((-.160, .630, .340), (-.070, .445, .520)),
          'bucket_stick_l': stick((.170, .630, .315), (.315, .445, .475))}
def paint():
    pic = Image.new('RGB', (512, 512), (214, 212, 204)); d = ImageDraw.Draw(pic); r = np.random.default_rng(19)
    def label(x, y, lines, col, ink):
        q = Image.new('RGB', (150, 92), col); e = ImageDraw.Draw(q)
        e.rectangle((0, 0, 150, 20), fill=ink); e.text((12, 28), lines[0], font=font(28), fill=ink)
        e.text((12, 62), lines[1], font=font(15), fill=ink)
        pic.paste(q.rotate(180), (x, y))                                             # upside down, because the bucket is
    for (x, y, c) in ((0, 0, (216, 213, 205)), (256, 0, (202, 198, 190)), (0, 256, (222, 218, 208)), (256, 256, (150, 152, 154))):
        d.rectangle((x, y, x + 256, y + 256), fill=c)
        for i in range(520):
            a, b = x + r.integers(0, 256), y + r.integers(0, 256)
            d.line((a, b, a + r.integers(-24, 25), b + r.integers(-4, 5)), fill=(120, 116, 108) if i % 3 else (236, 232, 222), width=2)
        for i in range(90):                                                          # paint drips and floor scuffs
            a = x + r.integers(0, 256); d.line((a, y + r.integers(0, 60), a + 2, y + r.integers(70, 210)), fill=(238, 236, 230), width=3)
            a, b = x + r.integers(0, 240), y + r.integers(205, 252); d.line((a, b, a + r.integers(4, 28), b), fill=(58, 56, 54), width=3)
    label(34, 72, ('FLAT', 'WHITE  5 GAL'), (44, 80, 132), (232, 236, 240))
    label(290, 84, ('JOINT', 'COMPOUND'), (226, 228, 230), (34, 62, 112))
    label(44, 330, ('PRIMER', 'LATEX  5 GAL'), (160, 52, 40), (240, 236, 230))
    d.rectangle((286, 310, 430, 400), fill=(52, 92, 128)); d.text((300, 330), 'SEMI', font=font(30), fill=(236, 238, 240))
    d.text((300, 368), 'GLOSS', font=font(16), fill=(210, 222, 234))
    for x, y in ((170, 150), (420, 130), (180, 410)):                               # a name in marker, and torn paper
        d.line((x, y, x + 46, y - 14), fill=(36, 36, 42), width=5); d.line((x + 8, y + 12, x + 58, y), fill=(36, 36, 42), width=5)
        d.polygon([(x - 70, y - 40), (x - 18, y - 46), (x - 30, y + 4), (x - 76, y + 12)], fill=(196, 190, 178))
    tops = Image.new('RGB', (512, 256), (212, 209, 201)); d = ImageDraw.Draw(tops)
    for cx in (128, 384):
        d.ellipse((cx - 126, 2, cx + 126, 254), fill=(206, 203, 196), outline=(150, 146, 140), width=6)
        d.ellipse((cx - 102, 24, cx + 102, 232), outline=(168, 164, 156), width=5)
        for i in range(2400):                                                        # the grey bloom where the sticks land
            a, rad = r.uniform(0, 6.28), abs(r.normal(0, 48))
            x, y = cx + rad * math.cos(a), 128 + rad * math.sin(a)
            d.ellipse((x, y, x + 4, y + 3), fill=(116, 112, 108) if i % 3 else (150, 146, 140))
        for i in range(160):                                                         # and chips round the rim, from the rimshots
            a = r.uniform(0, 6.28); x, y = cx + 116 * math.cos(a), 128 + 116 * math.sin(a)
            d.ellipse((x, y, x + 6, y + 4), fill=(92, 90, 88))
        d.text((cx - 14, 196), '5', font=font(24), fill=(150, 146, 140))
    sign = Image.new('RGB', (256, 256), (158, 122, 82)); e = ImageDraw.Draw(sign)
    for k in range(80): e.line((0, k * 3, 256, k * 3 - 2), fill=(146, 112, 74), width=1)
    e.rectangle((0, 0, 128, 128), outline=(120, 92, 60), width=4)
    e.text((14, 28), 'THANK', font=font(30), fill=(42, 36, 30)); e.text((34, 68), 'YOU', font=font(30), fill=(42, 36, 30))
    for i in range(220):
        x, y = r.integers(0, 128), r.integers(128, 256); e.line((x, y, x + r.integers(-18, 19), y), fill=(132, 100, 66), width=2)
    bag = np.full((128, 128, 3), (.14, .17, .14), 'f4') * (.8 + .35 * noise(128, 128, [(24, 1), (5, .4)], 6))[..., None]
    crate = np.zeros((128, 128, 3), 'f4'); crate[:] = (.10, .13, .22)
    crate *= (.82 + .30 * noise(128, 128, [(20, 1), (4, .5)], 8))[..., None]
    cymbal = np.zeros((128, 256, 3), 'f4'); cymbal[:] = (.62, .48, .24)
    cymbal *= (.82 + .20 * np.abs(np.sin(np.arange(128)[:, None] * 1.9)) + .18 * noise(128, 256, [(18, 1), (4, .5)], 3) - .09)[..., None]
    return {'flat_bucket_drums': pic, 'steel_cymbal': cymbal,
            'steel_cowbell': Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'musicians', 'cowbell.jpg')).convert('RGB'), 'flat_bucket_tops': tops, 'flat_bucket_sign': sign, 'soft_bucket_drums': bag,
            'flat_bucket_crate': crate, 'flat_bucket_bill': bill_picture(),
            'flat_bucket_dark': np.full((128, 128, 3), (.16, .16, .15), 'f4'),
            'wood_bucket_stick': np.full((128, 128, 3), (.80, .68, .50), 'f4') * (.9 + .16 * noise(128, 128, [(20, 1)], 2))[..., None]}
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
