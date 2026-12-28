# A slow blues on the L platform: a dreadnought in his lap, a harmonica on a rack at his mouth.
# The guitar is built flat-topped from its real outline, because an acoustic is full depth right
# out to the edge, and then it is put on his thigh with the top tipped back at him. His pose in
# tools/people_playing.py frets this neck, works his right wrist across this soundhole, and travels
# his head a little way along the harmonica to find the notes.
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
PROFILE = [(0, 0), (.020, .135), (.050, .175), (.100, .196), (.140, .199), (.200, .190), (.260, .165),
           (.320, .137), (.360, .142), (.420, .146), (.460, .138), (.490, .105), (.508, .065)]
def guitar_uv(u, v): return ((u + .22) / .44, 1 - (v + .02) / .55)
def build(m):
    U, V, W, at = frame((-.36, .56, .34), (.88, .36, -.08), (-.05, .28, .96))
    # A dreadnought somebody else drew in CAD and gave away (CREDITS.md), down to its fret wire,
    # its pins, its tuner gears and the strings breaking over the saddle. It was already the right
    # shape and very nearly the right size, only too shallow, so the back is pulled out to a
    # dreadnought's 12.4 cm and the front is left where his hands are: 50.4 cm of body, 39.8
    # across the lower bout, the soundhole where it was, 103 cm all told. The spruce, the rosette,
    # the pick wear and the mahogany are ours, painted in plan below, because the file had no
    # colours in it at all.
    def local(points):
        return np.stack([points[:, 0] * .215, (points[:, 1] + .008) * .215,
                         bent(points, ((-.333, -.124), (.119, 0.), (.180, .014)), 2)], 1)
    def choose(group, material, middle, facing, points):
        q = local(points)
        if group in ('body', 'rosette'):
            if facing[2] > .5: return 'wood_guitar', [guitar_uv(u, v) for u, v, w in q]
            return 'wood_guitar_back', [(u * 2 + .5, v) for u, v, w in q]
        if group == 'pickguard': return 'flat_guitar_guard', [(u * 6, v) for u, v, w in q]
        if group == 'neck' and q[:, 1].mean() > .865 and facing[2] > .5: return 'car_dark'
        return {'neck': 'wood_guitar_back', 'heel': 'wood_guitar_back', 'strings': 'steel',
                'frets': 'brushed', 'tuners': 'brushed', 'hardware': 'brushed', 'buttons': 'cream',
                'dots': 'cream', 'nut': 'cream', 'saddle': 'cream'}.get(group, 'car_dark')
    imported(m, 'musicians/guitar.obj', lambda q: np.array([at(*x) for x in local(q)]), choose)
    # A capo clamped behind his fretting hand, which is the detail that says folk busker.
    obox(m, at(0, .752, .006), (U, V, W), (.062, .012, .030), 'car_dark')
    bar(m, at(-.020, .752, .014), at(-.045, .720, .070), .005, 'car_dark', 7)
    ball(m, pp(at(-.048, .715, .077)), (.010, .010, .014), 'car_dark', FULL, 8, 6)
    # A strap from the tail pin over his shoulder, taking most of the weight.
    band(m, [tuple(at(0, .005, -.060)), (-.34, .72, .16), (-.22, 1.02, .10), (-.10, 1.13, .015)], .045, 'soft_blues_case', across=(0, 0, 1))
    rack(m); stool_round(m, 0, 0, .455); kit(m)
def rack(m):
    # The rack goes round the back of his neck, rests over his shoulders, and holds the harmonica
    # in a sprung clamp at his mouth, tilted so its holes face his lips.
    sweep(m, [(-.140, 1.115, .175), (-.175, 1.130, .020), (-.100, 1.155, -.065), (0, 1.165, -.085),
              (.100, 1.155, -.065), (.175, 1.130, .020), (.140, 1.115, .175)], [.0045] * 7, 'steel', 8, 6)
    for s in (1, -1):
        bar(m, (s * .140, 1.115, .175), (s * .085, 1.185, .255), .0045, 'steel', 8)
        bar(m, (s * .140, 1.115, .175), (s * .150, 1.020, .190), .004, 'steel', 7)     # the chest rest
        ball(m, pp((s * .150, 1.015, .195)), (.022, .010, .022), 'prop_rubber', FULL, 9, 7)
        ball(m, pp((s * .147, 1.115, .178)), (.014, .014, .014), 'car_dark', FULL, 8, 6)
        for a in (0, 1.57):                                                            # a wing nut at the pivot
            bar(m, (s * .160, 1.115 + .022 * math.cos(a), .168 + .022 * math.sin(a)),
                (s * .160, 1.115 - .022 * math.cos(a), .168 - .022 * math.sin(a)), .004, 'brushed', 6)
        bar(m, (s * .085, 1.185, .255), (s * .062, 1.199, .272), .004, 'steel', 7)
    # The harmonica itself is a free model too (CREDITS.md), turned so its holes face his lips.
    imported(m, 'musicians/harmonica.obj',
             lambda q: np.stack([.020 - q[:, 0] * .00578, 1.199 + (q[:, 1] - 1.46) * .0076 + q[:, 2] * .0012,
                                 .278 - q[:, 2] * .0055], 1), lambda *a: 'steel_harmonica')
    obox(m, (.020, 1.178, .278), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (.130, .030, .004), 'steel')   # the clamp under it
    obox(m, (.020, 1.222, .278), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (.070, .024, .004), 'steel')
def kit(m):
    # A little battery amp facing the platform, its leads, and the open shaped case with
    # spare harmonicas in a row and the tips where people can reach them.
    c, turn = np.array((-.72, 0, .38)), .35; X, Z = u3((math.cos(turn), 0, -math.sin(turn))), u3((math.sin(turn), 0, math.cos(turn)))
    at = lambda x, z, h: c + X * x + Z * z + np.array((0, h, 0))
    # The amp is a free model (CREDITS.md) with its corners, its handle, its knobs and a real woven
    # grille, taken down to a little battery amp and scuffed. Ours had the grille painted on the
    # bottom, which is how much of a box it was.
    def amp(points):
        q = np.stack([points[:, 0] * .00095, points[:, 2] * .00095, (points[:, 1] + 165) * .00095], 1)
        return np.array([at(x, z, h) for x, z, h in q])
    imported(m, 'musicians/amp.obj', amp, lambda *a: 'flat_guitar_amp')
    # A microphone on a boom, the mic itself from the same free set, because he sings a verse
    # between harmonica breaks and the lead has to go somewhere.
    base = np.array((-.66, 0, .18))
    for a in (.4, 2.5, 4.6): bar(m, base + np.array((0, .18, 0)), base + np.array((.20 * math.sin(a), .012, .20 * math.cos(a))), .007, 'car_dark', 7)
    bar(m, base + np.array((0, .03, 0)), base + np.array((0, 1.02, 0)), .009, 'car_dark', 9)
    ball(m, pp(tuple(base + np.array((0, 1.02, 0)))), (.020, .020, .020), 'car_dark', FULL, 9, 7)
    top = np.array((-.14, 1.20, .40))
    bar(m, base + np.array((0, 1.02, 0)), top, .007, 'car_dark', 8)
    bar(m, base + np.array((0, 1.02, 0)), base + np.array((-.16, .92, .12)), .006, 'car_dark', 7)   # the counterweight end
    way = u3(np.array((-.02, 1.20, .20)) - top)
    imported(m, 'musicians/microphone.obj',
             lambda q: top + np.outer(q[:, 0] * .016, u3(np.cross(way, (0, 1, 0)))) + np.outer(q[:, 1] * .016, way)
                       + np.outer(q[:, 2] * .016, u3(np.cross(u3(np.cross(way, (0, 1, 0))), way))),
             lambda *a: 'steel_microphone')
    sweep(m, [tuple(top), (-.40, .86, .30), (-.66, .45, .20), (-.62, .012, .34), tuple(at(.16, .06, .10))],
          [.004] * 5, 'car_dark', 7, 6)
    sweep(m, [tuple(at(.15, -.05, .28)), (-.55, .05, .22), (-.42, .012, .42), (-.25, .012, .30), (-.34, .18, .18), (-.365, .50, .20)],
          [.005] * 6, 'car_dark', 7, 6)
    profile = [(0, 0), (.02, .14), (.06, .19), (.14, .215), (.22, .20), (.32, .15), (.40, .16), (.50, .13),
               (.54, .070), (.60, .055), (.98, .055), (1.06, .070), (1.08, 0)]
    outline = outline_of(profile)
    c, along, across = np.array((-.30, 0, .92)), u3((1, 0, .18)), u3((-.18, 0, 1))
    f = lambda u, v, h: c + across * u + along * v + np.array((0, h, 0))
    plan = lambda u, v: ((u + .23) / .46 * .5, (1 - v / 1.10) * .5)
    open_case(m, outline, f, 'soft_blues_case', 'soft_blues_case', plan, deep=.125, floor=.028)
    lid = lambda u, v, h: f(.46 - u, v, h)
    open_case(m, outline, lid, 'soft_blues_case', 'soft_blues_case', lambda u, v: (.5 + plan(u, v)[0], plan(u, v)[1]), deep=.070, floor=.020)
    for v in (.18, .55, .92): obox(m, f(.235, v, .07), (across, along, (0, 1, 0)), (.035, .065, .040), 'brushed')
    for i in range(4):                                                               # spare harmonicas, in a row
        q = f(-.10, .62 + i * .085, .040); obox(m, q, (along, across, (0, 1, 0)), (.105, .028, .020), 'steel')
    q = f(0, .20, .032); bills(m, q[0], q[2], .032, 'flat_blues_bill', 5, 7, (.10, .10))
    bottle(m, .62, .18)
def paint():
    S = 512; X = lambda u: (u + .22) / .44 * S; Y = lambda v: (1 - (v + .02) / .55) * S
    a = np.zeros((S, S, 3), 'f4'); a[:] = (.66, .44, .23)
    y, x = np.mgrid[0:S, 0:S]
    a *= (.86 + .11 * np.sin(x * 3.4 + 5 * noise(S, S, [(70, 1)], 3)) + .13 * noise(S, S, [(60, 1), (8, .5)], 4) - .06)[..., None]
    a *= (1 - .30 * np.clip((np.abs(x - 256) / 256) ** 3 + (np.abs(y - 280) / 340) ** 4, 0, 1))[..., None]   # honey in the middle, darker where the light never got
    a[:, 254:258] *= .90                                                             # the centre seam
    top = Image.fromarray(np.clip(a * 255, 0, 255).astype('u1')); d = ImageDraw.Draw(top)
    outline = outline_of(PROFILE)
    d.line([(X(u * .965), Y(.25 + (v - .25) * .975)) for u, v in outline] + [(X(outline[0][0]), Y(outline[0][1]))],
           fill=(52, 34, 22), width=6, joint='curve')                               # binding
    d.line([(X(u * .945), Y(.25 + (v - .25) * .965)) for u, v in outline] + [(X(outline[0][0]), Y(outline[0][1]))],
           fill=(226, 208, 180), width=3, joint='curve')
    cx, cy = X(0), Y(.363); rx, ry = .051 / .44 * S, .051 / .55 * S
    for k, col in ((1.34, (40, 28, 20)), (1.28, (226, 210, 182)), (1.20, (120, 70, 40)), (1.12, (40, 28, 20)), (1.06, (226, 210, 182))):
        d.ellipse((cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k), fill=col)
    for i in range(48):                                                              # the checked band of the rosette
        q = i * math.pi / 24
        d.polygon([(cx + rx * 1.13 * math.cos(q), cy + ry * 1.13 * math.sin(q)), (cx + rx * 1.20 * math.cos(q + .07), cy + ry * 1.20 * math.sin(q + .07)),
                   (cx + rx * 1.20 * math.cos(q - .07), cy + ry * 1.20 * math.sin(q - .07))], fill=(226, 210, 182) if i % 2 else (46, 30, 20))
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(16, 10, 7))               # the soundhole, and a label inside it
    d.ellipse((cx - rx * .82, cy - ry * .70, cx + rx * .82, cy + ry * .86), fill=(34, 22, 14))
    d.rounded_rectangle((cx - 26, cy - 4, cx + 26, cy + 30), 5, fill=(196, 176, 138))
    d.line((cx - 18, cy + 8, cx + 18, cy + 8), fill=(90, 70, 50), width=3); d.line((cx - 13, cy + 18, cx + 13, cy + 18), fill=(90, 70, 50), width=2)
    r = np.random.default_rng(12)
    for _ in range(420):                                                             # pick wear, where the pick has been working
        q, rad = r.uniform(-.6, 2.4), r.uniform(.055, .105)
        u, v = rad * math.sin(q) * .9 + .02, .363 - rad * math.cos(q)
        d.line((X(u), Y(v), X(u) + r.integers(-9, 10), Y(v) + r.integers(-3, 4)), fill=(150, 104, 62) if r.random() < .6 else (214, 178, 130), width=2)
    for _ in range(160):
        u, v = r.uniform(-.18, .18), r.uniform(.02, .48); d.line((X(u), Y(v), X(u) + r.integers(-14, 15), Y(v) + 2), fill=(146, 102, 62), width=1)
    back = np.zeros((256, 256, 3), 'f4'); back[:] = (.35, .18, .10)
    back *= (.86 + .10 * np.sin(np.arange(256)[None, :] * 1.7) + .16 * noise(256, 256, [(44, 1), (7, .5)], 6) - .08)[..., None]
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'musicians')
    amp = Image.open(os.path.join(here, 'amp.jpg')).convert('RGB')
    case = Image.new('RGB', (512, 512), (34, 30, 28)); d = ImageDraw.Draw(case)
    for i in range(500):
        x, y = r.integers(0, 512), r.integers(256, 512); d.line((x, y, x + r.integers(-22, 22), y + r.integers(-3, 3)), fill=(66, 60, 54) if i % 3 else (24, 21, 20), width=2)
    for x0 in (0, 256):
        d.rectangle((x0, 0, x0 + 256, 256), fill=(46, 62, 58))
        d.rounded_rectangle((x0 + 30, 24, x0 + 226, 232), 40, fill=(56, 76, 70))
        d.rounded_rectangle((x0 + 70, 130, x0 + 186, 220), 8, fill=(38, 52, 49), outline=(96, 122, 112), width=3)
    guard = np.zeros((128, 128, 3), 'f4'); guard[:] = (.16, .07, .05)
    guard *= (.7 + .7 * noise(128, 128, [(16, 1), (5, .6)], 9))[..., None]           # tortoiseshell, more or less
    return {'wood_guitar': top, 'wood_guitar_back': back, 'flat_guitar_amp': amp, 'soft_blues_case': case,
            'flat_guitar_guard': guard, 
            'flat_guitar_dark': np.full((128, 128, 3), (.08, .07, .06), 'f4'),
            'steel_microphone': Image.open(os.path.join(here, 'microphone.jpg')).convert('RGB'),
            'steel_harmonica': Image.open(os.path.join(here, 'harmonica.jpg')).convert('RGB'), 'flat_blues_bill': bill_picture()}
def hear():
    # Twelve bars of slow blues of ours in E. The guitar is a real plucked string, a delay line fed
    # back through a filter, so notes bend and ring the way strings do. The harmonica answers.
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

    sounds.rng=np.random.default_rng(12)
    def pluck(dur,f,vel,r,kind=None):
        if kind=='harp':
            long=dur+.3; t=t_of(secs(long)); bend=1-.035*np.exp(-t*5)+.006*np.sin(2*np.pi*5*t)*np.clip((t-.2)/.3,0,1)
            ph=2*np.pi*np.cumsum(f*bend)/SR; x=sum(np.sin(k*ph)*(.9 if k%2 else .5)/k**1.2 for k in range(1,12))
            x+=band(r.normal(0,1,(len(t),1)),700,7000)[:,0]*.08
            return (x*.4*np.clip(t/.05,0,1)*np.clip((dur+.1-t)/.16,0,1)*vel)[:,None]
        if kind=='foot':
            t=t_of(secs(.25)); return ((tone(.25,72,54,decay=.07,attack=.003)[:,0]+band(r.normal(0,1,(len(t),1)),100,1600)[:,0]*np.exp(-t/.03)*.5)*vel)[:,None]
        n=max(2,int(SR/f)); long=dur+1.2; x=np.zeros(secs(long)); x[:n]=r.normal(0,1,n)
        x[:n]=np.convolve(np.pad(x[:n],2,mode='wrap'),np.ones(5)/5,'valid')[:n]
        for i in range(n,len(x)): x[i]=.996*.5*(x[i-n]+x[i-n+1])
        return (shape(x[:,None],low=6500,high=70)*vel*1.4)
    beat=60/66; seconds=beat*48; notes=[]
    roots=[40,40,40,40,45,45,40,40,47,45,40,47]
    for bar,root in enumerate(roots):
        at=bar*4*beat
        for i in range(4):
            notes.append((at+i*beat,beat*.5,28,.5,'foot'))
            notes.append((at+i*beat,beat*1.2,root+(0 if i%2==0 else 7),.8))
            if i in (1,3):
                for m in (root+16,root+19,root+22): notes.append((at+i*beat+.012,beat,m,.34))
        if bar%2==0:
            for s,m in [(0,64),(1.5,67),(2.5,64)]: notes.append((at+s*beat,beat*1.2,m+(5 if root==45 else 7 if root==47 else 0),.55,'harp'))
        else:
            for s,m in [(0,71),(1,69),(2.5,64)]: notes.append((at+s*beat,beat*1.1,m,.5,'harp'))
    x=render(seconds,human(notes,12,.012,.15),pluck,12)
    return {'guitar_and_harmonica_close.ogg':loop_file(in_tiles(x,seconds,.18),.17),'guitar_and_harmonica_far.ogg':loop_file(shape(in_tiles(x,seconds,.82,3),low=3400),.17)}
