# A tenor saxophone player in the hall, and the worn horn he is actually holding.
# The horn is its own piece because he leans into a phrase and comes back, and the header moves it
# exactly as far as tools/people_playing.py moves his mouth and his hands. Everything here is in the
# player's axes first (x to his left, y up, z in front of him), because a mouthpiece, two hands and
# six pearls have to be solved together; the case and what he wears stay still on the floor.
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
def cup(m, c, way, rad, deep, mat, n=14, dome=.005):
    # A shallow metal cup facing the crowd, with a rolled edge and a little dish to it.
    c = np.array(c, 'f8'); way, e, f = bases(way); rings = []
    for back, k in ((deep, .78), (deep * .45, .97), (0, 1.0)):
        rings.append([c - way * back + (e * math.cos(2 * math.pi * j / n) + f * math.sin(2 * math.pi * j / n)) * rad * k for j in range(n)])
    for A, B in zip(rings, rings[1:]):
        for j in range(n):
            pts = [pp(A[j]), pp(A[(j + 1) % n]), pp(B[(j + 1) % n]), pp(B[j])]; m.poly(pts, mat, [(0, 1), (1, 1), (1, 0), (0, 0)]); m.poly(pts[::-1], mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    face_disc(m, c, way, rad, mat, n, dome)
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
def shell(m, levels, a0, a1, mat, r=FULL, n=18, fold=0.):
    # Clothing round a scanned body. Levels are (height, half width, depth, middle), angle 0 in front.
    rows = []
    for h, rx, rz, cz in levels:
        row = []
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n; w = 1 + fold * math.sin(a * 7 + h * 3)
            row.append((rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), h))
        rows.append(row)
    grid(m, rows, mat, r)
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
def band(m, pts, wide, mat, across=(1, 0, 0), r=FULL):
    # A strap or a ribbon along points on the player, wide across the way it is told.
    a = u3(across); rows = [[pp(np.array(p, 'f8') - a * wide / 2), pp(p), pp(np.array(p, 'f8') + a * wide / 2)] for p in pts]
    grid(m, rows, mat, r)
def bottle(m, x, z, mat='brushed'):
    sweep(m, [(x, 0, z), (x, .16, z), (x, .20, z), (x, .225, z)], [.033, .033, .014, .013], mat, 12, 3)
    sweep(m, [(x, .22, z), (x, .245, z)], [.014, .014], 'navy', 12, 1)
BRASS = 'steel_sax_brass'
def build(m):
    # A real saxophone, scanned in a museum and given away (CREDITS.md), brought up from the alto it
    # is to a tenor's 82 cm and repainted as one worn lacquered horn. No drawn keywork comes close:
    # the cups, the pearls, the rods on their posts, the wire guards and the mouthpiece are all the
    # thing itself. It is placed by its mouthpiece, which stays at his lips at (-.010, 1.585, .150),
    # tipped a little toward him and turned to his right the way a player holds one. That puts the
    # upper pearls at (-.054, 1.313, .297) and the lower ones at (-.040, 1.182, .280), which is where
    # tools/playing/better_musicians.py puts his hands, the bell at (-.08, 1.05, .37) and the bow
    # down at his thigh. The neck is an alto's, straighter than a tenor's crook, and that is the one
    # thing about it that is not a tenor.
    def place(points):
        q = (points - np.array((.132, .330, -.021))) * 1.21       # from the tip of the mouthpiece
        a = np.stack([q[:, 2], q[:, 1], -q[:, 0]], 1)             # the scan looks along the horn, we look at the man
        for angle, axis in ((8, 0), (-24, 1)):
            c, n = math.cos(math.radians(angle)), math.sin(math.radians(angle)); b = a.copy()
            if axis == 0: b[:, 1], b[:, 2] = a[:, 1] * c - a[:, 2] * n, a[:, 1] * n + a[:, 2] * c
            else: b[:, 0], b[:, 2] = a[:, 0] * c + a[:, 2] * n, -a[:, 0] * n + a[:, 2] * c
            a = b
        return a + np.array((-.010, 1.585, .150))
    imported(m, 'musicians/saxophone.obj', place, lambda *a: BRASS)
    # The strap carries the horn, so it runs straight from the ring on its back to his neck and pulls tight.
    for s in (1, -1):
        band(m, [(-.021, 1.235, .205), (s * .035, 1.38, .145), (s * .075, 1.50, .060), (s * .070, 1.545, -.010)], .026, 'car_dark', across=(1, 0, 0))
    band(m, [(-.070, 1.545, -.010), (0, 1.560, -.055), (.070, 1.545, -.010)], .045, 'car_dark', across=(0, 1, 0))
    # His flat cap, tipped down the way his head is, so it goes where his head goes.
    ball(m, pp((-.024, 1.725, .035)), (.105, .115, .075), 'soft_sax_clothes', (.55, .55, .98, .98), 18, 10)
    obox(m, (-.024, 1.678, .165), ((1, 0, 0), (0, .30, 1), (0, 1, -.30)), (.150, .085, .012), 'soft_sax_clothes', r=(.55, .55, .98, .98))
    ball(m, pp((-.024, 1.798, .020)), (.014, .014, .008), 'car_dark', FULL, 8, 6)
    return []
def case(m):
    # The open case in front of him, moulded inside for a horn that is not in it, with the day's
    # bills and coins down in the hollow and a spare reed case in the compartment.
    m.box(-.42, .42, -1.04, -.72, 0, .022, 'soft_sax_case', r=(0, .5, 1, 1))          # a tray, not a slab
    for x0, x1, d0, d1 in ((-.42, .42, -1.04, -1.018), (-.42, .42, -.742, -.72), (-.42, -.398, -1.04, -.72), (.398, .42, -1.04, -.72)):
        m.box(x0, x1, d0, d1, .018, .095, 'soft_sax_case', r=(0, .5, 1, 1))
        m.box(x0 + .004, x1 - .004, d0 + .004, d1 - .004, .030, .092, 'soft_sax_velvet', r=(0, 0, .5, 1))
    m.box(-.398, .398, -1.018, -.742, .020, .030, 'soft_sax_velvet', faces={'h+': (0, 0, .5, 1)}, r=(0, 0, .5, 1))
    for x in (-.42, .42):
        for z in (.72, 1.04): m.box(x - .018, x + .018, -z - .018, -z + .018, 0, .085, 'brushed', scale=.2)
    c = np.array((0, .075, .720)); up = u3((0, .94, -.34)); out = u3((0, .34, .94))
    slab(m, pp(c - np.array((.42, 0, 0))), (.84, 0, 0), pp(up * .32), pp(-out * .065), 'soft_sax_case',
         faces={'f': ('soft_sax_velvet', (.5, 0, 1, 1))}, r=(0, .5, 1, 1))
    for x in (-.28, 0, .28):
        m.box(x - .035, x + .035, -1.055, -1.030, .025, .075, 'brushed', scale=.15)  # latches on the crowd side
        bar(m, (x, .080, .720), (x, .105, .735), .006, 'brushed', 6)                  # and hinges behind
    bar(m, (-.09, .035, 1.045), (-.09, .035, 1.085), .008, 'car_dark', 7); bar(m, (.09, .035, 1.045), (.09, .035, 1.085), .008, 'car_dark', 7)
    bar(m, (-.09, .035, 1.085), (.09, .035, 1.085), .010, 'car_dark', 7)
    bills(m, -.05, .88, .034, 'flat_sax_bill', 5, 4, (.24, .075))
    obox(m, (.315, .040, .880), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (.105, .150, .016), 'car_dark')   # reeds and a cloth
    ball(m, pp((.315, .054, .880)), (.045, .065, .014), 'soft_sax_clothes', (0, .56, .5, .74), 10, 7, wobble=.1, seed=2)
    bottle(m, .58, .30)
PIECES = {'sax_case': case}
def paint():
    a = Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'musicians', 'saxophone.jpg')).convert('RGB')
    r = np.random.default_rng(6)
    case = Image.new('RGB', (512, 256), (24, 24, 27)); d = ImageDraw.Draw(case)
    for i in range(700):
        x, y = r.integers(0, 512), r.integers(128, 256); d.line((x, y, x + r.integers(-18, 18), y + r.integers(-3, 3)), fill=(52, 52, 56) if i % 3 else (16, 16, 18), width=2)
    d.rectangle((0, 128, 512, 140), fill=(44, 42, 44))
    velvet = Image.new('RGB', (512, 256), (66, 16, 26)); d = ImageDraw.Draw(velvet)
    v = np.asarray(velvet).astype('f4') * (.78 + .38 * noise(256, 512, [(11, 1), (3, .5)], 7))[..., None]
    velvet = Image.fromarray(np.clip(v, 0, 255).astype('u1')); d = ImageDraw.Draw(velvet)
    # the horn-shaped hollow in the bottom, flattened shiny where the brass sits
    d.rounded_rectangle((18, 96, 205, 132), 18, fill=(58, 10, 22))
    d.ellipse((168, 62, 242, 158), fill=(58, 10, 22)); d.ellipse((182, 78, 228, 142), fill=(74, 16, 30))
    d.rounded_rectangle((24, 28, 150, 58), 12, fill=(62, 12, 24)); d.rounded_rectangle((24, 178, 150, 226), 8, fill=(66, 14, 27), outline=(120, 42, 54), width=3)
    d.rounded_rectangle((268, 24, 488, 232), 10, outline=(122, 44, 56), width=5)      # the lid and its pocket
    d.rounded_rectangle((300, 70, 456, 190), 8, fill=(76, 16, 29), outline=(128, 50, 62), width=3)
    d.line((300, 98, 456, 98), fill=(140, 66, 74), width=4)
    clothes = Image.new('RGB', (512, 512), (46, 47, 54)); d = ImageDraw.Draw(clothes)
    for x in range(0, 512, 7): d.line((x, 0, x + 20, 266), fill=(52, 53, 61), width=2)
    d.polygon([(256, 26), (196, 0), (316, 0)], fill=(222, 210, 188))                 # his shirt in the opening
    d.polygon([(256, 128), (196, 0), (316, 0), (286, 8), (256, 96), (226, 8)], fill=(210, 197, 174))
    for s in (1, -1):
        d.line((256 + s * 58, 0, 256, 126, 256 + s * 8, 266), fill=(30, 31, 37), width=7)
        d.rectangle((256 + s * 92 - 34, 196, 256 + s * 92 + 34, 210), fill=(34, 35, 42), outline=(82, 82, 92), width=2)
        d.rectangle((256 + s * 78 - 22, 74, 256 + s * 78 + 22, 84), fill=(34, 35, 42))
    d.rectangle((322, 58, 348, 78), fill=(150, 34, 42))                              # a pocket square
    for y in (142, 178, 214, 248): d.ellipse((248, y, 262, y + 14), fill=(24, 24, 28), outline=(96, 94, 100), width=2)
    d.rectangle((0, 286, 256, 380), fill=(118, 28, 38))                              # the scarf
    for x in range(0, 256, 24): d.line((x, 286, x + 30, 380), fill=(150, 54, 58), width=5); d.line((x + 12, 286, x + 42, 380), fill=(196, 150, 96), width=2)
    d.rectangle((282, 282, 502, 502), fill=(62, 58, 56))                             # cap cloth
    for x in range(282, 502, 6): d.line((x, 282, x, 502), fill=(72, 68, 64), width=2)
    return {'steel_sax_brass': a, 'soft_sax_case': case, 'soft_sax_velvet': velvet, 'soft_sax_clothes': clothes,
            'flat_sax_bill': bill_picture()}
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
