# A woman with a musical saw at the north end of the gallery, on a folding chair with the blade
# between her knees and a little amp playing the backing. It is a saw made for music, not a
# carpenter's one: no teeth, a long blued blade wide at the handle and narrow at the tip, a
# rectangular wooden handle wedged between her knees and a little wooden handle at the tip for
# her left hand. The blade is a piece for every step of its bend, because bending it is the whole
# instrument: the lower half bows out, the middle is flat enough to sing, and the top comes back
# at her, more of all of it the higher the note. Her pose in tools/playing/musical_saw.py puts her
# hands on these same numbers and src/more/musical_saw.h chooses the blade her hand is on.
#
# The free saws are the wrong tool. The best of them is a short rusty carpenter's saw with teeth
# and a pistol handle, and no free folding chair or saw case comes without an account, so those
# are ours at real size. The amp is the free model the guitarist already has, in CREDITS.md.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from imported_model import imported
from clothes import garment as worn_garment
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
    # One continuous map, and the shading averaged at every point the faces share. The bake
    # samples a face at a time, which turns plain cloth and a steel blade into a checker.
    quads = []
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            a = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
            u = lambda k, q: (r[0] + (r[2] - r[0]) * k / (len(rows[0]) - 1), r[1] + (r[3] - r[1]) * q / (len(rows) - 1))
            quads.append((a, [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]))
    shared = {}
    for pts, _ in quads:
        q = [np.array(x, 'f8') for x in pts]; n = np.cross(q[1] - q[0], q[2] - q[0])
        for x in pts: shared[tuple(np.round(x, 6))] = shared.get(tuple(np.round(x, 6)), 0) + n
    for pts, uv in quads:
        ns = [tuple(u3(shared[tuple(np.round(x, 6))])) for x in pts]
        m.poly(pts, mat, uv, ns)
        if both: m.poly(pts[::-1], mat, uv[::-1], [tuple(-np.array(n)) for n in ns[::-1]])

# The blade, in the player's metres. These are the pose's numbers too.
def saw_tip(bend): return np.array((.35 + .07 * bend, 1.46 - .16 * bend, .30 - .10 * bend))
def blade_at(s, bend):
    at = np.array((0., .56, .37)) * (1 - s) + saw_tip(bend) * s
    at[0] += .012 * math.sin(math.pi * s)
    at[2] += (.032 + .038 * bend) * math.sin(2 * math.pi * s)   # out low, flat in the middle, back at the top
    return at
def blade_piece(bend):
    def make(m):
        rows = []
        for i in range(65):
            s = i / 64; c = blade_at(s, bend)
            way = u3(blade_at(min(s + .01, 1), bend) - blade_at(max(s - .01, 0), bend))
            across = u3(np.cross(way, (0, 0, 1)))               # over the broad face, to the smooth edge
            wide = .180 * (1 - s) + .050 * s
            row = []
            for j in range(9):
                # The straight edge is where teeth would be and the back edge does the tapering,
                # so the middle is not the middle. Flat across it: a sheet of steel, no crown.
                k = -.44 + j / 8
                q = c + across * (k * wide)
                row.append(pp(q))
            rows.append(row)
        grid(m, rows, 'steel_saw_blade')
        # The handle between her knees: walnut cheeks, brass screws, worn where her knees are.
        base, way = blade_at(0, bend), u3(blade_at(.08, bend) - blade_at(0, bend))
        across = u3(np.cross(way, (0, 0, 1))); out = u3(np.cross(across, way))
        grip = base - way * .085 + across * .006
        obox(m, grip, (across, way, out), (.158, .185, .034), 'wood_saw_handle')
        obox(m, grip - way * .004, (across, way, out), (.166, .150, .020), 'wood_saw_handle', r=(0, .55, 1, 1))
        for a in (-.052, 0, .052):
            for h in (-.045, .055):
                q = grip + across * a + way * h
                face_disc(m, q + out * .019, out, .008, 'brushed', 12, .001)
                face_disc(m, q - out * .019, -out, .008, 'brushed', 12, .001)
        # The little handle at the tip, in her left hand, and the pin that holds it to the blade.
        tip = saw_tip(bend); way = u3(tip - blade_at(.92, bend)); across = u3(np.cross(way, (0, 0, 1))); out = u3(np.cross(across, way))
        cheat = tip + way * .018 - across * .008
        sweep(m, [tuple(cheat - across * .062), tuple(cheat - across * .020), tuple(cheat + across * .025), tuple(cheat + across * .066)],
              [.011, .014, .014, .010], 'wood_saw_handle', 12, 3)
        bar(m, tip - out * .018, tip + out * .018, .005, 'steel', 8)
        obox(m, tip + way * .004, (across, way, out), (.040, .045, .012), 'steel')
        return []
    return make

def bow(m):
    # A cello bow with its frog at the origin, so the header can put the frog in her hand and the
    # hair is already where the stroke says it is. Hair, cambered stick, winding, frog and button.
    A = u3((.989, .071, .131)); up = u3(np.cross((0, 0, 1), A)); out = u3(np.cross(A, up))
    frog, tip = np.zeros(3), A * .680
    hair = [frog + up * -.004, tip + up * -.004]
    obox(m, sum(hair) / 2, (A, out, up), (.680, .014, .0030), 'cream')
    pts = [tuple(frog - A * .055 + up * .025), tuple(frog + up * .028), tuple(A * .20 + up * .018),
           tuple(A * .46 + up * .019), tuple(tip + up * .011)]
    sweep(m, pts, [.0054, .0054, .0046, .0038, .0030], 'wood', 9, 6)
    sweep(m, [tuple(A * .018 + up * .026), tuple(A * .092 + up * .022)], [.0056, .0056], 'brushed', 9, 1)
    obox(m, frog + A * .006 + up * .012, (A, out, up), (.056, .011, .027), 'car_dark')
    face_disc(m, frog + A * .006 + up * .012 + out * .007, out, .006, 'cream', 10)
    bar(m, frog - A * .055 + up * .025, frog - A * .088 + up * .025, .0072, 'car_dark', 9)
    obox(m, tip + up * .006, (A, out, up), (.018, .009, .015), 'cream')
    return []

def chair(m):
    # The folding chair everybody brings to a pitch: tubular steel crossed under a dark vinyl
    # seat, a back on the same tubes, hinges, and caps on the feet. Seat at .46, where she is.
    for x in (-.205, .205):
        bar(m, (x, .012, .235), (x, .455, -.145), .011, 'car_dark', 10)      # front feet to the back of the seat
        bar(m, (x, .012, -.245), (x, .455, .175), .011, 'car_dark', 10)      # and the other half of the cross
        bar(m, (x, .440, -.135), (x, .845, -.225), .0105, 'car_dark', 10)    # up to the back
        face_disc(m, (x + (0.014 if x > 0 else -.014), .235, -.005), (1, 0, 0), .017, 'steel', 12)
        for z in (.235, -.245): ball(m, pp((x, .012, z)), (.020, .026, .011), 'prop_rubber', FULL, 9, 6)
    for y, z in ((.120, .150), (.120, -.165), (.440, .175)):
        bar(m, (-.205, y, z), (.205, y, z), .008, 'car_dark', 8)
    # Vinyl over padding, sagging a little where she sits and split at one front corner.
    rows = []
    for i in range(9):
        z = -.175 + i * .045; row = []
        for j in range(11):
            x = -.215 + j * .043
            y = .468 - .020 * math.exp(-((x / .15) ** 2 + ((z - .01) / .14) ** 2)) - .010 * (abs(x) / .215) ** 6 - .008 * (abs(z) / .185) ** 6
            row.append(pp((x, y, z)))
        rows.append(row)
    grid(m, rows, 'soft_saw_vinyl')
    m.box(-.215, .215, -.185, .185, .425, .452, 'car_dark', r=FULL)
    rows = []
    for i in range(7):
        k = i / 6; y = .655 + .190 * k; z = -.190 - .040 * k; row = []
        for j in range(11):
            x = -.200 + j * .040
            row.append(pp((x, y, z + .018 * (1 - (x / .20) ** 2) - .006 * math.sin(k * math.pi))))
        rows.append(row)
    grid(m, rows, 'soft_saw_vinyl', r=(0, .55, 1, 1))
    # Her coat over the back of it would be one cloth too many. A tote hung on a corner is enough.
    sweep(m, [(.205, .845, -.225), (.260, .780, -.260), (.270, .690, -.270)], [.006] * 3, 'cloth_saw_tote', 7, 4)
    obox(m, (.275, .520, -.275), ((1, 0, .1), (0, 0, 1), (0, 1, 0)), (.075, .310, .330), 'cloth_saw_tote')

def bucket(m, x, z):
    # A gold tip bucket with a folded bill or two and coins catching the light.
    rows = []
    for y, r in ((0, .105), (.02, .112), (.16, .128), (.235, .142), (.255, .148)):
        rows.append([pp((x + r * math.sin(2 * math.pi * j / 24), y, z + r * math.cos(2 * math.pi * j / 24))) for j in range(25)])
    grid(m, rows, 'steel_saw_bucket')
    face_disc(m, (x, .218, z), (0, 1, 0), .132, 'car_dark', 24)
    sweep(m, [(x - .145, .245, z), (x - .170, .340, z - .03), (x, .385, z - .06), (x + .170, .340, z - .03), (x + .145, .245, z)],
          [.004] * 5, 'steel', 7, 5)
    r = np.random.default_rng(4)
    for i in range(4):
        a = r.uniform(-.8, .8); q = (x + r.uniform(-.07, .07), .224 + i * .002, z + r.uniform(-.06, .06))
        obox(m, q, ((math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)), (.145, .064, .002), 'flat_saw_bill')
    for i in range(18):
        face_disc(m, (x + r.uniform(-.09, .09), .238, z + r.uniform(-.08, .08)), (0, 1, 0), .011, 'brushed', 10, .001)

def case(m):
    # The long soft case along the railing behind her, tapered the way the blade is, with its
    # zip, two straps and a handle. It is shut: the saw is out.
    c, along, across = np.array((.12, 0, -.42)), u3((1, 0, .05)), u3((-.05, 0, 1))
    rows = []
    for i in range(17):
        s = i / 16; v = -.58 + 1.16 * s; wide = .115 * (1 - s) + .045 * s + .018 * math.sin(math.pi * s)
        row = []
        for j in range(13):
            a = math.pi * j / 12
            q = c + along * v + across * (wide * math.cos(a)) + np.array((0, .012 + .055 * math.sin(a) ** .7 * (1 - .35 * s), 0))
            row.append(pp(q))
        rows.append(row)
    grid(m, rows, 'cloth_saw_case')
    for s in (.18, .52, .84):
        v = -.58 + 1.16 * s; wide = .120 * (1 - s) + .050 * s
        sweep(m, [tuple(c + along * v + across * q + np.array((0, .012 + .062 * (1 - (q / wide) ** 2) ** .4, 0))) for q in (-wide, -wide / 2, 0, wide / 2, wide)],
              [.009] * 5, 'car_dark', 6, 3)
    sweep(m, [tuple(c + along * (-.10) + np.array((0, .065, 0))), tuple(c + along * .02 + np.array((0, .135, -.02))),
              tuple(c + along * .15 + np.array((0, .060, 0)))], [.008] * 3, 'car_dark', 7, 5)
    # A box of discs beside it, sleeves up where somebody can look through them.
    obox(m, (-.62, .085, -.30), ((1, 0, .15), (-.15, 0, 1), (0, 1, 0)), (.34, .26, .17), 'soft_saw_box')
    r = np.random.default_rng(9)
    for i in range(9):
        x = -.755 + i * .033; a = .15 + r.uniform(-.05, .08)
        obox(m, (x, .205, -.30 + r.uniform(-.012, .012)), ((math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)),
             (.006, .235, .235), 'flat_saw_sleeves', r=(i % 4 / 4, 0, (i % 4 + 1) / 4, 1))

def build(m):
    chair(m); case(m); bucket(m, -.38, .70)
    # The little battery amp at her right foot, facing out into the gallery, with the player that
    # has the backing on it and both leads where they fell. The same free amp as the guitarist's.
    c, turn = np.array((-.66, 0, .34)), .22
    X, Z = u3((math.cos(turn), 0, -math.sin(turn))), u3((math.sin(turn), 0, math.cos(turn)))
    at = lambda x, z, h: c + X * x + Z * z + np.array((0, h, 0))
    def amp(points):
        q = np.stack([points[:, 0] * .00082, points[:, 2] * .00082, (points[:, 1] + 165) * .00082], 1)
        return np.array([at(x, z, h) for x, z, h in q])
    imported(m, 'musicians/amp.obj', amp, lambda *a: 'flat_guitar_amp')
    top = at(-.055, -.015, .285)
    obox(m, top, (X, Z, (0, 1, 0)), (.082, .018, .155), 'car_dark')
    rows = [[pp(at(-.092 + j * .0185, .000, .222 + i * .0315)) for j in range(5)] for i in range(5)]
    grid(m, rows, 'glow_saw_player', r=(0, 1, 1, 0), both=False)
    sweep(m, [tuple(at(.10, -.04, .20)), (-.48, .05, .22), (-.36, .012, .40), (-.50, .012, .56), (-.66, .012, .48), tuple(at(.14, .08, .06))],
          [.005] * 6, 'car_dark', 7, 6)
    sweep(m, [tuple(top + np.array((.03, -.07, 0))), (-.58, .16, .20), tuple(at(.12, -.06, .22))], [.0035] * 3, 'car_dark', 6, 5)
    # Water, a paper coffee cup going cold, and a spare bow in a tube against the chair.
    sweep(m, [(.42, 0, .12), (.42, .16, .12), (.42, .205, .12), (.42, .23, .12)], [.033, .033, .014, .013], 'brushed', 12, 3)
    sweep(m, [(.42, .225, .12), (.42, .250, .12)], [.014, .014], 'navy', 12, 1)
    rows = [[pp((.50 + r * math.sin(2 * math.pi * j / 18), y, .28 + r * math.cos(2 * math.pi * j / 18))) for j in range(19)]
            for y, r in ((0, .030), (.02, .034), (.115, .043), (.130, .045))]
    grid(m, rows, 'soft_saw_cup')
    face_disc(m, (.50, .134, .28), (0, 1, 0), .046, 'cream', 18, .004)
    bar(m, (.30, .012, -.30), (.24, .760, -.24), .021, 'navy', 12)
    bar(m, (.245, .700, -.245), (.24, .775, -.24), .023, 'car_dark', 12)

# December, made of her own triangles: a teal winter coat over the top she was scanned in, with
# her jeans and boots left hers, and a burgundy scarf at her throat. Nothing over her hands, and
# no cloth anywhere near skin. Twelve moments round the chain, three a stroke.
WORN = [dict(region='top', cloth='cloth_saw_coat', out=.026, hem=.012, underarm=.012, smooth=1),
        dict(region='torso', cloth='cloth_saw_scarf', out=.044, hem=.004, smooth=1, height=(1.115, 1.21))]
def worn_piece(k):
    def make(m):
        worn_garment(m, 'Female_Adult_07', ('playing', 5 + k // 3), WORN, k % 3 / 3)
        return []
    return make
PIECES = {**{f'saw_blade_{i}': blade_piece(.10 + .05 * i) for i in range(17)},
          **{f'saw_worn_{k}': worn_piece(k) for k in range(12)}, 'saw_bow': bow}

def woven(pic, seed=2, amount=.06):
    a = np.asarray(pic).astype('f4'); h, w = a.shape[:2]
    a *= (1 - amount / 2 + amount * ((np.arange(h) % 2)[:, None] - .5) + amount * noise(h, w, [(24, 1), (5, .5)], seed) - amount / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
def cloth_pic(base, seed=1, seams=()):
    a = np.full((256, 256, 3), base, 'f4')
    folds = 1 + .13 * np.sin(np.linspace(0, 38, 256)[None, :] + noise(256, 256, [(60, 1)], seed) * 5) + .06 * np.sin(np.linspace(0, 11, 256)[None, :] + seed)
    a *= (folds + .14 * noise(256, 256, [(36, 1), (6, .5)], seed) - .07)[..., None]
    down = np.linspace(0, 58, 256)[None, :] + noise(256, 256, [(70, 1)], seed + 4) * 7
    a *= (1 - .20 * (.5 + .5 * np.cos(down)) ** 6)[..., None]
    pic = woven(Image.fromarray(np.clip(a, 0, 255).astype('u1')), seed, .07); d = ImageDraw.Draw(pic)
    for x in seams: d.line((x, 0, x, 256), fill=tuple(int(c * .55) for c in base), width=3)
    return pic

def paint():
    r = np.random.default_rng(17)
    # Flat dark grey steel, one soft sheen along it and nothing drawn on it. The bend and the
    # station light do the rest; scratches and rosin at this size only read as stripes.
    S = 512; a = np.zeros((S, 256, 3), 'f4'); a[:] = (.47, .48, .49)
    y, x = np.mgrid[0:S, 0:256]
    a *= (.94 + .28 * np.exp(-((x - 165) / 52) ** 2) - .07 * np.exp(-((x - 18) / 42) ** 2))[..., None]
    blade = Image.fromarray(np.clip(a * 255, 0, 255).astype('u1'))
    # Walnut, oiled dark at the edges
    a = np.full((256, 256, 3), (.34, .17, .09), 'f4')
    a *= (.74 + .18 * np.sin(np.linspace(0, 95, 256)[None, :] + noise(256, 256, [(40, 1)], 6) * 8) + .24 * noise(256, 256, [(30, 1), (5, .5)], 6))[..., None]
    # The coat, with a zip up the front of its map and pockets; the back is the right half
    coat = cloth_pic((34, 72, 78), 5); d = ImageDraw.Draw(coat)
    d.line((64, 0, 64, 256), fill=(18, 34, 38), width=7); d.line((64, 0, 64, 256), fill=(54, 76, 80), width=2)
    for x in (18, 92): d.rounded_rectangle((x, 178, x + 34, 224), 5, outline=(20, 44, 48), width=4)
    d.rectangle((0, 238, 256, 256), fill=(26, 56, 62))
    scarf = cloth_pic((112, 34, 48), 8); d = ImageDraw.Draw(scarf)
    for x in range(0, 256, 32):
        d.line((x, 0, x + 44, 256), fill=(142, 54, 62), width=7); d.line((x + 14, 0, x + 58, 256), fill=(196, 150, 96), width=3)
    vinyl = Image.new('RGB', (256, 256), (38, 40, 46)); d = ImageDraw.Draw(vinyl)
    for _ in range(500):
        q, v = r.integers(0, 256), r.integers(0, 256); d.line((q, v, q + r.integers(-18, 19), v + r.integers(-3, 4)), fill=(66, 70, 80) if r.random() < .4 else (26, 28, 34), width=2)
    d.line((18, 34, 62, 48), fill=(150, 145, 130), width=3)   # the split, padding showing
    bucket = np.full((256, 256, 3), (.62, .46, .18), 'f4')
    bucket *= (.72 + .34 * noise(256, 256, [(44, 1), (7, .6)], 11) + .10 * np.sin(np.linspace(0, 70, 256)[None, :]))[..., None]
    sleeves = Image.new('RGB', (512, 256), (40, 44, 58)); d = ImageDraw.Draw(sleeves)
    for i, (base, ink) in enumerate((((34, 72, 86), (230, 220, 196)), ((128, 48, 52), (240, 226, 200)),
                                     ((226, 214, 190), (52, 58, 70)), ((48, 54, 74), (196, 164, 96)))):
        x = i * 128; d.rectangle((x, 0, x + 128, 256), fill=base)
        d.polygon([(x + 34, 218), (x + 58, 70), (x + 88, 48), (x + 96, 58), (x + 68, 82), (x + 62, 218)], fill=(150, 162, 178))
        d.line((x + 16, 150, x + 112, 132), fill=ink, width=4)
        d.text((x + 64, 24), 'SAW', font=font(25), fill=ink, anchor='mm')
    player = Image.new('RGB', (128, 256), (18, 24, 34)); d = ImageDraw.Draw(player)
    d.rectangle((14, 24, 114, 112), fill=(34, 72, 86)); d.polygon([(44, 104), (62, 42), (88, 34), (70, 104)], fill=(160, 176, 192))
    for y, w in ((132, 78), (150, 54)): d.rounded_rectangle((25, y, 25 + w, y + 8), 4, fill=(190, 200, 212))
    d.rectangle((16, 184, 112, 190), fill=(70, 82, 98)); d.rectangle((16, 184, 68, 190), fill=(220, 228, 238))
    d.ellipse((48, 202, 80, 234), outline=(210, 218, 230), width=3); d.polygon([(60, 210), (60, 226), (72, 218)], fill=(210, 218, 230))
    bill = Image.new('RGB', (128, 128), (196, 204, 186)); d = ImageDraw.Draw(bill)
    d.rectangle((4, 20, 124, 108), outline=(90, 112, 92), width=3); d.ellipse((46, 38, 82, 90), outline=(90, 112, 92), width=3)
    d.text((10, 26), '5', font=font(22), fill=(70, 92, 74)); d.text((104, 78), '5', font=font(22), fill=(70, 92, 74))
    box = cloth_pic((96, 78, 58), 13); tote = cloth_pic((58, 66, 58), 14); case = cloth_pic((34, 36, 42), 15)
    cup = Image.new('RGB', (128, 128), (232, 226, 214)); d = ImageDraw.Draw(cup)
    d.rectangle((0, 48, 128, 88), fill=(150, 112, 78)); d.rectangle((0, 6, 128, 18), fill=(206, 198, 182))
    return {'steel_saw_blade': blade, 'wood_saw_handle': a, 'cloth_saw_coat': coat, 'cloth_saw_scarf': scarf,
            'soft_saw_vinyl': vinyl, 'steel_saw_bucket': bucket, 'flat_saw_sleeves': sleeves,
            'glow_saw_player': player, 'flat_saw_bill': bill, 'soft_saw_box': box, 'cloth_saw_tote': tote,
            'cloth_saw_case': case, 'soft_saw_cup': cup}

def hear():
    # Sixteen seconds of ours, four bow strokes over a backing track out of the little amp. A saw
    # is nearly a pure sine: the note is always arriving from the last one, vibrato comes in after
    # it lands, the bow can just be heard on the edge, and the sound dips where the bow turns.
    # The bends below are the poses' bends, so the blade is where the note is. The backing is a
    # waltz on a piano nobody would mistake for a concert, with the bottom and top taken off by
    # a speaker the size of a lunchbox. No tune anybody owns, and no words.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(23)
    seconds = 16.0; n = secs(seconds); t = t_of(n)
    # When the blade is how bent. Notes are held, then travelled to, the way a saw has to do it.
    bend_points = [(0, .15), (.85, .15), (1.15, .406), (1.85, .406), (2.15, .598), (2.85, .598), (3.15, .726),
                   (4.55, .726), (4.85, .598), (5.55, .598), (5.85, .406), (6.55, .406), (6.90, .278),
                   (8.45, .278), (8.75, .406), (9.35, .406), (9.65, .598), (10.25, .598), (10.55, .726),
                   (11.00, .726), (11.30, .854), (12.65, .854), (12.95, .726), (13.45, .726), (13.75, .598),
                   (14.25, .598), (14.55, .406), (15.00, .406), (15.45, .15), (16, .15)]
    bend = np.interp(t, [q[0] for q in bend_points], [q[1] for q in bend_points])
    bend = np.convolve(np.pad(bend, (2400, 2400), mode='wrap'), np.ones(4800) / 4800, mode='valid')[:n]
    midi = 62 + (bend - .15) / .064
    settled = np.clip(1 - np.abs(np.gradient(midi) * SR) / 2.2, 0, 1)
    vibrato = 1 + .0075 * settled ** 2 * np.sin(2 * np.pi * (5.1 * t + .35 * np.sin(2 * np.pi * t / 4)))
    f = 440 * 2 ** ((midi - 69) / 12) * vibrato
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = np.sin(ph) + .16 * np.sin(2 * ph + .4) + .045 * np.sin(3 * ph + 1.1) + .012 * np.sin(4 * ph)
    # A stroke speaks, carries, and lets go a little before the bow turns round.
    local = t % 4
    amp = (.34 + .66 * np.clip(local / .45, 0, 1) ** .7) * (1 - .42 * np.clip((local - 3.55) / .45, 0, 1) ** 2)
    amp *= .92 + .10 * np.sin(2 * np.pi * t / 8 + .6) + .16 * bend
    r = np.random.default_rng(31)
    bow_noise = band(r.normal(0, 1, (n, 1)), 2400, 7600)[:, 0]
    bow_noise *= .020 + .055 * np.exp(-local / .35) + .030 * (1 - settled)
    lead = ((saw * .72 + bow_noise) * amp)[:, None]
    # The backing. Two seconds a bar, bass then the chord twice, played a little behind her.
    chords = [(50, (62, 66, 69)), (55, (62, 67, 71)), (47, (62, 66, 71)), (52, (64, 67, 71)),
              (57, (64, 69, 73)), (57, (64, 69, 73)), (50, (62, 66, 69)), (50, (62, 66, 69))]
    backing = np.zeros((n, 1))
    def piano(at, note, how, long=1.9):
        q = secs(long); x = t_of(q); hz = 440 * 2 ** ((note - 69) / 12); y = np.zeros(q)
        for k in range(1, 9):
            y += np.sin(2 * np.pi * hz * k * x * (1 + .00018 * k * k) + k) / k ** 1.55 * np.exp(-x * (1.1 + .55 * k))
        y *= np.clip(x / .006, 0, 1) * np.exp(-x * .55) * how
        i = secs(at) % n
        while len(y):
            j = min(len(y), n - i); backing[i:i + j, 0] += y[:j]; y, i = y[j:], 0
    for i, (root, chord) in enumerate(chords):
        at = i * 2 + .035
        piano(at, root - 12, .62, 2.4); piano(at + .012, root, .24, 2.0)
        for beat, how in ((.667, .30), (1.333, .22)):
            for j, note in enumerate(chord): piano(at + beat + j * .018, note, how, 1.5)
        piano(at + 1.72, chord[-1] + 12, .075, 1.1)   # the track filling its own bar
    backing = shape(np.tanh(backing * 1.25) / 1.25, low=5200, high=165)
    mix = lead + backing * .46
    def in_tiles(x, wet, tail):
        y = room(x, wet=wet, seconds=tail); out = y[:n].copy()
        if len(y) > n: out[:len(y) - n] += y[n:]
        return out
    def loop_file(x, wanted):
        x = level(np.tanh(level(x, .34) * 1.35) / 1.35, wanted)
        k = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
        x[:k] *= w; x[-k:] *= w[::-1]; return x
    return {'musical_saw_close.ogg': loop_file(in_tiles(mix, .26, 2.6), .17),
            'musical_saw_far.ogg': loop_file(shape(in_tiles(mix, .92, 3.8), low=2400), .17)}
