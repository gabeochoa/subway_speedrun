# The three kinds of subway car that stop at Union Sq, built from both sides of the wall, with a door leaf and a front for each.
#   blender -b --python tools/train.py -- TEXTURE_DIR OUT_DIR [samples] [r160 r68 r142]
# A car runs from d 0 with its floor at h 0.  A leaf is centred on x 0 and spans d 0 to 0.65, rubber edge last, so the game
# can turn it round for the other half.  A front looks toward -d and stands at the end of the first car.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from cars import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200; ONLY = A[3:] or list(CARS)
if set(ONLY) - set(CARS): sys.exit('no car is called ' + ' '.join(sorted(set(ONLY) - set(CARS))))
GLOW = {'lamp': ((1, .96, .88), 20), 'car_led': (None, .35), 'car_ads': (None, .25)}
FLOOR_TO_ROOF, WALL = 2.08, .09

def Q(r, P, U, W, toward, m, uv, den=30):   # a rectangle that faces the way we say, whatever order its corners came in
    P, U, W = V(*P), V(*U), V(*W)
    if np.dot(np.cross(U, W), V(*toward)) < 0: P, U = P + U, -U; a, b, c = uv; uv = ((a[0] + b[0], a[1] + b[1]), (-b[0], -b[1]), c)
    r.quad(tuple(P), tuple(U), tuple(W), m, uv, den)
def side(r, x, d0, d1, h0, h1, n, m, ua, ub, va, vb, den=32): Q(r, (x, d0, h0), (0, d1 - d0, 0), (0, 0, h1 - h0), (n, 0, 0), m, ((ua, va), (ub - ua, 0), (0, vb - va)), den)
def end(r, d, x0, x1, h0, h1, n, m, ua, ub, va, vb, den=30): Q(r, (x0, d, h0), (x1 - x0, 0, 0), (0, 0, h1 - h0), (0, n, 0), m, ((ua, va), (ub - ua, 0), (0, vb - va)), den)
def bx(r, s, a, b, d0, d1, h0, h1, m, sc=1.0, skip='', den=18): lo, hi = sorted((s * a, s * b)); r.box(lo, hi, d0, d1, h0, h1, m, sc, skip, den)
OUTSIDE, INSIDE, LEAF = (lambda d, h: (d / 2.3, 1 - (h + .12) / 2.20)), (lambda d, h: (d / 2.3, 1 - h / 2.12)), (lambda d, h: (d / .65, 1 - h / 1.98))
def skin(r, x, n, m, uv, d0, d1, h0, h1, den=32):
    if d1 - d0 > 1e-4 and h1 - h0 > 1e-4: a, b = uv(d0, h0), uv(d1, h1); side(r, x, d0, d1, h0, h1, n, m, a[0], b[0], a[1], b[1], den)
def fill_corners(r, x, n, m, uv, d0, d1, h0, h1, R, k=5, top=True, bottom=True):
    """Rounds off a square hole."""
    for i in range(k):
        y = R * (i + .5) / k; w = R - math.sqrt(R * R - (R - y) ** 2); a, b = R * i / k, R * (i + 1) / k
        for lo, hi, on in ((h0 + a, h0 + b, bottom), (h1 - b, h1 - a, top)):
            if on: skin(r, x, n, m, uv, d0, d0 + w, lo, hi, 22); skin(r, x, n, m, uv, d1 - w, d1, lo, hi, 22)
def outline(d0, d1, h0, h1, R, k=5, open_bottom=False):
    """Points round a rounded window, in order."""
    c = [(d1 - R, h1 - R, 0), (d0 + R, h1 - R, 90), (d0 + R, h0 + R, 180), (d1 - R, h0 + R, 270)]; p = []
    for a, b, t in c[:2] if open_bottom else c: p += [(a + R * math.cos(math.radians(t + 90 * i / k)), b + R * math.sin(math.radians(t + 90 * i / k))) for i in range(k + 1)]
    return [(d1, h0), *p, (d0, h0)] if open_bottom else [*p, p[0]]
def ring(r, x, n, m, path, w, den=16, lift=.006):
    """A flat metal frame that follows the edge of a hole, w wide, half on the wall and half over the hole."""
    for (a, b), (c, d) in zip(path, path[1:]):
        t = V(c - a, d - b); ln = np.linalg.norm(t)
        if ln < 1e-5: continue
        t = t / ln; g = V(-t[1], t[0]) * w / 2; o = min(.004, ln * .1) if ln < .1 else 0.; Q(r, (x + n * lift, a - g[0] - t[0] * o, b - g[1] - t[1] * o), (0, t[0] * (ln + 2 * o), t[1] * (ln + 2 * o)), (0, 2 * g[0], 2 * g[1]), (n, 0, 0), m, ((0, 0), (ln, 0), (0, w)), den)
def pane(r, x, n, d0, d1, h0, h1, name, edge, lift=.008):
    """A metal frame round a window, as one picture with a hole in it."""
    side(r, x + n * lift, d0 - edge, d1 + edge, h0 - edge, h1 + edge, n, name, 0, 1, 1, 0, 24)
def glass(r, x, d0, d1, h0, h1):
    for n in (1, -1): side(r, x + n * .001, d0, d1, h0, h1, n, 'glass', 0, 1, 1, 0, 1)
# From the edge of a seat to the top of its back: metres out from the wall, height, and how far down the picture that is.
SEAT = [(.468, .385, .985), (.476, .425, .955), (.462, .448, .92), (.42, .455, .875), (.33, .447, .78), (.24, .441, .70), (.175, .446, .645), (.135, .472, .615), (.112, .53, .555), (.095, .62, .455), (.074, .73, .32), (.050, .83, .18), (.030, .893, .08), (.012, .912, .02)]
def seat(r, at, along, out, wide, m, u, den=28):
    """One seat.  at is the foot of the wall behind it, along runs sideways and out into the car."""
    at, along, out = V(*at), V(*along) * wide, V(*out)
    for (a, h, v), (b, k, w) in zip(SEAT, SEAT[1:]): p, q = at + out * a + V(0, 0, h), at + out * b + V(0, 0, k); n = np.cross(along, q - p); n = n if n[2] > 0 or (abs(n[2]) < 1e-6 and np.dot(n, out) > 0) else -n; Q(r, p, along, q - p, n if np.dot(n, out) + n[2] > 0 else -n, m, ((u, v), (.5, 0), (0, w - v)), den)
    for e, s in ((0., -1), (1., 1)):   # its two edges, a finger thick
        for (a, h, v), (b, k, w) in zip(SEAT[1:], SEAT[2:]): p, q = at + along * e + out * a + V(0, 0, h), at + along * e + out * b + V(0, 0, k); Q(r, p, q - p, -out * .012 - V(0, 0, .012), along * s, m, ((u + .02, v), (0, w - v), (.02, 0)), 12)
def reveal(r, x0, x1, m, path, middle, den=16):
    """The thickness of the wall, seen through a hole."""
    for (a, b), (c, d) in zip(path, path[1:]): Q(r, (x0, a, b), (x1 - x0, 0, 0), (0, c - a, d - b), (0, middle[0] - (a + c) / 2, middle[1] - (b + d) / 2), m, ((0, 0), (.2, 0), (0, 1)), den)
def uv_of(name): x, y, w, h = SIGNS[name]; return (x + 1) / SIGN_W, (x + w - 1) / SIGN_W, (y + h - 1) / SIGN_H, (y + 1) / SIGN_H
LIT = ('side', 'hang', 'ring', 'strip'); on = lambda name: 'car_led' if name in LIT else 'car_sign'
def decal(r, x, d0, d1, h0, h1, n, name, den=14, flip=False): a, b, va, vb = uv_of(name); a, b = (b, a) if flip else (a, b); side(r, x, d0, d1, h0, h1, n, on(name), a if n > 0 else b, b if n > 0 else a, va, vb, den)
def decal_end(r, d, x0, x1, h0, h1, n, name, den=14): a, b, va, vb = uv_of(name); end(r, d, x0, x1, h0, h1, n, on(name), b if n > 0 else a, a if n > 0 else b, va, vb, den)

def build(kind):
    pitch, half, doors, _ = CARS[kind]; L = pitch - BETWEEN; R = Room(1.0); out, inn = half, half - WALL; new = kind not in ('r68', 'r62', 'r62s', 'r46'); body = 'car_steel' if new else 'car_steel_r62' if kind.startswith('r62') else 'car_steel_' + kind; wall = 'car_white' if new else 'car_wall_r62' if kind.startswith('r62') else 'car_wall_r46' if kind == 'r46' else 'car_wall'; H0, H1, RAD = (.92, 1.72, .09) if kind.startswith('r62') else (.84, 1.70, .15); gaps = bays(kind)
    wide = 1.74 if kind != 'r68' else 1.62; wins = [((a + b) / 2 - .75, (a + b) / 2 + .75) for a, b in gaps] if kind.startswith('r62') else [((a + b) / 2 - wide / 2, (a + b) / 2 + wide / 2) for a, b in gaps] if new else [w for a, b in gaps for w in ((a + 1.40, a + 1.40 + wide),)]
    ends = {'r160': (), 'r68': ((.42, 1.00), (L - 1.00, L - .42)), 'r142': ((.30, .86), (L - .86, L - .30)), 'r62': ((.30, .86), (L - .86, L - .30)), 'r62s': ((.30, .86), (L - .86, L - .30))}.get(kind, ((.42, 1.00), (L - 1.00, L - .42))); signs = {'r160': (0, 2), 'r68': (0, 2), 'r142': (0, 1), 'r62': (0, 1), 'r62s': (0, 1)}.get(kind, (0, 2))
    for s in (1, -1):
        holes = sorted([(c - .65, c + .65, 0., 1.98, 'door') for c in doors] + [(a, b, H0, H1, 'win') for a, b in wins] + [(a, b, H0 - .02, H1 - .02, 'end') for a, b in ends]); at = 0.
        for x, n, m, uv, lo, hi in ((s * out, s, body, OUTSIDE, -.12, FLOOR_TO_ROOF), (s * inn, -s, wall, INSIDE, 0., 1.74)):
            at = 0.
            for d0, d1, h0, h1, k in holes + [(L, L, 0, 0, '')]: skin(R, x, n, m, uv, at, d0, lo, hi, 34); skin(R, x, n, m, uv, d0, d1, h1, hi, 34); (h0 > 0) and skin(R, x, n, m, uv, d0, d1, lo, h0, 34); at = d1
            for d0, d1, h0, h1, k in holes: fill_corners(R, x, n, m, uv, d0, d1, h0, min(h1, hi), .09 if k == 'door' else RAD, 4 if k == 'door' else 5, True, k != 'door') if h1 < hi else None
        shown = 0
        for d0, d1, h0, h1, k in holes:
            mid = ((d0 + d1) / 2, (h0 + h1) / 2)
            if k == 'door':
                p = outline(d0, d1, h0, h1, .09, 4, True); reveal(R, s * inn, s * out, 'brushed', p, mid, 20); ring(R, s * out, s, 'brushed', p, .05); bx(R, s, inn - .05, out + .005, d0 - .015, d1 + .015, -.025, .007, 'brushed', .35, '', 24)
                for a, b in ((d0 + .14, (d0 + d1) / 2 - .06), ((d0 + d1) / 2 + .06, d1 - .14)): decal(R, s * (inn - .004), a, b, 2.0, 2.07, -s, 'hold')
                continue
            p = outline(d0, d1, h0, h1, RAD); reveal(R, s * inn, s * out, 'steel', p, mid, 18); f = 'frame_end' if k == 'end' or d1 - d0 < 1 else 'frame_wide'; pane(R, s * out, s, d0, d1, h0, h1, f, .052, .010); pane(R, s * inn, -s, d0, d1, h0, h1, f, .052); glass(R, s * (out - .008), d0, d1, h0, h1)
            if kind.startswith('r62'):   # a cream molding let into the stainless, round the one wide window
                w_ = .30 if k == 'win' else .14
                for a_, b_, c_, e_ in ((d0 - w_, d1 + w_, .70, h0 + .01), (d0 - w_, d1 + w_, h1 - .01, 1.745), (d0 - w_, d0 + .01, h0, h1), (d1 - .01, d1 + w_, h0, h1)): bx(R, s, inn - .016, inn, a_, b_, c_, e_, 'car_bay_r62', .8, 'x+' if s > 0 else 'x-', 16)
            if k == 'end': continue
            i = wins.index((d0, d1)); bar = h1 - .29; not kind.startswith('r62') and bx(R, s, out - .035, out - .005, d0 + .02, d1 - .02, bar - .022, bar + .022, 'brushed', .5, '', 16)
            if i in signs and not (kind.startswith('r62') and i != (0 if s > 0 else 1)):   # where it is going. One roll sign a side on the older cars, in its cream box
                a, b, lo, hi = ((d0 + d1) / 2 - .54, (d0 + d1) / 2 + .54, 1.42, 1.695) if kind.startswith('r62') else (d0 + .05, d1 - .05, bar + .02, h1 - .012); decal(R, s * (out - .015), a, b, lo, hi, s, 'side', 40)
                if kind.startswith('r62'): bx(R, s, inn - .11, out - .02, a - .05, b + .05, lo - .035, hi + .025, 'car_bay_r62', .8, '', 14); side(R, s * (inn - .113), a + .12, b - .12, lo + .035, hi - .035, -s, 'car_dark', 0, 1, 0, .3, 14)
                else: bx(R, s, inn + .005, out - .02, a, b, lo, hi, 'car_dark', .5, '', 14)
                if shown == 0 and new: decal(R, s * (out + .003), d1 + .11, d1 + .11 + .36, h1 - .30, h1 - .04, s, 'flag') if s > 0 else decal(R, s * (out + .003), d0 - .47, d0 - .11, h1 - .30, h1 - .04, s, 'flag')
                shown += 1
        e = doors[0] - .65; plate = (.20, .78) if kind == 'r160' else (1.24, 1.72) if kind == 'r68' else (1.02, 1.50); disc = (.28, .72) if kind == 'r160' else (1.24, 1.70) if kind == 'r68' else (1.04, 1.46)
        for a, b in (plate, (L - plate[1], L - plate[0])): decal(R, s * (out + .004), a, b, 1.68, 1.68 + (b - a) * .38, s, 'num', 26)
        for a, b in (disc, (L - disc[1], L - disc[0])): side(R, s * (out + .003), a, b, 1.10, 1.10 + (b - a), s, 'frame_disc', *((0, 1) if s > 0 else (1, 0)), 1, 0, 22)
        if kind == 'r142':   # a band of red that breaks up into dots
            for a, b, f in ((.10, 1.86, s < 0), (L - 1.86, L - .10, s > 0)): decal(R, s * (out + .002), a, b, .62, .76, s, 'stripe', 14, f)
            for a, b in gaps: decal(R, s * (out + .002), a + .08, a + 1.0, .62, .76, s, 'stripe', 14, s < 0); decal(R, s * (out + .002), b - 1.0, b - .08, .62, .76, s, 'stripe', 14, s > 0)
        bx(R, s, out - .04, out + .010, 0, L, 2.055, 2.10, 'brushed', .8, 'd+d-', 10)
        # over the windows: the wall leans in, with ads on it, then the lamps
        A0, A1 = (inn, 1.74), (inn - .27, 2.03); B1 = (inn - .42, 2.10); segs = []
        for a, b in [(.08, L - .08)]:
            n = max(1, round((b - a) / 1.62)); segs = [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
        lean = (-s * (A1[1] - A0[1]), 0, -(A0[0] - A1[0]))
        for i, (a, b) in enumerate(segs):
            W_ = (s * (A1[0] - A0[0]), 0, A1[1] - A0[1]); Q(R, (s * A0[0], a, A0[1]), (0, b - a, 0), W_, lean, 'car_dark', ((0, 0), (1, 0), (0, .2)), 14); off = V(*lean) / np.linalg.norm(lean) * .004; t = .10; P = V(s * A0[0], a + .02, A0[1]) + V(*W_) * t + off; U = (0, b - a - .04, 0); w2 = V(*W_) * (1 - 2 * t)
            if new and i % 3 == 1:   # the line and its next stops
                x0, x1, va, vb = uv_of('strip'); Q(R, P, U, w2 * .62, lean, 'car_led', ((x0 if s < 0 else x1, va), ((x1 - x0) * (1 if s < 0 else -1), 0), (0, vb - va)), 34)
            else: j = (i * 5 + (0 if s > 0 else 7)) % 12; c, ro = j % 4, j // 4; Q(R, P, U, w2, lean, 'car_ads', ((c / 4 if s < 0 else (c + 1) / 4, (ro + 1) / 4 - .004), (.25 if s < 0 else -.25, 0), (0, -.242)), 24)
        n = round(L / 2.3); step = L / n
        for i in range(n):
            a = i * step; Q(R, (s * A1[0], a, A1[1]), (0, step, 0), (s * (B1[0] - A1[0]), 0, B1[1] - A1[1]), (-s * .3, 0, -1), 'brushed', ((0, 0), (3, 0), (0, .2)), 14)
            q0, q1 = (A1[0] - .02, A1[1] + .002), (B1[0] + .02, B1[1] - .008); Q(R, (s * q0[0], a + .06, q0[1] - .012), (0, step - .12, 0), (s * (q1[0] - q0[0]), 0, q1[1] - q0[1]), (-s * .3, 0, -1), 'lamp', ((0, 0), (1, 0), (0, 1)), 8)

        # seats
        def pole(x, d, h0=0., h1=2.09, r=.016, m='brushed'): R.tube((s * x, d, h0), 'h', r, h1 - h0, m, 8, 12)
        front = inn - .47
        def bench(a, b, m, first=0):
            k = max(1, round((b - a) / .46)); bx(R, s, inn - .36, inn, a + .03, b - .03, .13, .38, 'car_bay_r62', .8, 'x+' if s > 0 else 'x-', 14) if m == 'car_seat_r62' else bx(R, s, inn - .30, inn, a + .06, b - .06, .05, .36, 'brushed', .8, 'x+' if s > 0 else 'x-', 14)
            for i in range(k):
                g = 0. if m == 'car_bench' else .008; p, q = a + (b - a) * i / k + g, a + (b - a) * (i + 1) / k - g; u = (0. if i in (k // 2 - 1, k // 2) else .5) if m == 'car_seat_r62' else (.5 if (first + i) % 2 else 0.) if m == 'car_seat' else (i % 2) * .5  # orange, two red in the middle, orange
                seat(R, (s * inn, p, 0), (0, 1, 0), (-s, 0, 0), q - p, m, u)
        def slats(d):   # the slanted bars at the end of a bench
            pts = [(front - .01, d, .40), (front - .01, d, 1.16), (front + .03, d, 1.27), (front + .13, d, 1.35), (inn, d, 1.38)]
            for p, q in zip(pts, pts[1:]): R.rod((s * p[0], p[1], p[2]), (s * q[0], q[1], q[2]), .016, 'brushed', 7, 14)
            for h in (.52, .68, .84, 1.00): R.rod((s * (front - .01), d, h + .14), (s * inn, d, h - .10), .0105, 'brushed', 6, 12)
        def across(d, way):   # a pair of seats facing along the car
            for i, x0 in enumerate((inn - .94, inn - .47)):
                x = s * (x0 + .235); u = i * .5; lo, w = min(s * x0, s * (x0 + .46)), .46
                seat(R, (lo, d, 0), (1, 0, 0), (0, way, 0), w, 'car_seat_r46' if kind == 'r46' else 'car_seat', u); Q(R, (lo, d + way * .10, .40), (w, 0, 0), (0, -way * .10, .50), (0, -way, 0), 'car_seat_r46' if kind == 'r46' else 'car_seat', ((u, .625), (.5, 0), (0, -.60)), 20)   # and the back of it
            bx(R, s, inn - .60, inn, d + way * .20 - .1, d + way * .20 + .1, .02, .43, 'brushed', .8, '', 12); pole(inn - .97, d + way * .03, .45)
        if new:
            for a, b, _ in benches(kind): bench(a, b, 'car_bench'); (a > .2) and slats(a - .05); (b < L - .2) and slats(b + .05); pole(front - .01, (a + b) / 2, .44) if b - a > 2 else None
        else:
            for a, b, c in benches(kind): bench(a, b, 'car_seat_r62' if kind.startswith('r62') else 'car_seat_r46' if kind == 'r46' else 'car_seat', c)
            for d, way in pairs(kind): across(d, way)
            for c in doors:
                for q in (-.74, .74):
                    if kind.startswith('r62'):   # a glass windscreen and the rail that slopes down to the bench end
                        bx(R, s, inn - .50, inn, c + q - .008, c + q + .008, .94, 1.84, 'glass', .6, '', 14); pole(inn - .50, c + q, 0, 1.94)
                        pts = [(inn - .50, .74), (inn - .42, .86), (inn - .18, 1.03), (inn, 1.06)]; [R.rod((s * x0, c + q, h0), (s * x1, c + q, h1), .016, 'brushed', 8, 14) for (x0, h0), (x1, h1) in zip(pts, pts[1:])]
                    else: bx(R, s, inn - .44, inn, c + q - .012, c + q + .012, .02, 1.12, 'wood' if kind == 'r46' else 'brushed', .6, '', 14); pole(inn - .45, c + q)
            for j, (a, b) in enumerate(gaps if kind.startswith('r62') else []):   # a tall framed map or poster in each door pocket
                for d, what in ((a + .13, 'map' if j == 0 else 'poster_1'), (b - .79, 'poster_0' if j == 0 else 'map')):
                    bx(R, s, inn - .022, inn, d, d + .66, .80, 1.72, 'brushed', .5, 'x+' if s > 0 else 'x-', 14)
                    if what == 'map': decal(R, s * (inn - .026), d + .045, d + .615, .86, 1.66, -s, 'map', 30)
                    else: Q(R, (s * (inn - .026), d + .045 if s < 0 else d + .615, .86), (0, .57 if s < 0 else -.57, 0), (0, 0, .80), (-s, 0, 0), what, ((0, 1), (1, 0), (0, -1)), 26)
            for a, b in gaps if kind in ('r68', 'r46') else []:   # ads in brown frames beside the doors
                for d in (a + .72,): bx(R, s, inn - .022, inn, d, d + .60, .96, 1.62, 'wood', 1, 'x+' if s > 0 else 'x-', 14); Q(R, (s * (inn - .024), d + .07 if s < 0 else d + .53, 1.03), (0, .46 if s < 0 else -.46, 0), (0, 0, .52), (-s, 0, 0), 'poster_0', ((0, 1), (1, 0), (0, -1)), 26)
        rail = inn - .60; R.tube((s * rail, .30, 1.93), 'd', .016, L - .6, 'brushed', 7, 10)
        for i in range(n + 1): R.tube((s * rail, min(L - .32, max(.32, i * step)), 1.93), 'h', .011, .20, 'brushed', 5, 8)
        # springs from this car to the next
        for h, r in ((1.06, .034), (.62, .030)):
            for e, w in ((0, -1), (L, 1)):
                p = [(s * (out - .06), e, h), (s * (out - .04), e + w * .045, h - .07), (s * (out - .03), e + w * .11, h - .14), (s * (out - .03), e + w * .178, h - .165)]; [R.rod(a, b, r, 'spring', 9, 16) for a, b in zip(p, p[1:])]; bx(R, s, out - .10, out + .012, e - .05 * (w > 0) , e + .05 * (w < 0), h - .05, h + .05, 'steel', .4, '', 10)
    # poles down the middle, with the yellow loops, and the signs that hang from the ceiling
    for i, (a, b) in enumerate(gaps):
        m = (a + b) / 2
        if kind == 'r142' or kind.startswith('r62'):
            R.tube((0, m, 0), 'h', .019, 2.15, 'brushed', 8, 12)
        else:
            for h0, h1 in ((0, .92), (1.74, 2.15)): R.tube((0, m, h0), 'h', .019, h1 - h0, 'brushed', 8, 12)
            p = [(0, .92)] + [(.085 * math.sin(math.radians(t)), 1.00 + .085 * (1 - math.cos(math.radians(t))) - .06) for t in (30, 60, 90)] + [(.085, 1.60)] + [(.085 * math.cos(math.radians(t)), 1.60 + .10 * math.sin(math.radians(t))) for t in (30, 60, 90)] + [(0, 1.74)]
            for q in (1, -1): [R.rod((q * x0, m, h0), (q * x1, m, h1), .021, 'loop', 8, 14) for (x0, h0), (x1, h1) in zip(p, p[1:])]
        R.tube((0, m, 0), 'h', .055, .018, 'brushed', 6, 6)
    for d in (doors[0] + 1.25, doors[-1] - 1.25):
        if not new: continue
        R.box(-.44, .44, d - .05, d + .05, 2.02, 2.15, 'car_dark', .5, 'h+', 14)
        for n_ in (1, -1): decal_end(R, d + n_ * .052, -.42, .42, 2.03, 2.118, n_, 'hang', 60)
    n = round(L / 2.3); step = L / n
    for i in range(n):
        a = i * step; Q(R, (-inn, a, 0), (2 * inn, 0, 0), (0, step, 0), (0, 0, 1), 'car_floor', ((0, 0), (1, 0), (0, 1)), 34); Q(R, (-(inn - .42), a, 2.15), (2 * (inn - .42), 0, 0), (0, step, 0), (0, 0, -1), 'car_ceiling_r62' if kind.startswith('r62') else 'car_ceiling', ((0, 0), (1, 0), (0, 1)), 24)
        for s in (1, -1): Q(R, (s * (inn - .42), a, 2.10), (0, step, 0), (0, 0, .05), (-s, 0, 0), 'brushed', ((0, 0), (1, 0), (0, .1)), 10)

    # ends: a wall each way, a door with a window, and the dark between the cars
    for e in (0, 1):
        n_ = 1 if e else -1; xo, xi = (L - .02, L - .12) if e else (.02, .12); xd = (xo + xi) / 2
        for d, nn, m, uvf, w, lo, hi in ((xo, n_, 'car_steel', OUTSIDE, out, -.12, FLOOR_TO_ROOF), (xi, -n_, wall, INSIDE, inn, 0., 2.15)):
            for x0, x1, h0, h1 in ((-w, -1.16 if w > 1.4 else -.98, lo, hi), (-.52, -.38, lo, hi), (.38, .52, lo, hi), (1.16 if w > 1.4 else .98, w, lo, hi), (-1.16 if w > 1.4 else -.98, -.52, lo, .98), (-1.16 if w > 1.4 else -.98, -.52, 1.74, hi), (.52, 1.16 if w > 1.4 else .98, lo, .98), (.52, 1.16 if w > 1.4 else .98, 1.74, hi), (-.38, .38, 1.98, hi)): a, b = uvf(x0 + 1.5, h0), uvf(x1 + 1.5, h1); end(R, d, x0, x1, h0, h1, nn, m, a[0], b[0], a[1], b[1], 28)
        z = 1.16 if out > 1.4 else .98
        for x0, x1 in ((-z, -.52), (.52, z)):   # the end windows
            for x, nn in ((x0, 1), (x1, -1)): Q(R, (x, xo, .98), (0, xi - xo, 0), (0, 0, .76), (nn, 0, 0), 'brushed', ((0, 0), (.2, 0), (0, 1)), 14)
            for h, nn in ((.98, 1), (1.74, -1)): Q(R, (x0, xo, h), (x1 - x0, 0, 0), (0, xi - xo, 0), (0, 0, nn), 'brushed', ((0, 0), (1, 0), (0, .2)), 14)
            for d, nn in ((xo + n_ * .006, n_), (xi - n_ * .006, -n_)):
                for a, b, c, f in ((x0 - .03, x1 + .03, .95, 1.02), (x0 - .03, x1 + .03, 1.70, 1.77), (x0 - .03, x0 + .04, 1.0, 1.72), (x1 - .04, x1 + .03, 1.0, 1.72)): end(R, d, a, b, c, f, nn, 'brushed', 0, 1, 0, .2, 14)
        for x, nn in ((-.38, 1), (.38, -1)): Q(R, (x, xo, 0), (0, xi - xo, 0), (0, 0, 1.98), (nn, 0, 0), 'brushed', ((0, 0), (.2, 0), (0, 2)), 16)
        for d, nn in ((xd + n_ * .02, n_), (xd - n_ * .02, -n_)):
            for x0, x1, h0, h1 in ((-.38, -.20, 0, 1.98), (.20, .38, 0, 1.98), (-.20, .20, 0, 1.0), (-.20, .20, 1.66, 1.98)): end(R, d, x0, x1, h0, h1, nn, 'car_door', (x0 + .38) / .76, (x1 + .38) / .76, 1 - h0 / 1.98, 1 - h1 / 1.98, 28)
            for a, b, c, f in ((-.23, .23, .97, 1.03), (-.23, .23, 1.63, 1.69), (-.23, -.17, 1.0, 1.66), (.17, .23, 1.0, 1.66)): end(R, d + nn * .005, a, b, c, f, nn, 'brushed', 0, 1, 0, .2, 14)
        for x0, x1, h0, h1 in ((-.66, -.52, -.05, 2.14), (.52, .66, -.05, 2.14), (-.66, .66, 2.02, 2.14)): (R.box(x0, x1, xo - .16 if not e else xo, xo if not e else xo + .16, h0, h1, 'car_dark', .5, '', 14) if h0 > 1 else None)
        R.tube((.30, xi - n_ * .06, .82), 'h', .013, .42, 'brushed', 8, 10); decal_end(R, xi - n_ * .006, -.50, -.40, 1.40, 1.46, -n_, 'call')
        if new: decal_end(R, xi - n_ * .006, .46, .98, 1.76, 2.0, -n_, 'rules')
        if kind.startswith('r62'): decal_end(R, xi - n_ * .006, -.17, .17, 2.0, 2.13, -n_, 'num', 30)  # its number over the end door
    # roof and underneath
    k = half / 1.5; PROF = [(1.50 * k, 2.08), (1.485 * k, 2.25), (1.425 * k, 2.41), (1.31 * k, 2.54), (1.10 * k, 2.64), (.78 * k, 2.71), (.38 * k, 2.74), (0., 2.75)]
    for i in range(n):
        d = i * step
        for s in (1, -1):
            for (x0, h0), (x1, h1) in zip(PROF, PROF[1:]):
                Q(R, (s * x0, d, h0), (0, step, 0), (s * (x1 - x0), 0, h1 - h0), (s * .6, 0, 1), 'car_roof', ((0, x0 / 2), (1, 0), (0, (x1 - x0) / 2)), 14)
                for e, nn in ((0, -1), (L, 1)):
                    if i == 0: Q(R, (s * x0, e + nn * .004, h0), (s * (x1 - x0), 0, h1 - h0), (0, 0, -.75), (0, nn, 0), 'car_steel', ((x0 / 2, .1), ((x1 - x0) / 2, 0), (0, .3)), 12)
    for d in (2.6, L - 6.0): R.box(-.82, .82, d, d + 3.4, 2.66, 2.775, 'car_roof', 1.4, 'h-', 12)
    for s in (1, -1):
        for i in range(n): side(R, s * (half - .14), i * step, i * step + step, -.52, -.10, s, 'car_dark', i, i + 2, 0, .6, 12)
        bx(R, s, half - .40, half - .14, 0, L, -.56, -.50, 'car_dark', 1.2, 'd+d-', 8)
    Q(R, (.14 - half, 0, -.12), (2 * half - .28, 0, 0), (0, L, 0), (0, 0, -1), 'car_dark', ((0, 0), (2, 0), (0, 8)), 6)
    for d0, d1 in ((L * .30, L * .44), (L * .47, L * .56), (L * .59, L * .70)): R.box(-.95, .95, d0, d1, -.78, -.18, 'car_dark', 1.0, 'h+', 10)
    for c in (3.1, L - 3.1):
        for s in (1, -1):
            bx(R, s, .84, .94, c - 1.30, c + 1.30, -.74, -.40, 'car_dark', .7, 'h+', 10)
            for d in (c - 1.05, c + 1.05): R.tube((s * .72 - .055, d, -.60), 'x', .40, .11, 'car_dark', 10, 10)
        for d in (c - 1.05, c + 1.05): R.tube((-.72, d, -.60), 'x', .065, 1.44, 'car_dark', 8, 6)
    return R, L, half, doors

def leaf(kind=''):
    """One door leaf.  Both faces are steel, so turning it round still looks right."""
    r = Room(1.0); a, b, lo, hi = (.175, .475, .86, 1.76) if kind.startswith('r62') else (.115, .535, .90, 1.70); p = outline(a, b, lo, hi, .13); mid = ((a + b) / 2, (lo + hi) / 2)
    for s in (1, -1):
        for d0, d1, h0, h1 in ((0, a, 0, 1.98), (b, .65, 0, 1.98), (a, b, 0, lo), (a, b, hi, 1.98)): skin(r, s * .0175, s, 'car_door', LEAF, d0, d1, h0, h1, 44)
        fill_corners(r, s * .0175, s, 'car_door', LEAF, a, b, lo, hi, .13); pane(r, s * .0175, s, a, b, lo, hi, 'frame_door', .045, .004); decal(r, s * .0215, a - .01, b + .01, .795, .845, s, 'lean', 40)
    glass(r, 0, a, b, lo, hi); reveal(r, -.0175, .0175, 'car_dark', p, mid, 18); r.box(-.021, .021, .628, .65, 0, 1.98, 'car_dark', .3, 'h+h-', 20); r.box(-.0175, .0175, 0, .012, 0, 1.98, 'brushed', .3, 'h+h-', 14); r.box(-.0175, .0175, 0, .65, 1.965, 1.98, 'brushed', .3, '', 10); r.box(-.0175, .0175, 0, .65, 0, .022, 'car_dark', .3, '', 10); return r

def front(kind):
    """The face of a train, looking toward -d.  Its lamps are two more pieces: white ahead, red behind."""
    half = CARS[kind][1]; r, m, k = Room(1.0), 'front_r62' if kind.startswith('r62') else 'front_' + kind, half / 1.5; roof = [(-1.5, 2.08), (-1.485, 2.25), (-1.425, 2.41), (-1.31, 2.54), (-1.10, 2.64), (-.78, 2.71), (-.38, 2.74), (0, 2.75), (.38, 2.74), (.78, 2.71), (1.10, 2.64), (1.31, 2.54), (1.425, 2.41), (1.485, 2.25), (1.5, 2.08)]
    def depth(x): return -.30 + .28 * max(0, (abs(x) - 1.05) / .45) ** 1.6
    xs = np.linspace(-1.5, 1.5, 97)  # fine enough that the roof reads as a curve, not steps
    glass_at = {'r160': (.52, 1.26, 1.02, 1.84), 'r68': (.50, 1.28, 1.04, 1.92), 'r142': (.56, 1.24, 1.06, 1.94), 'r211': (.50, 1.34, .92, 2.02), 'r179': (.50, 1.30, .96, 1.98)}.get(kind, (.56, 1.22, 1.08, 1.92))
    for a, b in zip(xs, xs[1:]):
        top = min(np.interp(a, *zip(*roof)), np.interp(b, *zip(*roof))); d0, d1 = depth(a), depth(b); mid = (a + b) / 2
        # the cab windows are holes with glass in them, so the operator is really behind them
        win = glass_at[0] < abs(mid) < glass_at[1] and not ((kind.startswith('r62') or kind == 'r46') and mid > 0)
        holes = [(-.5, glass_at[2]), (glass_at[3], top)] if win else [(-.5, top)]
        for lo, hi in holes: Q(r, (a * k, d0, lo), ((b - a) * k, d1 - d0, 0), (0, 0, hi - lo), (0, -1, 0), m, (((a + 1.5) / 3, (2.75 - lo) / 3.3), ((b - a) / 3, 0), (0, -(hi - lo) / 3.3)), 30)
        if win:
            for nn in (-1, 1): Q(r, (a * k, d0 + .012, glass_at[2]), ((b - a) * k, d1 - d0, 0), (0, 0, glass_at[3] - glass_at[2]), (0, nn, 0), 'glass', ((0, 0), (1, 0), (0, 1)), 1)
        Q(r, (a * k, d0, top), ((b - a) * k, d1 - d0, 0), (0, .32 - (d0 + d1) / 2, .0), (0, 0, 1), 'car_roof', ((0, 0), (.2, 0), (0, .3)), 10)
    decal_end(r, -.312, .52, 1.26, 1.13, 1.87, -1, 'ring', 60) if kind.startswith('r62') or kind == 'r46' else decal_end(r, -.312, (.74 - .17) if kind == 'r68' else -.155, (.74 + .17) if kind == 'r68' else .155, 1.30 if kind == 'r68' else 2.12, 1.64 if kind == 'r68' else 2.43, -1, 'ring', 60)
    r.box(-.42 * k, .42 * k, -.36, -.30, -.12, -.02, 'steel', 1, 'd+', 14); r.box(-1.2 * k, 1.2 * k, -.36, -.28, -.42, -.28, 'car_dark', 1, 'd+', 10); lamps = {}
    for name in ('headlight', 'taillight'):
        q = Room(1.0); lamps[name] = q
        for s in (-1, 1):
            for x, h, w in {'r160': ((.80, .78, .075), (1.10, .78, .06)), 'r68': ((.84, .74, .07), (1.04, .74, .07)), 'r142': ((.93, .68, .085), (.93, .48, .07)), 'r62': ((.94, .455, .10), (1.30, .885, .055)), 'r62s': ((.94, .455, .10), (1.30, .885, .055)), 'r46': ((.94, .455, .10), (1.30, .885, .055))}[kind][(0 if name == 'headlight' else 1) if kind != 'r68' else 0:][:2 if name == 'headlight' and kind == 'r68' else 1]:
                c = (s * x * k, -.325, h)
                for i in range(9): a, b = (-1 + 2 * i / 9) * w, (-1 + 2 * (i + 1) / 9) * w; m_ = (a + b) / 2; y = math.sqrt(w * w - m_ * m_); Q(q, (c[0] - y, c[1], c[2] + a), (2 * y, 0, 0), (0, 0, b - a), (0, -1, 0), name, ((0, 0), (1, 0), (0, .2)), 8)
    return r, lamps

def platform(L, half):
    """A temporary station on both sides, for light only.  It never goes in the car file."""
    E = Room(.72); H = 3.05; d0, d1 = -.1, L + .1; g = half + .08; n = 4; q = (d1 - d0) / n
    Q(E, (-g, d0, -1.05), (2 * g, 0, 0), (0, d1 - d0, 0), (0, 0, 1), 'dark', ((0, 0), (2, 0), (0, 8)), 10)
    for s in (1, -1):
        for i in range(n):
            d = d0 + i * q; Q(E, (s * (g + .54), d, 0), (s * 4.48, 0, 0), (0, q, 0), (0, 0, 1), 'floor_tile', ((0, 0), (1, 0), (0, 1)), 22); Q(E, (s * g, d, .004), (s * .54, 0, 0), (0, q, 0), (0, 0, 1), 'strip', ((0, 0), (.87, 0), (0, 7.5)), 22); side(E, s * (g + 5.0), d, d + q, 0, H, -s, 'wall_plain', 1 if s > 0 else 0, 0 if s > 0 else 1, 1, 0, 24); Q(E, (s * g, d, H), (s * 5.02, 0, 0), (0, q, 0), (0, 0, -1), 'ceiling_us', ((0, 0), (1.6, 0), (0, 1.5)), 14)
        side(E, s * g, d0, d1, -1.15, .004, -s, 'dark', 0, 8, 0, .6, 10)
        for i in range(1, 6): d = d0 + (d1 - d0) * i / 6; bx(E, s, g + 1.0, g + 1.3, d - .14, d + .14, 0, H - .3, 'green', 1.0, 'h+h-', 18)
        for x in (g + .42, g + 3.2):
            for i in range(round(L / 2.3)): d = i * 2.3 + 1.1; z = H - .40; E.box(s * x - .06, s * x + .06, d - .62, d + .62, z, z + .055, 'lamp', 1, 'h+', 8)
    Q(E, (-g, d0, H + .35), (2 * g, 0, 0), (0, d1 - d0, 0), (0, 0, -1), 'ceiling_us', ((0, 0), (1, 0), (0, 6)), 8); return E

def studio(half):
    """Light for a door leaf, the same from both sides, and for a front."""
    E = Room(.72)
    Q(E, (-3, -4, 0), (6, 0, 0), (0, 6, 0), (0, 0, 1), 'floor_tile', ((0, 0), (2, 0), (0, 1)), 10); Q(E, (-3, -4, 2.9), (6, 0, 0), (0, 6, 0), (0, 0, -1), 'ceiling_us', ((0, 0), (2, 0), (0, 1)), 10)
    for s in (1, -1): side(E, s * 3, -4, 2, 0, 2.9, -s, 'wall_plain', 0, 1.3, 1, 0, 10); [E.box(s * x - .055, s * x + .055, a, a + 1.3, 2.5, 2.56, 'lamp', 1, 'h+', 8) for x in (.95, 2.3) for a in (-3.2, -1.4, .3)]
    return E

for kind in ONLY:
    sc = start(SPP); body, L, half, doors = build(kind); lf = leaf(kind); face, lamps = front(kind); ENV, BOX = platform(L, half), studio(half)
    for r, w in ((body, 1024), (lf, 256), (face, 512), (ENV, 1024), (BOX, 256)): r.pack(w)
    car, lo, fo, env, box = (add_room(sc, n, r, TEX, GLOW, {}, b)[:2] for n, r, b in (('car', body, True), ('leaf', lf, True), ('front', face, True), ('env', ENV, False), ('box', BOX, False))); copies = []
    for s in (1, -1):   # doors shut while the car is lit, so the inside is lit by its own lamps
        for c in doors: copies += [copy_at(sc, lo[0], s * (half - .045), c - .65), copy_at(sc, lo[0], s * (half - .045), c + .65, math.pi)]
    def only(*show): [setattr(o, 'hide_render', o not in show) for o in (car[0], lo[0], fo[0], env[0], box[0], *copies)]; bpy.context.view_layer.update()
    only(car[0], env[0], *copies); bake(sc, car[0], SPP); write(f'{OUT}/{kind}.room', body, finish(body, car[1])); only(lo[0], box[0]); bake(sc, lo[0], SPP); write(f'{OUT}/{kind}_leaf.room', lf, finish(lf, lo[1])); only(fo[0], box[0]); bake(sc, fo[0], SPP); write(f'{OUT}/{kind}_front.room', face, finish(face, fo[1]))
    for n, r in lamps.items(): r.pack(64); write(f'{OUT}/{kind}_{n}.room', r, np.ones((r.size[1], r.size[0], 3), 'f4'))
    print(kind, 'triangles: car %d, leaf %d, front %d' % (len(body.q) * 2, len(lf.q) * 2, len(face.q) * 2), flush=True)
