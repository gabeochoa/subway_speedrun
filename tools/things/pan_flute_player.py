# The flute player at the railing over the downtown N Q R W stairs, and everything he brings with him.
# A beaded cap with long spotted feathers fanning up and back, a fringed leather vest with beaded
# panels and panpipes hanging on his chest, fur boots; a table under a red woven cloth with the
# things for sale on it, a mixer and a microphone on stands, two speakers on the floor, cables.
# He is one of the scanned bodies in his own pose (tools/people_playing.py); what he wears is built
# round that body here. The piece that moves with his breath is his headdress and the flute in his
# hands, and src/more/pan_flute_player.h moves it as far as he sways.
import math

FULL = (0, 0, 1, 1)
def grid(m, rows, mat, r=FULL, both=True):
    # rows of points top to bottom, each the same length. The picture runs across and down them.
    P = [[V3(q) for q in row] for row in rows]; N = [[np.zeros(3) for _ in row] for row in rows]
    for i in range(len(rows) - 1):      # one normal a point, averaged, so cloth is cloth and not facets
        for j in range(len(rows[0]) - 1):
            fn = normal_of([P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]])
            for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)): N[a][b] = N[a][b] + fn
    N = [[q / max(np.linalg.norm(q), 1e-9) for q in row] for row in N]
    for i in range(len(rows) - 1):
        for j in range(len(rows[0]) - 1):
            a = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
            ns = [N[i][j], N[i][j + 1], N[i + 1][j + 1], N[i + 1][j]]
            u = lambda k, q: (r[0] + (r[2] - r[0]) * k / (len(rows[0]) - 1), r[1] + (r[3] - r[1]) * q / (len(rows) - 1))
            uv = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]; m.poly(a, mat, uv, ns)
            if both: m.poly(a[::-1], mat, uv[::-1], [-q for q in ns[::-1]])
def shell(m, levels, a0, a1, mat, r=FULL, n=14, fold=0.):
    # A piece of clothing round the body. levels are (height, half width, front or back, middle)
    # in the body's own axes, where z is in front of him; the angle is 0 in front and pi behind.
    rows = []
    for h, rx, rz, cz in levels:
        row = []
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n; w = 1 + fold * math.sin(a * 7 + h * 3)
            row.append((rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), h))
        rows.append(row)
    grid(m, rows, mat, r)
def strip(m, pts, wide, mat, r=FULL, across=(1, 0, 0)):
    a = V3(across); a = a / np.linalg.norm(a); rows = []
    for i, p in enumerate(pts):
        w = wide(i / (len(pts) - 1)) if callable(wide) else wide
        rows.append([tuple(V3(p) - a * w / 2), tuple(V3(p)), tuple(V3(p) + a * w / 2)])
    grid(m, rows, mat, r)
def fringe(m, pts, long, mat='soft_pan_fringe', sway=0.):
    # Leather fringe hanging from a line of points, every thong its own, none of them quite straight.
    r = np.random.default_rng(17)
    for a, b in zip(pts, pts[1:]):
        a, b = V3(a), V3(b); n = max(2, int(np.linalg.norm(b - a) / .016))
        way = (b - a) / max(np.linalg.norm(b - a), 1e-6)
        for i in range(n):
            p = a + (b - a) * (i + .5) / n; ln = long * r.uniform(.82, 1.1); out = V3((r.uniform(-.012, .012), sway + r.uniform(-.015, .015), 0))
            strip(m, [tuple(p), tuple(p + out * .4 + V3((0, 0, -ln * .55))), tuple(p + out + V3((0, 0, -ln)))], .0115, mat, across=tuple(way))
def arc(cx, cz, rx, rz, h, a0, a1, n=10):
    return [(cx + rx * math.sin(a0 + (a1 - a0) * i / n), -(cz + rz * math.cos(a0 + (a1 - a0) * i / n)), h) for i in range(n + 1)]
def cable(m, pts, r=.006):
    # A lead on the floor, through the points it is given and sagging between them.
    P = [V3(p) for p in pts]; out = []
    for a, b, c in zip([P[0]] + P[:-1], P, P[1:] + [P[-1]]):
        for i in range(6):
            t = i / 6; out.append(tuple((a + b) / 2 * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + c) / 2 * t * t))
    for a, b in zip(out, out[1:]): rod(m, a, b, r, 'car_dark', 5)
def pipes(m, cx, d, top, wide=.17, long=.30, n=9, lean=0.):
    # Panpipes: tubes in a row, longest at one end, lashed together top and bottom.
    for i in range(n):
        x = cx - wide / 2 + wide * i / (n - 1); ln = long * (1 - .58 * i / (n - 1))
        rod(m, (x, d, top), (x + lean * ln, d, top - ln), .0105, 'wood_pan_bamboo', 8)
        disc(m, (x, d, top + .001), .008, 'car_dark', FULL, 8)
    for h in (top - .035, top - long * .38): rod(m, (cx - wide / 2 - .012, d - .011, h), (cx + wide / 2 + .012, d - .011, h - (0 if h > top - .1 else long * .1)), .006, 'soft_pan_leather', 5)
def flute_up(m, x, d, h, lean=.05, mat='wood_pan_bamboo'):
    rod(m, (x, d, .01), (x + lean, d + .03, h), .016, mat, 10, r2=.013)
    for i in range(6): disc(m, (x + lean * (0.45 + .08 * i), d - .014 + .03 * (0.45 + .08 * i), h * (0.45 + .08 * i)), .006, 'car_dark', FULL, 6, up=False)
    for t in (.18, .52, .86): rod(m, (x + lean * t, d + .03 * t, h * t), (x + lean * (t + .025), d + .03 * (t + .025), h * (t + .025)), .018, 'soft_pan_leather', 10)

def headdress(m):
    # The cap itself, beaded all over, sitting on his hair with the flaps down his cheeks.
    shell(m, [(1.845, .050, .070, -.005), (1.805, .088, .100, -.005), (1.745, .106, .116, -.002), (1.685, .109, .118, 0)], -math.pi, math.pi, 'soft_pan_beads', n=22)
    shell(m, [(1.70, .121, .127, 0), (1.655, .120, .126, 0)], -1.25, 1.25, 'soft_pan_beads', (0, .62, 1, .78), n=14)   # the band across his forehead
    for s in (1, -1):   # side flaps, with a medallion on each
        rows = [[(s * (.112 + .012 * math.sin(j / 4 * math.pi)), -(-.055 + .145 * j / 4), h) for j in range(5)] for h in (1.70, 1.60, 1.505)]
        grid(m, rows, 'soft_pan_beads', (.05, .05, .45, .58))
        ball(m, (s * .128, -.015, 1.655), (.012, .042, .042), 'soft_pan_medal', FULL, 12, 8)
    ball(m, (0, -.128, 1.725), (.045, .014, .045), 'soft_pan_medal', FULL, 14, 9)
    # Black hair down his back, under the feathers.
    shell(m, [(1.80, .10, .10, -.03), (1.62, .125, .115, -.045), (1.42, .14, .12, -.06), (1.24, .125, .11, -.07)], math.pi - 1.05, math.pi + 1.05, 'soft_pan_hair', n=12, fold=.03)
    for s in (1, -1):
        rows = [[(s * (.105 + .03 * j / 3), -(-.02 + .10 * j / 3), h) for j in range(4)] for h in (1.66, 1.50, 1.34, 1.22)]
        grid(m, rows, 'soft_pan_hair')
    # The feathers: long spotted tail feathers in a fan that goes up and back, longest in the middle
    # of the fan and tipping over behind him, the way they do in the footage. Each is a vane with a
    # shaft, curved along its length, and no two at quite the same angle.
    r = np.random.default_rng(4)
    for i in range(33):
        k = i / 32; side = (k - .5) * 2                       # -1 to 1 across the fan
        for rank, (back, ln, up) in enumerate(((.10, .94, 1.0), (.17, .72, .80))):
            if rank and i % 2: continue
            a = side * (.80 if rank == 0 else .62) + .22 + r.uniform(-.03, .03)   # the fan leans out to his left as well as up
            ln = ln * (1 - .26 * abs(side - .22) ** 1.6) * r.uniform(.94, 1.05)
            root = V3((side * .075, .055 + back * .3, 1.76 - .05 * abs(side)))
            # out of the cap, then bending back and down at the tip
            way = V3((math.sin(a) * .88, .72 + .34 * rank, math.cos(a) * up)); way = way / np.linalg.norm(way)
            pts = []
            for j in range(7):
                t = j / 6; bend = V3((0, .42 * t * t, -.26 * t * t * (1 - abs(side) * .4)))
                pts.append(tuple(root + way * ln * t + bend * ln * .55))
            across = np.cross(way, V3((0, 1, 0))); across = across / max(np.linalg.norm(across), 1e-6) if np.linalg.norm(across) > .1 else V3((1, 0, 0))
            strip(m, pts, lambda t: .044 * math.sin(math.pi * min(.12 + t * .95, 1)) ** .7 + .004, 'soft_pan_feather', across=tuple(across))
            for x, y in zip(pts, pts[1:]): rod(m, x, y, .0032, 'wood_pan_bamboo', 4, r2=.002)
    # The wooden flute at his mouth: a bore with a block tied on top of it, six holes, a leather tie.
    a, b = V3((0, -.125, 1.605)), V3((.03, -.365, 1.215)); way = (b - a) / np.linalg.norm(b - a)
    rod(m, tuple(a - way * .035), tuple(b), .0155, 'wood_pan_flute', 12, r2=.0135)
    disc(m, tuple(b), .011, 'car_dark', FULL, 10)
    for t in (.10, .16, .90):   # bindings
        c = a + (b - a) * t; rod(m, tuple(c), tuple(c + way * .018), .0175, 'soft_pan_leather', 12)
    c = a + (b - a) * .20       # the block, carved and tied down over the windway
    slab(m, tuple(c + V3((-.013, .004, .010))), (.026, 0, 0), tuple(way * .075), (0, -.006, .020), 'wood_pan_flute', r=FULL)
    for t in (.42, .52, .62, .74, .83, .92):
        c = a + (b - a) * t + V3((0, -.006, .013)); ball(m, tuple(c), (.0065, .0065, .004), 'car_dark', FULL, 8, 5)
    for t in (.30, .34):        # a bead and a feather tie hanging off it
        c = a + (b - a) * t; rod(m, tuple(c), tuple(c + V3((.01, .01, -.09))), .0025, 'soft_pan_leather', 4)
        ball(m, tuple(c + V3((.01, .01, -.10))), (.009, .009, .012), 'soft_pan_beads', (.6, .6, .9, .9), 8, 6)

def clothes(m):
    # A leather vest over a black shirt, beaded in front and behind, fringed at the shoulders and
    # all the way down its sides, with the long panels over his hips and a medallion at his waist.
    torso = [(1.545, .135, .105, .005), (1.475, .205, .145, .005), (1.38, .215, .160, .008), (1.24, .205, .162, .010), (1.10, .200, .165, .012), (.98, .210, .172, .012), (.90, .222, .180, .010)]
    shell(m, torso, -2.25, 2.25, 'soft_pan_vest', (0, 0, 1, .5), n=26, fold=.012)
    shell(m, [(h, rx, rz, cz) for h, rx, rz, cz in torso[1:]], math.pi - 1.05, math.pi + 1.05, 'soft_pan_vest', (0, .5, 1, 1), n=14, fold=.012)
    for s in (1, -1):
        fringe(m, [(s * .17, -.10, 1.50), (s * .235, -.02, 1.475), (s * .225, .09, 1.46)], .20)          # over the shoulder
        fringe(m, [(s * .222, .02, 1.30), (s * .228, .05, 1.12), (s * .235, .06, .96)], .17, sway=.02)  # down the side
        # the panel over the hip, pointed at the bottom with a diamond beaded on it
        rows = []
        for h, w, out in ((1.02, .105, .205), (.88, .115, .222), (.74, .105, .228), (.63, .055, .222), (.56, .004, .212)):
            rows.append([(s * (out + .018 * math.cos(j / 6 * math.pi - math.pi / 2)), .10 - 2 * w * j / 6, h) for j in range(7)])
        grid(m, rows, 'soft_pan_panels', (0, 0, .5, 1))
        fringe(m, [rows[2][0], rows[3][1], rows[4][3]], .13)
    fringe(m, arc(0, .010, .222, .180, .905, -1.15, 1.15, 12), .24, sway=-.015)      # the long front fringe
    fringe(m, arc(0, .010, .222, .180, .905, math.pi - 1.0, math.pi + 1.0, 10), .20, sway=.015)
    # a striped sash at the waist, knotted at the side, and the round beaded medallion in front
    shell(m, [(1.035, .214, .176, .012), (.975, .218, .180, .012)], -math.pi, math.pi, 'soft_pan_cloth', (0, .80, 1, .92), n=26)
    ball(m, (-.01, -.196, .955), (.085, .018, .085), 'soft_pan_panels', (.52, .04, .98, .50), 18, 12)
    strip(m, [(.20, -.10, 1.0), (.24, -.13, .86), (.225, -.11, .74)], .055, 'soft_pan_cloth', (0, .8, .3, .92), across=(0, 1, 0))
    # a bone choker and beads at his throat
    for i in range(17):
        a = -1.25 + 2.5 * i / 16; x, z = .105 * math.sin(a), .015 + .095 * math.cos(a)
        rod(m, (x, -z, 1.565 - .018 * math.cos(a)), (x, -z - .004, 1.525 - .018 * math.cos(a)), .0055, 'cream', 6)
    shell(m, [(1.575, .108, .098, .015), (1.565, .108, .098, .015)], -1.3, 1.3, 'soft_pan_leather', n=12)
    # Panpipes hanging on his chest from a cord, and a second, smaller set at his waist.
    pipes(m, .015, -.205, 1.315, .175, .29, 10)
    for s in (1, -1): rod(m, (s * .075, -.10, 1.55), (.015 + s * .082, -.20, 1.33), .0035, 'soft_pan_leather', 5)
    pipes(m, -.16, -.175, .99, .115, .19, 8)
    # Beaded cuffs where his wrists are, and the fur boots with bells round the ankles.
    for x, d, h in ((.075, -.185, 1.44), (-.065, -.245, 1.325)):
        ball(m, (x, d + .035, h - .025), (.052, .052, .045), 'soft_pan_beads', (0, .62, 1, .80), 12, 8)
    for cx, cz in ((.09, -.01), (-.135, .055)):    # where his legs are in the pose
        rows = []
        for h, rx, rz, c in ((.98, .112, .142, cz + .01), (.82, .106, .136, cz + .01), (.66, .096, .126, cz + .01), (.52, .088, .112, cz + .01)):
            rows.append([(cx + rx * (1 + .025 * math.sin(a * 6 + h * 5)) * math.sin(a), -(c + rz * math.cos(a)), h) for a in [(-math.pi + 2 * math.pi * j / 16) for j in range(17)]])
        grid(m, rows, 'soft_pan_dark')       # dark trousers under the panels, not jeans
        ball(m, (cx, -(cz + .085), .038), (.062, .145, .042), 'soft_pan_leather', FULL, 12, 8, flat=.7)
        rows = []
        for h, rx, rz, c in ((.52, .082, .082, cz), (.38, .092, .092, cz), (.22, .100, .100, cz + .01), (.08, .106, .112, cz + .03), (.012, .100, .128, cz + .05)):
            rows.append([(cx + rx * (1 + .05 * math.sin(a * 7 + h * 4)) * math.sin(a), -(c + rz * math.cos(a)), h) for a in [(-math.pi + 2 * math.pi * j / 16) for j in range(17)]])
        grid(m, rows, 'soft_pan_fur')
        rows = [[(cx + .098 * math.sin(a), -(cz + .098 * math.cos(a)), h) for a in [(-math.pi + 2 * math.pi * j / 16) for j in range(17)]] for h in (.545, .475)]
        grid(m, rows, 'soft_pan_panels', (.52, .56, .98, .78))       # the beaded band at the top of the boot
        fringe(m, [(cx + .10 * math.sin(a), -(cz + .10 * math.cos(a)), .55) for a in (-1.2, -.6, 0, .6, 1.2)], .09)
        for i in range(7):                                            # bells
            a = -1.5 + 3 * i / 6; ball(m, (cx + .125 * math.sin(a), -(cz + .03 + .125 * math.cos(a)), .105), (.016, .016, .018), 'brushed', FULL, 8, 6)

def table(m):
    # A folding table against the railing under a red woven cloth that hangs to the floor in folds,
    # a tan cloth over the far end, and what is for sale on top of it.
    x0, x1, d0, d1, h = -1.78, -.38, -.06, .52, .80
    def drape(pts, mat, r, drop=h, fold=.028):
        rows = []
        for q, (hh, out) in enumerate(((h + .012, .012), (h - .06, .030), (.48, .022), (.20, .030), (.025, .045))):
            row = []
            for i, (x, d, nx, nd) in enumerate(pts):
                w = math.sin(i * 2.4) * fold * (0.35 + .65 * q / 4) + out
                row.append((x + nx * w, d + nd * w, hh + (.012 * math.sin(i * 3.1) if q == 4 else 0)))
            rows.append(row)
        grid(m, rows, mat, r)
    front = [(x0 + (x1 - x0) * i / 28, d0, 0, -1) for i in range(29)]
    drape(front, 'soft_pan_cloth', (0, 0, 1, .78))
    drape([(x1, d0 + (d1 - d0) * i / 10, 1, 0) for i in range(11)], 'soft_pan_cloth', (.55, 0, 1, .78), fold=.02)
    drape([(x0, d1 - (d1 - d0) * i / 10, -1, 0) for i in range(11)], 'soft_pan_tan', FULL, fold=.02)
    rows = [[(x0 - .01 + (x1 - x0 + .02) * i / 14, d0 - .01 + (d1 - d0 + .02) * j / 4, h + .014 - .006 * math.sin(i * 2.4) ** 2) for i in range(15)] for j in range(5)]
    grid(m, rows, 'soft_pan_cloth', (0, .78, 1, 1), both=False)
    for x, d in ((x0 + .07, d0 + .06), (x1 - .07, d0 + .06), (x0 + .07, d1 - .06), (x1 - .07, d1 - .06)):
        rod(m, (x, d, 0), (x, d, h), .013, 'steel', 8)
    # folded textiles in piles, every one a different color, and small things in rows in front
    r = np.random.default_rng(9)
    for k, (cx, cd, n) in enumerate(((-1.58, .30, 5), (-1.30, .36, 4), (-.72, .38, 5), (-.50, .30, 3))):
        for i in range(n):
            w, dp = .24 - .012 * i, .17 - .008 * i; a = r.uniform(-.09, .09)
            c, s = math.cos(a), math.sin(a)
            slab(m, (cx - w / 2 * c + dp / 2 * s, cd - w / 2 * s - dp / 2 * c, h + .018 + i * .026), tuple(V3((c, s, 0)) * w), (0, 0, .026), tuple(V3((-s, c, 0)) * dp),
                 'soft_pan_goods', r=((k + i) % 4 / 4, (k * 2 + i) % 4 / 4, ((k + i) % 4 + 1) / 4, ((k * 2 + i) % 4 + 1) / 4))
    for i in range(11):     # little woven purses and bracelets along the front edge
        x = -1.66 + i * .115
        ball(m, (x, .035 + .02 * (i % 2), h + .045), (.045, .028, .038), 'soft_pan_goods', (i % 4 / 4, (i // 2) % 4 / 4, (i % 4 + 1) / 4, ((i // 2) % 4 + 1) / 4), 10, 7, wobble=.08, seed=i)
        rod(m, (x - .03, .04, h + .075), (x, .045, h + .115), .004, 'soft_pan_leather', 4); rod(m, (x, .045, h + .115), (x + .03, .04, h + .075), .004, 'soft_pan_leather', 4)
    pipes(m, -1.02, .13, h + .30, .20, .27, 11)          # a set standing up where people can see it
    # the rack at the back with earrings and tassels hanging off it, the brightest thing he has
    for x in (-1.24, -.78): rod(m, (x, .44, h), (x, .44, 1.34), .007, 'car_dark', 6)
    rod(m, (-1.27, .44, 1.34), (-.75, .44, 1.34), .006, 'car_dark', 6); rod(m, (-1.27, .44, 1.16), (-.75, .44, 1.16), .005, 'car_dark', 6)
    m.box(-1.26, -.76, .465, .485, 1.30, 1.42, 'soft_pan_goods', r=(0, 0, .5, .25))
    for i in range(19):
        x = -1.235 + i * .0255; ln = .15 + .07 * math.sin(i * 2.7) ** 2
        for top in (1.335, 1.155):
            if top < 1.2 and i % 3 == 2: continue
            rod(m, (x, .435, top), (x, .43, top - .035), .0022, 'car_dark', 4)
            ball(m, (x, .428, top - .035 - ln / 2), (.016, .009, ln / 2), 'soft_pan_goods', ((i + (top < 1.2)) % 4 / 4, i % 4 / 4, ((i + (top < 1.2)) % 4 + 1) / 4, (i % 4 + 1) / 4), 8, 6, wobble=.15, seed=i + 30)
    # tall flutes and a rain stick leaning on the front of the cloth
    flute_up(m, -.56, -.135, 1.02, -.04); flute_up(m, -.46, -.125, .92, .03)   # only the two he leans there
    rod(m, (-1.30, -.14, .01), (-1.24, -.09, 1.18), .026, 'wood_pan_bamboo', 12, r2=.023)
    for t in np.linspace(.08, .94, 9): rod(m, (-1.30 + .06 * t, -.14 + .05 * t, 1.18 * t), (-1.30 + .06 * (t + .018), -.14 + .05 * (t + .018), 1.18 * (t + .018)), .028, 'soft_pan_leather', 12)
    m.box(-.66, -.46, .18, .36, h + .02, h + .085, 'flat_pan_kit', r=(.52, .52, .98, .78))   # a little amplifier on the table

def stand(m, x, d, h, spread=.30):
    rod(m, (x, d, .12), (x, d, h), .011, 'car_dark', 8)
    for i in range(3):
        a = i * 2.1 + .5; rod(m, (x, d, .30), (x + spread * math.sin(a), d + spread * math.cos(a), .012), .008, 'car_dark', 6)
        ball(m, (x + spread * math.sin(a), d + spread * math.cos(a), .014), (.018, .018, .012), 'prop_rubber', FULL, 8, 5)
    rod(m, (x, d, .34), (x, d, .40), .018, 'car_dark', 8)
def kit(m):
    # The mixer he plays the backing track from, on a stand in front of him, tilted up at him.
    stand(m, -.26, -.40, .88, .30)
    c = V3((-.26, -.40, .915)); up = V3((0, .96, .18)); up = up / np.linalg.norm(up)
    slab(m, tuple(c - V3((.21, 0, 0)) - up * .13), (.42, 0, 0), tuple(up * .26), tuple(np.cross(V3((1, 0, 0)), up) * .055), 'car_dark',
         faces={'b': ('flat_pan_kit', (0, 0, .5, .5)), 'f': ('car_dark', FULL)})
    m.box(-.20, -.08, -.33, -.27, .965, .99, 'glow_pan_screen', r=FULL)     # the player on top of it, lit
    # The microphone on its boom, aimed at the flute.
    stand(m, -.52, -.58, 1.30, .30)
    rod(m, (-.52, -.58, 1.28), (-.10, -.34, 1.565), .008, 'car_dark', 7)
    rod(m, (-.52, -.58, 1.28), (-.68, -.68, 1.17), .013, 'car_dark', 7)      # the counterweight end
    rod(m, (-.115, -.345, 1.555), (-.045, -.30, 1.535), .016, 'car_dark', 10, r2=.020)
    ball(m, (-.035, -.295, 1.53), (.026, .026, .026), 'dark', FULL, 12, 8)   # the head of it
    cable(m, [(-.08, -.33, 1.54), (-.34, -.50, 1.38), (-.50, -.56, 1.05), (-.46, -.52, .55), (-.54, -.60, .06), (-.30, -.78, .012), (-.02, -.66, .012), (-.14, -.42, .05), (-.16, -.36, .60), (-.18, -.30, .99)], .0045)
    # Two speakers on the tiles, wedges tilted up and out at the hall, with their leads.
    for cx, cd, turn in ((-.72, -.92, -.18), (.38, -1.02, .14)):
        c, s = math.cos(turn), math.sin(turn); X, D = V3((c, s, 0)), V3((-s, c, 0)); o = V3((cx, cd, 0))
        def q(x, d, h): return tuple(o + X * x + D * d + V3((0, 0, h)))
        # a box with its face raked back: deep at the floor, shallow at the top
        A, B, C, E = q(-.21, -.16, .01), q(.21, -.16, .01), q(.21, .17, .01), q(-.21, .17, .01)
        F, G, H, I = q(-.20, -.015, .40), q(.20, -.015, .40), q(.20, .16, .40), q(-.20, .16, .40)
        for pts, mat, r in (([A, B, G, F], 'flat_pan_kit', (.52, 0, 1, .5)), ([F, G, H, I], 'car_dark', FULL), ([B, C, H, G], 'car_dark', FULL),
                            ([E, A, F, I], 'car_dark', FULL), ([C, E, I, H], 'car_dark', FULL)):
            m.poly(pts, mat, corners_uv(r))
        rod(m, q(-.10, .07, .415), q(-.10, .07, .45), .008, 'car_dark', 6); rod(m, q(-.10, .07, .45), q(.10, .07, .45), .008, 'car_dark', 6); rod(m, q(.10, .07, .45), q(.10, .07, .415), .008, 'car_dark', 6)
        cable(m, [q(.12, .17, .16), (cx + .18, cd + .30, .012), (cx - .05, cd + .48, .012), (-.20, -.55, .012), (-.17, -.38, .30), (-.17, -.32, .95)], .0055)
    # His bag, and discs and notebooks laid out on a dark cloth where people stop.
    ball(m, (-1.62, -.92, .19), (.29, .165, .175), 'soft_pan_dark', FULL, 16, 10, wobble=.05, seed=3, flat=.8)
    for x in (-1.80, -1.62, -1.44): rod(m, (x, -1.085, .10), (x, -1.06, .30), .012, 'car_dark', 6); rod(m, (x, -1.06, .30), (x, -.92, .365), .012, 'car_dark', 6)
    for x in (-1.76, -1.48): rod(m, (x, -1.02, .28), (x, -.92, .40), .011, 'car_dark', 6); rod(m, (x, -.92, .40), (x, -.82, .28), .011, 'car_dark', 6)
    m.box(-1.70, -1.54, -1.10, -1.06, .08, .24, 'soft_pan_dark', r=FULL)
    rows = [[(-.18 + .78 * i / 8, -1.28 + .52 * j / 4, .008 + .010 * math.sin(i * 2.2 + j) ** 2) for i in range(9)] for j in range(5)]
    grid(m, rows, 'soft_pan_dark', both=False)
    r = np.random.default_rng(6)
    for i in range(9):
        x, d = -.08 + (i % 3) * .19 + r.uniform(-.015, .015), -1.18 + (i // 3) * .16
        m.box(x - .062, x + .062, d - .062, d + .062, .014, .024, 'flat_pan_discs', faces={'h+': (i % 3 / 3, i // 3 * .26, (i % 3 + 1) / 3, i // 3 * .26 + .26)}, r=(0, 0, .05, .05))
    for i, (x, d) in enumerate(((-.34, -1.05), (-.26, -1.22), (.52, -.86))):   # papers with a code on them, and a notebook
        m.box(x - .105, x + .105, d - .075, d + .075, .006, .012 + .012 * (i == 2), 'flat_pan_discs', faces={'h+': (0, .78, .34, 1) if i < 2 else (.36, .78, .70, 1)}, r=(0, 0, .05, .05))
    for i in range(14): rod(m, (.415, -.93 + i * .011, .026), (.435, -.93 + i * .011, .030), .0022, 'steel', 4)
    ball(m, (.02, -.72, .055), (.085, .085, .06), 'soft_pan_goods', (.5, .5, .75, .75), 14, 8, wobble=.06, seed=8)   # a woven basket for tips
    disc(m, (.02, -.72, .108), .068, 'car_dark', FULL, 14)
    for i in range(10): disc(m, (float(r.uniform(-.035, .075)), float(r.uniform(-.775, -.665)), .112), .012, 'brushed', FULL, 9)
    m.box(-.045, .085, -.735, -.705, .115, .122, 'flat_pan_discs', r=(.72, .80, .98, .96))

def build(m):
    clothes(m); table(m); kit(m)
PIECES = {'pan_flute_headdress': headdress}

TURQ, DEEP, ORANGE, RED, CREAM, NAVY, BROWN, DARK = (34, 128, 142), (18, 92, 110), (222, 116, 32), (166, 38, 34), (238, 228, 202), (24, 34, 64), (96, 64, 40), (52, 36, 24)
def diamond(d, x, y, w, h, colors):
    for i, c in enumerate(colors):
        k = 1 - i / len(colors); d.polygon([(x, y - h * k), (x + w * k, y), (x, y + h * k), (x - w * k, y)], fill=c)
    for s in (1, -1):
        for q in (1, -1): d.polygon([(x + s * w * .72, y + q * h * .18), (x + s * w * .98, y + q * h * .42), (x + s * w * .60, y + q * h * .46)], fill=colors[min(1, len(colors) - 1)])
def beaded(pic, step=5):
    # Beadwork is thousands of glass beads, not print: every one catches the light on one side.
    a = np.asarray(pic).astype('f4'); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    u, v = (x % step) / step - .5, ((y + (x // step % 2) * step / 2) % step) / step - .5
    a *= np.clip(1.18 - 1.5 * (u ** 2 + v ** 2) - .35 * (u + v), .58, 1.22)[..., None]
    a *= (.94 + .10 * noise(h, w, [(3, 1)], 5))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
def woven(pic, seed=2):
    a = np.asarray(pic).astype('f4'); h, w = a.shape[:2]
    a *= (0.92 + 0.08 * ((np.arange(h) % 2)[:, None] - .5) * 2 + .10 * noise(h, w, [(24, 1), (5, .5)], seed) - .05)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
def paint():
    out = {}
    # beadwork for the cap: turquoise ground, a row of diamonds, stepped borders
    pic = Image.new('RGB', (512, 512), TURQ); d = ImageDraw.Draw(pic)
    for i in range(8): diamond(d, 32 + i * 64, 150, 30, 62, [CREAM, NAVY, RED, ORANGE, CREAM])
    for i in range(8): diamond(d, 32 + i * 64, 420, 24, 44, [NAVY, ORANGE, RED, CREAM])
    for y in (28, 258, 318, 492):
        d.rectangle((0, y - 13, 512, y + 13), fill=NAVY)
        for i in range(32): d.polygon([(i * 16, y + 11), (i * 16 + 8, y - 11), (i * 16 + 16, y + 11)], fill=ORANGE if i % 2 else CREAM)
    for i in range(64): d.ellipse((i * 8 + 2, 70, i * 8 + 7, 75), fill=CREAM); d.ellipse((i * 8 + 2, 232, i * 8 + 7, 237), fill=RED)
    out['soft_pan_beads'] = beaded(pic)
    pic = Image.new('RGB', (256, 256), NAVY); d = ImageDraw.Draw(pic)
    for rr, c in ((124, CREAM), (112, RED), (98, TURQ), (74, NAVY), (58, ORANGE)):
        d.ellipse((128 - rr, 128 - rr, 128 + rr, 128 + rr), fill=c)
    for i in range(24):
        a = i * math.pi / 12; d.polygon([(128 + 76 * math.cos(a), 128 + 76 * math.sin(a)), (128 + 96 * math.cos(a + .10), 128 + 96 * math.sin(a + .10)), (128 + 96 * math.cos(a - .10), 128 + 96 * math.sin(a - .10))], fill=CREAM)
    diamond(d, 128, 128, 46, 46, [TURQ, CREAM, RED, CREAM])
    out['soft_pan_medal'] = beaded(pic, 4)
    # the vest, front over back: dark leather, beaded yoke and chest panels, studs, painted borders
    pic = Image.new('RGB', (512, 512), BROWN); d = ImageDraw.Draw(pic)
    for top in (0, 256):
        d.rectangle((0, top, 512, top + 256), fill=(84, 56, 36))
        for x in range(0, 512, 4): d.line((x, top, x + 18, top + 256), fill=(78, 51, 32), width=1)
        d.polygon([(150, top), (362, top), (392, top + 62), (330, top + 96), (256, top + 72), (182, top + 96), (120, top + 62)], fill=TURQ)   # the yoke
        for i in range(5): diamond(d, 168 + i * 44, top + 42, 20, 30, [CREAM, NAVY, RED, ORANGE])
        d.line((120, top + 62, 182, top + 96, 256, top + 72, 330, top + 96, 392, top + 62), fill=CREAM, width=5)
        for x in (92, 420): diamond(d, x, top + 60, 34, 46, [CREAM, TURQ, NAVY, ORANGE, RED])
        for x in (176, 336):    # long beaded panels either side of the opening
            d.rectangle((x - 34, top + 88, x + 34, top + 248), fill=TURQ); d.rectangle((x - 34, top + 88, x + 34, top + 248), outline=CREAM, width=4)
            for i in range(3): diamond(d, x, top + 122 + i * 52, 27, 24, [NAVY, CREAM, RED, ORANGE])
        diamond(d, 256, top + 150, 42, 58, [CREAM, NAVY, TURQ, RED, ORANGE, CREAM])
        for x in (52, 460): diamond(d, x, top + 170, 38, 62, [CREAM, RED, NAVY, TURQ, ORANGE])
        for i in range(26):
            for y in (top + 104, top + 238): d.ellipse((i * 20 + 6, y, i * 20 + 13, y + 7), fill=(196, 178, 140))
        d.rectangle((246, top + 70, 266, top + 256), fill=(38, 30, 26)) if top == 0 else None
    out['soft_pan_vest'] = beaded(woven(pic, 3), 6)
    # hip panels, waist medallion, boot bands
    pic = Image.new('RGB', (512, 512), (58, 40, 28)); d = ImageDraw.Draw(pic)
    d.polygon([(8, 0), (248, 0), (240, 330), (170, 470), (128, 512), (86, 470), (16, 330)], fill=(66, 45, 30))
    d.line((8, 4, 248, 4, 240, 330, 170, 470, 128, 508, 86, 470, 16, 330, 8, 4), fill=CREAM, width=6)
    diamond(d, 128, 180, 92, 130, [CREAM, NAVY, TURQ, CREAM, RED, ORANGE, CREAM])
    diamond(d, 128, 392, 46, 58, [TURQ, NAVY, ORANGE, RED])
    for i in range(12): d.ellipse((24 + i * 19, 34, 33 + i * 19, 43), fill=(200, 182, 145))
    for rr, c in ((118, CREAM), (104, RED), (88, TURQ), (62, NAVY)):
        d.ellipse((384 - rr, 138 - rr, 384 + rr, 138 + rr), fill=c)
    for i in range(28):
        a = i * math.pi / 14; d.line((384 + 64 * math.cos(a), 138 + 64 * math.sin(a), 384 + 86 * math.cos(a), 138 + 86 * math.sin(a)), fill=CREAM, width=5)
    diamond(d, 384, 138, 50, 50, [ORANGE, CREAM, RED, TURQ])
    d.rectangle((266, 286, 502, 400), fill=TURQ)
    for i in range(6): diamond(d, 290 + i * 38, 343, 18, 42, [CREAM, NAVY, RED, ORANGE])
    out['soft_pan_panels'] = beaded(pic, 5)
    # a pheasant tail feather: tan barbs, dark chevrons all the way up, a pale shaft
    a = np.zeros((512, 128, 3), 'f4'); a[:] = (.50, .37, .23)
    y, x = np.mgrid[0:512, 0:128]; u = np.abs(x - 64) / 64
    a *= (1 - .35 * u + .16 * np.sin(x * 2.6 + y * .12) + .18 * noise(512, 128, [(18, 1), (4, .6)], 8) - .09)[..., None]
    spot = ((y + u * 46) % 34) < 13
    a[spot] *= (.30, .26, .24); a[((y + u * 46) % 34) < 4] *= 1.7
    a[y > 452] *= np.linspace(1, .45, 60)[:, None, None] if False else .62
    a[:, 61:67] = (.78, .68, .50); a[:, 63:65] = (.55, .44, .30)
    out['soft_pan_feather'] = a
    # the red woven cloth: big diamonds in cream and black, striped borders, and its top
    pic = Image.new('RGB', (512, 512), (128, 30, 34)); d = ImageDraw.Draw(pic)
    for i in range(3): diamond(d, 86 + i * 170, 190, 76, 118, [CREAM, (40, 32, 40), (178, 62, 40), CREAM, NAVY, ORANGE])
    for i in range(4): diamond(d, i * 170, 190, 34, 54, [ORANGE, CREAM, NAVY])
    for y, hh in ((18, 34), (330, 46), (392, 14)):
        for i, c in enumerate((CREAM, NAVY, ORANGE, (40, 32, 40), TURQ, CREAM)): d.rectangle((0, y + i * hh / 6, 512, y + (i + 1) * hh / 6), fill=c)
        for i in range(32): d.polygon([(i * 16, y + hh * .8), (i * 16 + 8, y + hh * .2), (i * 16 + 16, y + hh * .8)], fill=CREAM)
    for i in range(16): diamond(d, 16 + i * 32, 78, 13, 18, [CREAM, ORANGE, NAVY])
    d.rectangle((0, 400, 512, 512), fill=(116, 28, 32))
    for i in range(24): d.rectangle((0, 404 + i * 4.5, 512, 406 + i * 4.5), fill=(CREAM, ORANGE, NAVY, TURQ)[i % 4])
    out['soft_pan_cloth'] = woven(pic, 4)
    pic = Image.new('RGB', (256, 256), (154, 132, 92)); d = ImageDraw.Draw(pic)
    for i, c in enumerate((RED, NAVY, ORANGE, CREAM, TURQ, RED)): d.rectangle((0, 176 + i * 11, 256, 187 + i * 11), fill=c)
    for i in range(8): diamond(d, 16 + i * 32, 150, 14, 20, [RED, CREAM, NAVY])
    out['soft_pan_tan'] = woven(pic, 6)
    # things for sale, four by four: no two the same
    pic = Image.new('RGB', (512, 512)); d = ImageDraw.Draw(pic)
    grounds = [(150, 34, 70), (24, 90, 120), (196, 96, 24), (70, 44, 120), (168, 36, 36), (20, 120, 92), (220, 160, 40), (44, 60, 140), (190, 60, 110), (96, 130, 40), (130, 40, 90), (30, 140, 150), (210, 80, 30), (80, 36, 60), (36, 100, 70), (176, 128, 60)]
    for k, g in enumerate(grounds):
        x, y = k % 4 * 128, k // 4 * 128; d.rectangle((x, y, x + 128, y + 128), fill=g)
        for i in range(4): diamond(d, x + 16 + i * 32, y + 64, 15, 34, [CREAM, NAVY, ORANGE, TURQ])
        for i, c in enumerate((CREAM, ORANGE, NAVY)): d.rectangle((x, y + 8 + i * 7, x + 128, y + 13 + i * 7), fill=c); d.rectangle((x, y + 104 + i * 7, x + 128, y + 109 + i * 7), fill=c)
    out['soft_pan_goods'] = woven(pic, 7)
    # mixer, speaker, amplifier
    pic = Image.new('RGB', (512, 512), (26, 26, 30)); d = ImageDraw.Draw(pic)
    d.rectangle((6, 6, 250, 250), fill=(58, 60, 68), outline=(70, 72, 80), width=3)
    for i in range(6):
        x = 30 + i * 34; d.ellipse((x - 9, 18, x + 9, 36), fill=(12, 12, 14), outline=(150, 152, 160), width=3)
        for j, c in enumerate(((200, 60, 40), (230, 170, 50), (60, 140, 190), (190, 190, 196))):
            y = 58 + j * 30; d.ellipse((x - 11, y, x + 11, y + 22), fill=(16, 16, 18), outline=(90, 92, 100), width=2); d.line((x, y + 11, x + 8 * math.sin(i + j * 2), y + 11 - 8 * math.cos(i + j * 2)), fill=c, width=3)
        d.rectangle((x - 2, 184, x + 2, 238), fill=(10, 10, 12)); d.rectangle((x - 10, 196 + (i * 13) % 30, x + 10, 204 + (i * 13) % 30), fill=(215, 215, 220))
    for i in range(10): d.rectangle((222, 210 - i * 9, 240, 216 - i * 9), fill=(60, 220, 90) if i < 7 else (240, 70, 40))
    d.rectangle((262, 0, 512, 256), fill=(22, 22, 25))
    for yy in range(0, 256, 5):
        for xx in range(262 + (yy % 10), 512, 10): d.ellipse((xx, yy, xx + 4, yy + 3), fill=(52, 53, 58))
    d.ellipse((302, 58, 472, 228), outline=(66, 67, 74), width=7); d.ellipse((356, 6, 418, 52), outline=(66, 67, 74), width=5)
    d.rectangle((266, 266, 502, 400), fill=(30, 28, 27))
    for yy in range(300, 396, 5): d.line((274, yy, 494, yy), fill=(78, 70, 60), width=2)
    for i in range(5): d.ellipse((292 + i * 38, 272, 314 + i * 38, 294), fill=(14, 14, 15), outline=(190, 180, 160), width=2)
    d.ellipse((472, 274, 486, 288), fill=(240, 60, 40))
    out['flat_pan_kit'] = pic
    # discs, papers, a notebook, a bill
    pic = Image.new('RGB', (512, 512), (30, 30, 34)); d = ImageDraw.Draw(pic)
    for k in range(9):
        x, y = k % 3 * 170, k // 3 * 133; d.rectangle((x + 4, y + 4, x + 166, y + 129), fill=grounds[k])
        d.polygon([(x + 4, y + 96), (x + 60, y + 34), (x + 104, y + 76), (x + 136, y + 44), (x + 166, y + 96), (x + 166, y + 129), (x + 4, y + 129)], fill=(30, 34, 52))
        d.ellipse((x + 118, y + 14, x + 150, y + 42), fill=(244, 196, 90))
        for i in range(7): d.line((x + 76 + (i - 3) * 9, y + 58, x + 76 + (i - 3) * 13, y + 20), fill=(70, 50, 34), width=3)
        d.rectangle((x + 14, y + 104, x + 120, y + 112), fill=CREAM); d.rectangle((x + 14, y + 117, x + 86, y + 123), fill=(210, 200, 180))
    d.rectangle((0, 400, 174, 512), fill=(236, 234, 228))
    r = np.random.default_rng(3)
    for i in range(21):
        for j in range(21):
            if r.random() < .46: d.rectangle((44 + i * 4, 414 + j * 4, 48 + i * 4, 418 + j * 4), fill=(20, 20, 22))
    for x, y in ((44, 414), (104, 414), (44, 474)): d.rectangle((x, y, x + 24, y + 24), fill=(20, 20, 22)); d.rectangle((x + 4, y + 4, x + 20, y + 20), fill=(236, 234, 228)); d.rectangle((x + 8, y + 8, x + 16, y + 16), fill=(20, 20, 22))
    d.rectangle((184, 400, 358, 512), fill=(228, 224, 212))
    for i in range(11): d.line((196, 414 + i * 9, 346, 414 + i * 9), fill=(170, 180, 200), width=1)
    d.rectangle((368, 410, 502, 492), fill=(196, 204, 186)); d.rectangle((374, 416, 496, 486), outline=(90, 112, 92), width=3); d.ellipse((412, 424, 458, 478), outline=(90, 112, 92), width=3)
    out['flat_pan_discs'] = pic
    a = np.full((256, 256, 3), (.76, .60, .34), 'f4'); a *= (.86 + .18 * noise(256, 256, [(40, 1), (6, .4)], 11))[..., None]
    a[::64] *= .62; a[1::64] *= .74; out['wood_pan_bamboo'] = a
    a = np.full((256, 256, 3), (.48, .30, .16), 'f4')
    a *= (.82 + .12 * np.sin(np.linspace(0, 90, 256))[None, :] + .20 * noise(256, 256, [(30, 1), (5, .5)], 12))[..., None]; out['wood_pan_flute'] = a
    a = np.full((256, 256, 3), (.34, .23, .15), 'f4') * (.82 + .30 * noise(256, 256, [(16, 1), (4, .6)], 13))[..., None]; out['soft_pan_leather'] = a
    a = np.full((256, 256, 3), (.055, .045, .04), 'f4')
    a *= (0.7 + 0.7 * np.abs(np.sin(np.arange(256)[None, :] * 1.7 + noise(256, 256, [(30, 1)], 14) * 6)))[..., None]; out['soft_pan_hair'] = a
    a = np.full((256, 256, 3), (.80, .74, .63), 'f4')
    a *= (.66 + .44 * noise(256, 256, [(7, 1), (2, .7)], 15) + .12 * np.sin(np.arange(256)[None, :] * 2.2))[..., None]
    a[210:] *= np.linspace(1, .62, 46)[:, None, None]; out['soft_pan_fur'] = a
    out['soft_pan_fringe'] = np.full((128, 128, 3), (.42, .29, .18), 'f4') * (.78 + .38 * noise(128, 128, [(8, 1), (2, .6)], 19))[..., None]
    out['soft_pan_dark'] = np.full((128, 128, 3), (.075, .075, .085), 'f4') * (.8 + .35 * noise(128, 128, [(12, 1), (3, .6)], 16))[..., None]
    pic = Image.new('RGB', (128, 128), (16, 26, 40)); d = ImageDraw.Draw(pic)
    d.rectangle((8, 10, 120, 62), fill=(36, 90, 130)); d.ellipse((44, 16, 84, 56), fill=(240, 180, 80))
    d.rectangle((10, 74, 92, 82), fill=(230, 240, 250)); d.rectangle((10, 88, 66, 95), fill=(150, 180, 210))
    d.rectangle((10, 108, 118, 112), fill=(70, 90, 120)); d.rectangle((10, 108, 58, 112), fill=(240, 240, 250))
    out['glow_pan_screen'] = pic
    return out

def hear():
    # What comes out of the two speakers and the flute over it. The backing track is the kind he
    # plays to in the footage: a slow keyboard pad, a bass, a bombo and a shaker, charango strumming
    # eighths, all of it a little boxy from small speakers. Over it a wooden flute with breath in it,
    # grace notes and vibrato that comes in late, playing a tune of our own in A minor, and panpipes
    # under the second half. Then the tiled hall, which is most of what you hear from down the hall.
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(23); r = np.random.default_rng(23)
    beat, bars = 60 / 74, 16; seconds = beat * 4 * bars; n = secs(seconds); mix_ = np.zeros((n, 2))
    hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)
    def add(at, x, pan=.5):
        x = np.asarray(x, 'f8'); x = x[:, None] * np.array([2 * (1 - pan), 2 * pan]) if x.ndim == 1 else x
        i = int(at * SR) % n
        while len(x): j = min(len(x), n - i); mix_[i:i + j] += x[:j]; x, i = x[j:], 0
    def flute(dur, f, vel=1., pipes=False):
        long = dur + .22; t = t_of(secs(long))
        vib = 1 + (.004 if pipes else .007) * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .28) / .5, 0, 1)
        scoop = 1 - .012 * np.exp(-t * 16)          # the note finds its pitch as the breath does
        ph = 2 * np.pi * np.cumsum(f * vib * scoop) / SR
        x = np.sin(ph) + .34 * np.sin(2 * ph + .4) + .10 * np.sin(3 * ph) + (.02 if pipes else .05) * np.sin(4 * ph)
        breath = band(r.normal(0, 1, (len(t), 1)), f * 1.6, 7500)[:, 0]
        chiff = breath * ((.55 if pipes else .30) * np.exp(-t * 22) + .055)
        env = np.clip(t / (.035 if pipes else .07), 0, 1) ** .7 * np.clip((dur + .10 - t) / .16, 0, 1) ** 1.3
        env *= 1 + .10 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .28) / .5, 0, 1)
        return (x * .62 + chiff) * env * vel
    def pluck(dur, f, vel=1.):
        t = t_of(secs(dur)); x = sum(np.sin(2 * np.pi * f * k * t + .3 * k) * np.exp(-t * (4 + 3 * k)) / k ** 1.15 for k in range(1, 9))
        return (x + band(r.normal(0, 1, (len(t), 1)), 2500, 9000)[:, 0] * .20 * np.exp(-t * 90)) * vel
    def pad(dur, notes, vel=.16):
        t = t_of(secs(dur + .4)); x = np.zeros((len(t), 2))
        for midi in notes:
            for c, det in enumerate((-4, 5)):
                f = hz(midi) * 2 ** (det / 1200)
                x[:, c] += sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.9 for k in range(1, 7))
        return x * (np.clip(t / .5, 0, 1) * np.clip((dur + .35 - t) / .6, 0, 1))[:, None] * vel / len(notes)
    chords = [(45, (57, 60, 64)), (41, (53, 57, 60)), (48, (55, 60, 64)), (43, (55, 59, 62)),
              (45, (57, 60, 64)), (41, (53, 57, 60)), (45, (57, 60, 64)), (40, (52, 56, 59))] * 2
    for bar, (root, notes) in enumerate(chords):
        at = bar * 4 * beat; add(at, pad(4 * beat, notes))
        for b in range(4):
            midi = root + (0 if b % 2 == 0 else 7); t = t_of(secs(beat * 1.05))
            add(at + b * beat, (np.sin(2 * np.pi * hz(midi) * t) + .35 * np.sin(4 * np.pi * hz(midi) * t)) * np.clip(t / .012, 0, 1) * np.exp(-t * 3.2) * .50, .5)
        for e in range(8):      # charango, down and up, never quite on the beat
            when = at + e * beat / 2 + r.normal(0, .006)
            for i, midi in enumerate(notes + (notes[0] + 12,)):
                add(when + i * .011 * (1 if e % 2 == 0 else -1), pluck(.5, hz(midi + 12), .16 if e % 2 else .24), .38 if e % 2 else .62)
        for b, how in ((0, 1.), (1.5, .45), (2, .9), (3, .6), (3.5, .4)):   # the bombo
            t = t_of(secs(.42)); f = 92 * np.exp(-t * 7) + 48
            add(at + b * beat, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + band(r.normal(0, 1, (len(t), 1)), 300, 1800)[:, 0] * .35 * np.exp(-t * 55)) * how * .85, .5)
        for e in range(16):     # shaker and a rim on the back beat
            t = t_of(secs(.09)); add(at + e * beat / 4, band(r.normal(0, 1, (len(t), 1)), 5200, 11000)[:, 0] * np.exp(-t * 60) * (.20 if e % 2 else .11), .66)
        for b in (1, 3):
            t = t_of(secs(.16)); add(at + b * beat, band(r.normal(0, 1, (len(t), 1)), 1400, 6500)[:, 0] * np.exp(-t * 42) * .30 + np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 80) * .12, .44)
    # (bar, beat, midi, beats)  a sixteen bar tune that climbs, answers itself and comes home
    tune = [(0,0,76,1.5),(0,2,74,.5),(0,2.5,72,1.5),(1,0,74,1),(1,1.5,76,.5),(1,2,79,2),(2,0,76,1.5),(2,2,74,.5),(2,2.5,72,1),
            (2,3.5,74,.5),(3,0,71,3),(4,0,72,1),(4,1,74,1),(4,2,76,1.5),(4,3.5,79,.5),(5,0,81,2.5),(5,3,79,1),(6,0,76,1.5),
            (6,2,74,.5),(6,2.5,76,1.5),(7,0,68,1),(7,1.5,71,.5),(7,2,76,2),(8,0,81,1.5),(8,2,79,.5),(8,2.5,76,1.5),(9,0,79,1),
            (9,1.5,81,.5),(9,2,84,2),(10,0,81,1.5),(10,2,79,.5),(10,2.5,76,1),(10,3.5,74,.5),(11,0,74,3),(12,0,72,1),(12,1,74,1),
            (12,2,76,1.5),(12,3.5,74,.5),(13,0,72,2),(13,2,74,1),(13,3,71,1),(14,0,69,2.5),(14,3,72,1),(15,0,69,4)]
    for bar, b, midi, dur in tune:
        at = (bar * 4 + b) * beat + r.normal(0, .012); vel = .92 if dur >= 1.5 else .78
        if dur >= 1.5: add(at - .085, flute(.10, hz(midi - 2), .38), .5)     # a grace note into the long ones
        add(at, flute(dur * beat * .97, hz(midi), vel), .5)
        if bar >= 8: add(at + .012, flute(dur * beat * .95, hz(midi - 12), .34, pipes=True), .36)
        if bar >= 8 and dur >= 1: add(at + .02, flute(dur * beat * .9, hz(midi - 5), .16, pipes=True), .64)
    x = shape(mix_, low=8200, high=62)       # small speakers, and a flute over them
    def loop_file(y, how):
        out = y[:n].copy()
        if len(y) > n: out[:len(y) - n] += y[n:]
        out = level(np.tanh(level(out, .34) * 1.4) / 1.4, how); k = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
        out[:k] *= w; out[-k:] *= w[::-1]; return out
    return {'pan_flute_close.ogg': loop_file(room(x, wet=.30, seconds=2.6), .17),
            'pan_flute_far.ogg': loop_file(shape(room(x, wet=1.0, seconds=3.8), low=2400), .17)}
