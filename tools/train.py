# One subway car and one sliding door leaf, built from both sides of the wall.
#   blender -b --python tools/train.py -- TEXTURE_DIR OUT_DIR [samples]
# The car runs d 0 to 18.4 with its floor at h 0. The leaf is centred on x 0 and spans d 0 to 0.65,
# rubber meeting edge at d 0.65, so the game can place it sixteen times and turn it round for the other half.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
L = 18.4; DOORS = (2.3, 6.9, 11.5, 16.1); WIN = ((.30, .94), (3.78, 5.42), (8.38, 10.02), (12.98, 14.62), (17.46, 18.10)); WH = (.86, 1.66)
GLOW = {'lamp': ((1, .95, .86), 22), 'car_sign': (None, .35), 'car_ads': (None, .12)}   # the platform's lamps, colour and strength

def Q(r, P, U, W, toward, m, uv, den=30):   # a rectangle that faces the way we say, whatever order its corners came in
    P, U, W = V(*P), V(*U), V(*W)
    if np.dot(np.cross(U, W), V(*toward)) < 0: P, U = P + U, -U; a, b, c = uv; uv = ((a[0] + b[0], a[1] + b[1]), (-b[0], -b[1]), c)
    r.quad(tuple(P), tuple(U), tuple(W), m, uv, den)
def side(r, x, d0, d1, h0, h1, n, m, ua, ub, va, vb, den=32): Q(r, (x, d0, h0), (0, d1 - d0, 0), (0, 0, h1 - h0), (n, 0, 0), m, ((ua, va), (ub - ua, 0), (0, vb - va)), den)
def end(r, d, x0, x1, h0, h1, n, m, ua, ub, va, vb, den=30): Q(r, (x0, d, h0), (x1 - x0, 0, 0), (0, 0, h1 - h0), (0, n, 0), m, ((ua, va), (ub - ua, 0), (0, vb - va)), den)
def bx(r, s, a, b, d0, d1, h0, h1, m, sc=1.0, skip='', den=18): lo, hi = sorted((s * a, s * b)); r.box(lo, hi, d0, d1, h0, h1, m, sc, skip, den)
def steel_v(h): return 1 - (h + .12) / 2.20
def wall_v(h): return 1 - h / 2.12
def rect(x, y, w, h): return x / 1024, (x + w) / 1024, (y + h) / 512, y / 512     # a piece of car_sign: left, right, bottom, top
SIGNS = {'dest': rect(0, 0, 640, 140), 'num': rect(650, 0, 370, 140), 'door': rect(0, 140, 640, 100), 'gap': rect(640, 140, 160, 160),
         'call': rect(800, 140, 224, 200), 'roundel': rect(0, 242, 200, 196), 'map': rect(200, 240, 440, 272), 'rules': rect(640, 340, 384, 172)}
def decal(r, x, d0, d1, h0, h1, n, name, den=14):   # print that reads the right way from the side it faces
    a, b, va, vb = SIGNS[name]; side(r, x, d0, d1, h0, h1, n, 'car_sign', a if n > 0 else b, b if n > 0 else a, va, vb, den)
def decal_end(r, d, x0, x1, h0, h1, n, name):
    a, b, va, vb = SIGNS[name]; end(r, d, x0, x1, h0, h1, n, 'car_sign', b if n > 0 else a, a if n > 0 else b, va, vb, 14)

R = Room(1.0)
for s in (1, -1):
    holes = sorted([(c - .65, c + .65, 0., 1.98, 'door') for c in DOORS] + [(a, b, WH[0], WH[1], 'win') for a, b in WIN])
    panels, at = [], 0.
    for d0, d1, h0, h1, k in holes:
        if d0 > at: panels.append((at, d0, None, None))
        panels.append((d0, d1, h0, h1)); at = d1
    if at < L: panels.append((at, L, None, None))
    for d0, d1, h0, h1 in panels:                    # outer skin and inner lining, 9 cm apart, with the holes left out of both
        spans = [(-.12, 2.08)] if h0 is None else ([(h1, 2.08)] if h0 == 0 else [(-.12, h0), (h1, 2.08)])
        for a, b in spans: side(R, s * 1.50, d0, d1, a, b, s, 'car_steel', d0 / 2.3, d1 / 2.3, steel_v(a), steel_v(b), 34)
        spans = [(0., 2.06)] if h0 is None else ([(h1, 2.06)] if h0 == 0 else [(0., h0), (h1, 2.06)])
        for a, b in spans: side(R, s * 1.41, d0, d1, a, b, -s, 'car_wall', d0 / 2.3, d1 / 2.3, wall_v(a), wall_v(b), 34)
    for d0, d1, h0, h1, k in holes:
        m = 'brushed' if k == 'door' else 'car_dark'
        for dd, n in ((d0, 1), (d1, -1)): Q(R, (s * 1.41, dd, h0), (s * .09, 0, 0), (0, 0, h1 - h0), (0, n, 0), m, ((0, 0), (.2, 0), (0, 2)), 22)
        Q(R, (s * 1.41, d0, h1), (s * .09, 0, 0), (0, d1 - d0, 0), (0, 0, -1), m, ((0, 0), (.2, 0), (0, 2)), 22)
        if k == 'win':
            Q(R, (s * 1.41, d0, h0), (s * .09, 0, 0), (0, d1 - d0, 0), (0, 0, 1), 'car_dark', ((0, 0), (.2, 0), (0, 2)), 22)
            for x, n, g, mm in ((s * 1.503, s, .048, 'car_dark'), (s * 1.407, -s, .034, 'brushed')):   # rubber gasket out, metal sash in
                side(R, x, d0 - .012, d1 + .012, h1 - g, h1 + .012, n, mm, 0, 2, 0, .2, 18); side(R, x, d0 - .012, d1 + .012, h0 - .012, h0 + g, n, mm, 0, 2, 0, .2, 18)
                side(R, x, d0 - .012, d0 + g, h0, h1, n, mm, 0, .2, 0, 2, 18); side(R, x, d1 - g, d1 + .012, h0, h1, n, mm, 0, .2, 0, 2, 18)
            if d1 - d0 > 1.2: bx(R, s, 1.425, 1.49, (d0 + d1) / 2 - .026, (d0 + d1) / 2 + .026, h0, h1, 'car_dark', .4, 'h+h-', 18)
        else:
            bx(R, s, 1.46, 1.508, d0 - .10, d1 + .10, 1.975, 2.075, 'brushed', .7, 'h+', 18)             # door track, outside and in
            bx(R, s, 1.355, 1.42, d0 - .07, d1 + .07, 1.975, 2.10, 'brushed', .7, 'h+', 18)
            decal(R, s * 1.352, d0 + .10, d1 - .10, 2.005, 2.085, -s, 'door')
            bx(R, s, 1.36, 1.505, d0 - .015, d1 + .015, -.025, .007, 'brushed', .35, '', 24)           # threshold plate
            for dd in (d0, d1): bx(R, s, 1.42, 1.50, dd - .018, dd + .018, 0, 1.98, 'car_dark', .3, 'h+h-', 14)
    # destination box, car numbers, roundel
    bx(R, s, 1.46, 1.512, 8.62, 9.78, 1.815, 2.045, 'car_dark', .5, 'h+', 14); decal(R, s * 1.514, 8.66, 9.74, 1.83, 2.03, s, 'dest')
    for d in (.62, 17.78): decal(R, s * 1.504, d - .30, d + .30, 1.815, 2.03, s, 'num')
    decal(R, s * 1.504, 1.08, 1.38, 1.10, 1.40, s, 'roundel'); decal(R, s * 1.504, 17.02, 17.32, 1.10, 1.40, s, 'roundel')
    # ad cards above the windows
    segs = [(.10, 1.57, 3), (3.03, 6.17, 0), (7.63, 10.77, 1), (12.23, 15.37, 2), (16.83, 18.30, 3)]
    for d0, d1, row in segs:
        if row < 3 and s < 0: row = (row + 1) % 3
        bx(R, s, 1.400, 1.414, d0, d1, 1.698, 2.002, 'car_dark', .6, 'h+h-', 12)
        side(R, s * 1.398, d0, d1, 1.70, 2.00, -s, 'car_ads', 0 if s < 0 else 1, 1 if s < 0 else 0, (row + 1) / 4, row / 4, 26)
    bx(R, s, 1.46, 1.508, 0, L, 2.055, 2.095, 'brushed', .8, 'd+d-', 10)                              # gutter along the roof edge

# benches: bucket seats between the doors, orange with every third one yellow
BENCH = [(.14, 1.53, 3), (3.07, 6.13, 7), (7.67, 10.73, 7), (12.27, 15.33, 7), (16.87, 18.26, 3)]
for s in (1, -1):
    count = 0
    for d0, d1, k in BENCH:
        bx(R, s, 1.07, 1.405, d0 + .03, d1 - .03, .025, .365, 'brushed', .8, '', 16)
        R.tube((s * 1.365, d0, .965), 'd', .014, d1 - d0, 'brushed', 6, 10)
        for i in range(k):
            a = d0 + (d1 - d0) * i / k + .008; b = d0 + (d1 - d0) * (i + 1) / k - .008; u = .5 if (count + i) % 3 == 1 else 0.
            Q(R, (s * 1.295, a, .44), (0, b - a, 0), (s * .040, 0, .24), (-s, 0, .25), 'car_seat', ((u, .625), (.5, 0), (0, -.30)), 30)
            Q(R, (s * 1.335, a, .68), (0, b - a, 0), (s * .050, 0, .25), (-s, 0, .25), 'car_seat', ((u, .325), (.5, 0), (0, -.325)), 30)
            Q(R, (s * 1.305, a, .478), (0, b - a, 0), (-s * .24, 0, -.017), (0, 0, 1), 'car_seat', ((u, .625), (.5, 0), (0, .22)), 30)
            Q(R, (s * 1.065, a, .461), (0, b - a, 0), (-s * .15, 0, -.006), (0, 0, 1), 'car_seat', ((u, .845), (.5, 0), (0, .155)), 30)
            Q(R, (s * .915, a, .446), (0, b - a, 0), (-s * .012, 0, -.078), (-s, 0, 0), 'car_seat', ((u, .94), (.5, 0), (0, .06)), 16)
        count += k

# floor, ceiling and coves, in 2.3 m lengths
for i in range(8):
    d = i * 2.3
    Q(R, (-1.41, d, 0), (2.82, 0, 0), (0, 2.3, 0), (0, 0, 1), 'car_floor', ((0, 0), (1, 0), (0, 1)), 34)
    Q(R, (-1.17, d, 2.16), (2.34, 0, 0), (0, 2.3, 0), (0, 0, -1), 'car_ceiling', ((0, 0), (1, 0), (0, 1)), 26)
    for s in (1, -1):
        for (x0, h0), (x1, h1) in (((1.41, 2.06), (1.315, 2.125)), ((1.315, 2.125), (1.17, 2.16))):
            Q(R, (s * x0, d, h0), (0, 2.3, 0), (s * (x1 - x0), 0, h1 - h0), (-s, 0, -1), 'car_wall', ((d / 2.3, .06), (1, 0), (0, -.04)), 18)
# two rows of ceiling lamps
for s in (1, -1):
    for i in range(8):
        d = i * 2.3 + .50; R.box(s * .65 - .085, s * .65 + .085, d, d + 1.30, 2.122, 2.158, 'lamp', 1, 'h+', 8)
# poles and grab bars
for s in (1, -1):
    R.tube((s * .55, .35, 2.025), 'd', .016, L - .7, 'brushed', 8, 8)
    for i in range(8): R.tube((s * .55, 1.15 + i * 2.3, 2.025), 'h', .010, .135, 'brushed', 6, 8)
    for c in DOORS:
        for e in (-.74, .74): R.tube((s * .98, c + e, 0), 'h', .017, 2.16, 'brushed', 8, 12); R.tube((s * .98, c + e, 0), 'h', .048, .018, 'brushed', 6, 6)
for d in (4.6, 9.2, 13.8):
    R.tube((0, d, 0), 'h', .019, 2.16, 'brushed', 8, 12); R.tube((0, d, 0), 'h', .055, .018, 'brushed', 6, 6)
    R.tube((-.55, d, 2.025), 'x', .014, 1.10, 'brushed', 8, 8)

# ends: recessed wall, black diaphragm, closed end door with a real window, map and crew call inside
for e in (0, 1):
    n = 1 if e else -1; xo, xi = (L - .06, L - .14) if e else (.06, .14); xd = L - .10 if e else .10
    for d, nn, m, den in ((xo, n, 'car_steel', 28), (xi, -n, 'car_wall', 30)):
        vv = steel_v if m == 'car_steel' else wall_v
        for x0, x1, h0, h1 in ((-1.5, -.38, -.12 if m == 'car_steel' else 0, 2.20), (.38, 1.5, -.12 if m == 'car_steel' else 0, 2.20), (-.38, .38, 1.98, 2.20)):
            end(R, d, x0, x1, h0, min(h1, 2.08 if m == 'car_steel' else 2.16), nn, m, (x0 + 1.5) / 2.3, (x1 + 1.5) / 2.3, vv(h0), vv(min(h1, 2.08 if m == 'car_steel' else 2.16)), den)
    for x, nn in ((-.38, 1), (.38, -1)): Q(R, (x, xo, 0), (0, xi - xo, 0), (0, 0, 1.98), (nn, 0, 0), 'brushed', ((0, 0), (.2, 0), (0, 2)), 16)
    for d, nn in ((xd + n * .026, n), (xd - n * .026, -n)):      # the door slab itself
        for x0, x1, h0, h1 in ((-.38, -.17, 0, 1.98), (.17, .38, 0, 1.98), (-.17, .17, 0, 1.02), (-.17, .17, 1.58, 1.98)):
            end(R, d, x0, x1, h0, h1, nn, 'car_door', (x0 + .38) / .76, (x1 + .38) / .76, 1 - h0 / 1.98, 1 - h1 / 1.98, 28)
        gg = .04; dd = d + nn * .004
        end(R, dd, -.185, .185, 1.58 - gg, 1.595, nn, 'car_dark', 0, 1, 0, .2, 12); end(R, dd, -.185, .185, 1.005, 1.02 + gg, nn, 'car_dark', 0, 1, 0, .2, 12)
        end(R, dd, -.185, -.17 + gg, 1.02, 1.58, nn, 'car_dark', 0, .2, 0, 1, 12); end(R, dd, .17 - gg, .185, 1.02, 1.58, nn, 'car_dark', 0, .2, 0, 1, 12)
    for x, nn in ((-.17, 1), (.17, -1)): Q(R, (x, xd - .026, 1.02), (0, .052, 0), (0, 0, .56), (nn, 0, 0), 'car_dark', ((0, 0), (.2, 0), (0, 1)), 14)
    for h, nn in ((1.02, 1), (1.58, -1)): Q(R, (-.17, xd - .026, h), (.34, 0, 0), (0, .052, 0), (0, 0, nn), 'car_dark', ((0, 0), (1, 0), (0, .2)), 14)
    lo, hi = sorted((xo - n * .055, xo + n * .01))               # diaphragm standing proud of the recessed end
    for x0, x1, h0, h1 in ((-.68, -.56, -.05, 2.18), (.56, .68, -.05, 2.18), (-.68, .68, 2.06, 2.18)):
        R.box(x0, x1, lo, hi, h0, h1, 'car_dark', .5, '', 14)
    R.tube((.30, xi - n * .07, .82), 'h', .013, .42, 'brushed', 8, 10)   # door pull inside
    decal_end(R, xi - n * .006, -.98, -.48, 1.22, 1.53, -n, 'map'); decal_end(R, xi - n * .006, .50, .92, 1.30, 1.49, -n, 'rules')
    decal_end(R, xi - n * .006, .58, .82, .92, 1.13, -n, 'call')
    for s in (1, -1): R.box(s * 1.24 - .055, s * 1.24 + .055, lo, hi, 1.90, 2.02, 'car_dark', .3, '', 8)

# rounded roof, air conditioning, and the dark underframe with bogies
PROF = [(1.50, 2.08), (1.485, 2.25), (1.425, 2.41), (1.31, 2.54), (1.10, 2.64), (.78, 2.71), (.38, 2.74), (0., 2.75)]
for i in range(8):
    d = i * 2.3
    for s in (1, -1):
        for (x0, h0), (x1, h1) in zip(PROF, PROF[1:]):
            Q(R, (s * x0, d, h0), (0, 2.3, 0), (s * (x1 - x0), 0, h1 - h0), (s * .6, 0, 1), 'car_roof', ((0, x0 / 2), (1, 0), (0, (x1 - x0) / 2)), 14)
            for e, n in ((0, -1), (L, 1)):                        # end cap, carried down behind the end wall
                if i == 0: Q(R, (s * x0, e + n * .004, h0), (s * (x1 - x0), 0, h1 - h0), (0, 0, -.30), (0, n, 0), 'car_roof', ((x0 / 2, 0), ((x1 - x0) / 2, 0), (0, .3)), 12)
for d in (2.6, 12.2):
    R.box(-.82, .82, d, d + 3.4, 2.66, 2.775, 'car_roof', 1.4, 'h-', 12)
    for k in range(3): R.box(-.55, .55, d + .35 + k * 1.05, d + 1.05 + k * 1.05, 2.77, 2.785, 'car_dark', .8, 'h-', 8)
for s in (1, -1):
    for i in range(8): side(R, s * 1.36, i * 2.3, i * 2.3 + 2.3, -.52, -.10, s, 'car_dark', i, i + 2, 0, .6, 12)
    bx(R, s, 1.10, 1.36, 0, L, -.56, -.50, 'car_dark', 1.2, 'd+d-', 8)
Q(R, (-1.36, 0, -.12), (2.72, 0, 0), (0, L, 0), (0, 0, -1), 'car_dark', ((0, 0), (2, 0), (0, 8)), 6)
for d0, d1 in ((5.4, 8.2), (8.6, 10.4), (10.8, 13.0)): R.box(-.95, .95, d0, d1, -.78, -.18, 'car_dark', 1.0, 'h+', 10)
for c in (3.1, 15.3):
    for s in (1, -1):
        bx(R, s, .84, .94, c - 1.30, c + 1.30, -.74, -.40, 'car_dark', .7, 'h+', 10)
        for d in (c - 1.05, c + 1.05): R.tube((s * .72 - .055, d, -.60), 'x', .40, .11, 'car_dark', 10, 10)
    for d in (c - 1.05, c + 1.05): R.tube((-.72, d, -.60), 'x', .065, 1.44, 'car_dark', 8, 6)
    R.box(-.55, .55, c - .45, c + .45, -.80, -.30, 'car_dark', .8, '', 8)

# ---- one door leaf. Stainless both faces, like the real thing, so turning it round still looks right.
LF = Room(1.0); WW = (.16, .52, .95, 1.66)
for s in (1, -1):
    for d0, d1, h0, h1 in ((0, WW[0], 0, 1.98), (WW[1], .65, 0, 1.98), (WW[0], WW[1], 0, WW[2]), (WW[0], WW[1], WW[3], 1.98)):
        side(LF, s * .0175, d0, d1, h0, h1, s, 'car_door', d0 / .65, d1 / .65, 1 - h0 / 1.98, 1 - h1 / 1.98, 44)
    g = .045
    side(LF, s * .0205, WW[0] - .012, WW[1] + .012, WW[3] - g, WW[3] + .012, s, 'car_dark', 0, 1, 0, .2, 20); side(LF, s * .0205, WW[0] - .012, WW[1] + .012, WW[2] - .012, WW[2] + g, s, 'car_dark', 0, 1, 0, .2, 20)
    side(LF, s * .0205, WW[0] - .012, WW[0] + g, WW[2], WW[3], s, 'car_dark', 0, .2, 0, 1, 20); side(LF, s * .0205, WW[1] - g, WW[1] + .012, WW[2], WW[3], s, 'car_dark', 0, .2, 0, 1, 20)
    decal(LF, s * .0205, .035, .135, 1.24, 1.40, s, 'gap')
    LF.box(min(s * .0175, s * .024), max(s * .0175, s * .024), .055, .085, .86, 1.18, 'car_dark', .3, 'h+h-', 12)   # finger pull
for dd, n in ((WW[0], 1), (WW[1], -1)): Q(LF, (-.0175, dd, WW[2]), (.035, 0, 0), (0, 0, WW[3] - WW[2]), (0, n, 0), 'car_dark', ((0, 0), (.2, 0), (0, 1)), 20)
for h, n in ((WW[2], 1), (WW[3], -1)): Q(LF, (-.0175, WW[0], h), (.035, 0, 0), (0, WW[1] - WW[0], 0), (0, 0, n), 'car_dark', ((0, 0), (.2, 0), (0, 1)), 20)
LF.box(-.023, .023, .618, .65, 0, 1.98, 'car_dark', .3, 'h+h-', 20)      # rubber meeting edge
LF.box(-.0175, .0175, 0, .012, 0, 1.98, 'brushed', .3, 'h+h-', 14)
LF.box(-.0175, .0175, 0, .65, 1.965, 1.98, 'brushed', .3, '', 10); LF.box(-.0175, .0175, 0, .65, 0, .022, 'car_dark', .3, '', 10)

def platform():
    """A temporary station on both sides, for light only. It never goes in the car file."""
    E = Room(.72); H = 3.05; d0, d1 = -.1, L + .1
    Q(E, (-1.58, d0, -1.05), (3.16, 0, 0), (0, d1 - d0, 0), (0, 0, 1), 'dark', ((0, 0), (2, 0), (0, 8)), 10)
    for i in range(24): E.box(-1.18, 1.18, i * .78, i * .78 + .24, -1.05, -1.0, 'dark', 1, 'h-', 6)
    for s in (1, -1):
        E.box(s * .72 - .035, s * .72 + .035, d0, d1, -1.0, -.93, 'steel', .5, 'd+d-h-', 8)
        for i in range(4):
            d = d0 + i * 4.65
            Q(E, (s * 2.12, d, 0), (s * 4.48, 0, 0), (0, 4.65, 0), (0, 0, 1), 'floor', ((0, 0), (1, 0), (0, 1)), 22)
            Q(E, (s * 1.58, d, .004), (s * .54, 0, 0), (0, 4.65, 0), (0, 0, 1), 'strip', ((0, 0), (.87, 0), (0, 7.5)), 22)
            side(E, s * 6.6, d, d + 4.65, 0, H, -s, 'wall_b' if i == 1 else 'wall_a', 1 if s > 0 else 0, 0 if s > 0 else 1, 1, 0, 24)
            Q(E, (s * 1.58, d, H), (s * 5.02, 0, 0), (0, 4.65, 0), (0, 0, -1), 'ceiling', ((0, 0), (1.6, 0), (0, 1.5)), 14)
        side(E, s * 1.58, d0, d1, -1.15, .004, -s, 'dark', 0, 8, 0, .6, 10)
        for d in (3.4, 12.6):
            bx(E, s, 6.52, 6.6, d, d + 1.15, .80, 2.30, 'steel', 1, '', 10)
            side(E, s * 6.515, d + .05, d + 1.10, .85, 2.25, -s, 'poster_0' if d < 6 else 'poster_1', 1 if s > 0 else 0, 0 if s > 0 else 1, 1, 0, 16)
        for i in range(5):
            d = i * 4.65
            if 0 < d < L: bx(E, s, 4.56, 4.84, d - .14, d + .14, 0, H - .3, 'green', 1.0, 'h+h-', 18)
        for x in (2.6, 5.1):
            for i in range(8):
                d = i * 2.325 + 1.1; z = H - .40
                E.box(s * x - .06, s * x + .06, d - .62, d + .62, z, z + .055, 'lamp', 1, 'h+', 8); E.box(s * x - .085, s * x + .085, d - .64, d + .64, z + .055, z + .09, 'steel', 1, '', 10)
                for q in (-.4, .4): E.tube((s * x, d + q, z + .09), 'h', .012, H - z - .09, 'steel', 5, 6)
        for d in (4.65, 13.95):
            w, z = 1.42, 2.10
            for n in (1, -1): Q(E, (s * 3.7 - w / 2, d + n * .026, z), (w, 0, 0), (0, 0, .50), (0, n, 0), 'sign_up', ((1 if n > 0 else 0, 1), (-1 if n > 0 else 1, 0), (0, -1)), 20)
            E.box(s * 3.7 - w / 2, s * 3.7 + w / 2, d - .025, d + .025, z, z + .50, 'dark', 1, 'd+d-', 10)
            for q in (-.5, .5): E.tube((s * 3.7 + q, d, z + .50), 'h', .011, H - z - .50, 'steel', 5, 6)
    Q(E, (-1.58, d0, H + .35), (3.16, 0, 0), (0, d1 - d0, 0), (0, 0, -1), 'ceiling', ((0, 0), (1, 0), (0, 6)), 8)
    return E

def booth():
    """The same light on both faces of the leaf, because the game turns it round."""
    E = Room(.72)
    Q(E, (-3, -1.2, 0), (6, 0, 0), (0, 3.1, 0), (0, 0, 1), 'car_floor', ((0, 0), (2, 0), (0, 1)), 10)
    Q(E, (-3, -1.2, 2.35), (6, 0, 0), (0, 3.1, 0), (0, 0, -1), 'car_ceiling', ((0, 0), (2, 0), (0, 1)), 10)
    for s in (1, -1):
        side(E, s * 3, -1.2, 1.9, 0, 2.35, -s, 'car_wall', 0, 1.3, 1, 0, 10)
        for x in (1.25, 2.45): E.box(s * x - .055, s * x + .055, -.35, 1.0, 2.24, 2.30, 'lamp', 1, 'h+', 8)
    for d, n in ((-1.2, 1), (1.9, -1)): end(E, d, -3, 3, 0, 2.35, n, 'car_wall', 0, 2.6, 1, 0, 10)
    return E

sc = start(SPP); ENV, BOOTH = platform(), booth()
for r, w in ((R, 1024), (LF, 256), (ENV, 1024), (BOOTH, 256)): r.pack(w)
car, leaf, env, booth_o = (add_room(sc, n, r, TEX, GLOW, {}, True) for n, r in (('car', R), ('leaf', LF), ('env', ENV), ('booth', BOOTH)))
copies = []
for s in (1, -1):                       # doors shut while the car bakes, so the inside is lit by its own lamps
    for c in DOORS: copies += [copy_at(sc, leaf[0], s * 1.455, c - .65), copy_at(sc, leaf[0], s * 1.455, c + .65, math.pi)]
bpy.context.view_layer.update()
for o, off in ((leaf[0], True), (booth_o[0], True), (car[0], False), (env[0], False)): o.hide_render = off
bake(sc, car[0], SPP); write(OUT + '/car.room', R, finish(R, car[1]))
for o in copies + [car[0], env[0]]: o.hide_render = True
leaf[0].hide_render = booth_o[0].hide_render = False; bpy.context.view_layer.update()
bake(sc, leaf[0], SPP); write(OUT + '/car_leaf.room', LF, finish(LF, leaf[1]))
print('triangles: car %d, leaf %d, a whole car with sixteen leaves %d' % (len(R.q) * 2, len(LF.q) * 2, len(R.q) * 2 + 16 * len(LF.q) * 2))
