# The preacher with the bullhorn in the main hall at Times Sq, and everything he brought with
# him. He is not up on anything and he has not set up a stall: the backpack is still on both
# shoulders with his water in the side pocket, the bullhorn stays at his mouth, and what he
# owns is low on the tiles behind him, a folding wagon with his bag in it and two small signs
# leaning on a duffel, tops below his knees. He is one of the scanned bodies in his own plaid
# shirt and jeans (tools/playing/preacher_box.py); the bullhorn, the backpack and his shoes are
# separate pieces here, because the idea moves them with his mouth, his back and his feet.
# Coordinates are his own: x to his left, the front looks toward -d, h up from the tiles.
import math
try:
    # The shade bake samples every face on its own, so plain cloth comes out as a checker of
    # faces that disagree at the seams. Averaging the shade at each shared point fixes it.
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
    # One continuous picture over the rows, and normals averaged at every point, because
    # cloth and moulded plastic have no facets in them.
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
def cable(m, pts, r=.006, mat='car_dark'):
    P = [V3(p) for p in pts]; out = []
    for a, b, c in zip([P[0]] + P[:-1], P, P[1:] + [P[-1]]):
        for i in range(7):
            t = i / 7; out.append(tuple((a + b) / 2 * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + c) / 2 * t * t))
    for a, b in zip(out, out[1:]):
        if np.linalg.norm(V3(b) - V3(a)) > .002: rod(m, a, b, r, mat, 6)
def rounded(cx, cd, levels, n=36, square=.5, q=None):
    rows = []
    for h, rx, rd in levels:
        row = []
        for j in range(n + 1):
            a = -math.pi + 2 * math.pi * j / n
            sp = lambda v: math.copysign(abs(v) ** square, v)
            x, d = cx + rx * sp(math.sin(a)), cd - rd * sp(math.cos(a))
            row.append(q(x, d, h) if q else (x, d, h))
        rows.append(row)
    return rows
def prism(m, cx, cd, levels, mat, n=36, square=.5, cap=True):
    # A bag with rounded corners: levels are (height, half width, half depth).
    rows = rounded(cx, cd, levels, n, square); grid(m, rows, mat, both=False)
    if cap:
        m.capped(rows[0][:-1][::-1], mat, (.36, 0, .60, .10), True)
        m.capped(rows[-1][:-1], mat, (.36, 0, .60, .10), True)
def obox(m, c, u, w, t, mat, r=FULL, faces=None):
    c, u, w, t = V3(c), V3(u), V3(w), V3(t)
    slab(m, tuple(c - u / 2 - w / 2 - t / 2), tuple(u), tuple(w), tuple(t), mat, r=r, faces=faces)
def frame(cx, cd, degrees):
    a = math.radians(degrees)
    X, D, o = V3((math.cos(a), math.sin(a), 0)), V3((-math.sin(a), math.cos(a), 0)), V3((cx, cd, 0))
    return X, D, lambda x, d, h: tuple(o + X * x + D * d + V3((0, 0, h)))

def wagon(m):
    # A black folding wagon, the kind with a fabric tub on a scissor frame, parked behind him
    # with the handle still up. His other bag and a box of pamphlets are in it.
    X, D, q = frame(-.74, .86, -9); cloth = 'soft_preach_gear'
    rows = rounded(0, 0, [(.300, .395, .195), (.340, .420, .215), (.500, .440, .232), (.580, .450, .240)], n=40, square=.42, q=q)
    grid(m, rows, cloth)                                    # the tub, inside and out
    m.capped(rows[0][:-1], 'car_dark', FULL, True)          # its floor, down in the shade
    cable(m, rows[-1][::2], .013, 'car_dark')               # the padded rim
    for x in (-.30, -.10, .10, .30):                        # webbing straps up the long sides
        for s in (1, -1): obox(m, q(x, s * .238, .445), tuple(X * .038), (0, 0, .270), tuple(D * .010), 'car_dark')
    for s in (1, -1):                                       # the scissor frame under it
        for a, b in (((-.40, .30), (.38, .13)), ((.40, .30), (-.38, .13)), ((-.42, .30), (.42, .30))):
            rod(m, q(a[0], s * .205, a[1]), q(b[0], s * .205, b[1]), .011, 'dark', 7)
    for x in (-.40, .40): rod(m, q(x, -.21, .29), q(x, .21, .29), .011, 'dark', 7)
    for x, rad in ((-.38, .098), (.38, .080)):              # big wheels behind, casters in front
        for s in (1, -1):
            c = q(x, s * .225, rad); rings = rod(m, tuple(V3(c) - D * .026), tuple(V3(c) + D * .026), rad, 'prop_rubber', 18)
            m.capped(rings[0], 'car_dark', FULL, False); m.capped(rings[1], 'car_dark', FULL, True)
            rod(m, tuple(V3(c) - D * .034), tuple(V3(c) + D * .034), .028, 'brushed', 10)
            rod(m, q(x, s * .205, .29), tuple(V3(c) + V3((0, 0, .02))), .010, 'dark', 7)
    for s in (1, -1):                                       # the pull handle, left up
        rod(m, q(-.43, s * .10, .34), q(-.68, s * .085, .765), .014, 'dark', 7)
    rod(m, q(-.68, -.10, .765), q(-.68, .10, .765), .020, 'prop_rubber', 9)
    # What is in it: a soft bag filling most of the tub, and pamphlets where he can reach them.
    bag = rounded(-.09, .01, [(.340, .260, .150), (.400, .295, .172), (.540, .300, .175), (.610, .270, .155), (.645, .200, .115)], n=32, square=.55, q=q)
    grid(m, bag, cloth, both=False); m.capped(bag[-1][:-1], cloth, (.36, 0, .60, .10), True)
    for x in (-.24, .06): cable(m, [q(x, -.17, .46), q(x, -.15, .62), q(x, .0, .675), q(x, .16, .62), q(x, .18, .46)], .010, 'car_dark')
    cable(m, [q(-.34, -.02, .60), q(-.20, -.05, .685), q(-.05, -.04, .695), q(.08, -.01, .62)], .009, 'car_dark')
    obox(m, q(.315, -.02, .570), tuple(X * .150), (0, 0, .125), tuple(D * .230), 'cream')
    for i in range(5):
        obox(m, q(.305 + .004 * math.sin(i * 2.1), -.02, .638 + i * .0035), tuple(X * .105 + D * (.008 * math.sin(i))),
             (0, 0, .0025), tuple(D * .165 - X * (.008 * math.sin(i))), 'cream' if i % 2 else 'navy')

def signs_and_duffel(m):
    # His duffel on the tiles, and the two signs leaning on it. They are small printed boards,
    # not a billboard: you can read them from where you would stop, and nobody stops.
    cloth = 'soft_preach_gear'
    prism(m, .50, .84, [(.015, .300, .140), (.060, .335, .160), (.240, .340, .165), (.320, .310, .150), (.365, .240, .115)], cloth, n=36, square=.55)
    for x in (.32, .68):
        cable(m, [(x, .68, .20), (x, .70, .36), (x, .80, .445), (x, .90, .445), (x, .99, .36), (x, 1.00, .20)], .010, 'car_dark')
    cable(m, [(.20, .82, .365), (.36, .805, .385), (.52, .80, .390), (.70, .81, .380), (.82, .83, .350)], .006, 'dark')
    for cx, mat, turn in ((.305, 'flat_preach_sign', 5), (.680, 'flat_preach_news', -4)):
        X, D, q = frame(cx, .545, turn)
        A = [V3(q(-.170, 0, .006)), V3(q(.170, 0, .006)), V3(q(.170, .150, .468)), V3(q(-.170, .150, .468))]
        B = [p + D * .007 for p in A]
        m.poly([tuple(p) for p in A], mat, corners_uv(FULL))
        m.poly([tuple(p) for p in B[::-1]], 'cream', corners_uv((.1, .1, .3, .3)))
        for i in range(4):
            j = (i + 1) % 4; m.poly([tuple(A[i]), tuple(A[j]), tuple(B[j]), tuple(B[i])], 'cream', corners_uv(FULL))
    # A few pamphlets on the tiles, for anybody who wants one.
    for i in range(6):
        obox(m, (.035 + .003 * math.sin(i * 2.4), .60, .006 + i * .0028), (.105, .006 * math.sin(i), 0), (0, 0, .0022), (-.006 * math.sin(i), .165, 0), 'cream' if i < 5 else 'navy')

def backpack(m):
    # The backpack he never took off, built round his back in his own coordinates: a big soft
    # pack, a pocket on it, straps over both shoulders and down his chest, and his water in
    # the mesh pocket at his right side. The idea puts it where his back has paced to.
    cloth = 'soft_preach_gear'
    prism(m, 0, .252, [(.895, .150, .090), (.950, .172, .108), (1.160, .178, .112), (1.340, .168, .105), (1.420, .138, .088), (1.455, .090, .060)], cloth, n=36, square=.52)
    prism(m, 0, .362, [(.975, .105, .028), (1.020, .122, .038), (1.170, .120, .038), (1.220, .100, .030)], cloth, n=28, square=.55)
    for h, d, w in ((1.385, .352, .145), (1.205, .398, .108)):   # zips, with their pulls
        cable(m, [(-w, d - .030, h - .035), (-w * .6, d, h), (0, d + .006, h + .008), (w * .6, d, h), (w, d - .030, h - .035)], .005, 'dark')
        rod(m, (w * .72, d + .004, h - .006), (w * .76, d + .010, h - .045), .004, 'brushed', 5)
    cable(m, [(-.045, .240, 1.445), (-.030, .225, 1.505), (0, .220, 1.520), (.030, .225, 1.505), (.045, .240, 1.445)], .009, 'car_dark')
    for s in (1, -1):
        # A shoulder strap: up his chest, over the shoulder, and into the top of the pack,
        # with its buckle low on his chest.
        x = s * .122; pts = [(x, -.138, 1.030), (x, -.150, 1.160), (x, -.146, 1.295), (x, -.120, 1.405),
                             (x, -.055, 1.468), (x, .035, 1.478), (x * .95, .125, 1.452), (s * .105, .190, 1.400)]
        grid(m, [[(p[0] - .027, p[1], p[2]), p, (p[0] + .027, p[1], p[2])] for p in pts], cloth)
        cable(m, [(x, -.138, 1.040), (s * .165, -.090, .985), (s * .180, .020, .960), (s * .170, .150, .955)], .011, 'car_dark')
        obox(m, (x, -.156, 1.085), (.044, 0, 0), (0, .006, .052), (0, .014, 0), 'car_dark')
    bx, bd = -.196, .258    # his water, in the right pocket
    tube(m, (bx, bd, .985), 'h', .033, .175, 'cream', 14)
    tube(m, (bx, bd, 1.035), 'h', .0345, .070, 'navy', 14)
    tube(m, (bx, bd, 1.160), 'h', .030, .030, 'cream', 12, r2=.013)
    tube(m, (bx, bd, 1.190), 'h', .015, .026, 'navy', 12)

def bullhorn(m):
    # A black bullhorn, built round his mouth so the idea can keep it there: the cup at his
    # lips, the battery body, the cone with the driver down inside it, the pistol grip in his
    # right hand, and the wrist strap swinging under it. The front is -d, a little downhill,
    # the way a held bullhorn aims at people rather than at the ceiling.
    def circles(sections, mat, n=30):
        grid(m, [[(rad * math.sin(2 * math.pi * j / n), d, h + rad * math.cos(2 * math.pi * j / n)) for j in range(n + 1)]
                 for d, rad, h in sections], mat)
    circles([(.020, .033, 0), (.002, .037, 0), (-.032, .026, -.002), (-.058, .044, -.004), (-.105, .051, -.007),
             (-.155, .056, -.010), (-.200, .069, -.014), (-.260, .083, -.019), (-.310, .099, -.024),
             (-.336, .105, -.026), (-.348, .103, -.027), (-.342, .096, -.027)], 'flat_preach_horn')
    circles([(-.342, .096, -.027), (-.300, .084, -.023), (-.255, .067, -.018), (-.218, .048, -.015)], 'car_dark')
    ball(m, (0, -.220, -.015), (.047, .020, .047), 'car_dark', FULL, 16, 9)       # the driver
    ball(m, (0, -.238, -.015), (.027, .010, .027), 'brushed', FULL, 14, 8)        # and its pale cap
    for d, rad in ((-.058, .047), (-.155, .059)):                                 # moulded rings on the body
        circles([(d + .007, rad, -.004 if d > -.1 else -.010), (d - .007, rad, -.005 if d > -.1 else -.011)], 'car_dark')
    obox(m, (0, -.105, .048), (.040, 0, 0), (0, -.004, .018), (0, .085, 0), 'car_dark')   # controls on top
    ball(m, (-.012, -.085, .062), (.009, .009, .007), 'red_steel', FULL, 9, 6)
    rod(m, (.014, -.125, .058), (.014, -.125, .072), .010, 'dark', 10)
    rod(m, (-.058, -.120, -.008), (-.048, -.120, -.008), .018, 'dark', 12)        # the volume wheel
    # The grip, raked the way they are, with the trigger under his finger.
    obox(m, (0, -.140, -.122), (.040, 0, 0), (0, -.020, .165), (0, .062, .009), 'flat_preach_horn')
    obox(m, (0, -.172, -.075), (.014, 0, 0), (0, .010, .045), (0, .020, 0), 'dark')
    obox(m, (0, -.122, -.198), (.045, 0, 0), (0, 0, .016), (0, .070, 0), 'car_dark')
    cable(m, [(.012, -.120, -.195), (.045, -.105, -.265), (.040, -.085, -.340), (.005, -.080, -.375),
              (-.030, -.090, -.335), (-.038, -.105, -.260), (-.012, -.118, -.200)], .0045, 'car_dark')

def sneaker(m):
    # One worn running shoe, built round its ankle so the idea can put it on either foot and
    # lift its heel when he steps on the ball of it. The scanned shoes are white blobs, like
    # socks, so this is a little larger than they are in every direction and covers them: a
    # dark outsole, a pale midsole with a line in it, a grey mesh upper gone grubby at the toe,
    # a tongue, laces, and a padded collar round the ankle.
    sole = [(.108, .034), (.095, .058), (.055, .065), (0, .067), (-.060, .068), (-.120, .069),
            (-.170, .065), (-.202, .053), (-.220, .030), (-.228, .007)]
    def loop(h, inset=0.):
        pts = [(max(w - inset, .004), d, h) for d, w in sole] + [(-max(w - inset, .004), d, h) for d, w in sole[::-1]]
        return pts + pts[:1]
    grid(m, [loop(.001, .005), loop(.011)], 'dark')                         # the outsole
    m.capped(loop(.002, .005)[:-1], 'dark', FULL, False)
    grid(m, [loop(.011), loop(.021)], 'cream')                              # the midsole, its line, and the rest
    grid(m, [loop(.021, -.001), loop(.027, -.001)], 'navy')
    grid(m, [loop(.027), loop(.037, .003)], 'cream')
    def upper(sections, r, grow=0.):
        rows = []
        for d, w, top in sections:
            row = []
            for j in range(15):
                t = -1 + 2 * j / 14
                row.append((t * (w + grow), d, .034 + (top + grow - .034) * math.cos(t * math.pi / 2) ** .62))
            rows.append(row)
        grid(m, rows, 'soft_preach_shoe', r)
    body = [(.104, .042, .128), (.082, .060, .146), (.040, .064, .140), (0, .065, .116), (-.050, .065, .096),
            (-.100, .066, .083), (-.150, .063, .069), (-.190, .056, .058), (-.216, .038, .046), (-.226, .010, .040)]
    upper(body, (0, 0, .66, 1))
    upper(body[6:], (.68, 0, 1, 1), .0025)                                  # the toe cap
    upper(body[:3], (.68, 0, 1, 1), .0025)                                  # and the heel
    for s in (1, -1):                                                       # a stripe along each side
        pts = [(.040, .066), (0, .067), (-.060, .068), (-.120, .069), (-.165, .066)]
        grid(m, [[(s * (w + .002), d, .050 + .010 * math.sin(i)) for i, (d, w) in enumerate(pts)],
                 [(s * (w + .001), d, .072 + .008 * math.sin(i + 1)) for i, (d, w) in enumerate(pts)]], 'navy')
    # The tongue, sloping down from the collar, and the laces over it.
    grid(m, [[(x, d, h + .006 * (1 - (x / .030) ** 2)) for x in (-.030, -.015, 0, .015, .030)]
             for d, h in ((.018, .132), (-.020, .116), (-.060, .100), (-.100, .088), (-.132, .078))], 'soft_preach_shoe', (.68, 0, 1, 1))
    for i in range(5):
        d, h = -.018 - i * .026, .124 - i * .0095
        rod(m, (-.038, d, h - .010), (.038, d - .014, h - .013), .0065, 'cream', 6)
        rod(m, (.038, d, h - .010), (-.038, d - .014, h - .013), .0065, 'cream', 6)
        for s in (1, -1): ball(m, (s * .041, d - .004, h - .012), (.006, .006, .005), 'dark', FULL, 7, 5)
    cable(m, [(.046 * math.sin(a), .018 + .058 * math.cos(a), .142 + .006 * math.cos(a))
              for a in [2 * math.pi * i / 12 for i in range(13)]], .009, 'dark')   # the padded collar


def build(m):
    wagon(m); signs_and_duffel(m)
PIECES = {'preach_horn': bullhorn, 'preach_pack': backpack, 'preach_shoe': sneaker}

def lettered(d, words, cx, y, size, fill, r):
    f = font(size)
    widths = [d.textlength(c if c != ' ' else 'n', font=f) * (.94 if c != ' ' else .55) for c in words]
    x = cx - sum(widths) / 2
    for c, w in zip(words, widths):
        if c != ' ':
            tone = tuple(int(max(0, min(255, v * r.uniform(.85, 1.08)))) for v in fill)
            d.text((x, y + r.uniform(-1.6, 1.6)), c, font=f, fill=tone)
        x += w
def paint():
    out = {}; r = np.random.default_rng(19)
    # The yellow board. Two words as big as the board allows, printed, scuffed at the foot
    # where it stands on tiles, with tape over one corner.
    for name, ground, lines, edge in (
            ('flat_preach_sign', (242, 196, 24), (('JESUS', 38, 74, (22, 20, 18)), ('SAVES', 132, 74, (22, 20, 18))), (22, 20, 18)),
            ('flat_preach_news', (238, 235, 228), (('GOOD', 30, 58, (30, 38, 86)), ('NEWS', 102, 58, (30, 38, 86)),
                                                   ('FOR YOU', 182, 38, (150, 44, 40))), (30, 38, 86))):
        pic = Image.new('RGB', (256, 256), ground); d = ImageDraw.Draw(pic)
        for x in range(0, 256, 4): d.line((x, 0, x, 256), fill=tuple(int(v * .965) for v in ground), width=1)   # the flutes
        d.rectangle((7, 7, 249, 249), outline=edge, width=5)
        for words, y, size, fill in lines: lettered(d, words, 128, y, size, fill, r)
        for i in range(240):
            x, y = r.uniform(0, 256), 256 - abs(r.normal(0, 62))
            d.line((x, y, x + r.uniform(-22, 22), y + r.uniform(-3, 3)), fill=(150, 142, 128) if i % 3 else (96, 92, 86), width=int(r.uniform(1, 3)))
        for i in range(90):
            x, y = r.uniform(0, 256), r.uniform(0, 256)
            d.line((x, y, x + r.uniform(-16, 16), y + r.uniform(-3, 3)), fill=tuple(int(v * .88) for v in ground), width=1)
        d.rectangle((206, 2, 250, 22), fill=(214, 204, 178))
        a = np.asarray(pic).astype('f4') * (.93 + .11 * noise(256, 256, [(40, 1), (5, .4)], 5))[..., None]
        out[name] = a / 255
    # Black bag cloth, faded where it rubs, with the weave and a seam or two in it.
    pic = Image.new('RGB', (512, 512), (35, 37, 42)); d = ImageDraw.Draw(pic)
    for y in range(0, 512, 3): d.line((0, y, 512, y), fill=(43, 45, 51) if y % 6 else (28, 30, 34), width=1)
    for x in range(0, 512, 3): d.line((x, 0, x, 512), fill=(40, 42, 48), width=1)
    for i in range(260):
        x, y = r.uniform(0, 512), r.uniform(0, 512)
        d.ellipse((x, y, x + r.uniform(8, 60), y + r.uniform(4, 18)), fill=(50, 52, 58) if i % 3 else (27, 29, 33))
    for x in (64, 192, 320, 448):
        d.line((x, 0, x, 512), fill=(22, 23, 27), width=4)
        for y in range(6, 512, 11): d.line((x - 6, y, x - 6, y + 6), fill=(112, 114, 122), width=2); d.line((x + 6, y, x + 6, y + 6), fill=(112, 114, 122), width=2)
    for i in range(160):
        x, y = r.uniform(0, 512), 512 - abs(r.normal(0, 90))
        d.line((x, y, x + r.uniform(-26, 26), y + r.uniform(-4, 4)), fill=(92, 92, 98), width=1)
    a = np.asarray(pic).astype('f4') * (.86 + .22 * noise(512, 512, [(46, 1), (5, .45)], 11))[..., None]
    out['soft_preach_gear'] = a / 255
    # Moulded black plastic, knocked about in a wagon.
    pic = Image.new('RGB', (256, 256), (30, 30, 34)); d = ImageDraw.Draw(pic)
    for i in range(2400):
        x, y = r.uniform(0, 256), r.uniform(0, 256); d.ellipse((x, y, x + 2, y + 2), fill=(44, 44, 50) if i % 3 else (21, 21, 25))
    for i in range(150):
        x, y = r.uniform(0, 256), r.uniform(0, 256)
        d.line((x, y, x + r.uniform(-30, 30), y + r.uniform(-5, 5)), fill=(96, 96, 104) if i % 5 else (58, 58, 64), width=1)
    a = np.asarray(pic).astype('f4') * (.88 + .18 * noise(256, 256, [(34, 1), (4, .5)], 7))[..., None]
    out['flat_preach_horn'] = a / 255

    # Grey shoe mesh, grubby, with the darker cloth of the toe and heel beside it.
    pic = Image.new('RGB', (256, 256), (108, 111, 118)); d = ImageDraw.Draw(pic)
    d.rectangle((170, 0, 256, 256), fill=(70, 73, 80))
    for y in range(0, 256, 4):
        for x in range((y // 4 % 2) * 4, 256, 8): d.ellipse((x, y, x + 3, y + 2), fill=(84, 87, 94) if x < 170 else (56, 59, 66))
    for i in range(220):
        x, y = r.uniform(0, 256), r.uniform(0, 256)
        d.ellipse((x, y, x + r.uniform(4, 26), y + r.uniform(2, 8)), fill=(94, 93, 88) if i % 3 else (132, 135, 140))
    for i in range(120):
        x, y = r.uniform(0, 256), 256 - abs(r.normal(0, 54))
        d.line((x, y, x + r.uniform(-18, 18), y + r.uniform(-3, 3)), fill=(104, 102, 96), width=1)
    a = np.asarray(pic).astype('f4') * (.88 + .18 * noise(256, 256, [(30, 1), (4, .5)], 13))[..., None]
    out['soft_preach_shoe'] = a / 255
    return out

def hear():
    # A voice through a bullhorn in a tiled hall. Nobody preaches in equal lines: a short call,
    # a longer run, a breath you can hear because the cup is at his lips, another short call.
    # The phrases are on the same eighteen seconds as the pacing in the idea, so the hand comes
    # up on the phrase it belongs to and he is quiet while he turns. The words are ours and they
    # are made of formants rather than speech, through the narrow band a bullhorn has, and the
    # tile takes the consonants before any actual word could reach you. Nothing here is a
    # recording, and nobody in particular is being imitated.
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(43); r = np.random.default_rng(43)
    total = 18.0; n = secs(total); voice = np.zeros((n, 2))
    def add(at, x, into=voice):
        x = np.asarray(x, 'f8'); x = x[:, None] * np.array([1., 1.]) if x.ndim == 1 else x
        i = int(at * SR) % n
        while len(x): j = min(len(x), n - i); into[i:i + j] += x[:j]; x, i = x[j:], 0
    VOWELS = [(730, 1090, 2440), (570, 840, 2410), (530, 1840, 2480), (440, 1020, 2240), (300, 870, 2240), (660, 1720, 2410)]
    def syllable(dur, f0, vel, vowel, fall=0.):
        t = t_of(secs(dur + .06))
        f = f0 * (1 + .06 * np.sin(np.pi * np.clip(t / dur, 0, 1)) - fall * np.clip((t - dur * .45) / max(dur * .55, .01), 0, 1)
                  + .007 * np.sin(2 * np.pi * 5.1 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR; F = VOWELS[vowel % len(VOWELS)]; x = np.zeros(len(t))
        for k in range(1, 34):
            fk = f0 * k
            if fk > 7500: break
            amp = 1 / k ** 1.2 * (0.20 + sum(g * np.exp(-.5 * (np.log2(fk / fc) / .32) ** 2) for fc, g in zip(F, (1.5, .95, .4))))
            x += amp * np.sin(k * ph + .4 * k)
        env = np.clip(t / .014, 0, 1) ** .7 * np.clip((dur + .035 - t) / .07, 0, 1) ** 1.1
        return x / max(np.abs(x).max(), 1e-9) * env * vel
    # When a phrase starts, how long it runs, how hard it lands and how high he is by then.
    # The long hard one at 8.25 is the hand over his head, out in the hall.
    phrases = [(1.72, .95, .88, 1.02), (3.02, .52, .96, 1.08), (3.86, 1.28, .84, .98), (5.48, .68, .92, 1.04),
               (6.28, 1.02, .90, 1.03), (7.62, .48, 1.0, 1.10), (8.25, 1.48, 1.0, 1.13), (10.08, .78, .88, 1.04),
               (10.98, .98, .86, 1.0), (12.32, .52, .94, 1.06), (13.06, 1.18, .82, .97), (14.58, .92, .88, 1.02),
               (15.98, .48, .96, 1.08), (16.88, 1.34, .94, 1.07)]
    vowel = 0
    for at, length, hard, lift in phrases:
        t = 0.
        while t < length - .30:      # the run of it, in words with room between them
            for _ in range(int(r.integers(1, 4))):
                if t >= length - .30: break
                dur = float(r.uniform(.095, .160)); stress = 1.0 if r.random() < .42 else .66
                f0 = (132 * lift - 11 * t / max(length, .1) + r.uniform(-6, 8)) * (1.08 if stress > .9 else 1.0)
                add(at + t, syllable(dur, f0, .80 * stress * hard, vowel)); vowel += int(r.integers(1, 4))
                if r.random() < .6:   # a consonant, which the bullhorn will mostly take
                    tt = t_of(secs(.050))
                    add(at + t - .010, band(r.normal(0, 1, (len(tt), 1)), 2600, 7200)[:, 0] * np.exp(-tt * 95) * .20 * stress)
                t += dur + float(r.uniform(.014, .038))
            t += float(r.uniform(.055, .135))
        # The end of the phrase, slower and higher, and then he lets the hall have it.
        for i, (when, dur, up, fall) in enumerate(((length - .27, .15, 1.06, 0.), (length - .10, .26, 1.13, .17))):
            add(at + when, syllable(dur, 134 * lift * up, (.88 + .14 * i) * hard, vowel + i * 2, fall))
            tt = t_of(secs(.05)); add(at + when - .01, band(r.normal(0, 1, (len(tt), 1)), 2400, 6800)[:, 0] * np.exp(-tt * 95) * .17)
        vowel += 3
    for at in (3.66, 8.04, 12.86, 16.68):   # breaths, close to the cup, before the long ones
        tt = t_of(secs(.20))
        add(at, band(r.normal(0, 1, (len(tt), 1)), 1000, 4800)[:, 0] * np.sin(np.pi * tt / .20) ** 2 * .15)
    tt = t_of(secs(.030))                   # the trigger, once, as he steps out
    add(8.20, band(r.normal(0, 1, (len(tt), 1)), 1800, 6500)[:, 0] * np.exp(-tt * 260) * .35)
    x = np.tanh(level(voice, .36) * 2.6) / 2.6                 # a bullhorn working hard
    x = shape(x, low=3400, high=360, order=2)                   # the band it has, and no other
    x = x + band(x, 850, 1900) * .38                            # and the honk in the middle of it
    x = x + band(r.normal(0, 1, (n, 2)), 3000, 8000) * .003
    def loop_file(y, how):
        out = y[:n].copy()
        if len(y) > n: out[:len(y) - n] += y[n:]
        out = level(out, how); out *= min(1, .48 / max(np.abs(out).max(), 1e-9))
        k = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
        out[:k] *= w; out[-k:] *= w[::-1]; return out
    return {'preacher_close.ogg': loop_file(room(x, wet=.42, seconds=2.8), .175),
            'preacher_far.ogg': loop_file(shape(room(x, wet=1.0, seconds=4.4), low=2000), .175)}
