# Double seconds at the far end of the Broadway platform: two chrome pans on spider stands,
# a yellow tip bucket, and the round cases they came in stacked beside him.
#
# What the subway actually has, counted off fourteen clips of people playing these in New
# York stations: a single tenor sitting down, a single tenor on a tall stand, and, for a man
# standing up with room round him, double seconds. No amp in any of the double second clips
# and almost nothing under 120 Hz in the sound of them, so there is no speaker and no backing
# here either. The pans are tipped hard toward the player, their skirts are deep chrome with
# the drum's ribs still in them, the sticks are short with rubber tubing on the ends, and
# there is a bucket for money in front. In December, January and February they are in a coat, which is what he is in.
#
# Nothing free is this instrument. The one steelpan in the free libraries is a rusted, mouldy
# prop made to sit in a cave, under a licence that would do but behind an account; the rest
# of what a search turns up is frying pans and oil drums. So the pans are ours, from the drum
# they are made of and a double second's own note layout: 57.2 cm across, sunk 14.8 cm, eight
# big areas round the edge, six inside them and one in the middle, every area hammered up out
# of the dish with a groove round it. The areas are geometry, not a picture, because chrome
# in this game is a mirror of the lamps and a flat picture of notes reflects like a plate.
# tools/playing/steel_pan.py puts his hands on five of those areas a pan and
# src/more/steel_pan.h has the tune that walks between them.
import math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
def grid(m, rows, mat, r=FULL, both=True, uvs=None):
    # One continuous map, and the shading averaged at every point the faces share. The bake
    # samples a face at a time, which turns plain cloth and hammered steel into a checker.
    quads = []
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            a = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
            if uvs is not None: q = [uvs[i][j], uvs[i][j + 1], uvs[i + 1][j + 1], uvs[i + 1][j]]
            else:
                u = lambda k, w: (r[0] + (r[2] - r[0]) * k / (len(rows[0]) - 1), r[1] + (r[3] - r[1]) * w / (len(rows) - 1))
                q = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]
            quads.append((a, q))
    shared = {}
    for pts, _ in quads:
        q = [np.array(x, 'f8') for x in pts]; n = np.cross(q[1] - q[0], q[2] - q[0])
        for x in pts: shared[tuple(np.round(x, 6))] = shared.get(tuple(np.round(x, 6)), 0) + n
    for pts, uv in quads:
        ns = [tuple(u3(shared[tuple(np.round(x, 6))])) for x in pts]
        m.poly(pts, mat, uv, ns)
        if both: m.poly(pts[::-1], mat, uv[::-1], [tuple(-np.array(n)) for n in ns[::-1]])

# A double second, in the player's metres. These are the pose's numbers too.
PAN_R, TIP = .286, math.radians(20)
# Every note area: its pitch, the angle round the pan from the far edge, and how far out.
# The two pans of a double second split the chromatic scale between them, which is why the
# tune has to use both hands and why no hand can play it on its own.
LAYOUT = {1: [(68, 5, .76), (60, 52, .76), (66, 97, .76), (58, 142, .76), (54, 182, .76), (62, 227, .76), (56, 272, .76), (64, 317, .76),
              (80, 2, .42), (72, 62, .42), (78, 127, .42), (70, 182, .42), (74, 237, .42), (76, 302, .42), (82, 0, 0)],
          -1: [(67, 5, .76), (59, 52, .76), (65, 97, .76), (57, 142, .76), (53, 182, .76), (61, 227, .76), (55, 272, .76), (63, 317, .76),
               (79, 2, .42), (71, 62, .42), (77, 127, .42), (69, 182, .42), (73, 237, .42), (75, 302, .42), (81, 0, 0)]}
def note_at(note):
    _, angle, out = note; a = math.radians(angle)
    return np.array((-math.sin(a) * out * PAN_R, math.cos(a) * out * PAN_R))
def note_shape(note):
    return (.062, .081) if note[2] > .6 else (.046, .053) if note[2] else (.044, .052)   # out along the radius, then across it
def note_q(note, q):
    c = note_at(note); radial, across = note_shape(note)
    e = c / np.linalg.norm(c) if np.linalg.norm(c) else np.array((0., 1.))
    d = np.asarray(q, 'f8') - c
    return np.hypot((d @ e) / radial, (d @ np.array((-e[1], e[0]))) / across)
def dish_depth(side, u, v):
    # The sunk bowl, with every note hammered up out of it and a groove where the tuner
    # stopped the area from talking to its neighbours. The middle of an area is near enough
    # flat, which is what throws one whole lamp back at you as you walk past.
    r = math.hypot(u, v) / PAN_R
    depth = .148 * max(0., 1 - r * r) ** .82
    lift, groove = 0., 0.
    for note in LAYOUT[side]:
        q = float(note_q(note, (u, v)))
        if q < 1.35:
            lift = max(lift, .008 * (1 - min(q, 1.) ** 3) ** .5)   # near enough flat in the middle, bent hard at the edge, so each area takes a lamp at its own moment
            groove = max(groove, .0055 * math.exp(-((q - 1.) / .09) ** 2))
    return depth - lift + groove
def pan_axes(side):
    centre = np.array((side * .305, 1.01, .45))
    return centre, np.array((1., 0, 0)), np.array((0, math.sin(TIP), math.cos(TIP))), np.array((0, math.cos(TIP), -math.sin(TIP)))
def pan_point(side, u, v, up=0.):
    c, x, away, n = pan_axes(side)
    return c + x * u + away * v + n * up

def pan(m, side):
    c, x, away, n = pan_axes(side)
    half = 0. if side > 0 else .5
    # The face. Rings, because a pan is made in rings, fine enough that a groove is a groove.
    rows, uvs = [], []
    for i in range(43):
        r = PAN_R * (i / 42) ** .92; row, uv = [], []
        for j in range(129):
            a = 2 * math.pi * j / 128; u, v = r * math.cos(a), r * math.sin(a)
            row.append(pp(pan_point(side, u, v, -dish_depth(side, u, v))))
            uv.append((half + (u / PAN_R * .5 + .5) * .5, .5 - v / PAN_R * .5))
        rows.append(row); uvs.append(uv)
    grid(m, rows, 'steel_pan_face', both=False, uvs=uvs)
    # Underneath it is the same hammering the other way, duller, and you can see it through
    # the open bottom of the skirt from a train door. Fewer rings: nobody reads it.
    rows = []
    for i in range(19):
        r = PAN_R * i / 18; row = []
        for j in range(65):
            a = 2 * math.pi * j / 64; u, v = r * math.cos(a), r * math.sin(a)
            row.append(pp(pan_point(side, u, v, -dish_depth(side, u, v) - .003)))
        rows.append(row)
    grid(m, [row[::-1] for row in rows], 'steel_pan_skirt', both=False, r=(0, .82, 1, 1))
    # The rolled rim the drum came with, and the skirt under it: deep, with two ribs rolled
    # into it, a seam, and the dents a pan gets from being carried down stairs every day.
    # The two ribs are bends, not lines in a picture: about 5 mm proud over 16 mm, the
    # rolled beads of the drum the pan was sunk from. Chrome is a cube map of this station
    # in the shader, so these are what break the platform's reflection into bands.
    profile = [(0.004, .001), (-.012, .002), (-.028, .0005), (-.058, -.0005), (-.068, .0025), (-.078, .0045),
               (-.088, .0025), (-.098, -.0005), (-.150, -.001), (-.178, -.001), (-.188, .002), (-.198, .004),
               (-.208, .002), (-.218, -.001), (-.252, -.0015), (-.268, .0005), (-.276, -.002)]
    rows, uvs = [], []
    for k, (down, proud) in enumerate(profile):
        row, uv = [], []
        for j in range(97):
            a = 2 * math.pi * j / 96
            dent = -.0016 * max(0., math.cos(a - (1.2 if side > 0 else 4.0))) ** 6 * math.sin(math.pi * k / (len(profile) - 1)) \
                   -.0012 * max(0., math.cos(a - 5.3)) ** 9
            r = PAN_R + proud + dent
            row.append(pp(pan_point(side, r * math.cos(a), r * math.sin(a), down)))
            uv.append(((j / 96 + (0 if side > 0 else .37)) % 1, k / (len(profile) - 1) * .78))
        rows.append(row); uvs.append(uv)
    grid(m, rows, 'steel_pan_skirt', both=False, uvs=uvs)
    # Inside the skirt, dark, as far up as anybody can see, and the rim's own roll over the top.
    rows = [[pp(pan_point(side, (PAN_R - .006) * math.cos(2 * math.pi * j / 64), (PAN_R - .006) * math.sin(2 * math.pi * j / 64), d))
             for j in range(65)] for d in (-.276, -.190)]
    grid(m, [row[::-1] for row in rows], 'car_dark', both=False)
    rows = []
    for k in range(13):
        a = 2 * math.pi * k / 12; row = []
        for j in range(97):
            b = 2 * math.pi * j / 96; r = PAN_R + .001 + .0085 * math.cos(a)
            row.append(pp(pan_point(side, r * math.cos(b), r * math.sin(b), .002 + .0085 * math.sin(a))))
        rows.append(row)
    grid(m, rows, 'steel_pan_skirt', both=False, r=(0, .80, 1, .84))
    # Three lugs under the rim, where the stand's arms take it and where it hangs in a band.
    for a in (math.radians(25), math.radians(155), math.radians(270)):
        q = pan_point(side, (PAN_R + .004) * math.cos(a), (PAN_R + .004) * math.sin(a), -.045)
        out = u3(x * math.cos(a) + away * math.sin(a))
        obox(m, q, (u3(np.cross(n, out)), n, out), (.032, .058, .007), 'steel')
        face_disc(m, q + out * .006 - n * .018, out, .008, 'car_dark', 12)

def stand(m, side):
    # A spider stand a pan: a post, three legs with rubber feet, a collar and a wing knob,
    # and three arms up to the lugs. Nothing touches the bowl, because the bowl is the sound.
    cx, cz = side * .305, .49
    bar(m, (cx, .16, cz), (cx, .74, cz + .015), .014, 'steel', 12)
    bar(m, (cx, .30, cz + .004), (cx, .375, cz + .007), .021, 'car_dark', 12)      # the collar
    bar(m, (cx, .68, cz + .013), (cx, .74, cz + .015), .019, 'car_dark', 12)
    knob = np.array((cx + side * .055, .345, cz - .01))
    bar(m, (cx, .345, cz), tuple(knob), .006, 'steel', 8)
    for d in (-1, 1): obox(m, knob + np.array((0, d * .020, 0)), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (.012, .016, .032), 'car_dark')
    feet = [(cx - .30, .78), (cx + .31, .76), (cx + side * .04, .16)]
    for fx, fz in feet:
        sweep(m, [(cx, .36, cz + .006), ((cx + fx) / 2, .17, (cz + fz) / 2), (fx, .025, fz)], [.011, .010, .009], 'steel', 10, 5)
        bar(m, (cx, .17, cz), ((cx + fx) / 2, .165, (cz + fz) / 2), .005, 'steel', 7)   # the brace
        ball(m, pp((fx, .016, fz)), (.026, .034, .015), 'prop_rubber', FULL, 10, 6)
    c, x, away, n = pan_axes(side)
    for a in (math.radians(25), math.radians(155), math.radians(270)):
        lug = pan_point(side, (PAN_R + .010) * math.cos(a), (PAN_R + .010) * math.sin(a), -.075)
        elbow = np.array((cx, .72, cz + .015)) * .38 + lug * .62 + np.array((0, -.055, 0))
        sweep(m, [(cx, .72, cz + .015), tuple(elbow), tuple(lug)], [.009, .0085, .008], 'steel', 9, 5)
        ball(m, pp(lug), (.017, .017, .014), 'prop_rubber', FULL, 9, 6)

def bucket(m):
    # The yellow bucket in front of him, which is in half the clips: faded, scuffed where
    # shoes have caught it, bills folded into it and coins over them.
    cx, cz = -.07, 1.04
    profile = [(0, .118), (.014, .122), (.05, .126), (.20, .140), (.27, .148), (.292, .155), (.305, .152)]
    rows = [[pp((cx + r * math.sin(2 * math.pi * j / 32), y, cz + r * math.cos(2 * math.pi * j / 32))) for j in range(33)] for y, r in profile]
    grid(m, rows, 'flat_pan_bucket', both=False)
    rows = [[pp((cx + r * math.sin(2 * math.pi * j / 32), y, cz + r * math.cos(2 * math.pi * j / 32))) for j in range(33)]
            for y, r in ((.305, .146), (.235, .136))]
    grid(m, [row[::-1] for row in rows], 'flat_pan_bucket', both=False, r=(0, .85, 1, 1))
    face_disc(m, (cx, .222, cz), (0, 1, 0), .137, 'car_dark', 28)
    r = np.random.default_rng(19)
    for i in range(5):
        a = r.uniform(-1.1, 1.1)
        obox(m, (cx + r.uniform(-.07, .07), .226 + i * .0025, cz + r.uniform(-.06, .06)),
             ((math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)), (.150, .065, .0025), 'flat_pan_bill')
    for i in range(14):
        face_disc(m, (cx + r.uniform(-.10, .10), .238 + r.uniform(0, .005), cz + r.uniform(-.09, .09)), (0, 1, 0), .0115, 'brushed', 10, .0012)
    sweep(m, [(cx - .150, .285, cz), (cx - .185, .17, cz + .05), (cx - .12, .035, cz + .13), (cx + .02, .018, cz + .165)],
          [.004] * 4, 'steel', 7, 6)   # the wire handle, down where it fell
    bar(m, (cx - .09, .022, cz + .145), (cx + .01, .018, cz + .165), .012, 'car_dark', 9)

def cases(m):
    # Two round cases stacked at his left, the size of the pans and no smaller, with their
    # zips, handles and the strap he carries them by. A backpack against them, a bottle and
    # a coffee going cold by a leg.
    for k, (cx, cz, y, turn) in enumerate(((.80, .10, 0, .3), (.775, .13, .145, -.18))):
        rows = []
        for dy, r in ((.004, .288), (.020, .306), (.062, .312), (.078, .306), (.118, .310), (.138, .292)):
            rows.append([pp((cx + r * math.sin(2 * math.pi * j / 36 + turn), y + dy, cz + r * math.cos(2 * math.pi * j / 36 + turn)))
                         for j in range(37)])
        grid(m, rows, 'cloth_pan_case', both=False, r=(0, k * .5, 1, k * .5 + .38))
        face_disc(m, (cx, y + .140, cz), (0, 1, 0), .292, 'cloth_pan_case', 36, .012, r=(k * .5, .55, k * .5 + .5, 1))
        for a in (turn + .6, turn + 3.7):
            q = np.array((cx + .310 * math.sin(a), y + .072, cz + .310 * math.cos(a)))
            sweep(m, [tuple(q + np.array((-.055 * math.cos(a), 0, .055 * math.sin(a)))),
                      tuple(q + np.array((.045 * math.sin(a), .012, .045 * math.cos(a)))),
                      tuple(q + np.array((.055 * math.cos(a), 0, -.055 * math.sin(a))))], [.010] * 3, 'car_dark', 7, 5)
    sweep(m, [(.52, .30, .34), (.66, .36, .46), (.86, .33, .50), (1.02, .26, .38)], [.009] * 4, 'car_dark', 6, 6)   # the carrying strap, loose
    ball(m, pp((.58, .20, -.22)), (.165, .125, .210), 'cloth_pan_pack', FULL, 18, 11, wobble=.05, seed=6, flat=.75)
    obox(m, (.58, .17, -.085), ((1, 0, .08), (0, 0, 1), (0, 1, 0)), (.210, .055, .230), 'cloth_pan_pack', r=(.5, 0, 1, 1))
    for x in (.505, .655):
        sweep(m, [(x, .40, -.24), (x + .02, .30, -.35), (x, .08, -.36)], [.016] * 3, 'car_dark', 7, 5)
    sweep(m, [(-.56, 0, .30), (-.56, .165, .30), (-.56, .21, .30), (-.56, .235, .30)], [.034, .034, .015, .014], 'brushed', 12, 3)
    sweep(m, [(-.56, .23, .30), (-.56, .256, .30)], [.015, .015], 'navy', 12, 1)
    rows = [[pp((-.46 + r * math.sin(2 * math.pi * j / 18), y, .42 + r * math.cos(2 * math.pi * j / 18))) for j in range(19)]
            for y, r in ((0, .031), (.02, .035), (.118, .044), (.132, .046))]
    grid(m, rows, 'soft_pan_cup', both=False)
    face_disc(m, (-.46, .136, .42), (0, 1, 0), .047, 'cream', 18, .004)
    bar(m, (-.305, .44, .492), (.305, .44, .492), .009, 'steel', 10)   # the bar that keeps the stands a pair

def build(m):
    for side in (1, -1): pan(m, side); stand(m, side)
    bucket(m); cases(m)

def stick_piece(side, lift):
    # A stick in his hand, the grip at the origin: 23 cm of wood with rubber tubing over the
    # last three, and a piece for every step of its lift so the tip can leave the note, hover
    # and fall again while his wrist is already on its way somewhere else.
    def make(m):
        a = math.radians(lift)
        def turned(q):
            q = np.array(q, 'f8')
            return np.array((q[0], q[1] * math.cos(a) + q[2] * math.sin(a), -q[1] * math.sin(a) + q[2] * math.cos(a)))
        tip = np.array((-side * .024, -.132, .146)); way = u3(tip)
        sweep(m, [tuple(turned(-way * .052)), tuple(turned(way * .02)), tuple(turned(tip - way * .034))],
              [.0070, .0066, .0054], 'wood_pan_stick', 10, 4)
        sweep(m, [tuple(turned(tip - way * .038)), tuple(turned(tip - way * .012)), tuple(turned(tip + way * .004))],
              [.0095, .0105, .0090], 'flat_pan_rubber', 12, 3)
        return []
    return make

# December, made of his own triangles: a navy winter coat over the sweater he was scanned in. Nothing over his hands, because a pan player in
# gloves is a man who has given up. Twenty five moments round the ring, five a way, because he crosses between places in a quarter of a second and a sleeve left behind his arm shows.
WORN = [dict(region='top', cloth='cloth_pan_coat', out=.028, hem=.014, underarm=.013, smooth=1, height=(.82, 1.52))]
def worn_piece(k):
    def make(m):
        worn_garment(m, 'Male_Adult_18', ('playing', k // 5), WORN, k % 5 / 4)
        return []
    return make
PIECES = {**{f'steel_pan_stick_{s}_{i}': stick_piece(side, lift)
             for s, side in (('l', 1), ('r', -1)) for i, lift in enumerate((0, 5, 10, 16, 22, 29, 37))},
          **{f'steel_pan_worn_{k}': worn_piece(k) for k in range(25)}}

def woven(pic, seed=2, amount=.06):
    a = np.asarray(pic).astype('f4'); h, w = a.shape[:2]
    a *= (1 - amount / 2 + amount * ((np.arange(h) % 2)[:, None] - .5) + amount * noise(h, w, [(24, 1), (5, .5)], seed) - amount / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
def cloth_pic(base, seed=1):
    a = np.full((256, 256, 3), base, 'f4')
    folds = 1 + .12 * np.sin(np.linspace(0, 34, 256)[None, :] + noise(256, 256, [(60, 1)], seed) * 5) + .05 * np.sin(np.linspace(0, 11, 256)[None, :] + seed)
    a *= (folds + .13 * noise(256, 256, [(36, 1), (6, .5)], seed) - .065)[..., None]
    return woven(Image.fromarray(np.clip(a, 0, 255).astype('u1')), seed, .07)

def paint():
    r = np.random.default_rng(23)
    # Chrome is mostly the room, and the lamps in the shader are fourteen times the roof,
    # so the picture is dark: black where the dish sees the station, white only where a lamp
    # is really in it, hammered all over, a groove round every area, a little wear
    # where the rubber lands and the tuner's scratches between them. No note names. A pan
    # with the names painted on is a teaching pan, and he is not teaching.
    face = np.zeros((256, 512, 3), 'f4')
    for side, x0 in ((1, 0), (-1, 256)):
        y, x = np.mgrid[0:256, 0:256]
        u, v = (x / 255 * 2 - 1) * PAN_R, (1 - y / 255 * 2) * PAN_R
        a = np.full((256, 256), .22, 'f4')
        a *= .93 + .14 * noise(256, 256, [(26, 1), (7, .7), (3, .4)], 4 if side > 0 else 9)
        a *= 1 + .05 * np.sin(np.hypot(u, v) * 900 + noise(256, 256, [(40, 1)], 3) * 9)   # polishing, in rings
        for i, note in enumerate(LAYOUT[side]):
            q = note_q(note, np.stack((u, v), -1))
            a *= 1 + (.03 + .11 * math.sin(i * 2.7 + side * 1.3)) * np.clip(1 - q, 0, 1) ** .6   # no two areas catch the lamps the same way
            a *= 1 - .38 * np.exp(-((q - 1.) / .075) ** 2)
            a *= 1 - .08 * np.exp(-(q / .30) ** 2)      # where the sticks have been landing for years
        a[np.hypot(u, v) > PAN_R] = .10
        face[:, x0:x0 + 256] = np.clip(a, 0, 1)[..., None] * np.array((.985, 1.0, 1.025))
    # The skirt's own picture is only the steel under the mirror: polishing, a seam, and
    # scuffs at the bottom. The station bent round the drum is not painted here at all. It
    # is resources/tex/steel_pan_cube_0..5.tex, this platform taken from the pans a metre
    # up in six directions at ninety degrees, nobody in it, and the shader mirrors that.
    S = np.zeros((256, 512, 3), 'f4') + .22
    S *= (.94 + .12 * noise(256, 512, [(52, 1), (9, .5)], 8))[..., None]
    S[:, 118:122] *= .5
    S[205:] *= np.linspace(1, .70, 51)[:, None, None]
    S *= np.array((.985, 1.0, 1.02))
    coat = cloth_pic((25, 29, 38), 5); d = ImageDraw.Draw(coat)
    d.line((64, 0, 64, 256), fill=(15, 19, 30), width=8); d.line((64, 0, 64, 256), fill=(66, 74, 92), width=2)
    for yy in range(28, 256, 46): d.line((0, yy, 256, yy), fill=(22, 28, 44), width=3)   # quilted, in bands
    for x in (14, 94): d.rounded_rectangle((x, 184, x + 36, 228), 5, outline=(16, 21, 34), width=4)
    d.rectangle((0, 240, 256, 256), fill=(22, 28, 44))
    bucket_pic = np.full((256, 256, 3), (168, 132, 46), 'f4')
    bucket_pic *= (.76 + .34 * noise(256, 256, [(42, 1), (8, .6)], 11))[..., None]
    pic = Image.fromarray(np.clip(bucket_pic, 0, 255).astype('u1')); d = ImageDraw.Draw(pic)
    for i in range(160):
        x, y = r.integers(0, 256), r.integers(0, 256)
        d.line((x, y, x + r.integers(-26, 27), y + r.integers(-4, 5)), fill=(96, 84, 52) if r.random() < .6 else (226, 196, 110), width=2)
    d.rectangle((0, 218, 256, 256), fill=(70, 64, 48))
    bill = Image.new('RGB', (128, 128), (104, 112, 96)); d = ImageDraw.Draw(bill)
    d.rectangle((4, 20, 124, 108), outline=(90, 112, 92), width=3); d.ellipse((46, 38, 82, 90), outline=(90, 112, 92), width=3)
    d.text((10, 26), '5', font=font(22), fill=(70, 92, 74)); d.text((104, 78), '5', font=font(22), fill=(70, 92, 74))
    case = cloth_pic((36, 38, 44), 15); d = ImageDraw.Draw(case)
    for y in (58, 186): d.line((0, y, 256, y), fill=(14, 15, 18), width=5); d.line((0, y + 5, 256, y + 5), fill=(78, 82, 92), width=2)
    cup = Image.new('RGB', (128, 128), (232, 226, 214)); d = ImageDraw.Draw(cup)
    d.rectangle((0, 48, 128, 90), fill=(150, 112, 78)); d.rectangle((0, 6, 128, 18), fill=(206, 198, 182))
    return {'steel_pan_face': face, 'steel_pan_skirt': S, 'cloth_pan_coat': coat, 'flat_pan_bucket': pic,
            'flat_pan_bill': bill, 'cloth_pan_case': case, 'cloth_pan_pack': cloth_pic((46, 54, 48), 14),
            'soft_pan_cup': cup,
            'wood_pan_stick': np.full((128, 128, 3), (.62, .47, .29), 'f4') * (.85 + .25 * noise(128, 128, [(20, 1)], 6))[..., None],
            'flat_pan_rubber': np.full((128, 128, 3), (.30, .10, .09), 'f4') * (.8 + .35 * noise(128, 128, [(12, 1)], 2))[..., None]}

# The tune. Thirty two places, two beats each, walking the ring of five in
# tools/playing/steel_pan.py, and a pattern of sticks for each. src/more/steel_pan.h has
# these same three tables, because a note you can hear has to be a stick you can see fall.
PAN_SEQUENCE = [0, 1, 2, 1, 2, 3, 4, 0, 1, 2, 3, 2, 3, 4, 0, 4,
                0, 4, 3, 4, 0, 1, 2, 3, 4, 0, 1, 2, 1, 2, 3, 4]
PAN_PATTERNS = [0, 1, 2, 1, 3, 2, 3, 0, 1, 3, 4, 2, 1, 3, 5, 3,
                0, 3, 2, 3, 0, 1, 4, 2, 3, 0, 1, 3, 1, 4, 3, 5]
# When in the two beats, which hand (0 left, 1 right), and how hard. The left stick is a
# breath behind the right on a chord, the way two hands are, and nothing lands exactly
# where a machine would put it.
PAN_STICKS = [
    [(0, 1, .95), (.02, 0, .92), (.75, 1, .55), (1.0, 0, .72), (1.5, 1, .62)],
    [(0, 0, .90), (.5, 1, .58), (.75, 0, .52), (1.0, 1, .80), (1.03, 0, .78), (1.5, 0, .55)],
    [(0, 1, .90), (.02, 0, .88), (1.0, 0, .62), (1.5, 1, .58)],
    [(0, 1, .94), (.02, 0, .90), (.5, 1, .60), (.75, 0, .62), (1.0, 1, .70), (1.25, 0, .60), (1.5, 1, .72)],
    [(0, 1, .92), (.02, 0, .88), (.75, 1, .50), (.875, 1, .42), (1.0, 1, .66), (1.25, 0, .58), (1.5, 1, .62)],
    [(0, 0, .85), (.75, 1, .55), (1.5, 0, .60)],
]
PAN_NOTES = [(62, 55), (74, 71), (76, 79), (72, 81), (78, 69)]   # left and right, at each place

def hear():
    # Ours, and nobody else's: a calypso strum in G at the speed the man in the clips plays,
    # 104, on the ten note areas his sticks can reach from the five places he stands in.
    # Double seconds are the harmony of a steel band, so this is chords with the top note
    # moving, which is also what one man on a platform does with them. No backing, no shaker,
    # no tune anybody owns, and every note in it is a stick falling in the picture.
    #
    # A pan area is tuned to its note, its octave and its fifth, and the rest of the steel
    # does not agree with any of them: inharmonic edge modes that speak first and die first,
    # a skirt that rings underneath, and two halves of the area a shade apart so a long note
    # beats slowly instead of standing still. Rubber on chrome is a short bright tick, not a
    # click, and the low areas ring for seconds over everything after them.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(29)
    beat, seconds = 60 / 104, 60 / 104 * 64
    n = secs(seconds); dry = np.zeros((n, 2)); r = np.random.default_rng(31)
    def strike(at, midi, how, hand):
        f = 440 * 2 ** ((midi - 69) / 12)
        long = 3.4 if midi < 65 else 2.6 if midi < 74 else 1.9
        t = t_of(secs(long)); y = np.zeros(len(t))
        ring = 1.15 if midi < 65 else .85 if midi < 74 else .62
        for mult, amp, decay in ((1, 1.0, ring), (2, .58, ring * .72), (3, .30, ring * .45), (4.16, .16, .20),
                                 (5.43, .09, .12), (7.91, .05, .07), (11.3, .025, .04)):
            # Hit harder and the steel above the note speaks up, which is most of the accent
            y += np.sin(2 * np.pi * f * mult * t + r.uniform(0, 3)) * amp * (how ** (1 + mult * .12)) * np.exp(-t / decay)
        y += .42 * np.sin(2 * np.pi * f * 1.0016 * t + .7) * np.exp(-t / (ring * .9))       # the other half of the area
        y += .10 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t / 1.3)                        # the skirt under it
        tick = band(r.normal(0, 1, (len(t), 1)), 2200, 9500)[:, 0]
        y += tick * np.exp(-t / .016) * .30 * how + tick * np.exp(-t / .09) * .045
        y *= np.clip(t / .0025, 0, 1) * how * (1.12 if midi < 65 else 1)
        # The pans are 60 cm apart and you are in front of them, so a hand is a little to its side
        side = .16 if hand == 0 else -.16
        stereo = np.stack((y * (1 - side), y * (1 + side)), 1)
        i = secs(at) % n
        while len(stereo):
            j = min(len(stereo), n - i); dry[i:i + j] += stereo[:j]; stereo, i = stereo[j:], 0
    for visit, (key, pattern) in enumerate(zip(PAN_SEQUENCE, PAN_PATTERNS)):
        for when, hand, how in PAN_STICKS[pattern]:
            # He pushes the top of a phrase and lets the end of one fall back
            lean = 1 + .07 * math.sin(2 * math.pi * visit / 8)
            strike((visit * 2 + when) * beat, PAN_NOTES[key][hand], how * lean, hand)
    def in_tiles(x, wet, tail):
        y = room(x, wet=wet, seconds=tail); out = y[:n].copy()
        if len(y) > n: out[:len(y) - n] += y[n:]
        return out
    def loop_file(x, wanted):
        x = level(np.tanh(level(x, .34) * 1.3) / 1.3, wanted)
        k = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
        x[:k] *= w; x[-k:] *= w[::-1]; return x
    return {'steel_pan_close.ogg': loop_file(in_tiles(dry, .30, 2.8), .17),
            'steel_pan_far.ogg': loop_file(shape(in_tiles(dry, .95, 4.2), low=2600), .17)}
