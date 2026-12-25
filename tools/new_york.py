# Two New York stations and the tunnels between them: Flatiron on the F, Park Slope on the J.
# Writes three lit rooms and new_york.plan, which tells the game where people can walk.
#   blender -b --python tools/new_york.py -- TEXTURE_DIR OUT_DIR [samples]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
BAY, TILE = 4.5, 3.05
UP = 4.2         # the halls sit this far above the platforms
CEIL = 2.85      # headroom in the halls
RISE, RUN = .175, .30
PLAN = []        # lines for new_york.plan
FLOORS = []      # x0, d0, x1, d1, height at the low end, height at the high end, which way it climbs

flatiron, halls, slope = Room(.52), Room(.52), Room(.52)

def walk(p, x0, x1, d0, d1, zone, h0=0., h1=None):
    a = p.area(x0, x1, d0, d1); up = p.spin((0, 1, 0)); axis = 'd' if abs(up[1]) > .5 else 'x'; lo, hi = h0 + p.o[2], (h0 if h1 is None else h1) + p.o[2]
    if up[0] + up[1] < 0: lo, hi = hi, lo
    FLOORS.append((*a, lo, hi, axis)); PLAN.append('floor %.3f %.3f %.3f %.3f %.3f %.3f %s %s' % (*a, lo, hi, axis, zone))
def block(p, x0, x1, d0, d1): PLAN.append('block %.3f %.3f %.3f %.3f' % p.area(x0, x1, d0, d1))
def cuts(a, b, step=BAY): return [(a + i * step, min(b, a + (i + 1) * step)) for i in range(math.ceil((b - a) / step - 1e-6))]
def ground(p, x0, x1, d0, d1, zone, m='floor'):
    for a, b in cuts(d0, d1):
        for s, t in cuts(x0, x1): p.quad((s, a, 0), (t - s, 0, 0), (0, b - a, 0), m, (((s - x0) / BAY, 0), ((t - s) / BAY, 0), (0, (b - a) / BAY)))
    walk(p, x0, x1, d0, d1, zone)
def roof(p, x0, x1, d0, d1, h, m='ceiling'):
    for a, b in cuts(d0, d1):
        for s, t in cuts(x0, x1): p.quad((s, b, h), (t - s, 0, 0), (0, a - b, 0), m, ((s / 3, b / 3), ((t - s) / 3, 0), (0, (a - b) / 3)), 34)
def wall(p, a, b, h, m, gaps=(), low=0., den=40):
    """From a to b, seen from its right-hand side.  A gap is (from, to, top) along the wall."""
    a, b = V(*a, 0), V(*b, 0); ln = np.linalg.norm(b - a); u = (b - a) / ln; at = 0.
    def piece(s, t, lo, hi):
        for q, r in cuts(s, t): p.quad(a + u * q + V(0, 0, lo), u * (r - q), (0, 0, hi - lo), m, ((q / BAY, 1 - lo / TILE), ((r - q) / BAY, 0), (0, -(hi - lo) / TILE)), den)
    for s, t, top in sorted(gaps):
        if s > at: piece(at, s, low, h)
        if top < h: piece(s, t, top, h)
        at = t
    if at < ln: piece(at, ln, low, h)
def lamp(p, x, d, h, top, across=False, ln=1.24):
    w = (.06, ln / 2); a, b = w[::-1] if across else w; p.box(x - a, x + a, d - b, d + b, h, h + .055, 'lamp', 1, 'h+', 10); p.box(x - a - .025, x + a + .025, d - b - .02, d + b + .02, h + .055, h + .09, 'steel', 1, '', 18)
    for q in (-.4, .4): p.tube((x + (q if across else 0), d + (0 if across else q), h + .09), 'h', .011, max(.02, top - h - .09), 'steel', 4, 10)
def column(p, x, d, h):
    for r in ((x - .14, x + .14, d - .13, d - .108), (x - .14, x + .14, d + .108, d + .13), (x - .011, x + .011, d - .108, d + .108)): p.box(*r, 0, h - .30, 'green', 1, 'h+h-', 34)
    p.box(x - .20, x + .20, d - .19, d + .19, 0, .03, 'green', 1, 'h-'); p.box(x - .17, x + .17, d - .16, d + .16, .03, .20, 'green', 1, 'h-'); p.box(x - .19, x + .19, d - .18, d + .18, h - .34, h - .30, 'green')
    for z in (.42, .62, h - .72, h - .56):
        for q in (-.09, .09): p.box(x + q - .013, x + q + .013, d + .13, d + .142, z - .013, z + .013, 'green', 1, 'd-', 16); p.box(x + q - .013, x + q + .013, d - .142, d - .13, z - .013, z + .013, 'green', 1, 'd+', 16)
    block(p, x - .16, x + .16, d - .16, d + .16)
def beam(p, x0, x1, d0, d1, h):
    if x1 - x0 < d1 - d0: x = (x0 + x1) / 2; p.box(x - .1, x + .1, d0, d1, h - .30, h - .27, 'beam', 1.2, 'd+d-'); p.box(x - .012, x + .012, d0, d1, h - .27, h, 'beam', 1.2, 'd+d-h+h-')
    else: d = (d0 + d1) / 2; p.box(x0, x1, d - .09, d + .09, h - .24, h - .21, 'beam', 1.2, 'x+x-'); p.box(x0, x1, d - .012, d + .012, h - .21, h, 'beam', 1.2, 'x+x-h+h-')
def sign(p, x, d, front, back, top, h=2.18):
    """front faces people walking toward +d, back faces people coming the other way."""
    w, hh = 2.4, .45
    for i, P, U in ((front, (x - w / 2, d, h), (w, 0, 0)), (back, (x + w / 2, d + .06, h), (-w, 0, 0))):
        if i is None: p.quad(P, U, (0, 0, hh), 'dark', ((0, 0), (1, 0), (0, .2)), 24)
        else: u, v = i % 2 * .5, i // 2 * .09375; p.quad(P, U, (0, 0, hh), 'sign_new_york', ((u, v + .09375), (.5, 0), (0, -.09375)), 50)
    p.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 20)
    if top > h + hh + .03:
        for q in (-.9, .9): p.tube((x + q, d + .03, h + hh), 'h', .011, top - h - hh, 'steel', 5, 12)
def framed(p, a, b, m, z=.85, tall=1.40):
    """A picture on a wall, from a to b, seen from the right-hand side."""
    a, b = V(*a, 0), V(*b, 0); u = b - a; n = V(u[1], -u[0], 0) / np.linalg.norm(u); e = u / np.linalg.norm(u) * .05
    for s, t, lo, hi in ((a - e, a, z - .05, z + tall + .05), (b, b + e, z - .05, z + tall + .05), (a, b, z - .05, z), (a, b, z + tall, z + tall + .05)): p.quad(s + n * .045 + V(0, 0, lo), t - s, (0, 0, hi - lo), 'steel', ((0, 0), (1, 0), (0, 1)), 20)
    p.quad(a + n * .03 + V(0, 0, z), u, (0, 0, tall), m, ((0, 1), (1, 0), (0, -1)), 44)
def tablet(p, a, u, which): a, u = V(*a, 1.18), V(*u, 0); n = V(u[1], -u[0], 0); p.quad(a - u * .92 + n * .006, u * 1.84, (0, 0, .55), 'names', ((0, .5 * which + .5), (1, 0), (0, -.5)), 40)
def bin(p, x, d): p.tube((x, d, 0), 'h', .27, .92, 'green', 12); p.tube((x, d, .90), 'h', .285, .05, 'steel', 12); p.quad((x - .26, d - .26, .90), (.52, 0, 0), (0, .52, 0), 'dark', ((0, 0), (1, 0), (0, 1)), 18); block(p, x - .24, x + .24, d - .24, d + .24)
def bench(p, x, d, ln=1.8):
    for i in range(4): p.box(x + i * .12, x + .10 + i * .12, d, d + ln, .42, .46, 'wood', .8)
    for q in (.15, ln - .2): p.box(x + .02, x + .44, d + q, d + q + .06, 0, .42, 'dark')
    block(p, x, x + .48, d, d + ln)

def stairs(p, x0, x1, up, zone, m='wall_tile', middle=False, head=2.75):
    """Climbs toward +d from the origin.  Returns how far it goes."""
    n = round(up / RISE); rise = up / n; ln = n * RUN; w = x1 - x0
    for i in range(n):
        d, z = i * RUN, i * rise; p.quad((x0, d, z), (w, 0, 0), (0, 0, rise), 'stair', ((0, 0), (w / 1.6, 0), (0, .12)), 34); p.quad((x0, d, z + rise), (w, 0, 0), (0, RUN, 0), 'stair', ((0, .3), (w / 1.6, 0), (0, .2)), 34); p.box(x0, x1, d - .012, d + .035, z + rise - .012, z + rise + .004, 'strip' if i in (0, n - 1) else 'steel', 1, 'h-x+x-d+', 14)
    for a, b, za, zb in ((0, ln, 0, up), (ln, 0, up, 0)):
        x = x0 if b > a else x1; p.quad((x, a, za - .3), (0, b - a, zb - za), (0, 0, head + .3), m, ((a / BAY, 1 - (za - .3) / TILE), ((b - a) / BAY, -(zb - za) / TILE), (0, -(head + .3) / TILE)), 34)
    p.quad((x0, ln, up + head), (w, 0, 0), (0, -ln, -up), 'ceiling', ((0, 0), (w / 3, 0), (0, ln / 3)), 30); k = up / ln
    rails = [x0 + .09, x1 - .09] + ([(x0 + x1) / 2] if middle else [])
    for x in rails:
        for z in (.92,) if x != rails[-1] or not middle else (.92, .55): p.rod((x, -.15, z), (x, 0, z), .021, 'brushed', 6); p.rod((x, 0, z), (x, ln, up + z), .021, 'brushed', 6); p.rod((x, ln, up + z), (x, ln + .15, up + z), .021, 'brushed', 6)
        for i in range(5):
            d = (i + .5) * ln / 5
            if middle and x == rails[-1]: p.tube((x, d, k * d), 'h', .021, .92, 'brushed', 6, 14)
            else: s = .09 if x < (x0 + x1) / 2 else -.09; p.rod((x, d, k * d + .90), (x - s, d, k * d + .86), .012, 'steel', 4, 10)
    for i in range(3): d = (i + .5) * ln / 3; lamp(p, (x0 + x1) / 2, d, k * d + head - .14, k * d + head, True)
    walk(p, x0, x1, 0, ln, zone, 0., up)
    if middle: block(p, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, 0, ln)
    return ln

BORE = 15.75     # the tunnel carries on this far past each end of a platform, so trains stick out into the dark
def track(p, x, side, L, wallname, which):
    """Rails, bed and far wall on one side of a platform.  side is -1 for the left, 1 for the right."""
    far = x + side * 4.1; lo, hi = min(x, far), max(x, far); A0, A1 = -BORE, L + BORE
    for a, b in cuts(A0, A1): p.quad((lo, a, -1.15), (hi - lo, 0, 0), (0, b - a, 0), 'dark', ((0, 0), (2, 0), (0, 2)), 18); p.quad((lo, b, 3.35), (hi - lo, 0, 0), (0, a - b, 0), 'ceiling', ((0, 0), (1.3, 0), (0, 1.5)), 20)
    (p.quad((x, L, -1.15), (0, -L, 0), (0, 0, 1.15), 'dark', ((0, .5), (L / 2, 0), (0, -.5)), 14) if side < 0 else p.quad((x, 0, -1.15), (0, L, 0), (0, 0, 1.15), 'dark', ((0, .5), (L / 2, 0), (0, -.5)), 14))
    wall(p, *(((far, 0), (far, L)) if side < 0 else ((far, L), (far, 0))), 3.35, wallname, low=-1.15, den=26)
    for s, t in ((A0, 0), (L, A1)):  # bare concrete past the platform, both sides, with a lamp to pass by
        wall(p, *(((far, s), (far, t)) if side < 0 else ((far, t), (far, s))), 3.35, 'stair', low=-1.15, den=14); wall(p, *(((x, t), (x, s)) if side < 0 else ((x, s), (x, t))), 3.35, 'stair', low=-1.15, den=14)
        lamp(p, far - side * .25, (s + t) / 2, 2.3, 2.42)
    for b in range(1, int(L / BAY), 3): tablet(p, (far, (b + .5) * BAY), (0, 1) if side < 0 else (0, -1), which)
    c = x + side * 1.66
    for q in (-.72, .72): p.box(c + q - .035, c + q + .035, A0, A1, -1.02, -.94, 'steel', 1, 'h-d+d-', 10)
    for i in range(int((A1 - A0) / .75)): d = A0 + i * .75 + .2; p.box(c - 1.2, c + 1.2, d, d + .22, -1.15, -1.03, 'wood', 1, 'h-x+x-', 8)
    p.quad((lo, A1, -1.15), (hi - lo, 0, 0), (0, 0, 4.5), 'dark', ((0, 0), (1, 0), (0, 1)), 8); p.quad((hi, A0, -1.15), (lo - hi, 0, 0), (0, 0, 4.5), 'dark', ((0, 0), (1, 0), (0, 1)), 8)
    p.quad((x, 0, 3.05) if side < 0 else (x, L, 3.05), (0, L * -side, 0), (0, 0, .3), 'beam', ((0, 0), (L / 3, 0), (0, .3)), 14)

def platform(p, X0, X1, nb, zone, wallname, which, right_track, columns, door):
    """A platform nb bays long with a track on the left, and on the right too if asked.  door is the way out at one end: (end, x0, x1)."""
    L = nb * BAY; T = 3.05; e0, e1 = X0 + .62, X1 - .62 if right_track else X1; ground(p, e0, e1, 0, L, zone); walk(p, X0, e0, 0, L, zone)
    if right_track: walk(p, e1, X1, 0, L, zone)
    for a, b in cuts(0, L):
        p.quad((X0, a, .004), (.62, 0, 0), (0, b - a, 0), 'strip', ((0, 0), (1, 0), (0, BAY / .62)))
        if right_track: p.quad((e1, a, .004), (.62, 0, 0), (0, b - a, 0), 'strip', ((0, 0), (1, 0), (0, BAY / .62)))
    roof(p, X0, X1, 0, L, T); track(p, X0, -1, L, wallname, which)
    if right_track: track(p, X1, 1, L, wallname, which)
    else:
        wall(p, (X1, L), (X1, 0), T, wallname, den=44)
        for b in range(1, nb, 3): tablet(p, (X1, (b + .5) * BAY), (0, -1), which)
    for x in columns: beam(p, x - .1, x + .1, 0, L, T)
    for b in range(nb):
        d = b * BAY; beam(p, X0, X1, d - .09, d + .09, T)
        for x in columns:
            if 2 < d < L - 2: column(p, x, d, T)
        rows = (X0 + .42, X0 + 2.15, X1 - 2.15 - (0 if right_track else .7), X1 - (.42 if right_track else .6))
        for i, x in enumerate(rows):
            for o in ((1.15, 3.35) if i in (1, 2) else (2.25,)): lamp(p, x, d + o, T - .39, T)
    for x, h, r, m in ((.18, 2.86, .055, 'pipe'), (.34, 2.90, .035, 'pipe'), (-.35, 2.88, .045, 'steel'), (X1 - 1.05, 2.83, .075, 'pipe'), (X0 + 1.5, 2.90, .04, 'pipe')):
        for a, b in cuts(0, L): p.tube((x, a, h), 'd', r, b - a, m, 7)
    end, a, b = door; s = [(0, X0, X1), (L, X0, X1)]
    for d in (0, L):
        g = [] if d != end else [((a - X0) if d else (X1 - b), (b - X0) if d else (X1 - a), 2.75)]
        wall(p, (X0, d) if d else (X1, d), (X1, d) if d else (X0, d), T, wallname, g)

def turnstiles(p, d, x0, lanes, zone):
    """A row of cabinets one metre apart, with a bar across each lane."""
    for i in range(lanes + 1):
        x = x0 + i; p.box(x - .14, x + .14, d - .75, d + .75, .06, .98, 'brushed', 1, 'h-', 30); p.box(x - .15, x + .15, d - .78, d + .78, .98, 1.02, 'dark', 1, '', 24); p.box(x - .10, x + .10, d - .70, d + .70, 0, .06, 'dark', 1, 'h-', 14)
        for s in (-1, 1): p.quad((x - .07 * -s, d + s * .756, .60), (-.14 * s, 0, 0), (0, 0, .14), 'go', ((0, 1), (1, 0), (0, -1)), 20); p.quad((x - .08, d + s * .45 - .09, 1.021), (.16, 0, 0), (0, .18, 0), 'go', ((0, 1), (1, 0), (0, -1)), 20)
        block(p, x - .115, x + .115, d - .75, d + .75)
        if i < lanes:
            p.tube((x + .14, d, .74), 'x', .055, .05, 'steel', 8, 16); PLAN.append('gate %.3f %.3f' % (x + .5, p.o[1] + d))
            for t in (0, 2.09, 4.19): p.rod((x + .17, d, .74), (x + .17 + .52 * max(.35, math.cos(t)), d + .24 * math.sin(t), .74 + .42 * math.sin(t) * (1 if t < 3 else .8)), .018, 'brushed', 6, 12)
def fence(p, x0, x1, d):
    for z in (.10, 1.05, 2.05): p.box(x0, x1, d - .02, d + .02, z, z + .04, 'dark', 1, 'x+x-', 14)
    for i in range(int((x1 - x0) / .13) + 1): x = x0 + i * .13; p.box(x - .011, x + .011, d - .011, d + .011, .1, 2.09, 'steel', 1, 'h+h-', 8)
    block(p, x0, x1, d - .1, d + .1)

# ---- Flatiron: one platform, trains on the left, stairs up at the far end
FL = 14 * BAY; F = Part(flatiron); platform(F, -3.2, 3.6, 14, 'flatiron', 'wall_flatiron', 0, False, (-2.2, 1.9), (FL, -2.0, 1.8))
stairs(Part(flatiron, 0, FL), -2.0, 1.8, UP, 'flatiron_stairs', middle=True)
for d in (18.2, 36.2, 49.7): sign(F, -1.0, d, 12, 16, 3.05); sign(F, 1.75, d, 0, None, 3.05)
sign(F, -1.45, FL - .10, 1, None, 0, 2.36); sign(F, 1.35, FL - .10, 0, None, 0, 2.36); sign(F, .2, .04, None, 14, 0, 2.2)
for k, d in enumerate((3.4, 16.6, 21.0, 30.2, 34.6, 43.8, 57.4)): framed(F, (3.6, d + 1.05), (3.6, d), f'poster_{k % 3}')
for d in (25.6, 47.6): bench(F, 3.02, d)
bin(F, 3.05, 9.9); bin(F, 2.95, 40.4); framed(F, (3.6, 53.9), (3.6, 52.5), 'map', .8, 1.4)
for d in (6.2, 24.1, 37.6): F.tube((3.52, d, 0), 'h', .05, 3.05, 'pipe', 7)

# ---- the hall: up from Flatiron, through the gates, off to the tunnels
MX0, MX1, M0, M1 = -9., 13.5, FL + 7.2, FL + 25.2; M = Part(halls, 0, 0, UP); GATE = M0 + 9
PX0, PX1, P1 = 7.5, 11.5, M1 + 13 * BAY; QX0, QX1, QD = -7.5, -5.1, M1 + 27
ground(M, MX0, MX1, M0, M1, 'hall'); roof(M, MX0, MX1, M0, M1, CEIL)
wall(M, (MX1, M0), (MX0, M0), CEIL, 'wall_flatiron', [(MX1 - 1.8, MX1 + 2.0, 2.75)]); wall(M, (MX0, M0), (MX0, M1), CEIL, 'wall_flatiron', [(12.3, 15.3, 2.6)])
wall(M, (MX0, M1), (MX1, M1), CEIL, 'wall_flatiron', [(QX0 - MX0, QX1 - MX0, 2.3), (PX0 - MX0, PX1 - MX0, 2.6)]); wall(M, (MX1, M1), (MX1, M0), CEIL, 'wall_flatiron')
for i in range(1, 5):
    for j in range(1, 4):
        x, d = MX0 + i * BAY, M0 + j * BAY
        if abs(d - GATE) > .5: column(M, x, d, CEIL)
for i in range(1, 5): beam(M, MX0 + i * BAY - .1, MX0 + i * BAY + .1, M0, M1, CEIL)
for j in range(1, 4): beam(M, MX0, MX1, M0 + j * BAY - .09, M0 + j * BAY + .09, CEIL)
for i in range(5):
    for j in range(4):
        for o in (1.15, 3.35): lamp(M, MX0 + i * BAY + o, M0 + j * BAY + 2.25, CEIL - .16, CEIL)
turnstiles(M, GATE, -4.875, 10, 'hall'); fence(M, MX0, -5.05, GATE); fence(M, 5.3, 11.25, GATE)
sign(M, 2.3, M0 + 2.6, 2, 11, CEIL); sign(M, -2.6, M0 + 2.6, 3, None, CEIL); sign(M, .1, GATE - .9, 15, None, CEIL, 2.12); sign(M, 9.5, M1 - 2.4, 4, 17, CEIL); sign(M, -4.2, M1 - 5.2, 3, None, CEIL); sign(M, 5.0, GATE + 1.4, 2, 17, CEIL)
for a, b, m in (((MX0, M0 + 2.2), (MX0, M0 + 3.6), 'map'), ((MX0, M0 + 5.4), (MX0, M0 + 6.45), 'poster_1')): framed(M, a, b, m)
for k, d in enumerate((M1 - 2.0, M1 - 6.6, M0 + 6.4, M0 + 2.6)): framed(M, (MX1, d), (MX1, d - 1.05), f'poster_{k % 3}')
framed(M, (-2.6, M1), (-1.2, M1), 'map'); framed(M, (1.4, M1), (2.45, M1), 'poster_2'); bin(M, 12.9, M0 + 11.6); bin(M, -8.4, M0 + 8.1); bench(M, 3.2, M1 - .60, .48)
W = Part(halls, MX0, M0 + 13.8, UP, 1); lw = stairs(W, -1.5, 1.5, 3.5, 'street_west', head=2.6); W.quad((-1.5, lw + 1.2, 3.5), (3, 0, 0), (0, 0, 2.6), 'night', ((0, 1), (1, 0), (0, -1)), 10); ground(Part(halls, MX0 - lw, M0 + 13.8, UP + 3.5, 1), -1.5, 1.5, 0, 1.2, 'street_west', 'stair')

# ---- the long passage, and the quiet way round it
wall(M, (PX0, M1), (PX0, P1), 2.6, 'wall_tile', [(QD - M1, QD - M1 + 2.4, 2.3)]); wall(M, (PX1, P1), (PX1, M1), 2.6, 'wall_tile'); ground(M, PX0, PX1, M1, P1, 'passage'); roof(M, PX0, PX1, M1, P1, 2.6)
for a, b in cuts(M1, P1):
    M.box(PX0, PX1, a - .15, a + .15, 2.42, 2.6, 'beam', 1.2, 'x+x-h+'); [lamp(M, 9.5, a + o, 2.44, 2.6) for o in (1.15, 3.35)]
for x, r in ((PX0 + .16, .05), (PX0 + .30, .03), (PX1 - .14, .06)):
    for a, b in cuts(M1, P1): M.tube((x, a, 2.34), 'd', r, b - a, 'pipe', 7)
for k, d in enumerate(np.arange(M1 + 5, P1 - 4, 7.3)): framed(M, (PX1, d + 1.05), (PX1, d), f'poster_{k % 3}'); (abs(d + 3 - QD) > 4) and framed(M, (PX0, d + 3), (PX0, d + 4.05), f'poster_{(k + 1) % 3}')
sign(M, 9.5, M1 + 20.0, 5, 10, 2.6, 2.0); sign(M, 9.5, M1 + 42.5, 5, 10, 2.6, 2.0)
ground(M, QX0, QX1, M1, QD + 2.4, 'quiet'); roof(M, QX0, QX1, M1, QD + 2.4, 2.3); wall(M, (QX0, M1), (QX0, QD + 2.4), 2.3, 'wall_old'); wall(M, (QX1, QD), (QX1, M1), 2.3, 'wall_old'); wall(M, (QX0, QD + 2.4), (PX0, QD + 2.4), 2.3, 'wall_old'); wall(M, (PX0, QD), (QX1, QD), 2.3, 'wall_old'); ground(M, QX1, PX0, QD, QD + 2.4, 'quiet'); roof(M, QX1, PX0, QD, QD + 2.4, 2.3)
for d in np.arange(M1 + 3, QD, 6.4): lamp(M, -6.3, d, 2.16, 2.3)
for x in (-1.8, 4.2): lamp(M, x, QD + 1.2, 2.16, 2.3, True)
M.tube((QX0 + .14, M1, 2.1), 'd', .07, QD + 2.4 - M1, 'pipe', 7); M.tube((QX1, QD + 2.26, 2.1), 'x', .05, PX0 - QX1, 'steel', 7)

PLAN.append('lane %.2f %.2f %.2f %.2f d' % (-5.0, GATE - 1.6, 5.4, GATE + 1.6)); PLAN.append('lane %.2f %.2f %.2f %.2f d' % (PX0, M1, PX1, P1)); PLAN.append('lane %.2f %.2f %.2f %.2f d' % (QX0, M1, QX1, QD)); PLAN.append('lane %.2f %.2f %.2f %.2f x' % (QX1, QD, PX0, QD + 2.4))

# ---- the landing over Park Slope
LX0, LX1, L1 = 2.7, 16.2, P1 + 5.4; ground(M, LX0, LX1, P1, L1, 'landing'); roof(M, LX0, LX1, P1, L1, CEIL)
wall(M, (LX1, P1), (LX0, P1), CEIL, 'wall_slope', [(LX1 - PX1, LX1 - PX0, 2.6)]); wall(M, (LX0, P1), (LX0, L1), CEIL, 'wall_slope'); wall(M, (LX0, L1), (LX1, L1), CEIL, 'wall_slope', [(7.6 - LX0, 11.4 - LX0, 2.75)]); wall(M, (LX1, L1), (LX1, P1), CEIL, 'wall_slope', [(1.2, 4.2, 2.6)])
for x in np.arange(LX0 + 1.7, LX1, 3.3):
    for d in (P1 + 1.6, P1 + 3.9): lamp(M, x, d, CEIL - .16, CEIL)
sign(M, 9.5, L1 - .10, 6, None, 0, 2.30); sign(M, 13.0, P1 + 1.8, 13, None, CEIL); sign(M, 9.5, P1 + .03, None, 10, 0, 2.33); framed(M, (LX0, P1 + 1.2), (LX0, P1 + 2.6), 'map'); framed(M, (LX0, P1 + 3.4), (LX0, P1 + 4.45), 'poster_0'); framed(M, (4.6, L1), (5.65, L1), 'poster_1'); framed(M, (13.0, L1), (14.05, L1), 'poster_2')
E_ = Part(halls, LX1, L1 - 2.7, UP, 3); le = stairs(E_, -1.5, 1.5, 3.5, 'street_east', head=2.6); E_.quad((-1.5, le + 1.2, 3.5), (3, 0, 0), (0, 0, 2.6), 'night', ((0, 1), (1, 0), (0, -1)), 10); ground(Part(halls, LX1 + le, L1 - 2.7, UP + 3.5, 3), -1.5, 1.5, 0, 1.2, 'street_east', 'stair')

# ---- Park Slope: an island with a train on each side
SD = L1 + 7.2; S = Part(slope, 9.5, SD); platform(S, -3.4, 3.4, 14, 'park_slope', 'wall_slope', 1, True, (-2.4, 2.4), (0, -1.9, 1.9)); stairs(Part(slope, 9.5, SD, 0, 2), -1.9, 1.9, UP, 'park_slope_stairs', middle=True)
for d in (4.4, 22.4, 40.4): sign(S, -1.7, d, 7, 19, 3.05); sign(S, 1.7, d, 8, 18, 3.05)
sign(S, .0, 31.4, None, 9, 3.05); sign(S, .0, 13.4, None, 9, 3.05); sign(S, -1.3, .04, None, 1, 0, 2.36); sign(S, 1.3, .04, None, 9, 0, 2.36); sign(S, 0, FL - .1, 14, None, 0, 2.2)
for d in (11.3, 29.3, 47.3): S.box(-.06, .06, d, d + 1.8, .42, .80, 'wood', .8); [S.box(x, x + .42, d, d + 1.8, .42, .46, 'wood', .8) for x in (-.48, .06)]; [S.box(-.44, .44, d + q, d + q + .06, 0, .42, 'dark') for q in (.15, 1.6)]; block(S, -.48, .48, d, d + 1.8)
bin(S, 0, 9.6); bin(S, 0, 27.2); bin(S, 0, 45.4)

# ---- trains: where to stand inside, and which cells to walk through to get in.  The game draws the cars.
def train(name, x, d0, side, zone):
    """x is the middle of the car, side is where the platform is."""
    PLAN.append('train %s %.3f %.3f %d %s' % (name, x, d0 - 6, side, zone)); Q = Part(slope, 0, 0)
    for c in range(4):
        d = d0 - 6 + c * 18.75
        for a, b in ((.6, 1.3), (3.3, 5.9), (7.9, 10.5), (12.5, 15.1), (17.1, 17.8)):
            if d0 < d + a and d + b < d0 + FL: walk(Q, x - .95, x + .95, d + a, d + b, zone); PLAN.append('seat %s %.3f %.3f' % (zone, x, d + (a + b) / 2))
        for k in (2.3, 6.9, 11.5, 16.1):
            if d0 < d + k - .7 and d + k + .7 < d0 + FL: walk(Q, x - 1.4, x + 1.4, d + k - 1.0, d + k + 1.0, zone); PLAN.append('door %s %.3f %.3f %.3f %.3f' % (name, min(x + side * 1.35, x + side * 1.75), d + k - .6, max(x + side * 1.35, x + side * 1.75), d + k + .6))
train('F', -4.86, 0, 1, 'train_f'); train('J_express', 9.5 - 5.06, SD, 1, 'train_j_express'); train('J', 9.5 + 5.06, SD, -1, 'train_j')

SEES = {'flatiron': 'flatiron_stairs train_f hall', 'flatiron_stairs': 'train_f hall passage quiet street_west', 'hall': 'passage quiet street_west landing', 'passage': 'quiet landing park_slope_stairs street_east', 'quiet': '', 'landing': 'park_slope_stairs park_slope street_east', 'park_slope_stairs': 'park_slope train_j_express train_j', 'park_slope': 'train_j_express train_j', 'street_west': '', 'street_east': '', 'train_f': '', 'train_j_express': 'train_j', 'train_j': ''}
head = ['# Written by tools/new_york.py. Metres, x to the right and d away from the first platform.'] + ['zone ' + z for z in SEES] + ['sees ' + z + ' ' + s for z, s in SEES.items() if s]
head += ['piece ny_flatiron flatiron flatiron_stairs train_f', 'piece ny_halls hall passage quiet landing street_west street_east', 'piece ny_park_slope park_slope_stairs park_slope train_j_express train_j']
head += ['goal street_west 14 spot %.2f %.2f' % (MX0 - lw - .5, M0 + 13.8), 'goal street_east 12 spot %.2f %.2f' % (LX1 + le + .5, L1 - 2.7), 'goal F 22 zone train_f', 'goal J_express 26 zone train_j_express', 'goal J 26 zone train_j']
import json
for name, l in (('F', 'line_f'), ('J_express', 'line_j_express'), ('J', 'line_j')):  # letter, color, ring, stop, then where it is headed
    l = next(x for x in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../map/underground.json'))['lines'] if x['id'] == l); head.append(' '.join(['line', name, l['symbol']['text'], l['color'], l['symbol']['ring_shape'], 'Flatiron' if name == 'F' else 'Park_Slope', ('Express ' if l.get('express') else '') + 'to ' + (l['direction_names'][0] if name == 'J' else l['direction_names'][-1])]))
os.makedirs(OUT, exist_ok=True); open(OUT + '/new_york.plan', 'w').write('\n'.join(head + PLAN) + '\n'); print('plan', len(PLAN), 'lines', flush=True)
if not SPP: sys.exit()  # 0 samples writes the plan and nothing else

def height(x, d):
    best, h = 1e9, 0.
    for a, b, c, e, lo, hi, axis in FLOORS:
        far = max(a - x, 0, x - c) + max(b - d, 0, d - e)
        if far < best: t = min(1, max(0, (d - b) / (e - b) if axis == 'd' else (x - a) / (c - a))); best, h = far, lo + (hi - lo) * t
    return h
GOOD = lambda x, d: any(a + .1 < x < c - .1 and b + .1 < d < e - .1 for a, b, c, e, *_ in FLOORS)

GLOW = {'lamp': ((1, .95, .86), 24), 'train': (None, 0), 'go': (None, 2.), 'night': ((.30, .42, .70), .5)}
sc = start(SPP); rooms = {'ny_flatiron': flatiron, 'ny_halls': halls, 'ny_park_slope': slope}
# stand-in trains, so the platforms are lit the way they are when one is in
cars = Room(.2)
for x, d0, side in ((-4.86, 0, 1), (4.44, SD, 1), (14.56, SD, -1)):
    for c in range(4):
        d = d0 - 6 + c * 18.75
        for s in (-1, 1): X = x + s * 1.5; cars.quad((X, d if s > 0 else d + 18.4, 0), (0, 18.4 * s, 0), (0, 0, 2.55), 'train', ((0, 1), (1, 0), (0, -1)), 20)
        cars.quad((x - 1.5, d, 2.6), (3, 0, 0), (0, 18.4, 0), 'steel', ((0, 0), (1, 0), (0, 6)), 8); cars.quad((x - 1.5, d + 18.4, 2.3), (3, 0, 0), (0, -18.4, 0), 'steel', ((0, 0), (1, 0), (0, 6)), 8); cars.quad((x - 1.5, d, .0), (3, 0, 0), (0, 18.4, 0), 'dark', ((0, 0), (1, 0), (0, 6)), 8)
        for q in (-.6, .6): cars.quad((x + q - .1, d + 18, 2.28), (.2, 0, 0), (0, -17.6, 0), 'lamp', ((0, 0), (1, 0), (0, 1)), 8)
cars.pack(1024); add_room(sc, 'cars', cars, TEX, GLOW, {}, False)
objs = {}
for n, r in rooms.items(): r.pack(2048); objs[n] = add_room(sc, n, r, TEX, GLOW, {}, True)
PX, PY, PZ = (-15.0, 1.5, 26), (.75, 1.5, 149), (.25, .75, 3)
probes, pi = add_probes(sc, PX, PY, PZ, height); bake(sc, probes, SPP * 2); grid = (fill_in(probe_values(pi, PX, PY, PZ), GOOD, PX, PY, PZ), PX, PY, PZ)
for i, (n, r) in enumerate(rooms.items()): bake(sc, objs[n][0], SPP); write(f'{OUT}/{n}.room', r, finish(r, objs[n][1]), grid if i == 0 else None)
