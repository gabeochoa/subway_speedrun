# The singer under the enamel mural in the main hall at Times Sq, and the half circle that has
# stopped for her. She wears a long wine red dress with small pale sprigs on it and chunky black
# sneakers, keeps her bag on one shoulder and her phone in her free hand, and sings a big ballad
# that comes out of a small tilted speaker on the tiles. The suitcase, the orange power station
# on top of it, the open tip box with a code card taped to it and the loose loops of microphone
# cable are all part of the act, so they are all here. She is one of the scanned bodies in her own
# pose (tools/people_playing.py); what she wears is built round that body, and the pieces that move
# with the dance are named at the end of the geometry.
import math
try:
    # The shade bake samples every face on its own, so plain cloth comes out as a checker of faces
    # that disagree at the seams. Averaging the shade at each shared point makes it continuous.
    import props as _props
    _bake = _props.bake_ao
    def _smooth_bake(name, mesh, floors):
        ao = _bake(name, mesh, floors); at = {}
        for (pts, *_), vals in zip(mesh.p, ao):
            for q, v in zip(pts, vals): at.setdefault(tuple(np.round(q, 4)), []).append(v)
        mean = {q: sum(v) / len(v) for q, v in at.items()}
        return [[mean[tuple(np.round(q, 4))] for q in pts] for pts, *_ in mesh.p]
    _props.bake_ao = _smooth_bake
except Exception:
    pass

FULL = (0, 0, 1, 1)
def grid(m, rows, mat, r=FULL, both=True, vs=None):
    # One continuous picture over the rows, and normals averaged at every point (and across the
    # seam where a shell meets itself), because cloth and hair have no facets in them.
    R = [[V3(q) for q in row] for row in rows]; h, w = len(R), len(R[0]); N = []
    for i in range(h):
        row = []
        for j in range(w):
            du = R[i][min(j + 1, w - 1)] - R[i][max(j - 1, 0)]; dv = R[min(i + 1, h - 1)][j] - R[max(i - 1, 0)][j]
            q = np.cross(du, dv); row.append(q / max(np.linalg.norm(q), 1e-9))
        if np.linalg.norm(R[i][0] - R[i][-1]) < 1e-6:
            q = row[0] + row[-1]; row[0] = row[-1] = q / max(np.linalg.norm(q), 1e-9)
        N.append(row)
    for i in range(h - 1):
        for j in range(w - 1):
            a = [tuple(R[i][j]), tuple(R[i][j + 1]), tuple(R[i + 1][j + 1]), tuple(R[i + 1][j])]
            q = [tuple(N[i][j]), tuple(N[i][j + 1]), tuple(N[i + 1][j + 1]), tuple(N[i + 1][j])]
            def u(k, t):
                v = vs[t] if vs else t / (h - 1)
                return (r[0] + (r[2] - r[0]) * k / (w - 1), r[1] + (r[3] - r[1]) * v)
            uv = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]; m.poly(a, mat, uv, q)
            if both: m.poly(a[::-1], mat, uv[::-1], [tuple(-V3(v)) for v in q[::-1]])
def strip(m, pts, wide, mat, r=FULL, across=(1, 0, 0)):
    a = V3(across); a = a / np.linalg.norm(a); rows = []
    for i, p in enumerate(pts):
        w = wide(i / (len(pts) - 1)) if callable(wide) else wide
        rows.append([tuple(V3(p) - a * w / 2), tuple(V3(p)), tuple(V3(p) + a * w / 2)])
    grid(m, rows, mat, r)
def shell(m, levels, a0, a1, mat, r=FULL, n=16, fold=0., cx=0.):
    # A piece of clothing round the body. Levels are (height, half width, front or back, middle)
    # in the body's own axes, where z is in front of her; the angle is 0 in front and pi behind.
    rows = []
    for h, rx, rz, cz in levels:
        row = []
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n; w = 1 + fold * math.sin(a * 7 + h * 3)
            row.append((cx + rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), h))
        rows.append(row)
    grid(m, rows, mat, r)
def cable(m, pts, r=.006, mat='car_dark'):
    # A lead through the points it is given, sagging between them.
    P = [V3(p) for p in pts]; out = []
    for a, b, c in zip([P[0]] + P[:-1], P, P[1:] + [P[-1]]):
        for i in range(7):
            t = i / 7; out.append(tuple((a + b) / 2 * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + c) / 2 * t * t))
    for a, b in zip(out, out[1:]):
        if np.linalg.norm(V3(b) - V3(a)) > .002: rod(m, a, b, r, mat, 6)
def prism(m, cx, cd, levels, mat, r=FULL, n=40, square=.48, cap=True):
    # A case with rounded corners: levels are (height, half width, half depth), and the picture
    # wraps it once, with the broad front in the middle of the picture.
    rows, vs = [], []
    hs = [q[0] for q in levels]
    for h, rx, rd in levels:
        row = []
        for j in range(n + 1):
            a = -math.pi + 2 * math.pi * j / n
            sp = lambda v: math.copysign(abs(v) ** square, v)
            row.append((cx + rx * sp(math.sin(a)), cd - rd * sp(math.cos(a)), h))
        rows.append(row); vs.append((max(hs) - h) / max(max(hs) - min(hs), .001))
    grid(m, rows, mat, r, both=False, vs=vs)
    if cap:
        m.capped(rows[0][:-1][::-1], mat, (r[0] + .36 * (r[2] - r[0]), r[1], r[0] + .60 * (r[2] - r[0]), r[1] + .10 * (r[3] - r[1])), True)
def obox(m, c, u, w, t, mat, r=FULL, faces=None):
    # A box by its middle and three whole edges, which is how the tilted things stay honest.
    c, u, w, t = V3(c), V3(u), V3(w), V3(t)
    slab(m, tuple(c - u / 2 - w / 2 - t / 2), tuple(u), tuple(w), tuple(t), mat, r=r, faces=faces)

def cloth(m, levels, neck=False, hem=False):
    # One length of her dress. It is in three pieces, bodice and skirt and hem, overlapping each
    # other, so the idea can let the cloth follow her hips and arrive a little after them the way
    # a long skirt does when somebody turns in it. Every piece wears the same map at the same
    # heights, so the sprigs and the folds run straight through the joins.
    n = 44; rows = []; vs = []
    for li, (h, rx, rz, cz, fold) in enumerate(levels):
        row = []
        for j in range(n + 1):
            a = -math.pi + 2 * math.pi * j / n; hh = h
            if neck and li == 0:   # the V, the armholes, and a back that sits a little higher
                hh -= .085 * math.exp(-(a / .42) ** 2) + .038 * math.exp(-((abs(a) - 1.45) / .35) ** 2) - .012 * math.exp(-((abs(a) - math.pi) / .7) ** 2)
            if hem and li == len(levels) - 1:
                hh += .022 * math.sin(a * 5 + 1.2) + .014 * math.sin(a * 11) - .020 * math.exp(-((abs(a) - math.pi) / .9) ** 2)
            w = 1 + fold * math.sin(a * 11 + h * 1.7 + .6) + fold * .55 * math.sin(a * 5 - h * 2.2)
            if h < .75: w += .035 * (1 - h / .75) * math.cos(a * 2 + .4)   # it eases out over a knee
            row.append((-.010 + rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), hh))
        rows.append(row); vs.append((1.45 - h) / 1.34)
    grid(m, rows, 'soft_sing_dress', vs=vs)

def dress(m):
    # The bodice: fitted, a soft V, a real waist, and over her hips. Her own short sleeves are
    # dyed the same wine red, so they read as the dress's sleeves.
    cloth(m, [(1.430, .150, .128, -.012, .010), (1.380, .163, .140, -.010, .012), (1.300, .168, .148, -.008, .014),
              (1.215, .158, .140, -.008, .016), (1.140, .150, .134, -.008, .020), (1.085, .152, .136, -.010, .026),
              (1.020, .180, .160, -.014, .026), (.945, .198, .174, -.018, .030), (.855, .204, .180, -.018, .034),
              (.780, .210, .184, -.017, .038)], neck=True)
    shell(m, [(1.098, .156, .140, -.010), (1.072, .157, .141, -.010)], -math.pi, math.pi, 'soft_sing_dress', (0, .965, 1, 1), n=36, fold=.02, cx=-.010)
    ball(m, (-.010, -.150, 1.345), (.022, .014, .018), 'soft_sing_dress', (.45, .05, .55, .12), 10, 7)
    for s in (1, -1):
        strip(m, [(-.010 + s * .008, -.154, 1.335), (-.010 + s * .020, -.158, 1.265), (-.010 + s * .014, -.150, 1.205)], .017, 'soft_sing_dress', (.45, .05, .52, .16), across=(1, 0, 0))
    # The small quilted bag she never takes off, on her right shoulder with a chain strap. It sits
    # against her hip, clear of the arm that does the gesturing, and it dances with her.
    prism(m, -.228, .020, [(.965, .105, .040), (.995, .118, .047), (1.075, .118, .047), (1.108, .108, .042), (1.128, .088, .034)], 'flat_sing_gear', (.50, .52, 1.0, .76), n=28, square=.55)
    ball(m, (-.228, -.033, 1.085), (.020, .008, .014), 'brushed', FULL, 8, 6)     # the clasp
    for d in (-.028, .058):   # chain up both sides of her shoulder
        cable(m, [(-.255, d, 1.115), (-.222, d, 1.250), (-.185, d * .7, 1.385), (-.158, d * .35, 1.455)], .0045, 'car_dark')
    rod(m, (-.158, -.010, 1.458), (-.158, .020, 1.458), .009, 'car_dark', 6)
def skirt(m):
    # A full skirt, not a tube: there is room in it for a knee to cross in front of the other leg.
    cloth(m, [(.880, .190, .170, -.014, .026), (.800, .198, .176, -.008, .032), (.700, .210, .184, .000, .038),
              (.580, .222, .192, .008, .042), (.470, .234, .200, .012, .046), (.400, .242, .206, .014, .048)])
def hem(m):
    cloth(m, [(.500, .230, .198, .010, .044), (.430, .242, .206, .014, .048), (.345, .252, .212, .014, .052),
              (.265, .260, .218, .010, .055), (.200, .266, .222, .006, .058)], hem=True)
def sneaker(m):
    # One chunky black sneaker, built round its ankle so the idea can put it on either foot and
    # lift its heel when she dances on the ball of it. Thick sole with a pale line in it, a
    # padded tongue and laces, and the ankle and sock over it, because her scanned legs are gone
    # under the dress and ten centimetres of ankle and shoe show under the hem, as in the footage.
    # The sneakers under an evening dress are the whole character.
    rod(m, (0, .018, .070), (0, .026, .270), .033, 'flat_sing_gear', 12, rr=(.78, .80, .90, .98), r2=.043)
    rod(m, (0, .016, .065), (0, .020, .155), .037, 'car_dark', 12, r2=.035)
    prism(m, 0, -.042, [(.008, .052, .122), (.034, .056, .127), (.050, .053, .124)], 'flat_sing_gear', (.02, .80, .24, .88), n=24, square=.62, cap=False)
    ball(m, (0, -.075, .058), (.052, .092, .046), 'flat_sing_gear', (.02, .86, .24, .98), 14, 8, flat=.55)
    ball(m, (0, .038, .082), (.047, .055, .045), 'flat_sing_gear', (.02, .86, .24, .98), 12, 8, flat=.4)
    ball(m, (0, -.018, .108), (.034, .050, .020), 'car_dark', FULL, 10, 6)
    for i in range(4):
        d = -.108 + i * .030; rod(m, (-.032, d, .088 + i * .009), (.032, d - .010, .092 + i * .009), .0045, 'dark', 5)
        rod(m, (.032, d, .088 + i * .009), (-.032, d - .010, .092 + i * .009), .0045, 'dark', 5)

def hair(m):
    # Long straight hair in one colour, parted in the middle. This piece is what is on her head
    # and in front of her shoulders, and the fall down her back is its own piece, so it can
    # arrive after a turn the way loose hair does.
    shell(m, [(1.790, .062, .082, -.030), (1.735, .102, .116, -.032), (1.645, .112, .120, -.034), (1.580, .114, .118, -.038)],
          -math.pi, math.pi, 'soft_sing_hair', n=24, fold=.015, cx=-.005)
    for s in (1, -1):   # lengths in front of her shoulders, the way loose hair really falls
        rows = []
        for h, out, front in ((1.62, .105, .030), (1.52, .130, .038), (1.42, .148, .048), (1.32, .154, .060), (1.23, .150, .066), (1.17, .144, .064)):
            rows.append([(s * (out + .016 * math.sin(j / 4 * math.pi)), -(-.035 + (front + .035) * j / 4), h + (.025 * math.sin(j * 3.1 + s) if h < 1.2 else 0)) for j in range(5)])
        grid(m, rows, 'soft_sing_hair')
def hair_fall(m):
    rows = []
    for h, rx, rz, cz in ((1.70, .108, .116, -.034), (1.58, .126, .124, -.045), (1.46, .142, .132, -.056),
                          (1.34, .150, .134, -.066), (1.24, .148, .130, -.074), (1.15, .140, .122, -.080), (1.09, .132, .116, -.084)):
        row = []
        for j in range(19):
            a = math.pi - 1.18 + 2.36 * j / 18; w = 1 + .035 * math.sin(a * 9 + h * 4)
            hh = h + (.035 * math.sin(j * 2.7) ** 2 if h < 1.12 else 0)
            row.append((-.005 + rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), hh))
        rows.append(row)
    grid(m, rows, 'soft_sing_hair')
def microphone(m):
    # A handheld microphone at her mouth, which is at (0, 1.544, .092 in front of her) in the pose
    # she was scanned standing in: silver ball head, dark body angled down and out through her
    # left hand, a ring and a switch. The idea moves the whole piece by wherever her mouth has
    # danced to, so it cannot drift off it. Its cable drops in a slack curve to the tiles and ends
    # in loose loops by the speaker, which are in the still gear.
    a, b = V3((0, -.092, 1.544)), V3((.205, -.267, 1.309)); way = (b - a) / np.linalg.norm(b - a)
    ball(m, tuple(a + way * .030), (.037, .037, .037), 'flat_sing_gear', (.02, .02, .20, .20), 16, 11)
    rod(m, tuple(a + way * .054), tuple(a + way * .072), .021, 'brushed', 12)
    rod(m, tuple(a + way * .068), tuple(b), .0175, 'car_dark', 12, r2=.0145)
    rod(m, tuple(b - way * .010), tuple(b + way * .018), .010, 'dark', 8)
    c = a + way * .115 + V3((0, -.012, .010)); ball(m, tuple(c), (.010, .006, .016), 'dark', FULL, 8, 6)
    cable(m, [tuple(b + way * .018), (.245, -.245, 1.12), (.235, -.205, .88), (.205, -.175, .62),
              (.225, -.185, .36), (.285, -.225, .14), (.390, -.275, .018), (.510, -.320, .008)], .0058)

def her_phone(m):
    # Her phone, built round the origin of this piece so the idea can keep it in her gesturing hand
    # for the whole song. Pale case, and a lit music screen with square artwork and a progress bar.
    a = math.radians(38)   # tipped up toward her, a believable angle both on her chest and out wide
    U, W, T = V3((.078, 0, 0)), V3((0, .160 * math.sin(a), .160 * math.cos(a))), V3((0, -.011 * math.cos(a), .011 * math.sin(a)))
    c = V3((0, 0, 1.20))   # the idea puts this height in her hand
    obox(m, tuple(c), tuple(U), tuple(W), tuple(T), 'flat_sing_gear', (.78, .80, .90, .98))
    P = c - U * .46 - W * .46 + T * .58
    m.quad(tuple(P), tuple(U * .92), tuple(W * .92), 'glow_sing_screens', ((0, 1), (.5, 0), (0, -1)))
    ball(m, tuple(c + U * .30 + W * .40 - T * .62), (.011, .005, .011), 'car_dark', FULL, 8, 6)

def film_phone(m):
    # A phone held up to film her, built where the filming pose puts the hands: portrait, a little
    # above the chest and well in front of the face, with what it sees lit on the back of it. From
    # behind the half circle these little screens are most of what tells you what is happening.
    c = V3((-.035, -.405, 1.430))
    obox(m, tuple(c), (.078, 0, 0), (0, .012, .162), (0, .011, 0), 'car_dark')
    U, W = V3((.072, 0, 0)), V3((0, .011, .150))
    m.quad(tuple(c + U / 2 - W / 2 + V3((0, .0075, 0))), tuple(-U), tuple(W), 'glow_sing_screens', ((1, 1), (-.5, 0), (0, -1)))
    ball(m, (-.059, -.412, 1.492), (.010, .004, .010), 'dark', FULL, 8, 6)
    ball(m, (-.059, -.412, 1.468), (.008, .004, .008), 'dark', FULL, 8, 6)

def gear(m):
    # Four black objects and a cable, with one orange box among them.
    # The cabin suitcase behind her, broad face out, with its dimpled shell, zip, handles and the
    # pale hubs of its spinner wheels.
    cx, cd = .58, .50
    prism(m, cx, cd, [(.065, .165, .100), (.095, .182, .115), (.470, .182, .115), (.520, .174, .108), (.550, .150, .092)], 'flat_sing_case', n=44)
    for dx in (-.128, .128):
        for dd in (-.078, .078):   # double spinners
            rod(m, (cx + dx, cd + dd, .075), (cx + dx, cd + dd, .038), .010, 'car_dark', 7)
            for o in (-.016, .016):
                tube(m, (cx + dx + o - .006, cd + dd, .032), 'x', .032, .012, 'prop_rubber', 12)
                tube(m, (cx + dx + o - .007, cd + dd, .032), 'x', .016, .014, 'brushed', 10)
    rod(m, (cx - .075, cd - .010, .552), (cx - .075, cd - .010, .580), .009, 'car_dark', 7)   # carry handle
    rod(m, (cx - .075, cd - .010, .582), (cx + .075, cd - .010, .582), .010, 'car_dark', 8)
    rod(m, (cx + .075, cd - .010, .552), (cx + .075, cd - .010, .580), .009, 'car_dark', 7)
    m.box(cx - .085, cx + .085, cd + .070, cd + .104, .548, .560, 'car_dark', r=FULL)          # telescoping handle, fully down
    for s in (1, -1): rod(m, (cx + s * .184, cd - .02, .30), (cx + s * .184, cd + .05, .30), .008, 'dark', 6)   # zip pulls
    # The orange power station on top of it, which is how the whole act runs.
    px, pd, ph = cx - .015, cd + .005, .552
    obox(m, (px, pd, ph + .095), (.235, 0, 0), (0, 0, .190), (0, .165, 0), 'flat_sing_gear', (.52, .26, .74, .50),
         faces={'f': ('flat_sing_gear', (.50, .02, 1.0, .25)), 'b': ('flat_sing_gear', (.52, .26, .74, .50))})
    for dx in (-.075, .075): rod(m, (px + dx, pd, ph + .188), (px + dx, pd, ph + .235), .011, 'car_dark', 7)
    rod(m, (px - .075, pd, ph + .237), (px + .075, pd, ph + .237), .013, 'car_dark', 8)
    cable(m, [(px + .10, pd + .05, ph + .06), (cx + .22, cd + .10, .42), (cx + .24, cd + .02, .16), (cx + .12, cd - .14, .012), (.30, .18, .010), (-.08, .24, .010), (-.48, .22, .012), (-.66, .16, .07)], .0052)
    # The small battery speaker a step to her other side, tilted back on its kickback edge and
    # aimed up at the ceiling rather than at anybody's ears. Grille, handle slot, two blue lights.
    a = math.radians(25); sx, sd = -.72, .10; turn = math.radians(9)
    X = V3((math.cos(turn), -math.sin(turn), 0)); D = V3((math.sin(turn), math.cos(turn), 0)); o = V3((sx, sd, 0))
    q = lambda x, d, h: tuple(o + X * x + D * d + V3((0, 0, h)))
    W = D * (.305 * math.sin(a)) + V3((0, 0, .305 * math.cos(a)))
    T = D * (.225 * math.cos(a)) - V3((0, 0, .225 * math.sin(a)))
    P = o - X * .170 - D * .045 + V3((0, 0, .098))
    slab(m, tuple(P), tuple(X * .340), tuple(W), tuple(T), 'car_dark', faces={'f': ('flat_sing_gear', (.02, .02, .48, .48))})
    for s in (1, -1):   # the cheeks that let it sit at that angle
        pts = [q(s * .168, -.048, .10), q(s * .168, .155, .012), q(s * .168, -.030, .012)]
        m.poly(pts, 'car_dark', [(0, 1), (1, 1), (0, 0)]); m.poly(pts[::-1], 'car_dark', [(0, 0), (1, 1), (0, 1)])
    top = P + W + T * .45
    obox(m, tuple(top + X * .170), tuple(X * .150), tuple(D * .035 + V3((0, 0, -.012))), (0, 0, .018), 'dark')   # handle slot
    for i in range(5):   # knobs along the top back edge
        c = top + X * (.055 + i * .060) + T * .38; rod(m, tuple(c), tuple(c + V3((0, 0, .020))), .011, 'dark', 8)
    # The open tip box in front of her, turned a few degrees off square, with bills in it and a
    # white card taped to the front. The code on the card is meaningless and there are no words.
    bx, bd, ba = .20, -1.14, math.radians(-8)
    X, D = V3((math.cos(ba), -math.sin(ba), 0)), V3((math.sin(ba), math.cos(ba), 0)); o = V3((bx, bd, 0))
    q = lambda x, d, h: tuple(o + X * x + D * d + V3((0, 0, h)))
    walls = [((- .170, -.140), (.170, -.140)), ((.170, -.140), (.170, .140)), ((.170, .140), (-.170, .140)), ((-.170, .140), (-.170, -.140))]
    for (x0, d0), (x1, d1) in walls:
        for inset, mat in ((0., 'flat_sing_gear'), (.012, 'car_dark')):
            shrink = lambda x, d: (x - math.copysign(inset, x) if abs(x) > .1 else x, d - math.copysign(inset, d) if abs(d) > .1 else d)
            A, B = shrink(x0, d0), shrink(x1, d1)
            pts = [q(*A, .012), q(*B, .012), q(B[0] * 1.05, B[1] * 1.06, .300), q(A[0] * 1.05, A[1] * 1.06, .300)]
            m.poly(pts if not inset else pts[::-1], mat, corners_uv((.02, .52, .24, .76) if not inset else FULL))
        pts = [q(x0 * 1.05, d0 * 1.06, .300), q(x1 * 1.05, d1 * 1.06, .300), q(x1 * .96, d1 * .95, .306), q(x0 * .96, d0 * .95, .306)]
        m.poly(pts, 'car_dark', corners_uv(FULL))
    m.poly([q(-.16, -.13, .030), q(.16, -.13, .030), q(.16, .13, .030), q(-.16, .13, .030)], 'car_dark', corners_uv(FULL))
    for s in (1, -1):   # carry slots near the top of the ends
        obox(m, q(s * .180, 0, .258), tuple(D * .110), (0, 0, .026), tuple(X * s * .010), 'dark')
    r = np.random.default_rng(5)
    for i in range(7):   # what people have put in it
        x, d = r.uniform(-.09, .09), r.uniform(-.07, .07); t = r.uniform(-.7, .7)
        u = X * math.cos(t) + D * math.sin(t); v = -X * math.sin(t) + D * math.cos(t)
        obox(m, q(x, d, .055 + i * .009), tuple(u * .150), tuple(v * .066), (0, 0, .004), 'flat_sing_gear', (.26, .80, .48, .92))
    for i in range(9): disc(m, q(float(r.uniform(-.12, .12)), float(r.uniform(-.09, .09)), .115), .012, 'brushed', FULL, 9)
    card = [q(-.085, -.158, .075), q(.095, -.163, .082), q(.092, -.170, .272), q(-.088, -.165, .265)]
    m.poly(card, 'flat_sing_gear', corners_uv((.76, .26, .995, .50)))
    m.poly(card[::-1], 'cream', corners_uv(FULL))
    for x in (-.070, .075):   # tape
        obox(m, q(x, -.166, .278), tuple(X * .045), (0, 0, .030), tuple(D * -.004), 'cream')
    # Loose loops of microphone cable on the tiles beside her, going nowhere.
    loops = []
    for cx2, cd2, rx, rd, a0, turns in ((.62, -.34, .20, .13, 2.8, 1.25), (.48, -.52, .16, .105, 5.5, 1.1), (.76, -.58, .13, .09, 1.2, .9)):
        for i in range(15):
            t = a0 + turns * 2 * math.pi * i / 14
            loops.append((cx2 + rx * math.sin(t) + .012 * math.sin(t * 3), cd2 + rd * math.cos(t), .009 + .004 * math.sin(t * 2) ** 2))
    cable(m, [(.52, -.33, .010)] + loops, .0058)
    cable(m, [(-.62, .12, .05), (-.45, -.05, .010), (-.25, -.28, .009), (-.38, -.52, .009), (-.65, -.55, .009), (-.80, -.34, .010)], .005)
    # A water bottle by the tip box and a paper shopping bag against the wall.
    tube(m, (.52, -1.02, .012), 'h', .034, .170, 'flat_sing_gear', 12, rr=(.92, .80, 1.0, .98))
    tube(m, (.52, -1.02, .182), 'h', .016, .035, 'flat_sing_gear', 10, rr=(.92, .80, 1.0, .98), r2=.013)
    tube(m, (.52, -1.02, .215), 'h', .014, .022, 'navy', 10)
    prism(m, -0.42, .62, [(.008, .150, .075), (.030, .160, .082), (.330, .166, .086), (.385, .158, .070)], 'flat_sing_gear', (.50, .78, .76, .98), n=24, square=.60)
    for s in (1, -1):
        cable(m, [(-.42 + s * .07, .555, .375), (-.42 + s * .05, .535, .450), (-.42 - s * .02, .545, .460), (-.42 - s * .07, .555, .375)], .004, 'wood')

def build(m):
    gear(m)
PIECES = {'sing_dress': dress, 'sing_skirt': skirt, 'sing_hem': hem, 'sing_sneaker': sneaker, 'sing_hair': hair,
          'sing_hair_fall': hair_fall, 'sing_mic': microphone, 'sing_phone': her_phone, 'sing_film_phone': film_phone}

def sprig(d, x, y, s, a, petal, leaf, r):
    ca, sa = math.cos(a), math.sin(a)
    P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    d.line([P(0, .55), P(.08, 0), P(0, -.42)], fill=leaf, width=max(1, int(s * .09)))
    for u, v, w in ((-.30, .12, .30), (.30, -.05, .27), (-.24, -.30, .22)):
        d.polygon([P(0, v + .12), P(u, v), P(u * .35, v - .16)], fill=leaf)
    for cx, cy, rr in ((0, -.48, .30), (-.34, -.28, .20), (.32, -.34, .18)):
        for k in range(5):
            q = a + k * 2 * math.pi / 5
            ex, ey = P(cx + rr * .72 * math.cos(k * 2.5), cy + rr * .72 * math.sin(k * 2.5))
            d.ellipse((ex - rr * s * .52, ey - rr * s * .40, ex + rr * s * .52, ey + rr * s * .40), fill=petal)
        ex, ey = P(cx, cy); d.ellipse((ex - s * .07, ey - s * .07, ex + s * .07, ey + s * .07), fill=(214, 176, 118))
def paint():
    out = {}
    # Wine red dress: the pattern is small, and that is the point. From across the hall it reads
    # as dark red with a slight texture, and the pale sprigs only appear when you get close.
    pic = Image.new('RGB', (512, 512), (112, 30, 40)); d = ImageDraw.Draw(pic); r = np.random.default_rng(12)
    petals = [(196, 158, 152), (184, 132, 134), (204, 176, 164), (170, 118, 122)]
    for row in range(17):
        for col in range(17):
            x = (col + .5 + .42 * (row % 2)) * 512 / 17 + r.uniform(-5, 5); y = (row + .5) * 512 / 17 + r.uniform(-6, 6)
            for dx in (-512, 0, 512):
                sprig(d, x + dx, y, r.uniform(7.5, 10), r.uniform(0, 6.28), petals[(row * 3 + col) % 4], (92, 96, 76), r)
            if r.random() < .7:   # a tiny bud between the sprigs
                bx, by = x + 17, y + 15
                for dx in (-512, 0, 512):
                    d.ellipse((bx + dx - 3, by - 3, bx + dx + 3, by + 3), fill=petals[(row + col) % 4])
                    d.line((bx + dx, by + 3, bx + dx - 4, by + 10), fill=(92, 96, 76), width=1)
    a = np.asarray(pic).astype('f4')
    # drape shading that lines up with the folds in the mesh, a waist seam and worn cloth
    u = np.arange(512)[None, :] / 512; v = np.arange(512)[:, None] / 512
    a *= (1 + .035 * np.sin((u * 2 - 1) * math.pi * 11 + .6) * np.clip(v * 1.5, 0, 1)  + .02 * np.sin((u * 2 - 1) * math.pi * 5) * v)[..., None]
    a *= (.90 + .16 * noise(512, 512, [(46, 1), (7, .5), (2, .35)], 4))[..., None]
    a[138:143] *= .72; a[143:146] *= 1.10                      # the seam at her waist
    a[494:] = (92, 24, 33)                                     # the seam band itself
    out['soft_sing_dress'] = a / 255
    # long straight hair, one colour
    a = np.full((256, 256, 3), (.21, .15, .11), 'f4')
    strands = .72 + .42 * np.abs(np.sin(np.arange(256)[None, :] * 2.4 + noise(256, 256, [(36, 1)], 8) * 7))
    a *= strands[..., None] * (.82 + .28 * noise(256, 256, [(18, 1), (3, .5)], 9))[..., None]
    a *= (1.12 - .35 * (np.arange(256)[:, None] / 255))[..., None]
    out['soft_sing_hair'] = a
    # the suitcase wrap: dimpled black shell, shallow ribs on the broad faces, a zip and scuffs
    pic = Image.new('RGB', (512, 256), (30, 30, 34)); d = ImageDraw.Draw(pic)
    for x in range(0, 512, 7):
        for y in range(0, 256, 7): d.ellipse((x + (y // 7 % 2) * 3, y, x + (y // 7 % 2) * 3 + 3, y + 3), fill=(43, 43, 48))
    for cx in (256, 0, 512):
        for i in range(-4, 5):
            x = cx + i * 17; d.line((x, 18, x, 238), fill=(18, 18, 21), width=5); d.line((x + 4, 18, x + 4, 238), fill=(52, 52, 58), width=2)
        d.rectangle((cx - 86, 12, cx + 86, 244), outline=(52, 52, 58), width=3)
    for x in (128, 384):   # the zip running up each narrow side
        d.line((x, 4, x, 252), fill=(12, 12, 14), width=7)
        for y in range(6, 252, 6): d.line((x - 4, y, x + 4, y), fill=(74, 74, 80), width=2)
    r = np.random.default_rng(3)
    for i in range(90):
        x, y = r.uniform(0, 512), r.uniform(0, 256); d.line((x, y, x + r.uniform(-24, 24), y + r.uniform(-5, 5)), fill=(66, 66, 70), width=1)
    d.rectangle((218, 226, 294, 240), fill=(20, 20, 23))
    a = np.asarray(pic).astype('f4') * (.86 + .22 * noise(256, 512, [(30, 1), (5, .5)], 6))[..., None]
    out['flat_sing_case'] = a / 255
    # speaker, power station, code card, bag, bills, sneakers, paper bag, bottle
    pic = Image.new('RGB', (512, 512), (28, 28, 32)); d = ImageDraw.Draw(pic)
    d.rounded_rectangle((14, 14, 240, 240), 22, fill=(20, 20, 23), outline=(58, 58, 64), width=4)
    for y in range(28, 232, 6):
        for x in range(28 + (y // 6 % 2) * 5, 232, 10): d.ellipse((x, y, x + 5, y + 4), fill=(92, 93, 100))
    d.ellipse((52, 62, 202, 212), outline=(40, 40, 45), width=8); d.ellipse((98, 18, 156, 58), outline=(42, 42, 47), width=5)
    for x in (196, 218): d.ellipse((x, 222, x + 9, 231), fill=(70, 170, 255))
    d.rectangle((256, 10, 512, 128), fill=(34, 34, 38))       # power station front
    d.rectangle((256, 10, 306, 128), fill=(214, 106, 28)); d.rectangle((462, 10, 512, 128), fill=(214, 106, 28))
    d.rounded_rectangle((322, 24, 398, 76), 6, fill=(10, 18, 24))
    d.rectangle((334, 38, 386, 48), fill=(90, 200, 220)); d.rectangle((334, 56, 366, 64), fill=(52, 120, 140))
    for i in range(3):
        d.rounded_rectangle((412, 20 + i * 24, 452, 38 + i * 24), 4, fill=(16, 16, 18), outline=(90, 90, 96), width=2)
        d.ellipse((426, 25 + i * 24, 438, 33 + i * 24), fill=(8, 8, 10))
    for i in range(4): d.rounded_rectangle((322 + i * 34, 90, 350 + i * 34, 112), 4, fill=(14, 14, 16), outline=(76, 76, 82), width=2)
    d.rectangle((266, 133, 379, 256), fill=(204, 100, 26))    # its sides
    for i in range(7): d.line((282, 150 + i * 13, 360, 150 + i * 13), fill=(150, 72, 18), width=4)
    d.rectangle((389, 133, 510, 256), fill=(238, 236, 230))   # the code card, meaningless
    r = np.random.default_rng(21)
    for i in range(23):
        for j in range(23):
            if r.random() < .45: d.rectangle((407 + i * 4, 146 + j * 4, 411 + i * 4, 150 + j * 4), fill=(18, 18, 20))
    for x, y in ((407, 146), (471, 146), (407, 210)):
        d.rectangle((x, y, x + 28, y + 28), fill=(18, 18, 20)); d.rectangle((x + 5, y + 5, x + 23, y + 23), fill=(238, 236, 230)); d.rectangle((x + 9, y + 9, x + 19, y + 19), fill=(18, 18, 20))
    d.rectangle((10, 266, 123, 389), fill=(24, 24, 27))       # nubbed black plastic
    for x in range(12, 122, 6):
        for y in range(268, 388, 6): d.ellipse((x, y, x + 3, y + 3), fill=(42, 42, 47))
    d.rectangle((256, 266, 512, 389), fill=(30, 29, 32))      # the quilted bag
    for i in range(-8, 16):
        d.line((256 + i * 32, 266, 256 + i * 32 + 70, 389), fill=(56, 54, 58), width=3)
        d.line((256 + i * 32, 266, 256 + i * 32 - 70, 389), fill=(14, 14, 16), width=3)
    d.rectangle((338, 292, 430, 306), fill=(58, 56, 60))
    d.rectangle((133, 410, 246, 471), fill=(188, 198, 178))   # bills, no numbers anyone can read
    d.rectangle((141, 417, 238, 464), outline=(96, 116, 98), width=3); d.ellipse((172, 420, 208, 461), outline=(96, 116, 98), width=3)
    d.rectangle((10, 410, 123, 450), fill=(22, 22, 25)); d.line((10, 434, 123, 434), fill=(150, 150, 152), width=4)   # sneaker sole
    d.rectangle((10, 440, 123, 502), fill=(36, 36, 40))
    for i in range(26): d.line((10, 442 + i * 2, 123, 442 + i * 2), fill=(48, 48, 53), width=1)
    d.rectangle((256, 399, 389, 502), fill=(158, 122, 84))    # paper bag
    for i in range(40):
        x = 260 + i * 3.2; d.line((x, 399, x + 8, 502), fill=(140, 106, 70), width=1)
    d.rectangle((256, 399, 389, 420), fill=(176, 140, 98))
    d.rectangle((399, 410, 461, 502), fill=(206, 188, 184))   # pale phone case
    d.rectangle((471, 410, 512, 502), fill=(148, 176, 190))   # water bottle
    d.rectangle((471, 448, 512, 478), fill=(52, 96, 140))
    a = np.asarray(pic).astype('f4') * (.88 + .18 * noise(512, 512, [(28, 1), (4, .5)], 7))[..., None]
    out['flat_sing_gear'] = a / 255
    # two lit screens: the music she is singing to, and what a phone filming her sees
    pic = Image.new('RGB', (256, 256), (14, 14, 20)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, 128, 256), fill=(18, 17, 26))
    d.rectangle((14, 18, 114, 118), fill=(74, 46, 86))
    for i in range(9): d.ellipse((8 + i * 13, 82 - (i % 4) * 13, 38 + i * 13, 124), fill=(46, 32, 68))
    d.ellipse((76, 26, 104, 54), fill=(238, 206, 160))
    d.rectangle((16, 134, 98, 143), fill=(235, 235, 242)); d.rectangle((16, 151, 70, 158), fill=(140, 140, 160))
    d.rectangle((14, 182, 114, 187), fill=(70, 70, 88)); d.rectangle((14, 182, 74, 187), fill=(240, 240, 248)); d.ellipse((68, 178, 80, 190), fill=(250, 250, 255))
    d.ellipse((49, 202, 79, 232), fill=(240, 240, 248))
    for x, s in ((22, 1), (92, -1)): d.polygon([(x, 207), (x, 227), (x + s * 14, 217)], fill=(190, 190, 205))
    d.rectangle((128, 0, 256, 256), fill=(196, 198, 196))     # tile wall on the camera screen
    for x in range(128, 257, 16): d.line((x, 0, x, 178), fill=(150, 152, 150), width=2)
    for y in range(0, 179, 14): d.line((128, y, 256, y), fill=(154, 156, 154), width=2)
    d.rectangle((128, 0, 256, 34), fill=(188, 120, 110))      # the mural over her
    for i, c in enumerate(((30, 90, 130), (220, 160, 40), (150, 40, 60), (30, 130, 120), (220, 120, 40), (40, 70, 140))):
        d.rectangle((132 + i * 21, 8 + (i % 3) * 5, 148 + i * 21, 34), fill=c)
    d.rectangle((128, 178, 256, 256), fill=(72, 72, 78))
    for x in range(128, 257, 22): d.line((x, 178, x - 10, 256), fill=(52, 52, 58), width=2)
    d.polygon([(184, 82), (200, 82), (206, 122), (214, 190), (170, 190), (178, 122)], fill=(112, 30, 40))   # her, small and red
    for i in range(46): d.ellipse((176 + (i * 37) % 34, 92 + (i * 23) % 92, 179 + (i * 37) % 34, 95 + (i * 23) % 92), fill=(220, 190, 182))
    d.ellipse((184, 60, 201, 82), fill=(198, 164, 140)); d.rectangle((182, 58, 203, 96), fill=(38, 28, 24))
    d.line((184, 92, 154, 112), fill=(198, 164, 140), width=5); d.line((200, 92, 194, 72), fill=(198, 164, 140), width=5)
    d.rectangle((216, 150, 240, 190), fill=(24, 24, 28)); d.rectangle((150, 168, 172, 190), fill=(24, 24, 28))
    d.ellipse((136, 10, 148, 22), fill=(240, 50, 45)); d.rectangle((154, 12, 178, 19), fill=(245, 245, 245))
    d.ellipse((180, 224, 204, 248), outline=(245, 245, 245), width=3); d.ellipse((187, 231, 197, 241), fill=(240, 50, 45))
    out['glow_sing_screens'] = pic
    return out

def hear():
    # A big ballad out of a small box in a tiled hall. The song is ours: piano arpeggios, a bass,
    # soft drums and a pad under a sung line made of vowels, with scoops into the long notes,
    # vibrato that arrives late and breath in the gaps. The voice sits far in front of the backing
    # and you still cannot make out a word of it, which is what a phone recording of one of these
    # performances really sounds like. Then the little speaker takes the bottom and the top off
    # it, and the hall does the rest. It sounds the same whichever way you are facing, because it
    # is not coming from her.
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(31); r = np.random.default_rng(31)
    beat, bars = 60 / 76, 16; n = secs(beat * 4 * bars); mix_ = np.zeros((n, 2)); voice = np.zeros((n, 2))
    hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)
    def add(at, x, pan=.5, into=None):
        into = mix_ if into is None else into
        x = np.asarray(x, 'f8'); x = x[:, None] * np.array([2 * (1 - pan), 2 * pan]) if x.ndim == 1 else x
        i = int(at * SR) % n
        while len(x): j = min(len(x), n - i); into[i:i + j] += x[:j]; x, i = x[j:], 0
    VOWELS = [(730, 1090, 2440), (570, 840, 2410), (530, 1840, 2480), (660, 1720, 2410), (440, 1020, 2240)]
    def sung(dur, f, vel=1., vowel=0, scoop=.035):
        long = dur + .18; t = t_of(secs(long))
        vib = 1 + .009 * np.sin(2 * np.pi * 5.2 * t + .7) * np.clip((t - .22) / .55, 0, 1)
        slide = 1 - scoop * np.exp(-t * 7) + .006 * np.sin(2 * np.pi * 1.3 * t) * np.clip(t / .4, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * vib * slide) / SR
        F = VOWELS[vowel % len(VOWELS)]; x = np.zeros(len(t))
        for k in range(1, 26):
            fk = f * k
            if fk > 9000: break
            amp = 1 / k ** 1.15 * (0.22 + sum(g * np.exp(-.5 * (np.log2(fk / fc) / .34) ** 2) for fc, g in zip(F, (1.3, .9, .45))))
            x += amp * np.sin(k * ph + .35 * k)
        breath = band(r.normal(0, 1, (len(t), 1)), 1800, 8000)[:, 0]
        x = x / max(np.abs(x).max(), 1e-9) + breath * (.10 * np.exp(-t * 30) + .025)
        env = np.clip(t / .09, 0, 1) ** .8 * np.clip((dur + .10 - t) / .20, 0, 1) ** 1.2
        env *= 1 + .13 * np.sin(2 * np.pi * 5.2 * t + .7) * np.clip((t - .22) / .55, 0, 1)
        env *= .82 + .18 * np.clip(t / max(dur, .2), 0, 1)     # she leans into the end of a note
        return x * env * vel
    def piano(dur, f, vel=1.):
        t = t_of(secs(dur))
        x = sum(np.sin(2 * np.pi * f * k * (1 + .00022 * k * k) * t + .2 * k) * np.exp(-t * (1.5 + 1.5 * k)) / k ** 1.5 for k in range(1, 10))
        return (x + band(r.normal(0, 1, (len(t), 1)), 2200, 8000)[:, 0] * .12 * np.exp(-t * 70)) * np.clip(t / .006, 0, 1) * vel
    def pad(dur, notes, vel=.14):
        t = t_of(secs(dur + .5)); x = np.zeros((len(t), 2))
        for midi in notes:
            for c, det in enumerate((-6, 7)):
                f = hz(midi) * 2 ** (det / 1200)
                x[:, c] += sum(np.sin(2 * np.pi * f * k * t + k * 1.7) / k ** 2.1 for k in range(1, 8))
        return x * (np.clip(t / .7, 0, 1) * np.clip((dur + .4 - t) / .8, 0, 1))[:, None] * vel / len(notes)
    # D, B minor, G, A in the verse, and the chorus walks the other way round them
    verse = [(38, (62, 66, 69, 74)), (35, (59, 62, 66, 71)), (43, (59, 62, 67, 71)), (33, (57, 61, 64, 69))]
    chorus = [(43, (59, 62, 67, 74)), (38, (62, 66, 69, 74)), (35, (59, 62, 66, 74)), (33, (57, 61, 64, 73))]
    chords = verse * 2 + chorus * 2
    for bar, (root, notes) in enumerate(chords):
        at = bar * 4 * beat; big = bar >= 8; lift = .55 + .45 * min(max((bar - 5) / 3, 0), 1)
        add(at, pad(4 * beat, notes, .20 if big else .11))
        for e in range(8):      # piano, broken chords that fill out as it builds
            when = at + e * beat / 2 + r.normal(0, .005)
            order = (0, 2, 1, 3, 2, 1, 2, 3)
            add(when, piano(1.6, hz(notes[order[e]] + (12 if e in (3, 7) and big else 0)), .30 * lift), .38 + .05 * (e % 3))
            if e % 2 == 0: add(when + .01, piano(1.8, hz(notes[0] - 12), .22 * lift), .46)
        if bar % 2 == 0: add(at, piano(2.4, hz(root + 12), .34), .5)
        for b in range(4):
            midi = root + 12 + (7 if b == 3 and big else 0); t = t_of(secs(beat * 1.1))
            add(at + b * beat, (np.sin(2 * np.pi * hz(midi) * t) + .4 * np.sin(4 * np.pi * hz(midi) * t)) * np.clip(t / .015, 0, 1) * np.exp(-t * 2.4) * .42 * lift, .5)
        if bar >= 4:
            for b, how in ((0, 1.), (2, .95), (2.75, .35)) if big else ((0, .7), (2, .6)):
                t = t_of(secs(.4)); f = 96 * np.exp(-t * 9) + 52
                add(at + b * beat, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * how * .8 * lift, .5)
            for b in (1, 3):    # a soft snare, mostly air by the time a small speaker has had it
                t = t_of(secs(.30))
                add(at + b * beat, (band(r.normal(0, 1, (len(t), 1)), 1500, 7500)[:, 0] * np.exp(-t * 26) * .5 +
                                    np.sin(2 * np.pi * 196 * t) * np.exp(-t * 34) * .22) * lift, .52)
            for e in range(8):
                t = t_of(secs(.07)); add(at + e * beat / 2, band(r.normal(0, 1, (len(t), 1)), 6500, 12000)[:, 0] * np.exp(-t * 80) * (.13 if e % 2 else .07) * lift, .64)
        if bar == 7:            # the fill into the chorus
            for e in range(6):
                t = t_of(secs(.22)); add(at + (2.5 + e * .25) * beat, band(r.normal(0, 1, (len(t), 1)), 1400, 7000)[:, 0] * np.exp(-t * 30) * (.2 + .09 * e), .5)
    # (bar, beat, midi, beats, vowel). A verse that stays close to home and a chorus that climbs
    # past it and holds, with real gaps where she breathes.
    tune = [(0,1,69,1.2,1),(0,2.5,66,.9,0),(0,3.5,69,.5,2),(1,0,71,1.6,0),(1,2,69,.8,1),(1,3,66,1.4,4),
            (2,1,67,1.0,2),(2,2.2,69,.7,0),(2,3,71,1.8,0),(3,1.2,69,.8,1),(3,2.2,64,.7,2),(3,3,66,1.6,0),
            (4,1,69,1.0,0),(4,2.2,71,.7,2),(4,3,74,1.9,0),(5,1.2,73,.8,1),(5,2.2,71,.7,0),(5,3,69,1.5,4),
            (6,0,71,1.2,2),(6,1.5,74,.8,0),(6,2.5,76,1.4,0),(7,0,74,1.0,1),(7,1.2,73,.6,2),(7,2,71,1.2,0),
            (8,0,78,2.6,0),(8,3,76,.9,2),(9,0,74,1.4,0),(9,1.7,76,.7,1),(9,2.5,78,2.2,0),
            (10,1,81,2.4,0),(10,3.6,78,.5,2),(11,0,76,1.6,1),(11,2,73,1.0,0),(11,3.2,74,.8,2),
            (12,0,78,2.2,0),(12,2.5,76,.8,2),(12,3.5,74,.5,1),(13,0,76,2.8,0),(13,3,73,.9,4),
            (14,0,74,1.6,0),(14,2,71,1.0,1),(14,3.2,69,.8,2),(15,0,66,3.4,0)]
    for bar, b, midi, dur, vowel in tune:
        at = (bar * 4 + b) * beat + r.normal(0, .010); big = bar >= 8
        vel = (.95 if big else .78) * (1.05 if dur >= 2 else .92)
        add(at, sung(dur * beat * .99, hz(midi), vel, vowel, .045 if dur >= 1.6 else .018), .5, into=voice)
        if big and dur >= 1.4:   # a harmony under the long chorus notes, the way a produced vocal has
            add(at + .015, sung(dur * beat * .96, hz(midi - 5), vel * .30, vowel, .03), .40, into=voice)
            add(at + .025, sung(dur * beat * .94, hz(midi - 12), vel * .18, vowel, .03), .60, into=voice)
        if dur >= 1.6:           # breath before a long note
            t = t_of(secs(.22)); add(at - .20, band(r.normal(0, 1, (len(t), 1)), 1600, 7000)[:, 0] * np.sin(np.pi * t / .22) ** 2 * .16, .5, into=voice)
    # The vocal gets the studio reverb it was recorded with, and only then does the speaker get it.
    wet = room(voice, wet=.55, seconds=2.2); sung_mix = np.zeros((n, 2)); sung_mix[:n] = wet[:n]; sung_mix[:len(wet) - n] += wet[n:]
    x = mix_ * .78 + sung_mix * 1.25
    x = np.tanh(level(x, .30) * 1.7) / 1.7                 # a small amplifier working hard
    x = shape(x, low=7600, high=150, order=2)              # and a small box, which has no bottom
    x = shape(x, low=None, high=120, order=1) * 1.0 + shape(band(x, 700, 2600), low=None, high=None) * .18
    def loop_file(y, how):
        out = y[:n].copy()
        if len(y) > n: out[:len(y) - n] += y[n:]
        out = level(out, how); out *= min(1, .46 / max(np.abs(out).max(), 1e-9))
        k = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
        out[:k] *= w; out[-k:] *= w[::-1]; return out
    return {'lip_sync_singer_close.ogg': loop_file(room(x, wet=.34, seconds=2.8), .175),
            'lip_sync_singer_far.ogg': loop_file(shape(room(x, wet=1.0, seconds=4.0), low=2600), .175)}
