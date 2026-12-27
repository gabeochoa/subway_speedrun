# The hander by the 16th St stairs and everything he brought with him. He is one of the scanned
# bodies in his own pose (tools/playing/free_papers.py: waiting, with his right hand on the stack over
# his left forearm, and reaching one copy out), so what he wears here is only what the job gives
# him: a red canvas apron over his own jacket, with the paper's name on the bib, and a knit cap.
# The papers have to look like papers, because you get within a metre of them. The stack over his
# forearm sags where his arm is not under it and shows page edges all round, the copy in his hand
# hangs from his fingers with a curl in it and its own back page, and a fresh bundle sits on the
# tiles by his feet in a torn wrapper, tied with string, with a few copies loose beside it.
# src/more/free_papers.h moves the copy, the apron and the cap by the same amount he reaches.
import math
try:
    # The shade bake samples every face on its own, so plain cloth and plain paper come out as a
    # checker of faces that disagree at the seams. Averaging the shade at each shared point makes
    # it continuous, the same way the normals are.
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
FRONT, BACK, EDGES = 'soft_transfer_front', 'soft_transfer_back', 'soft_transfer_edges'
def P(x, y, z): return (x, -z, y)   # a place on a body (x to his left, y up, z in front) as this mesh wants it

def grid(m, rows, mat, r=FULL, both=True, flip=False):
    # Rows of points top to bottom, each the same length. The picture runs across and down them
    # once, so a garment wears one continuous map, and the normals are averaged at every point
    # (and across the seam where a shell meets itself) because cloth has no facets in it.
    R0 = [[V3(q) for q in row] for row in rows]
    # through the rings on a curve rather than in straight pieces, so hems pool and shoulders roll
    R = []
    for i in range(len(R0) - 1):
        for k in range(3):
            t = k / 3; R.append([.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                                 for a, b, c, d in zip(R0[max(i - 1, 0)], R0[i], R0[i + 1], R0[min(i + 2, len(R0) - 1)])])
    R.append(R0[-1]); h, w = len(R), len(R[0]); N = []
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
            q = [N[i][j], N[i][j + 1], N[i + 1][j + 1], N[i + 1][j]]
            u = lambda k, t: (r[0] + (r[2] - r[0]) * k / (w - 1), r[1] + (r[3] - r[1]) * t / (h - 1))
            uv = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]
            if flip: a, uv, q = a[::-1], uv[::-1], [-v for v in q[::-1]]
            m.poly(a, mat, uv, [tuple(v) for v in q])
            if both: m.poly(a[::-1], mat, uv[::-1], [tuple(-v) for v in q[::-1]])

def sheet(m, rows, front=FRONT, back=BACK, r=FULL):
    # One piece of paper, rows top to bottom as you read the front of it. The front looks toward
    # -d and reads the right way round from there; the back gets its own page, unmirrored, because
    # you see it the moment you walk past him. Normals are averaged so a curl stays a curl.
    R = [[V3(q) for q in row] for row in rows]; h, w = len(R), len(R[0]); N = []
    for i in range(h):
        row = []
        for j in range(w):
            du = R[i][min(j + 1, w - 1)] - R[i][max(j - 1, 0)]; dv = R[min(i + 1, h - 1)][j] - R[max(i - 1, 0)][j]
            q = np.cross(dv, du); row.append(q / max(np.linalg.norm(q), 1e-9))
        N.append(row)
    for i in range(h - 1):
        for j in range(w - 1):
            a = [tuple(R[i][j]), tuple(R[i][j + 1]), tuple(R[i + 1][j + 1]), tuple(R[i + 1][j])]
            q = [N[i][j], N[i][j + 1], N[i + 1][j + 1], N[i + 1][j]]
            u = lambda k, t: (r[0] + (r[2] - r[0]) * k / (w - 1), r[1] + (r[3] - r[1]) * t / (h - 1))
            uv = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]
            m.poly(a[::-1], front, uv[::-1], [tuple(v) for v in q[::-1]])
            uv = [(1 - x, y) for x, y in uv]
            m.poly(a, back, uv, [tuple(-v) for v in q])

def shell(m, levels, mat, r=FULL, n=36, fold=0.):
    # Clothing round a body. A level is (height, half width, how far the front is, middle, how far
    # round it goes), with the angle 0 in front of him, so a bib can be narrow at the chest and
    # the skirt of the same apron can come round his sides without a seam anywhere.
    rows = []
    for h, rx, rz, cz, amax in levels:
        row = []
        for j in range(n + 1):
            a = -amax + 2 * amax * j / n
            w = 1 + fold * math.sin(a * 7 + h * 3.0) * math.sin(math.pi * min(1, abs(a) / max(amax, 1e-6)))
            row.append((rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), h))
        rows.append(row)
    grid(m, rows, mat, r, both=False, flip=True)
    return rows

def strap(m, pts, wide, mat, across=(1, 0, 0)):
    a = V3(across); a = a / np.linalg.norm(a)
    grid(m, [[tuple(V3(p) + a * wide * (j / 4 - .5)) for j in range(5)] for p in pts], mat)

def stack(m, cx, cz, top, wide=.385, deep=.285, thick=.078, turn=0., droop=.030, sag=.012, tip=0., copies=1.0, top_page=True, seed=3):
    # A stack of tabloids, long side across x. It is not a box: the top bends down away from
    # whatever is holding it up, the copies under the top one are each a hair out of line, and
    # the sides are page edges with the darker line of a cover every few millimetres. The front
    # page on top has its masthead at his left end, the way a cradled stack does.
    c, s = math.cos(turn), math.sin(turn); nx, nz = 12, 8; rnd = np.random.default_rng(seed)
    wob = {(i, j): float(rnd.uniform(-.0016, .0016)) for i in range(nx + 1) for j in range(nz + 1)}
    def at(i, j, down=0.):
        u, v = i / nx, j / nz                       # u across, v from the back edge to the front
        x, z = (u - .5) * wide, (v - .5) * deep
        y = top - droop * max(0., (v - .42) / .58) ** 2 - sag * (2 * u - 1) ** 2 * (.35 + .65 * v) + tip * (u - .5)
        y += .004 * math.sin(u * 9 + seed) * v - down + (wob[(i, j)] if down else 0)
        if down: y += droop * .35 * max(0., (v - .42) / .58) ** 2    # the underside is flatter than the top
        return P(cx + x * c - z * s, y, cz + x * s + z * c)
    if top_page:   # the page runs along the stack, so its top is at one end of it
        sheet(m, [[at(i, j) for j in range(nz, -1, -1)] for i in range(nx, -1, -1)], FRONT, FRONT)
    for j in range(nz):   # the underside, which is the back page of the last copy
        for i in range(nx):
            q = [at(i, j, thick), at(i + 1, j, thick), at(i + 1, j + 1, thick), at(i, j + 1, thick)]
            m.poly(q, BACK, [(i / nx, j / nz), ((i + 1) / nx, j / nz), ((i + 1) / nx, (j + 1) / nz), (i / nx, (j + 1) / nz)])
    rim = [(i, nz) for i in range(nx + 1)] + [(nx, j) for j in range(nz - 1, -1, -1)] + [(i, 0) for i in range(nx - 1, -1, -1)] + [(0, j) for j in range(1, nz)]
    far = 0.
    for a, b in zip(rim, rim[1:] + rim[:1]):
        step = float(np.linalg.norm(V3(at(*b)) - V3(at(*a)))); u0, u1 = far * copies, (far + step) * copies; far += step
        for k in range(3):   # in bands, so the edge of a stack is never one flat wall of paper
            f0, f1 = k / 3, (k + 1) / 3; out = .0055 * math.sin(k * 2.7 + a[0] * 1.3 + a[1]) + (0.004 if k == 1 else 0)
            q = []
            for ij, f in ((a, f0), (b, f0), (b, f1), (a, f1)):
                p = V3(at(*ij, thick * f)); away = V3((p[0] - cx, p[1] + cz, 0)); away = away / max(np.linalg.norm(away), 1e-6)
                q.append(tuple(p + away * out * math.sin(math.pi * f)))
            m.poly(q[::-1], EDGES, [(u0, f0), (u1, f0), (u1, f1), (u0, f1)][::-1])
    for down, out, across in ((.24, .014, .008), (.58, -.010, -.012), (.86, .009, .014)):
        # copies that are not quite in line with the rest, which is every real stack
        rows = []
        for j in range(nz // 2 + 1):
            jj = nz // 2 + j; row = []
            for i in range(nx + 1):
                p = V3(at(i, min(jj, nz), thick * down)); row.append(tuple(p + V3((across, -out * (j / max(nz // 2, 1)), .001))))
            rows.append(row)
        grid(m, rows, FRONT if down < .4 else BACK, (0, .55, 1, 1))
    return at

def copy_in_hand(m):
    # The copy he is offering, built round the place his fingers have it, which is the origin:
    # the top edge sags away from his hand, the sheet bellies a little and then kicks toward you
    # at the bottom, and the pages behind the front one show at the lower edge. It hangs, so it
    # stays the same shape whether his hand is on the stack or out toward you.
    def one(back=0., short=0., sway=0., front=FRONT, page=BACK):
        rows = []
        for i in range(15):
            v = i / 14; row = []
            for j in range(13):
                u = j / 12; x = -.155 + .285 * u + sway * v * v
                y = -.020 * ((x + .012) / .145) ** 2 * (1 - v) - (.385 - short) * v + .010 * max(0., v - .82) / .18 * (u ** 3)
                z = -back + .052 * v ** 2.2 - .014 * math.sin(math.pi * v) + .030 * (2 * u - 1) ** 2 * (.25 + .75 * v)
                z -= .010 * math.exp(-((x + .012) / .035) ** 2) * (1 - v * .5)      # the fold down the middle
                z += .006 * math.sin(u * 11 + v * 4) * v
                row.append(P(x, y, z))
            rows.append(row)
        sheet(m, rows, front, page)
    one()
    one(.0055, .012, -.008, BACK, BACK)     # the rest of the copy, a few pages behind the front one
    one(.011, .026, .006, BACK, BACK)
    return []

def apron(m):
    # A red canvas bib apron over his denim jacket, tied at the waist with the ends hanging behind
    # him. It follows his chest and then hangs clear of his legs, and the pocket across the front
    # is where his money and his phone are. One map, top of the bib to the hem.
    levels = [(1.428, .162, .148, .004, .62), (1.375, .185, .164, .006, .82), (1.305, .198, .172, .008, .96),
              (1.235, .205, .178, .009, 1.08), (1.165, .210, .182, .010, 1.18), (1.095, .212, .184, .010, 1.28),
              (1.025, .214, .184, .008, 1.36), (.955, .218, .182, .004, 1.42), (.885, .222, .180, .000, 1.46),
              (.815, .227, .178, -.004, 1.49), (.745, .232, .178, -.008, 1.51), (.675, .236, .178, -.010, 1.52)]
    rows = shell(m, levels, 'soft_transfer_apron', fold=.034)
    # the underside of the hem, so it has a thickness where it hangs away from his legs
    grid(m, [rows[-1], [(x * .985, d * .94, h + .035) for x, d, h in rows[-1]]], 'soft_transfer_apron', (0, .965, 1, 1), both=False)
    for sign in (1, -1):
        # the neck strap, from the corner of the bib up round his neck
        x = sign * .096
        strap(m, [P(x, 1.438, .128), P(sign * .088, 1.520, .118), P(sign * .074, 1.580, .055), P(sign * .052, 1.598, -.030)], .034, 'soft_transfer_strap')
        # the waist tie, round his side to a knot behind him, with the ends hanging
        strap(m, [P(sign * .198, 1.015, .055), P(sign * .200, 1.005, -.040), P(sign * .155, .998, -.128), P(sign * .060, .995, -.162), P(sign * .018, .992, -.168)],
              .030, 'soft_transfer_strap', across=(0, 0, 1))
        strap(m, [P(sign * .018, .990, -.170), P(sign * .045, .905, -.180), P(sign * .038, .815, -.172)], .027, 'soft_transfer_strap')
    ball(m, P(0, .995, -.170), (.035, .022, .028), 'soft_transfer_strap', FULL, 10, 7, wobble=.12, seed=4)   # the knot
    return []

def cap(m):
    # A dark knit cap with the brim turned up, which is what you wear to stand by a stair in December.
    shell(m, [(1.828, .052, .070, .012, math.pi), (1.785, .092, .104, .012, math.pi), (1.725, .108, .118, .014, math.pi),
              (1.680, .112, .122, .016, math.pi), (1.648, .116, .126, .018, math.pi)], 'soft_transfer_knit', (0, 0, 1, .68), n=28, fold=.012)
    shell(m, [(1.672, .121, .131, .018, math.pi), (1.622, .119, .129, .018, math.pi)], 'soft_transfer_knit', (0, .68, 1, 1), n=28, fold=.008)
    return []

def bundle(m):
    # A fresh bundle on the tiles on his left, where his feet can find it, with the wrapper torn
    # open across the top and the string still on it. Two copies have got loose beside it and one
    # is face down a little way off, which is what a morning of handing them out leaves behind.
    at = stack(m, .44, .04, .168, thick=.162, turn=-.22, droop=.004, sag=.004, tip=.010, seed=8)
    c, s = math.cos(-.22), math.sin(-.22)
    def q(x, z, y): return P(.44 + x * c - z * s, y, .04 + x * s + z * c)
    # the torn wrapper: it covers the far end and the sides, and it is ripped back off the top
    rows = []
    for i in range(9):
        v = i / 8; x = -.205 + .30 * v; row = []
        for j in range(9):
            u = j / 8; z = -.152 + .304 * u
            torn = .045 * math.sin(u * 13 + 2) * max(0., v - .7) / .3
            row.append(q(x - torn, z, .173 + .006 * math.sin(u * 9 + v * 5) + .012 * max(0., v - .78) / .22 * math.sin(u * math.pi)))
        rows.append(row)
    grid(m, rows, 'soft_transfer_wrap', (0, 0, 1, .62))
    for z, flip in ((.154, 0), (-.154, 1)):
        rows = [[q(-.205 + .30 * i / 8, z, y) for i in range(9)] for y in (.172, .095, .012)]
        grid(m, rows, 'soft_transfer_wrap', (0, .62, 1, 1), both=False, flip=bool(flip))
    rows = [[q(-.207, -.152 + .304 * i / 8, y) for i in range(9)] for y in (.172, .095, .012)]
    grid(m, rows, 'soft_transfer_wrap', (0, .62, .7, 1), both=False, flip=True)
    for x, z, along in ((.085, 0, 1), (0, .02, 0)):      # string, both ways round, knotted on top
        pts = [q(x, -.158, .010), q(x, -.160, .168), q(x, -.10, .182), q(x, .10, .182), q(x, .160, .168), q(x, .158, .010)] if along else \
              [q(-.200, z, .010), q(-.202, z, .168), q(-.12, z, .184), q(.12, z, .180), q(.198, z, .166), q(.196, z, .010)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .0035, 'soft_transfer_string', 6)
    ball(m, q(.085, .02, .186), (.018, .018, .010), 'soft_transfer_string', FULL, 8, 6, wobble=.2, seed=7)
    for a, b in ((q(.085, .02, .186), q(.150, .085, .178)), (q(.085, .02, .186), q(.030, .105, .176))): rod(m, a, b, .0032, 'soft_transfer_string', 5)
    def loose(cx, cz, turn, face=FRONT, page=BACK, lift=.006, curl=.030):
        c, s = math.cos(turn), math.sin(turn); rows = []
        for i in range(11):
            v = i / 10; row = []
            for j in range(9):
                u = j / 8; x, z = (u - .5) * .285, (.5 - v) * .385
                y = lift + curl * (max(0., v - .74) / .26) ** 2 * (.4 + .6 * u) + .012 * (2 * u - 1) ** 4 + .005 * math.sin(u * 8 + v * 6)
                row.append(P(cx + x * c - z * s, y, cz + x * s + z * c))
            rows.append(row)
        sheet(m, rows, face, page)
    loose(.24, .42, .42)
    loose(.30, .38, .18, lift=.013, curl=.018)
    loose(-.30, .10, -1.05, BACK, FRONT, lift=.005, curl=.022)
    # his coffee, going cold on the bundle
    x, d = q(-.13, -.085, .18)[0], q(-.13, -.085, .18)[1]
    tube(m, (x, d, .178), 'h', .034, .115, 'soft_transfer_cup', 16, rr=FULL, r2=.044)
    tube(m, (x, d, .282), 'h', .045, .014, 'cream', 16, r2=.042); disc(m, (x, d, .298), .040, 'cream', FULL, 16)
    return at

def build(m):
    # The stack rests over his left forearm and against the apron, front edge drooping where
    # nothing holds it, and the next copy is already half pulled out of it.
    stack(m, .015, .325, 1.138, thick=.096, turn=.10, droop=.023, sag=.010, tip=-.008, seed=5)
    bundle(m)
PIECES = {'free_papers_copy': copy_in_hand, 'free_papers_apron': apron, 'free_papers_cap': cap}

RED, DARK_RED, INK, PAPER = (178, 32, 36), (128, 22, 26), (26, 26, 30), (238, 235, 227)

def paint():
    out = {}
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    serif = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', int(s))
    def grain(pic, seed=8, how=.10):
        a = np.asarray(pic).astype('f4'); h, w = a.shape[:2]
        a *= (1 - how / 2 + how * noise(h, w, [(140, 1), (9, .6), (2, .4)], seed))[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
    def columns(d, x, y, w, n, rows, gap=12, tone=(148, 146, 140)):
        for c in range(n):
            cx = x + c * ((w - gap * (n - 1)) / n + gap); cw = (w - gap * (n - 1)) / n
            for i in range(rows):
                end = cw - ((i * 41 + c * 17) % 19 if i % 6 == 5 else 0)
                d.line((cx, y + i * 7, cx + end, y + i * 7), fill=tone, width=3)
    # The Transfer, our own free paper. It is drawn the shape of a tabloid and then squeezed into
    # a square picture, which the sheet stretches back out, so the type is type and not a squint.
    pic = Image.new('RGB', (400, 540), PAPER); d = ImageDraw.Draw(pic); r = np.random.default_rng(12)
    d.rectangle((0, 0, 400, 66), fill=RED)
    d.text((16, 34), 'THE TRANSFER', font=cond(50), fill=(250, 248, 242), anchor='lm')
    d.rectangle((330, 12, 390, 54), fill=(246, 196, 44)); d.text((360, 34), 'FREE', font=cond(34), fill=INK, anchor='mm')
    d.text((16, 76), 'NEW YORK', font=font(13), fill=(96, 94, 92))
    d.text((384, 76), 'MORNING EDITION', font=font(13), fill=(96, 94, 92), anchor='ra')
    d.line((16, 96, 384, 96), fill=INK, width=2)
    d.text((16, 104), 'THE COMMUTE', font=font(15), fill=RED)
    d.text((14, 122), 'SNOW MOVES IN', font=cond(58), fill=INK)
    d.text((14, 176), 'AFTER MIDNIGHT', font=cond(58), fill=INK)
    d.text((16, 240), 'Six inches by the morning rush, and the trains are\nthe only sure way in. What to know before you leave.',
           font=font(15, False), fill=(72, 72, 76), spacing=4)
    # the photograph: a station stair in the snow, before it is light
    x0, y0, x1, y1 = 16, 282, 264, 430
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0); d.line((x0, y, x1, y), fill=(int(58 + 70 * t), int(72 + 72 * t), int(96 + 70 * t)))
    for i in range(15):
        bx = x0 + i * 17 + int(r.uniform(-3, 3)); bh = 58 + (i * 47) % 74; tone = 34 + (i * 13) % 26
        d.rectangle((bx, y1 - 44 - bh, bx + 15, y1 - 38), fill=(tone, tone + 8, tone + 20))
        for wy in range(y1 - 40 - bh, y1 - 46, 9):
            for wx in range(bx + 3, bx + 13, 6):
                if r.random() < .55: d.rectangle((wx, wy, wx + 3, wy + 4), fill=(246, 204, 120) if r.random() < .7 else (190, 205, 220))
    d.polygon([(x0, y1), (x0, y1 - 42), (x1, y1 - 30), (x1, y1)], fill=(206, 212, 220))     # snow on the street
    d.polygon([(x0, y1), (x0 + 66, y1 - 36), (x0 + 118, y1 - 34), (x0 + 60, y1)], fill=(92, 100, 112))
    for i in range(7):   # the stair rail, and the steps going down out of the snow
        t = i / 6; d.line((x0 + 128 + 96 * t, y1 - 8 - 30 * t, x0 + 128 + 96 * t, y1 - 44 - 24 * t), fill=(26, 62, 46), width=4)
    d.line((x0 + 122, y1 - 46, x0 + 230, y1 - 72), fill=(32, 78, 56), width=6)
    d.polygon([(x0 + 128, y1 - 4), (x0 + 226, y1 - 34), (x0 + 246, y1 - 30), (x0 + 170, y1 - 2)], fill=(40, 44, 52))
    for i in range(6): d.line((x0 + 136 + i * 16, y1 - 6 - i * 5, x0 + 176 + i * 13, y1 - 4 - i * 5), fill=(120, 128, 140), width=3)
    d.rectangle((x0 + 196, y0 + 34, x0 + 262, y0 + 66), fill=(20, 20, 24))
    d.ellipse((x0 + 204, y0 + 39, x0 + 226, y0 + 61), fill=(240, 196, 44)); d.text((x0 + 232, y0 + 50), '14 ST', font=font(15), fill=(240, 240, 238), anchor='lm')
    for i in range(5):   # people coming up, heads down
        px, py, ph = x0 + 40 + i * 34, y1 - 16 - (i % 3) * 7, 30 + (i * 7) % 10
        d.ellipse((px - 4, py - ph, px + 4, py - ph + 8), fill=(38, 36, 40))
        d.polygon([(px - 7, py), (px - 5, py - ph + 8), (px + 6, py - ph + 8), (px + 8, py)], fill=[(52, 46, 58), (96, 40, 38), (38, 54, 74), (60, 62, 66), (120, 92, 54)][i])
    for _ in range(700):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = r.uniform(.6, 2.6)
        d.ellipse((x, y, x + s, y + s), fill=(244, 246, 250))
    d.rectangle((x0, y0, x1, y1), outline=(120, 118, 112), width=2)
    d.text((16, 436), 'The stairs at Union Sq, before the first squall.', font=font(11, False), fill=(110, 108, 104))
    d.text((278, 282), 'Crews out\nall night', font=serif(21), fill=INK, spacing=3); columns(d, 278, 336, 106, 1, 13)
    d.line((16, 462, 384, 462), fill=RED, width=3)
    for x, head in ((16, 'TRAINS'), (140, 'WEATHER'), (264, 'THE CITY')):
        d.text((x, 470), head, font=font(14), fill=RED); columns(d, x, 492, 112, 1, 6)
    for i in range(26): d.rectangle((330 + i * 2, 516, 331 + i * 2, 534), fill=INK if i % 3 else PAPER)
    d.rectangle((0, 0, 7, 540), fill=(214, 210, 200))     # the fold
    out[FRONT] = grain(pic).resize((512, 512), Image.LANCZOS)
    # the back page: the weather, the crossword nobody finishes, and a small ad of our own
    pic = Image.new('RGB', (400, 540), PAPER); d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, 400, 44), fill=INK); d.text((16, 23), 'THE TRANSFER', font=cond(32), fill=(246, 244, 238), anchor='lm')
    d.text((384, 23), 'BACK PAGE', font=font(14), fill=(246, 196, 44), anchor='ra')
    d.text((14, 56), 'COLD, THEN SNOW', font=cond(46), fill=INK)
    d.rectangle((16, 112, 238, 250), fill=(168, 188, 204))
    for i in range(9): d.ellipse((10 + i * 26, 128 + (i * 31) % 70, 86 + i * 26, 178 + (i * 31) % 70), fill=(226, 233, 240))
    d.polygon([(70, 250), (104, 160), (132, 132), (150, 190), (132, 250)], fill=(112, 140, 116))
    d.ellipse((112, 196, 130, 214), fill=RED); d.text((136, 205), '31', font=font(22), fill=INK, anchor='lm')
    for _ in range(260):
        x, y = r.uniform(16, 238), r.uniform(112, 250); d.ellipse((x, y, x + 3, y + 3), fill=(250, 251, 252))
    d.rectangle((16, 112, 238, 250), outline=(120, 118, 112), width=2)
    for i, (day, lo) in enumerate((('TONIGHT', '31'), ('TOMORROW', '28'), ('FRIDAY', '36'))):
        y = 116 + i * 46; d.text((252, y), day, font=font(13), fill=RED); d.text((252, y + 16), lo, font=cond(34), fill=INK); columns(d, 300, y + 18, 84, 1, 3)
    d.line((16, 266, 384, 266), fill=INK, width=2)
    d.text((228, 276), 'THE CROSSWORD', font=font(14), fill=RED)
    for i in range(13):
        for j in range(13):
            x, y = 228 + i * 12, 298 + j * 12
            d.rectangle((x, y, x + 12, y + 12), fill=INK if (i * 7 + j * 11) % 5 == 0 else (250, 248, 242), outline=(150, 148, 142))
    d.text((16, 276), 'Getting home', font=serif(22), fill=INK); columns(d, 16, 306, 196, 2, 20)
    d.rectangle((16, 466, 384, 528), fill=(34, 74, 84))
    d.text((32, 497), 'SOUP', font=cond(48), fill=(246, 240, 222), anchor='lm')
    d.text((130, 486), 'Hot all night, two stops from here.', font=font(15, False), fill=(220, 232, 234))
    d.text((130, 508), 'Open late. Cash and cards.', font=font(13, False), fill=(170, 196, 202))
    d.ellipse((322, 476, 372, 520), fill=(232, 178, 92)); d.ellipse((330, 482, 364, 512), fill=(196, 116, 54))
    out[BACK] = grain(pic, 9).resize((512, 512), Image.LANCZOS)
    # page edges: covers darker than the pages between them, and never quite straight
    pic = Image.new('RGB', (256, 256), (178, 172, 158)); d = ImageDraw.Draw(pic)
    for y in range(256):
        tone = 138 + int(52 * r.random())
        if y % 7 < 2: tone = 92 + int(30 * r.random())
        if y % 49 < 3: tone = 74
        d.line((0, y, 256, y + int(r.uniform(-1, 1))), fill=(tone, tone - 3, tone - 12), width=1)
    for _ in range(90):
        x, y = r.uniform(0, 256), r.uniform(0, 256); d.line((x, y, x + r.uniform(8, 50), y), fill=(176, 60, 56) if r.random() < .3 else (130, 128, 122), width=1)
    out[EDGES] = grain(pic, 4, .16)
    # the apron, one map from the bib to the hem: printed name, a pocket across the front, and the
    # grime a canvas apron picks up where hands and bundles go against it
    pic = Image.new('RGB', (512, 512), (132, 34, 37)); d = ImageDraw.Draw(pic)
    for x in range(0, 512, 3): d.line((x, 0, x, 512), fill=(170, 30, 34), width=1)
    for y in range(0, 512, 3): d.line((0, y, 512, y), fill=(186, 38, 42), width=1)
    d.rectangle((0, 0, 512, 10), fill=DARK_RED); d.rectangle((0, 500, 512, 512), fill=DARK_RED)
    for x in (8, 504): d.line((x, 0, x, 512), fill=(232, 190, 170), width=2)
    d.text((256, 62), 'THE', font=cond(26), fill=(248, 240, 228), anchor='mm')
    d.text((256, 98), 'TRANSFER', font=cond(52), fill=(248, 240, 228), anchor='mm')
    d.rectangle((206, 130, 306, 160), fill=(248, 240, 228)); d.text((256, 146), 'FREE', font=cond(28), fill=RED, anchor='mm')
    d.line((0, 288, 512, 288), fill=DARK_RED, width=10)                     # the waistband
    d.line((0, 280, 512, 280), fill=(232, 190, 170), width=2); d.line((0, 298, 512, 298), fill=(232, 190, 170), width=2)
    d.rectangle((112, 356, 400, 468), fill=(146, 33, 36))                  # the pocket
    d.rectangle((112, 356, 400, 468), outline=(104, 22, 26), width=6)
    d.rectangle((112, 356, 400, 376), fill=(104, 22, 26))
    for x in (208, 304): d.line((x, 376, x, 468), fill=(104, 22, 26), width=6)
    for inset in (10, 17):
        d.rectangle((112 + inset, 356 + inset, 400 - inset, 468 - inset), outline=(236, 198, 176), width=2)
    for x in (150, 362): d.ellipse((x - 7, 342, x + 7, 356), fill=(196, 196, 200), outline=(90, 90, 96), width=2)   # rivets
    a = np.asarray(pic).astype('f4')
    yy, xx = np.mgrid[0:512, 0:512]
    crease = np.sin(xx / 512 * 58 + 2.2 * np.sin(yy / 512 * 5) + yy / 512 * 3) + .6 * np.sin(xx / 512 * 130 - yy / 512 * 7)
    a *= (1 + .05 * crease * np.clip((yy - 120) / 300, 0, 1) + .02 * crease)[..., None]   # folds that light alone will not show
    a *= (.76 + .36 * noise(512, 512, [(90, 1), (14, .6), (3, .4)], 21))[..., None]
    a[400:] *= np.linspace(1, .76, 112)[:, None, None]                      # hands, bundles, the floor
    a[:, :70] *= .90; a[:, 442:] *= .90
    out['soft_transfer_apron'] = Image.fromarray(np.clip(a, 0, 255).astype('u1'))
    # wrapper, straps, string, knit and cup
    pic = Image.new('RGB', (512, 512), (178, 148, 110)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 120, 512, 196), fill=RED)
    d.text((256, 146), 'THE TRANSFER', font=cond(44), fill=(248, 240, 228), anchor='mm')
    d.text((256, 182), 'FREE  -  100 COPIES', font=font(17), fill=(246, 208, 190), anchor='mm')
    d.text((30, 250), 'KEEP DRY', font=font(20), fill=(110, 88, 62))
    for i in range(30): d.rectangle((360 + i * 4, 232, 362 + i * 4, 268), fill=(70, 58, 44) if i % 3 else (178, 148, 110))
    for y in range(320, 512, 26): d.line((0, y, 512, y), fill=(164, 134, 98), width=3)
    out['soft_transfer_wrap'] = grain(pic, 17, .22)
    pic = Image.new('RGB', (128, 128), (150, 27, 31)); d = ImageDraw.Draw(pic)
    for x in range(0, 128, 3): d.line((x, 0, x, 128), fill=(138, 24, 28), width=1)
    out['soft_transfer_strap'] = grain(pic, 18, .18)
    pic = Image.new('RGB', (256, 256), (44, 48, 58)); d = ImageDraw.Draw(pic)
    for x in range(256):
        d.line((x, 0, x, 256), fill=(58, 63, 76) if (x // 5) % 2 else (34, 38, 48), width=1)
    for y in range(0, 256, 4): d.line((0, y, 256, y), fill=(38, 42, 52), width=1)
    out['soft_transfer_knit'] = grain(pic, 19, .20)
    pic = Image.new('RGB', (256, 256), (236, 232, 224)); d = ImageDraw.Draw(pic)
    d.rectangle((0, 92, 256, 176), fill=(176, 142, 104))
    for x in range(0, 256, 6): d.line((x, 92, x, 176), fill=(164, 130, 94), width=2)
    d.ellipse((96, 22, 160, 78), outline=(128, 74, 54), width=5); d.text((128, 196), 'COFFEE', font=font(16), fill=(128, 74, 54), anchor='mm')
    out['soft_transfer_cup'] = grain(pic, 20, .12)
    out['soft_transfer_string'] = np.full((128, 128, 3), (.62, .54, .40), 'f4') * (.76 + .42 * noise(128, 128, [(6, 1), (2, .7)], 22))[..., None]
    return out

def hear():
    # Only the paper itself, and only when he puts it out or takes it back. A copy coming off a
    # stack is a few short bursts of dry rustle with the stack settling under it, so that is what
    # this is. He does not call out, because nobody wants to hear that twice a trip.
    sr = 48000; r = np.random.default_rng(31); x = np.zeros(int(sr * .62))
    def burst(at, long, loud, low):
        n = int(sr * long); t = np.arange(n) / sr; noise_ = r.normal(0, 1, n)
        bright = noise_ - np.roll(noise_, 2)
        body = np.convolve(noise_, np.ones(low) / low, 'same') * low ** .5
        env = np.clip(t / .012, 0, 1) * np.exp(-t * (16 if long > .12 else 44)) * (1 + .5 * np.sin(2 * np.pi * 37 * t + at * 20))
        i = int(at * sr); x[i:i + n] += (bright * .62 + body * .55) * env * loud
    burst(0, .20, .50, 7); burst(.055, .13, .34, 5); burst(.13, .26, .42, 9); burst(.24, .10, .22, 4); burst(.31, .18, .16, 11)
    t = np.arange(len(x)) / sr
    x += np.sin(2 * np.pi * 92 * t) * np.exp(-t * 22) * .06        # the stack taking the weight again
    for delay, g in ((.063, .20), (.137, .11), (.29, .05)):         # the tiled hall, a little of it
        y = np.zeros_like(x); y[int(sr * delay):] = x[:-int(sr * delay)] * g; x = x + y
    return {'free_papers_rustle.wav': x / max(np.abs(x).max(), 1e-6) * .42}
