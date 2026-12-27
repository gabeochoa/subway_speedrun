# A cellist in the gallery over the 4 5 6, with the cello between her knees and its case open beside her.
# The instrument is built in its own axes from a real outline, then leaned back at her the way the
# photographs show it: upper bout below her sternum, scroll beside her ear, endpin on a rock stop.
# Her pose in tools/people_playing.py puts her left hand on this neck, and the bow is a piece of its
# own because the header slides it along the strings exactly as far as her right hand travels.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from imported_model import bent, imported, open_case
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
def outline_of(profile, keep=()):
    # (along, half width) into the whole outline, smoothed a little, with the corners left where they are.
    def cut(P):
        out = [P[0]]
        for a, b in zip(P, P[1:]):
            a, b = np.array(a, 'f8'), np.array(b, 'f8')
            out += [tuple(a + (b - a) * .22), tuple(a + (b - a) * .78)]
            if b[0] in keep: out.append(tuple(b))
        return out
    P = [(0., profile[0][0])] if profile[0][1] == 0 else []
    half = [(w, v) for v, w in cut(profile) if w > .001]
    top = [(0., profile[-1][0])] if profile[-1][1] == 0 else []
    return P + half + top + [(-w, v) for w, v in half[::-1]]
def frame(origin, along, out):
    v = u3(along); w = u3(np.array(out, 'f8') - v * np.dot(v, np.array(out, 'f8'))); u = np.cross(v, w); o = np.array(origin, 'f8')
    return u, v, w, lambda a, b, c=0.: o + u * a + v * b + w * c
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
def stool_round(m, x=0., z=0., h=.46):
    sweep(m, [(x, h - .035, z), (x, h, z)], [.165, .175], 'car_dark', 20, 1)
    face_disc(m, (x, h + .001, z), (0, 1, 0), .175, 'car_dark', 20, .004)
    for a in (.6, 2.2, 3.7, 5.3):
        dx, dz = math.sin(a), math.cos(a)
        bar(m, (x + dx * .12, h - .03, z + dz * .12), (x + dx * .18, .012, z + dz * .18), .011, 'steel', 8)
        ball(m, pp((x + dx * .18, .012, z + dz * .18)), (.020, .020, .010), 'prop_rubber', FULL, 8, 5)
    for a, b in zip((.6, 2.2, 3.7, 5.3), (2.2, 3.7, 5.3, .6 + 6.283)):
        bar(m, (x + math.sin(a) * .155, .15, z + math.cos(a) * .155), (x + math.sin(b) * .155, .15, z + math.cos(b) * .155), .006, 'steel', 6)
def taper(m, sections, mat, r=FULL):
    # A slab through sections of four corners each, capped at both ends: fingerboards, necks, harps.
    for A, B in zip(sections, sections[1:]):
        for j in range(4):
            k = (j + 1) % 4; pts = [pp(A[j]), pp(A[k]), pp(B[k]), pp(B[j])]
            m.poly(pts, mat, [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])])
            m.poly(pts[::-1], mat, [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])])
    for S in (sections[0], sections[-1]):
        pts = [pp(q) for q in S]; m.poly(pts, mat, corners_uv(r)); m.poly(pts[::-1], mat, corners_uv(r)[::-1])
PROFILE = [(0, 0), (.015, .115), (.040, .170), (.080, .205), (.140, .222), (.190, .215), (.250, .193),
           (.295, .148), (.315, .121), (.380, .119), (.440, .123), (.465, .143), (.490, .158), (.570, .171),
           (.630, .163), (.690, .140), (.730, .100), (.750, .055), (.755, 0)]
def cello_uv(u, v): return ((u + .25) / .5, 1 - (v + .02) / .795)
def build(m):
    U, V, W, at = frame((0, .185, .435), (.09, .955, -.28), (.14, .28, .95))
    # A cello somebody else modelled and gave away (CREDITS.md), because its plates are carved, its
    # f-holes are holes and its scroll turns over properly, none of which our outline could do. It
    # came too wide, too deep and with too long a neck, so it is pulled through the real
    # measurements a part at a time: a 75.5 cm body, 44.4 across the lower bout and 14.5 deep in
    # the middle, the bridge 36 cm up it standing a proper 11 cm proud, the nut at 103.5 and the
    # scroll done by 123.5. The varnish is ours, painted in plan below, rosin and all. Her left
    # hand is already on this neck and the bow already crosses these strings, because the whole
    # thing is put in the frame the old one stood in.
    def local(points):
        return np.stack([points[:, 2] * .3105,
                         bent(points, ((.90, -.030), (.996, 0.), (2.040, .360), (3.283, .755), (4.294, 1.035), (4.996, 1.235)), 0),
                         bent(points, ((-.30, -.148), (-.26, -.132), (.26, 0.), (.288, .018), (.414, .075), (.488, .112)), 1)], 1)
    def choose(group, material, middle, facing, points):
        if group.startswith(('body', 'soundboards')):
            q = local(points)
            if group.startswith('body') and facing[1] > .5: return 'car_dark'   # the dark inside, seen through the f-holes
            if facing[1] > .5: return 'wood_cello', [cello_uv(u, v) for u, v, w in q]
            if facing[1] < -.5: return 'wood_cello_back', [cello_uv(-u, v) for u, v, w in q]
            return 'wood_cello_ribs', [(v * 2.2, w * 4) for u, v, w in q]
        if group.startswith('bridge.001'): return 'wood_cello_light'
        if group.startswith('tuner'): return 'brushed'
        if group.startswith(('neck', 'headstock')) and material != 'Material.004': return 'wood_cello_ribs'
        return 'car_dark'
    imported(m, 'musicians/cello.obj', lambda q: np.array([at(*x) for x in local(q)]), choose)
    # Our strings, because the model's were ropes: tailpiece to bridge, bridge to nut, nut to pegs,
    # with the silk winding at the tailpiece end.
    foot = at(0, 0, -.070); foot = foot - V * (foot[1] / V[1])
    bar(m, at(0, .010, -.070), foot, .004, 'steel', 8)                                # the endpin, to its rock stop
    face_disc(m, (foot[0], .006, foot[2]), (0, 1, 0), .055, 'prop_rubber', 16, .004)
    face_disc(m, (foot[0], .011, foot[2]), (0, 1, 0), .018, 'brushed', 12)
    for i, u in enumerate((-.027, -.009, .009, .027)):
        nut, peg = u * .62, (1.065, 1.100, 1.135, 1.165)[i]
        rad = .0019 if i < 2 else .0013; mat = 'brushed' if i < 2 else 'steel'
        bar(m, at(u * .9, .220, .086), at(u, .360, .114), rad, mat, 5)
        bar(m, at(u, .360, .114), at(nut, 1.035, .030), rad, mat, 5)
        bar(m, at(nut, 1.035, .030), at(nut * .5, peg, .020), rad, mat, 5)
        bar(m, at(u * .9, .220, .086), at(u * .92, .248, .092), .003, 'flat_cello_silk', 6)
    stool_round(m, 0, 0, .46)
    # A scarf against the gallery, over the hoodie she was scanned in.
    shell(m, [(1.145, .090, .085, .055), (1.095, .105, .100, .060), (1.050, .100, .098, .065)], -math.pi, math.pi, 'soft_cello_scarf', FULL, n=20, fold=.05)
    band(m, [(.075, 1.07, .135), (.105, .96, .160), (.095, .86, .170)], .070, 'soft_cello_scarf', across=(1, 0, 0))
    case(m)
    bottle(m, -.58, .18)
def case(m):
    # One big shaped case open on its back beside her, a spare bow in the lid and the tips in the
    # hollow where the cello was. It is the same outline as the instrument, grown a little.
    outline = outline_of([(v * 1.06, w * 1.10 + .012) for v, w in PROFILE] + [(.86, .085), (.94, .058), (1.20, .058), (1.27, .075), (1.30, 0)], (.313, .493))
    c, along, across = np.array((.62, 0, .04)), u3((.16, 0, 1)), u3((1, 0, -.16))
    at = lambda u, v, h: c + across * u + along * v + np.array((0, h, 0))
    plan = lambda u, v: ((u + .27) / .54 * .5, (1 - v / 1.30) * .5)
    open_case(m, outline, at, 'soft_cello_case', 'soft_cello_case', plan, deep=.135, floor=.030)
    # the lid laid back flat on the tiles, shallower, a spare bow clipped inside it
    hinge = .255
    lid = lambda u, v, h: at(2 * hinge - u, v, h)
    open_case(m, outline, lid, 'soft_cello_case', 'soft_cello_case', lambda u, v: (.5 + plan(u, v)[0], plan(u, v)[1]), deep=.075, floor=.022)
    a, b = lid(-.05, .18, .034), lid(-.05, .90, .034)
    bar(m, a, b, .004, 'wood', 7); bar(m, a + np.array((0, .012, 0)), b + np.array((0, .012, 0)), .0018, 'cream', 5)
    for v in (.25, .65, 1.05):
        q = at(hinge + .01, v, .09); obox(m, q, (across, along, (0, 1, 0)), (.035, .070, .045), 'brushed')
    for u, v in ((-.15, .18), (.15, .18), (-.12, 1.10), (.12, 1.10)):
        q = at(u, v, .012); face_disc(m, (q[0], .012, q[2]), (1, 0, 0), .028, 'prop_rubber', 12)
    q = at(-.03, .48, .034); bills(m, q[0], q[2], .034, 'flat_cello_player_tip_bill', 4, 11, (.10, .16))
def bow(m):
    # The bow in her right hand at the middle of its stroke: hair on the strings a little above the
    # bridge, stick cambered over it, frog under her fingers. The header slides the whole piece
    # along the strings, so the contact walks down the hair the way a real stroke does.
    U, V, W, at = frame((0, .185, .435), (.09, .955, -.28), (.14, .28, .95))
    c = at(0, .410, .108); frog, tip = c - U * .160, c + U * .460
    obox(m, (frog + tip) / 2, (U, V, W), (.620, .010, .0025), 'cream')
    pts = [tuple(frog - U * .055 + W * .026), tuple(frog + W * .028), tuple(c + U * .10 + W * .019),
           tuple(c + U * .32 + W * .020), tuple(tip + W * .012)]
    sweep(m, pts, [.0045, .0045, .0038, .0032, .0026], 'wood', 9, 6)
    sweep(m, [tuple(frog + U * .015 + W * .027), tuple(frog + U * .085 + W * .023)], [.0055, .0055], 'brushed', 9, 1)   # winding
    obox(m, frog + U * .008 + W * .013, (U, V, W), (.055, .011, .026), 'car_dark')      # the frog
    face_disc(m, frog + U * .008 + W * .027, W, .006, 'cream', 10)
    bar(m, frog - U * .055 + W * .026, frog - U * .085 + W * .026, .007, 'car_dark', 9)  # the button
    obox(m, tip + W * .007, (U, V, W), (.018, .009, .014), 'cream')
    return []
PIECES = {'cello_bow': bow}
def paint():
    # The top plate in plan, because the f-holes, the purfling and the rosin are what say cello.
    S = 512; X = lambda u: (u + .25) / .5 * S; Y = lambda v: (1 - (v + .02) / .795) * S
    a = np.zeros((S, S, 3), 'f4'); a[:] = (.46, .185, .075)
    y, x = np.mgrid[0:S, 0:S]
    a *= (.88 + .10 * np.sin(x * 2.7 + 4 * noise(S, S, [(60, 1)], 3)) + .16 * noise(S, S, [(70, 1), (9, .5)], 4) - .08)[..., None]
    a *= (1 - .28 * np.clip((np.abs(x - 256) / 256) ** 3 + (np.abs(y - 256) / 300) ** 4, 0, 1))[..., None]   # varnish deep at the edges
    top = Image.fromarray(np.clip(a * 255, 0, 255).astype('u1')); d = ImageDraw.Draw(top)
    outline = outline_of(PROFILE, (.295, .465))
    r = np.random.default_rng(8)
    for _ in range(260):                                                             # rosin dust under the strings
        u, v = r.normal(0, .045), r.uniform(.28, .50)
        d.ellipse((X(u), Y(v), X(u) + 3, Y(v) + 2), fill=(172, 122, 84))
    for _ in range(35):                                                             # varnish polished pale at the edges
        u, v = outline[r.integers(0, len(outline))]; d.ellipse((X(u * .96), Y(v), X(u * .96) + 7, Y(v) + 4), fill=(178, 112, 62))
    back = np.zeros((S, S, 3), 'f4'); back[:] = (.42, .16, .065)
    back *= (.82 + .26 * np.abs(np.sin(y * .10 + 5 * noise(S, S, [(80, 1)], 6))) + .12 * noise(S, S, [(40, 1)], 2) - .06)[..., None]   # flame
    back[:, 253:258] *= .72
    pic = Image.fromarray(np.clip(back * 255, 0, 255).astype('u1')); d = ImageDraw.Draw(pic)
    ribs = np.zeros((128, 256, 3), 'f4'); ribs[:] = (.40, .15, .06)
    ribs *= (.84 + .24 * np.abs(np.sin(np.arange(256)[None, :] * .22)) + .14 * noise(128, 256, [(30, 1)], 5) - .07)[..., None]
    case = Image.new('RGB', (512, 512), (30, 30, 34)); d = ImageDraw.Draw(case)
    for i in range(500):
        x, y = r.integers(0, 512), r.integers(256, 512); d.line((x, y, x + r.integers(-22, 22), y + r.integers(-3, 3)), fill=(58, 58, 64) if i % 3 else (20, 20, 23), width=2)
    for x0 in (0, 256):                                                              # plush, with the cello hollow shaded in
        d.rectangle((x0, 0, x0 + 256, 256), fill=(58, 34, 46))
        pts = [(x0 + (u * 1.10 + .27) / .54 * 256, (1 - v * 1.68 / 1.30) * 256) for u, v in outline]
        d.polygon(pts, fill=(74, 46, 60))
        pts = [(x0 + (u * .92 + .27) / .54 * 256, (1 - (.06 + v * 1.45) / 1.30) * 256) for u, v in outline]
        d.polygon(pts, fill=(44, 25, 36))
    d.rounded_rectangle((300, 150, 470, 230), 8, fill=(50, 30, 41), outline=(100, 74, 88), width=3)
    scarf = Image.new('RGB', (128, 128), (104, 26, 34)); d = ImageDraw.Draw(scarf)
    for x in range(0, 128, 16): d.line((x, 0, x + 20, 128), fill=(136, 48, 52), width=4); d.line((x + 8, 0, x + 28, 128), fill=(190, 144, 92), width=2)
    return {'wood_cello': top, 'wood_cello_back': pic, 'wood_cello_ribs': ribs,
            'wood_cello_light': np.full((128, 128, 3), (.78, .66, .50), 'f4') * (.9 + .16 * noise(128, 128, [(20, 1)], 1))[..., None],
            'soft_cello_case': case, 'soft_cello_scarf': scarf,
            'flat_cello_silk': np.full((128, 128, 3), (.18, .22, .52), 'f4'),
            'flat_cello_player_tip_bill': bill_picture()}
def hear():
    # A long low line of ours in C minor. The bow takes time to speak, open strings ring under the
    # melody, and the corridor does the rest.
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    def render(seconds, notes, voice, seed=1):
        # notes: (start, dur, midi, vel, extra) rendered with tails folded round the loop seam
        r = np.random.default_rng(seed); n = secs(seconds); x = np.zeros((n, 1))
        for at, dur, midi, vel, *extra in notes:
            y = voice(dur, 440 * 2 ** ((midi - 69) / 12), vel, r, *(extra or [None]))
            i = int(at * SR) % n
            while len(y): j = min(len(y), n - i); x[i:i+j] += y[:j]; y, i = y[j:], 0
        return x
    def in_tiles(x, seconds, wet, tail=2.4):
        y = room(x, wet=wet, seconds=tail); n = secs(seconds); out = y[:n].copy()
        if len(y) > n: out[:len(y)-n] += y[n:]
        return out
    def loop_file(x, level_):
        x = level(np.tanh(level(x, .34) * 1.5) / 1.5, level_)
        n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
        x[:n] *= w; x[-n:] *= w[::-1]; return x
    def human(notes, seed=5, when=.012, loud=.12):
        r = np.random.default_rng(seed)
        return [(a + (r.normal(0, when) if a else 0), d, m, v * r.uniform(1-loud, 1+loud), *e) for a,d,m,v,*e in notes]

    sounds.rng=np.random.default_rng(41)
    def cello(dur,f,vel,r,_=None):
        long=dur+.7; t=t_of(secs(long)); vib=1+.006*np.sin(2*np.pi*4.8*t)*np.clip((t-.35)/.6,0,1)
        ph=2*np.pi*np.cumsum(f*vib*(1-.002*np.exp(-t*8)))/SR; x=np.zeros(len(t))
        for k in range(1,18):
            hz=f*k; body=.4+np.exp(-((np.log(hz/220))**2)/.3)+.8*np.exp(-((np.log(hz/620))**2)/.2)+.55*np.exp(-((np.log(hz/1450))**2)/.16)
            x+=np.sin(k*ph+.2*np.sin(ph))*body/k**1.12
        bow=band(r.normal(0,1,(len(t),1)),900,6500)[:,0]*(.07*np.exp(-t*5)+.012)
        env=np.clip(t/.16,0,1)**.8*np.clip((dur+.25-t)/.3,0,1)**1.2
        return ((x*.5+bow)*env*vel)[:,None]
    beat=60/52; seconds=beat*48; notes=[]
    line=[48,None,None,51,55,None,53,None,51,None,None,None,53,None,55,58,55,None,53,None,51,None,None,None,48,None,50,51,53,None,51,50,48,None,None,None,43,None,46,48,None,None,None,None,48,None,None,None]
    i=0
    while i<len(line):
        j=i+1
        while j<len(line) and line[j] is None: j+=1
        if line[i]: notes.append((i*beat,(j-i)*beat*.97,line[i],.92))
        i=j
    for at,m in [(0,36),(12,39),(24,36),(36,31)]: notes.append((at*beat,5*beat,m,.48))
    x=render(seconds,human(notes,41,.018,.09),cello,41)
    return {'cello_player_close.ogg':loop_file(in_tiles(x,seconds,.24),.18),'cello_player_far.ogg':loop_file(shape(in_tiles(x,seconds,.9,3.6),low=2600),.18)}
