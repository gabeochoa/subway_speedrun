# A violinist against the tile in the hall over the 4 5 6, case open in front of her. The violin
# is a free model somebody else made (CREDITS.md), because its plates are carved, its f-holes are
# holes and its scroll turns over, at a real 35.5 cm of body with the bridge 16 cm up it. It is a
# piece of its own, and the bow another, because the header moves both with her hands: her pose in
# tools/playing/violin_player.py is built on the numbers here, so change one and you change both.
# No amp and no stand. In a tiled hall a violin does not need either, and she knows the line.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from imported_model import imported, open_case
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
def obox(m, c, axes, sizes, mat, r=FULL):
    c = np.array(c, 'f8'); A = [u3(a) * s for a, s in zip(axes, sizes)]
    slab(m, pp(c - sum(A) / 2), pp(A[0]), pp(A[1]), pp(A[2]), mat, r=r)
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
    for i in range(13): face_disc(m, (cx + r.uniform(-spread[0], spread[0]), h + .002, cz + r.uniform(-spread[1], spread[1])), (0, 1, 0), .012, 'brushed', 10, .001)
def bill_picture():
    pic = Image.new('RGB', (128, 128), (104, 124, 104)); d = ImageDraw.Draw(pic)
    d.rectangle((3, 3, 125, 125), outline=(90, 112, 92), width=3); d.ellipse((44, 34, 84, 94), outline=(90, 112, 92), width=3)
    d.text((10, 26), '5', font=font(22), fill=(70, 92, 74)); d.text((104, 78), '5', font=font(22), fill=(70, 92, 74))
    return pic

# Her violin, in her own metres. The same frame as tools/playing/violin_player.py.
O = np.array((.010, 1.418, .048))
V = u3((.86, -.05, .46))
W = u3(np.array((-.12, 1, .15)) - V * np.dot(V, (-.12, 1, .15)))
U = np.cross(V, W)
BOW = u3(U - W * .28)
def at(across, along, out=0.): return O + U * across + V * along + W * out
CONTACT = at(0, .188, .053)
PROFILE = [(0, .020), (.013, .077), (.025, .087), (.038, .096), (.051, .101), (.063, .103), (.089, .101),
           (.114, .091), (.139, .091), (.152, .090), (.165, .061), (.190, .054), (.216, .054), (.228, .073),
           (.254, .073), (.279, .080), (.304, .081), (.330, .073), (.355, .030)]
def plan_uv(u, v): return ((u + .11) / .22, 1 - (v + .008) / .371)

def held(m):
    def choose(group, material, middle, facing, points):
        if group.startswith('top'):
            if facing[2] > .42: return 'wood_violin', [plan_uv(u, v) for u, v, w in points]
            if facing[2] < -.42: return 'car_dark'          # the inside, seen through the f-holes
            return 'wood_violin_ribs', [(v * 3, w * 6) for u, v, w in points]
        if group.startswith(('back_rim', 'front_rim')): return 'wood_violin_ribs', [(v * 3, w * 6) for u, v, w in points]
        if group.startswith('back'):
            if facing[2] > .3: return 'car_dark'
            return 'wood_violin_back', [plan_uv(-u, v) for u, v, w in points]
        if group.startswith('bridge'): return 'wood_violin_light'
        if group.startswith('neck'): return 'wood_violin_ribs', [(v * 3, w * 6) for u, v, w in points]
        if group.startswith('tuner'): return 'brushed'
        return 'car_dark'                                   # ebony: fingerboard, chin rest, tailpiece, pegs
    imported(m, 'musicians/violin.obj', lambda q: O + q[:, :1] * U + q[:, 1:2] * V + q[:, 2:] * W, choose)
    # Our strings, because the model's were ropes: tailpiece to bridge, bridge to nut, nut to the
    # pegs, silk at the tailpiece end and a fine tuner under the top one.
    for i, u in enumerate((-.0165, -.0055, .0055, .0165)):
        rad = .0012 if i < 2 else .0009; mat = 'brushed' if i < 2 else 'steel'
        bar(m, at(u * .92, .098, .047), at(u, .161, .058), rad, mat, 5)
        bar(m, at(u, .161, .058), at(u * .5, .484, .019), rad, mat, 5)
        bar(m, at(u * .5, .484, .019), at(u * .3, (.500, .520, .505, .525)[i], .004), rad, mat, 5)
        bar(m, at(u * .92, .098, .047), at(u * .94, .116, .050), .0022, 'flat_violin_silk', 6)
    # The shoulder rest under the back, which is most of why it sits where it sits.
    sweep(m, [tuple(at(-.085, .055, -.042)), tuple(at(0, .045, -.052)), tuple(at(.085, .055, -.042))], [.007, .009, .007], 'car_dark', 9, 6)
    for u in (-.070, .070): bar(m, at(u, .055, -.044), at(u, .055, -.026), .004, 'brushed', 7)
    return []

def bow(m):
    # The bow with the frog at the strings. The header slides it along its own length by however
    # far her right hand has travelled, so the hair is on the strings in every frame there is and
    # the contact walks down the hair the way a real stroke does it.
    frog, tip = CONTACT + BOW * .010, CONTACT - BOW * .640
    obox(m, (frog + tip) / 2, (BOW, V, W), (.650, .010, .0022), 'cream')
    pts = [tuple(CONTACT + BOW * .115 + W * .027), tuple(CONTACT + BOW * .035 + W * .028),
           tuple(CONTACT - BOW * .18 + W * .020), tuple(CONTACT - BOW * .44 + W * .019), tuple(tip + W * .011)]
    sweep(m, pts, [.0048, .0048, .0041, .0034, .0027], 'wood', 9, 6)
    sweep(m, [tuple(CONTACT + BOW * .055 + W * .028), tuple(CONTACT + BOW * .105 + W * .027)], [.0052, .0052], 'brushed', 9, 1)   # the winding
    obox(m, CONTACT + BOW * .035 + W * .013, (BOW, V, W), (.052, .010, .027), 'car_dark')      # the frog
    face_disc(m, CONTACT + BOW * .035 + W * .028, W, .0055, 'cream', 10)
    bar(m, CONTACT + BOW * .115 + W * .027, CONTACT + BOW * .145 + W * .027, .0065, 'car_dark', 9)   # the button
    obox(m, tip + W * .006, (BOW, V, W), (.020, .008, .013), 'cream')
    return []

def case(m):
    # An oblong case open in front of her, lid flat on the tiles past it with the spare bow in it,
    # the tips in the hollow where the violin was. It is turned a little, the way a case put down
    # in a hurry is, and it is the only thing of hers anybody has to walk round.
    outline = []
    for cx, cv, a0 in ((.095, .335, 0), (-.095, .335, 90), (-.095, -.335, 180), (.095, -.335, 270)):
        for j in range(6):
            a = math.radians(a0 + j * 18); outline.append((cx + .032 * math.cos(a), cv + .032 * math.sin(a)))
    c, along, across = np.array((-.05, 0, .50)), u3((.94, 0, .30)), u3((-.30, 0, .94))
    atc = lambda u, v, h: c + across * u + along * v + np.array((0, h, 0))
    open_case(m, outline, atc, 'soft_violin_case', 'soft_violin_case',
              lambda u, v: ((u + .13) / .26 * .5, (.40 - v) / .80 * .5), deep=.078, floor=.026, wall=.016)
    hinge = .127
    lid = lambda u, v, h: atc(2 * hinge - u, v, h)
    open_case(m, outline, lid, 'soft_violin_case', 'soft_violin_case',
              lambda u, v: (.5 + (u + .13) / .26 * .5, (.40 - v) / .80 * .5), deep=.052, floor=.018, wall=.016)
    a, b = lid(-.055, -.32, .030), lid(-.055, .32, .030)     # the spare bow, clipped in the lid
    bar(m, a, b, .0035, 'wood', 7); bar(m, a + np.array((0, .010, 0)), b + np.array((0, .010, 0)), .0016, 'cream', 5)
    for v in (-.24, 0, .24): obox(m, lid(-.055, v, .036), (across, along, (0, 1, 0)), (.030, .018, .012), 'car_dark')
    obox(m, lid(.055, .26, .030), (across, along, (0, 1, 0)), (.085, .150, .020), 'soft_violin_case', r=(.56, .06, .72, .20))  # the music pocket
    for v in (-.26, .26): obox(m, atc(hinge + .008, v, .055), (across, along, (0, 1, 0)), (.028, .060, .035), 'brushed')
    q = atc(-.127, 0, .050)                                  # the handle, on her side of it
    sweep(m, [tuple(atc(-.130, -.085, .045)), tuple(atc(-.175, 0, .058)), tuple(atc(-.130, .085, .045))], [.009, .010, .009], 'car_dark', 8, 6)
    obox(m, atc(.070, -.30, .036), (across, along, (0, 1, 0)), (.075, .110, .022), 'soft_violin_case', r=(.06, .36, .20, .48))  # rosin and strings, under a flap
    face_disc(m, atc(-.055, -.30, .032), (0, 1, 0), .021, 'wood_violin_light', 12, .003)
    q = atc(0, .05, .030); bills(m, q[0], q[2], .030, 'flat_violin_bill', 3, 17, (.13, .05))
def build(m):
    case(m)
    # December, left against the tile: her coat folded over her bag and her scarf on top of it,
    # because nobody plays a violin in a winter coat, and a cup going cold by her foot.
    c = np.array((.56, 0, -.36))
    for i, (dx, dz, h, a) in enumerate(((0, 0, .055, .2), (.03, -.02, .120, -.15), (-.02, .03, .180, .45))):
        obox(m, c + (dx, h, dz), ((math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)),
             (.42 - i * .05, .30 - i * .03, .065), 'cloth_violin_coat')
    rows = []
    for j in range(9):
        t = j / 8; x = .38 + .34 * t
        rows.append([pp((x, .235 - .13 * max(0, t - .72) / .28 + .012 * math.sin(t * 19), -.42 + .10 * t + q)) for q in (-.055, 0, .055)])
    grid(m, rows, 'cloth_violin_scarf')
    for j in range(7): bar(m, (.72, .12, -.37 + j * .016), (.735, .055, -.37 + j * .016), .0025, 'cloth_violin_scarf', 5)
    obox(m, (.88, .17, -.42), ((.94, 0, -.34), (.34, 0, .94), (0, 1, 0)), (.36, .13, .34), 'cloth_violin_coat')
    sweep(m, [(.76, .33, -.40), (.84, .46, -.44), (.96, .33, -.46)], [.008, .008, .008], 'car_dark', 7, 6)
    x, z = -.46, -.18
    sweep(m, [(x, 0, z), (x, .02, z), (x, .115, z), (x, .130, z)], [.030, .034, .043, .045], 'cream', 14, 2)
    sweep(m, [(x, .055, z), (x, .095, z)], [.040, .043], 'wood', 14, 1)
    face_disc(m, (x, .134, z), (0, 1, 0), .046, 'cream', 14, .004)
PIECES = {'violin_in_hands': held, 'violin_bow': bow}

def paint():
    S = 512; X = lambda u: (u + .11) / .22 * S; Y = lambda v: (1 - (v + .008) / .371) * S
    y, x = np.mgrid[0:S, 0:S]
    a = np.zeros((S, S, 3), 'f4'); a[:] = (.50, .215, .085)
    a *= (.90 + .09 * np.sin(x * 3.1 + 4 * noise(S, S, [(60, 1)], 3)) + .15 * noise(S, S, [(70, 1), (9, .5)], 4) - .075)[..., None]
    a *= (1 - .30 * np.clip((np.abs(x - 256) / 256) ** 3 + (np.abs(y - 256) / 310) ** 4, 0, 1))[..., None]
    top = Image.fromarray(np.clip(a * 255, 0, 255).astype('u1')); d = ImageDraw.Draw(top)
    for shrink, colour, wide in ((.945, (46, 20, 12), 3), (.925, (150, 96, 58), 1)):       # the purfling, in from the edge
        pts = [(X(w * shrink), Y(v)) for v, w in PROFILE] + [(X(-w * shrink), Y(v)) for v, w in PROFILE[::-1]]
        d.line(pts + pts[:1], fill=colour, width=wide, joint='curve')
    r = np.random.default_rng(8)
    for _ in range(300):                                                                    # rosin dust under the strings
        u, v = r.normal(0, .028), r.uniform(.13, .25); d.ellipse((X(u), Y(v), X(u) + 3, Y(v) + 2), fill=(186, 138, 96))
    for _ in range(40):                                                                     # varnish worn pale where hands go
        v, w = PROFILE[r.integers(0, len(PROFILE))]; u = w * .95 * r.choice((-1, 1))
        d.ellipse((X(u) - 5, Y(v), X(u) + 6, Y(v) + 5), fill=(192, 124, 70))
    for _ in range(26): d.line((r.integers(60, 450), r.integers(0, S), r.integers(60, 450), r.integers(0, S)), fill=(96, 48, 24), width=1)
    back = np.zeros((S, S, 3), 'f4'); back[:] = (.46, .185, .075)
    back *= (.82 + .28 * np.abs(np.sin(y * .13 + 5 * noise(S, S, [(80, 1)], 6))) + .12 * noise(S, S, [(40, 1)], 2) - .06)[..., None]   # flame
    back[:, 253:258] *= .70
    pic = Image.fromarray(np.clip(back * 255, 0, 255).astype('u1')); d = ImageDraw.Draw(pic)
    pts = [(X(w * .945), Y(v)) for v, w in PROFILE] + [(X(-w * .945), Y(v)) for v, w in PROFILE[::-1]]
    d.line(pts + pts[:1], fill=(42, 18, 10), width=3, joint='curve')
    ribs = np.zeros((128, 256, 3), 'f4'); ribs[:] = (.43, .175, .07)
    ribs *= (.84 + .26 * np.abs(np.sin(np.arange(256)[None, :] * .25)) + .14 * noise(128, 256, [(30, 1)], 5) - .07)[..., None]
    case = Image.new('RGB', (512, 512), (26, 26, 30)); d = ImageDraw.Draw(case)
    for i in range(700):                                                                    # black canvas, scuffed
        q, w = r.integers(0, 512), r.integers(256, 512); d.line((q, w, q + r.integers(-24, 24), w + r.integers(-3, 3)), fill=(54, 54, 60) if i % 3 else (16, 16, 19), width=2)
    for x0 in (0, 256):                                                                     # burgundy plush
        d.rectangle((x0, 0, x0 + 256, 256), fill=(92, 40, 52))
        for i in range(500):
            q, w = x0 + r.integers(0, 256), r.integers(0, 256); d.line((q, w, q + 5, w + 2), fill=(92, 42, 54) if i % 2 else (58, 22, 32))
    pts = [(128 + w / .13 * 105, 238 - v / .80 * 220) for v, w in PROFILE]                 # where the violin lay
    d.polygon(pts + [(256 - q, w) for q, w in pts[::-1]], fill=(54, 20, 30))
    d.rectangle((118, 18, 138, 90), fill=(54, 20, 30))
    d.rounded_rectangle((286, 30, 370, 100), 8, fill=(62, 25, 35), outline=(128, 84, 96), width=3)
    coat = np.zeros((256, 256, 3), 'f4'); coat[:] = (.13, .16, .20)
    coat *= (.82 + .22 * np.sin(np.linspace(0, 30, 256)[None, :] + noise(256, 256, [(50, 1)], 7) * 6) + .12 * noise(256, 256, [(18, 1)], 3))[..., None]
    scarf = Image.new('RGB', (128, 128), (122, 34, 38)); d = ImageDraw.Draw(scarf)
    for q in range(-128, 128, 18): d.line((q, 0, q + 60, 128), fill=(154, 58, 54), width=5); d.line((q + 8, 0, q + 68, 128), fill=(198, 154, 96), width=2)
    return {'wood_violin': top, 'wood_violin_back': pic, 'wood_violin_ribs': ribs,
            'wood_violin_light': np.full((128, 128, 3), (.80, .68, .52), 'f4') * (.9 + .16 * noise(128, 128, [(20, 1)], 1))[..., None],
            'soft_violin_case': case, 'cloth_violin_coat': coat, 'cloth_violin_scarf': scarf,
            'flat_violin_silk': np.full((128, 128, 3), (.20, .16, .46), 'f4'), 'flat_violin_bill': bill_picture()}

def hear():
    # A slow line of ours in D minor, sixteen seconds of it, a bow stroke every two. Nobody's
    # recording and nobody's tune: a recording could not turn its bow when her hand does. The bow
    # bites a little where it changes and not where she only changes a finger, the vibrato arrives
    # after a note has landed, open strings ring under two of the long notes, and the tile does
    # the rest. src/more/violin_player.h has the same notes, for her hand.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(503)
    # when, how long, the note, how hard, and whether the bow turns on it
    notes = [(0, 1.2, 74, 1.0, 1), (1.2, .8, 77, .95, 0), (2, 2, 76, 1.0, 1), (4, 1, 74, .95, 1),
             (5, 1, 73, .90, 0), (6, 2, 74, 1.0, 1), (8, 1, 69, .92, 1), (9, 1, 70, .90, 0),
             (10, 2, 69, .95, 1), (12, 1, 67, .88, 1), (13, 1, 65, .85, 0), (14, 1, 64, .88, 1),
             (15, 1, 69, .92, 0), (0, 1.2, 62, .34, 1), (6, 2, 62, .28, 1), (10, 2, 62, .22, 1)]
    def violin(dur, f, vel, r, turn):
        t = t_of(secs(dur + .45))
        vib = 1 + .0068 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .45) / .55, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * vib * (1 - .0035 * np.exp(-t * 9))) / SR; x = np.zeros(len(t))
        for k in range(1, min(30, int(9500 / f))):
            hz = f * k
            body = .35 + np.exp(-((np.log(hz / 275)) ** 2) / .18) + .9 * np.exp(-((np.log(hz / 460)) ** 2) / .14) \
                 + .55 * np.exp(-((np.log(hz / 1050)) ** 2) / .20) + .30 * np.exp(-((np.log(hz / 2600)) ** 2) / .12)
            x += np.sin(k * ph + .35 * np.sin(ph)) * body / k ** 1.16
        hair = band(r.normal(0, 1, (len(t), 1)), 2400, 7800)[:, 0] * ((.085 if turn else .030) * np.exp(-t * 7) + .013)
        env = np.clip(t / (.15 if turn else .065), 0, 1) ** .8 * np.clip((dur + .20 - t) / .24, 0, 1) ** 1.2
        return ((x * .42 + hair) * env * vel)[:, None]
    r = np.random.default_rng(503); x = np.zeros((secs(16), 1))
    for at, dur, midi, vel, turn in notes:
        y = violin(dur, 440 * 2 ** ((midi - 69) / 12), vel * r.uniform(.95, 1.05), r, turn)
        i = int((at + (r.normal(0, .008) if at else 0)) * SR) % len(x)
        while len(y): j = min(len(y), len(x) - i); x[i:i + j] += y[:j]; y, i = y[j:], 0
    t = t_of(len(x))                                        # the sound dips where the bow turns
    x *= (.87 + .13 * np.sin(np.pi * (t % 2) / 2) ** .6)[:, None]
    def in_tiles(wet, tail):
        y = room(x, wet=wet, seconds=tail); out = y[:len(x)].copy(); out[:len(y) - len(x)] += y[len(x):]; return out
    def loop_file(y):
        y = level(np.tanh(level(y, .34) * 1.5) / 1.5, .175)
        n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
        y[:n] *= w; y[-n:] *= w[::-1]; return y
    return {'violin_player_close.ogg': loop_file(in_tiles(.30, 2.6)),
            'violin_player_far.ogg': loop_file(shape(in_tiles(.95, 3.8), low=3400))}
