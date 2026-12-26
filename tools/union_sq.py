# 14 St-Union Sq, in New York.  Set out like the real one: the L at the bottom under 14 St, Broadway and Lexington
# crossing over it a floor up, and the mezzanine on top of all of them.  Lengths and heights are rounded.
#   blender -b --python tools/union_sq.py -- TEXTURE_DIR OUT_DIR [samples, 0 for the plan alone]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from station_kit import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
low, bway, lex, mezz = (Room(.40) for _ in range(4)); cars = Room(.2)
BX, LX = -28., 58.              # the middle of the Broadway tracks and of the Lexington tracks, metres east of the L's middle
IM, PL, MZ = 4.2, 5.6, 9.8      # how high the floors are over the L platform
BO0 = 6.85; NB = 35; LEN = NB * BAY; CEIL = 2.85
Y, G, SL = 'F6BC26', '009952', '7C858C'
NQRW, LEXI, ELL = ('N', 'Q', 'R', 'W'), ('4', '5', '6'), ('L',)
for z, s in (('l', 'L'), ('bway_down', 'P'), ('bway_up', 'P'), ('lex_down', 'P'), ('lex_up', 'P'), ('im', 'im'), ('hall', 'M'), ('gallery', 'M'), ('north', 'M'), ('link', 'M'), ('corridor', 'M'), ('bridge_s', 'M'), ('bridge_n', 'M'), ('west', 'M'), ('out_sw', 'M'), ('out_se', 'M'), ('out_n', 'M')): PLAN.zone(z, s)
NEXT = []
def near(a, *b): NEXT.extend((a, c) for c in b)

# ---- the L: one island, 8 Av trains on the north side, Brooklyn trains on the south
P = Part(low, -LEN / 2, 0, 0, 3); at = lambda x: x + LEN / 2      # along the platform is east
W1 = Part(low, -46, 0, 0, 1); B1 = Part(low, BX - BO0 - 5.85, 0, 0, 3); B2 = Part(low, BX + BO0 + 5.85, 0, 0, 1); E1 = Part(low, 6, 0, 0, 3); E2 = Part(low, 36.3, 0, 0, 1)
feet = [(-1.5, 1.5, at(-64.2), at(-46)), (-1.2, 1.2, at(BX - BO0 - 5.85), at(BX - BO0 + 1.05)), (-1.2, 1.2, at(BX + BO0 - 1.05), at(BX + BO0 + 5.85)), (-1.6, 1.6, at(6), at(13.2)), (-1.75, 1.75, at(27.2), at(36.3))]
island(P, 8., NB, 'l', feet, True, 'rust', thick=.18); track(P, -4., -1, LEN, 4.1, 'wall_l', 0); track(P, 4., 1, LEN, 4.1, 'wall_l', 0)
for p, a, b, ln, z in ((W1, -1.5, 1.5, 18.2, 'w1'), (B1, -1.2, 1.2, 6.9, 'b1'), (B2, -1.2, 1.2, 6.9, 'b2'), (E1, -1.6, 1.6, 7.2, 'e1')): PLAN.zone(z); housing(p, a, b, 0, ln, 3.05, 'l', 'wall_plain'); foot(p, a, b, 'l', z)
shaft(W1, -1.5, 1.5, ((0, 5.6), (1.4, 0), (0, 4.2)), 'w1', middle=True); top(W1, -1.5, 1.5, 18.2, MZ, 'w1', 'west')
for p, x, z, up, turn in ((B1, BX - BO0, 'b1', 'bway_down', -1), (B2, BX + BO0, 'b2', 'bway_up', 1)):
    shaft(p, -1.2, 1.2, ((0, 2.8),), z); q = Part(low, x, 1.2, 2.8); x0, x1 = -1.05, 1.05      # halfway up it turns to face uptown
    plate(p, -1.2, 1.2, 4.8, 6.9, 2.8, 'floor_tile'); walk(p, -1.2, 1.2, 4.8, 6.9, z, 2.8); roof(p, -1.2, 1.2, 4.8, 6.9, 5.3); s = -turn
    wall(q, (x1, -2.4), (x0, -2.4), 2.5, 'wall_plain'); wall(q, *(((x1, 0), (x1, -2.4)) if s > 0 else ((x0, -2.4), (x0, 0))), 2.5, 'wall_plain'); lamp(q, 0, -1.2, 2.37, 2.5, True)
    shaft(q, x0, x1, ((0, 2.8),), z); top(q, x0, x1, 4.8, 2.8, z, up)
shaft(E1, -1.6, 1.6, ((0, IM),), 'e1'); top(E1, -1.6, 1.6, 7.2, IM, 'e1', 'im')
# by the escalator, a narrow stair
PLAN.zone('e2'); PLAN.zone('belt'); housing(E2, -1.75, 1.75, 0, 9.1, 3.05, 'l', 'wall_plain'); treads(E2, -1.70, -.10, .95, 24, RISE); K = RISE / RUN
plate(E2, -1.75, 1.75, 0, .95, 0, 'floor_tile', holes=[(.02, 1.58, 0, .95)]); plate(E2, -1.75, 1.75, 8.15, 9.1, IM, 'floor_tile', holes=[(.02, 1.58, 8.15, 9.1)]); rail(E2, -1.62, .95, 8.15, 0, IM, -1); rail(E2, -.04, .95, 8.15, 0, IM)
for x, a, b in ((-1.75, 0, 9.1), (1.75, 9.1, 0)): E2.quad((x, a, -.3), (0, b - a, 0), (0, 0, IM + 2.9), 'wall_plain', ((0, 1), (9.1 / BAY, 0), (0, -(IM + 2.9) / TILE)), 32)
E2.quad((-1.75, 1.2, 2.5), (3.5, 0, 0), (0, -1.2, 0), 'ceiling_us', ((0, 0), (1.2, 0), (0, .4)), 28); E2.quad((-1.75, 8.2, IM + 2.5), (3.5, 0, 0), (0, -7., -IM), 'ceiling_us', ((0, 0), (1.2, 0), (0, 2.4)), 28); E2.quad((-1.75, 9.1, IM + 2.5), (3.5, 0, 0), (0, -.9, 0), 'ceiling_us', ((0, 0), (1.2, 0), (0, .3)), 28)
for d, h in ((1.6, 2.6), (4.2, 4.15), (6.8, 5.75)): lamp(E2, 0, d, h - .02, h + .1, True)
walk(E2, -1.70, -.10, 0, .95, 'e2'); walk(E2, -1.70, -.10, .95, 8.15, 'e2', 0, IM); walk(E2, -1.70, -.10, 8.15, 9.1, 'e2', IM); foot(E2, -1.70, -.10, 'l', 'e2', .01); top(E2, -1.70, -.10, 9.1, IM, 'e2', 'im', .01)
walk(E2, .30, 1.30, 0, .9, 'belt'); walk(E2, .30, 1.30, .9, 8.2, 'belt', 0, IM); walk(E2, .30, 1.30, 8.2, 9.1, 'belt', IM); foot(E2, .30, 1.30, 'l', 'belt', .01); top(E2, .30, 1.30, 9.1, IM, 'belt', 'im', .01)
v = E2.spin((0, .433, 0)); PLAN.rect('belt', 'belt', E2.area(.30, 1.30, .3, 8.8), f'{v[0]:.2f} {v[1]:.2f}'); block(E2, -.10, .30, 0, 1.2, 'l'); block(E2, 1.30, 1.75, 0, 1.2, 'l')
prop(E2, 'escalator', .8, .9, 'belt')

# ---- the little mezzanine over the L
X0, X1, D0, D1 = 13.2, 27.2, -6., 6.; I = Part(low, 0, 0, IM); ground(I, X0, X1, D0, D1, 'im'); roof(I, X0, X1, D0, D1, 2.6)
wall(I, (X1, D0), (X0, D0), 2.6, 'wall_mezz'); wall(I, (X0, D0), (X0, D1), 2.6, 'wall_mezz', [(4.4, 7.6, 2.5)]); wall(I, (X0, D1), (X1, D1), 2.6, 'wall_mezz', [(1., 4.2, 2.5)]); wall(I, (X1, D1), (X1, D0), 2.6, 'wall_mezz', [(.5, 3.5, 2.5), (4.25, 7.75, 2.5)])
for x in (16.2, 20.2, 24.2):
    for d in (-3.2, .5, 4.2): lamp(I, x, d, 2.45, 2.6)
column(I, 20.2, -1.6, 2.6, 'im'); column(I, 20.2, 2.6, 2.6, 'im'); framed(I, (22., D1), (23.6, D1), 'map', .75, 1.6); framed(I, (19.5, D0), (18.45, D0), 'poster_0')
S1, S2 = Part(mezz, 15.8, 6, IM), Part(mezz, 27.2, 4.0, IM, 3)
for p, a, b, z, up in ((S1, -1.6, 1.6, 's1', 'link'), (S2, -1.5, 1.5, 's2', 'corridor')): PLAN.zone(z); shaft(p, a, b, ((0, 2.8), (1.4, 0), (0, 2.8)), z, 'wall_mezz'); foot(p, a, b, 'im', z); top(p, a, b, 11., 5.6, z, up)
near('l', 'w1', 'b1', 'b2', 'e1', 'e2', 'belt', 'train_l1', 'train_l2'); near('im', 'e1', 'e2', 'belt', 's1', 's2'); near('b1', 'bway_down'); near('b2', 'bway_up'); near('w1', 'west'); near('s1', 'link'); near('s2', 'corridor')

# ---- Broadway: two islands, locals on the outside, expresses in the middle
BD = 6.; holes_up = []; WIDE = 6.6; SW = 1.2; WL = 7.4; BO, LO = 3.55 + WIDE / 2, 3.55 + WL / 2
def stair_set(room, x, h, spots, lower, tag, m, uppers, cut=True):
    """spots are (where the foot is, which way it climbs).  Gives back the holes, in real positions."""
    out = []
    for i, (d, way) in enumerate(spots):
        p = Part(room, x, d, h, 0 if way > 0 else 2); z = f'{tag}{i + 1}'; q = open_stairs(p, -SW, SW, MZ - h, lower, uppers[i], z, m, cut=cut); near(lower, z); near(z, uppers[i])
        if q: a = p.area(*q); out.append((a[0], a[2], a[1], a[3]))
    return out
SPOTS = ((16., 1), (40., -1), (48., 1), (99., -1), (138., 1)); UPS = ('hall', 'hall', 'hall', 'gallery', 'north')
for x, name, side, tag in ((BX - BO, 'bway_down', -1, 'd'), (BX + BO, 'bway_up', 1, 'u')):
    h = stair_set(bway, x, PL, SPOTS, name, tag, 'wall_plain', UPS); holes_up += h; p = Part(bway, x, BD, PL); near(name, *(f'train_{name[5:]}_{t}' for t in ('local', 'express')))
    island(p, WIDE, NB, name, [(a - x, b - x, c - BD, d - BD) for a, b, c, d in h], True, 'green'); track(p, side * WIDE / 2, side, LEN, 4.1, 'wall_bway', 1); track(p, -side * WIDE / 2, -side, LEN, 3.55)
    for d, gap in ((0., (WIDE / 2 - 1.05, WIDE / 2 + 1.05, 2.5)), (LEN, None)): wall(p, *(((-WIDE / 2, d), (WIDE / 2, d)) if d else ((WIDE / 2, d), (-WIDE / 2, d))), 3.05, 'wall_plain', [gap] if gap else [])
M = Part(bway, BX, BD, PL)
for i in range(round(LEN / 1.5) + 1): M.box(-.12, .12, i * 1.5 - .1, i * 1.5 + .1, -1.15, 3.35, 'green', 1, 'h+h-', 12)

# ---- Lexington: the two platforms are not level with each other.  Both have their stairs at the front of the train
DN, UP = -20., -95.; VOID = (LX - LO - WL / 2 - 4.1, LX + LO + WL / 2 + 4.1, -10., 50.)    # over this part the roof is up at the mezzanine's
for x, d0, name, side, spots, tag in ((LX - LO, DN, 'lex_down', -1, ((13.2, -1), (25.8, 1), (45.2, -1)), 'x'), (LX + LO, UP, 'lex_up', 1, ((13.2, -1), (25.8, 1), (-6.2, 1)), 'y')):
    ups = ('bridge_s', 'bridge_n', 'bridge_n' if name == 'lex_down' else 'bridge_s'); stair_set(lex, x, PL, spots, name, tag, 'wall_plain', ups, cut=False); p = Part(lex, x, d0, PL); near(name, *(f'train_{name}_{t}' for t in ('local', 'express')))
    island(p, WL, NB, name, [], True, 'blue_steel', skip=[(-WL / 2, WL / 2, VOID[2] - d0, VOID[3] - d0)]); track(p, side * WL / 2, side, LEN, 4.1, 'wall_lex', 2); track(p, -side * WL / 2, -side, LEN, 3.55)
    for d in (0., LEN): wall(p, *(((-WL / 2, d), (WL / 2, d)) if d else ((WL / 2, d), (-WL / 2, d))), 3.05, 'wall_plain')
    for a, b in (((UP - BORE, DN - BORE),) if name == 'lex_up' else ((UP + LEN + BORE, DN + LEN + BORE),)): wall(Part(lex, LX, 0, PL), *(((0, a), (0, b)) if name == 'lex_up' else ((0, b), (0, a))), 3.35, 'stair', low=-1.15, den=12)
M = Part(lex, LX, 0, PL)
for i in range(round((UP + LEN - DN) / 1.5) + 1): d = DN + i * 1.5; M.box(-.12, .12, d - .1, d + .1, -1.15, 3.35, 'blue_steel', 1, 'h+h-', 12)

# ---- the mezzanine
Q = Part(mezz, 0, 0, MZ); x0, x1 = BX - BO - 3.4, BX + BO + 3.4; n0, n1 = BX - 3.4, BX + 3.4
ground(Q, x0, x1, 12, 66, 'hall', 'floor_mezz', holes_up); ground(Q, n0, n1, 66, 86, 'gallery', 'floor_mezz'); ground(Q, x0, x1, 86, 100, 'gallery', 'floor_mezz', holes_up); ground(Q, n0, n1, 100, 134, 'gallery', 'floor_mezz'); ground(Q, x0, x1, 134, 152, 'north', 'floor_mezz', holes_up)
for a, b, c, d in ((x0, x1, 12, 66), (n0, n1, 66, 86), (x0, x1, 86, 100), (n0, n1, 100, 134), (x0, x1, 134, 152)):
    roof(Q, a, b, c, d, CEIL)
    for q, r in cuts(c, d):
        for k in range(round((b - a) / 4.75)): X = a + (k + .5) * (b - a) / round((b - a) / 4.75); lamp(Q, X, (q + r) / 2, CEIL - .13, CEIL)
        beam(Q, a, b, q - .09, q + .09, CEIL)
W = 'wall_mezz'; side = lambda a, b, c, d, gaps=(): wall(Q, (a, b), (c, d), CEIL, W, gaps)
side(x1, 12, x0, 12, [((x1 - x0) / 2 - 3.5, (x1 - x0) / 2 + 3.5, 2.6)]); side(x0, 12, x0, 66, [(16.4, 20., 2.4)]); side(x1, 66, x1, 12, [(41., 49., 2.6)])
for d, s in ((66, 1), (86, -1), (100, 1), (134, -1)):
    if s > 0: side(x0, d, n0, d); side(n1, d, x1, d)
    else: side(n0, d, x0, d); side(x1, d, n1, d)
for a, b in ((66, 86), (100, 134)): side(n0, a, n0, b); side(n1, b, n1, a)
side(x0, 86, x0, 100); side(x1, 100, x1, 86); side(x0, 134, x0, 152); side(x1, 152, x1, 134); side(x0, 152, x1, 152, [((x1 - x0) / 2 - 3.5, (x1 - x0) / 2 + 3.5, 2.6)])
for x in (BX - 3.6, BX + 3.6):
    for d in [16.5, 21, 25.5, 30, 34.5, 39, 43.5, 48, 52.5, 57, 61.5]: column(Q, x, d, CEIL, 'hall')
    for d in (90, 96): column(Q, x, d, CEIL, 'gallery')
    for d in (138, 143, 148): column(Q, x, d, CEIL, 'north')
# the wide way across to Lexington
a0, a1 = x1, 38.2; ground(Q, a0, a1, 17, 25, 'link', 'floor_mezz'); roof(Q, a0, a1, 17, 25, 2.6); wall(Q, (a1, 17), (a0, 17), 2.6, W, [(a1 - 17.4, a1 - 14.2, 2.5)]); wall(Q, (a0, 25), (a1, 25), 2.6, W)
for q, r in cuts(a0, a1): column(Q, q, 21, 2.6, 'link') if q > a0 + 1 else None; lamp(Q, (q + r) / 2, 19, 2.46, 2.6, True); lamp(Q, (q + r) / 2, 23, 2.46, 2.6, True); beam(Q, q - .09, q + .09, 17, 25, 2.6)
# over the Lexington tracks: a corridor down the west side and two bridges, with the trains right there below
c0, c1 = 38.2, VOID[0]; e1 = VOID[1]; SB, NBR = (1., 6.), (33., 38.)
ground(Q, c0, c1, -7, 44, 'corridor', 'floor_mezz'); roof(Q, c0, c1, -7, 44, CEIL); wall(Q, (c0, -7), (c0, 44), CEIL, W, [(9.5, 12.5, 2.5), (24., 32., 2.6)]); wall(Q, (c0, 44), (c1, 44), CEIL, W)
for d in np.arange(-4.75, 44, 4.5): lamp(Q, (c0 + c1) / 2, d, CEIL - .13, CEIL); beam(Q, c0, c1, d + 2.16, d + 2.34, CEIL); any(b[0] - .3 < d + 2.25 < b[1] + .3 for b in (SB, NBR)) or column(Q, c1 - .35, d + 2.25, CEIL, 'corridor')
def parapet(p, a, b, zone, tall=1.05):
    """A low tiled wall with a mesh on top, from a to b.  You look through it at the trains."""
    a, b = V(*a, 0), V(*b, 0); u = b - a; ln = np.linalg.norm(u); u = u / ln; n = V(u[1], -u[0], 0)
    if ln < .1: return
    for s in (1, -1): f, t = (a, b) if s > 0 else (b, a); wall(p, tuple((f + n * .06 * s)[:2]), tuple((t + n * .06 * s)[:2]), tall, 'wall_plain')
    p.quad(a + n * .06 + V(0, 0, tall), u * ln, -n * .12, 'steel', ((0, 0), (ln, 0), (0, .2)), 18)
    for i in range(int(ln / .45) + 1): q = a + u * min(ln, i * .45); p.tube((q[0], q[1], tall), 'h', .012, 1.15, 'green', 4, 8)
    for z in (tall + .55, tall + 1.13): p.rod((*a[:2], z), (*b[:2], z), .014, 'green', 4, 8)
    r = p.area(min(a[0], b[0]) - .06, max(a[0], b[0]) + .06, min(a[1], b[1]) - .06, max(a[1], b[1]) + .06); PLAN.rect('block', zone, r)
for a, b in ((-7, SB[0]), (SB[1], NBR[0]), (NBR[1], 44)): parapet(Q, (c1, a), (c1, b), 'corridor')
xd, xu = LX - LO, LX + LO
for (a, b), z, south, north in ((SB, 'bridge_s', (xu,), (xd, xu)), (NBR, 'bridge_n', (xd, xu), (xd,))):
    ground(Q, c1, e1, a, b, z, 'floor_mezz'); plate(Q, c1, e1, a, b, -.95, 'ceiling_us', True); [Q.quad(P0, U, (0, 0, .95), 'beam', ((0, 0), (9, 0), (0, .3)), 16) for P0, U in (((c1, a, -.95), (e1 - c1, 0, 0)), ((e1, b, -.95), (c1 - e1, 0, 0)))]
    for d, gaps in ((a, south), (b, north)):
        s = c1
        for g in sorted(gaps): parapet(Q, (s, d), (g - SW - .12, d), z); s = g + SW + .12
        parapet(Q, (s, d), (e1, d), z)
v0, v1 = VOID[2], VOID[3]; V7 = Part(mezz, 0, 0, PL); H7 = MZ - PL + CEIL
roof(V7, c1, e1, v0, v1, H7); wall(V7, (e1, v1), (e1, v0), H7, 'wall_old', low=3.05, lift=.4); wall(V7, (e1, v0), (c1, v0), H7, 'wall_old', low=3.05, lift=.4); wall(V7, (c1, v1), (e1, v1), H7, 'wall_old', low=3.05, lift=.4); wall(V7, (c1, 44), (c1, v1), H7, 'wall_old', low=3.05, lift=.4); wall(V7, (c1, v0), (c1, -7), H7, 'wall_old', low=3.05, lift=.4); wall(V7, (c1, -7), (c1, 44), MZ - PL, 'beam', low=3.05)
for x in (LX - 10, LX - 3.4, LX + 3.4, LX + 10):
    for d in np.arange(v0 + 2.5, v1, 4.5): lamp(V7, x, d, H7 - .45, H7)
# the quiet way round from the west end of the L
w0, w1 = -68., -64.2; ground(Q, w0, w1, -3, 32, 'west', 'floor_tile'); ground(Q, w1, x0, 28.4, 32, 'west', 'floor_tile'); roof(Q, w0, w1, -3, 32, 2.4); roof(Q, w1, x0, 28.4, 32, 2.4)
wall(Q, (w1, -3), (w0, -3), 2.4, 'wall_old'); wall(Q, (w0, -3), (w0, 32), 2.4, 'wall_old'); wall(Q, (w0, 32), (x0, 32), 2.4, 'wall_old'); wall(Q, (x0, 28.4), (w1, 28.4), 2.4, 'wall_old'); wall(Q, (w1, 28.4), (w1, -3), 2.4, 'wall_old', [(26.9, 29.9, 2.4)])
for d in np.arange(0, 32, 5.2): lamp(Q, (w0 + w1) / 2, d, 2.27, 2.4)
for x in np.arange(w1 + 2, x0, 5.2): lamp(Q, x, 30.2, 2.27, 2.4, True)
# ways out to the street
def way_out(x, w, d, way, z, frm, name, busy, label):
    """Turnstiles, then stairs up to the street."""
    p = Part(mezz, x, d, MZ, 0 if way > 0 else 2); ground(p, -w / 2, w / 2, 0, 10, z, 'floor_mezz'); roof(p, -w / 2, w / 2, 0, 10, 2.6); wall(p, (-w / 2, 0), (-w / 2, 10), 2.6, W); wall(p, (w / 2, 10), (w / 2, 0), 2.6, W); wall(p, (-w / 2, 10), (w / 2, 10), 2.6, W, [(w / 2 - 1.5, w / 2 + 1.5, 2.5)])
    n = int(w - .6); turnstiles(p, 4, -n / 2, n, z, way); r = (w - n) / 2 - .1
    for a, b in ((-w / 2, -n / 2 - .14), (n / 2 + .14, w / 2)): fence(p, a, b, 4, z) if r > .1 else None
    lane(p, -n / 2, n / 2, 2.4, 5.6, z)
    for y in (2., 6., 8.8): lamp(p, -1.4, y, 2.46, 2.6); lamp(p, 1.4, y, 2.46, 2.6)
    s = PLAN.zone('st_' + z[4:]); q = Part(mezz, *(p.o + p.spin((0, 10, 0)))[:2], MZ, 0 if way > 0 else 2); ln, up = shaft(q, -1.5, 1.5, ((0, 4.2),), s, W); foot(q, -1.5, 1.5, z, s); ground(Part(mezz, *(q.o + q.spin((0, ln, 0)))[:2], MZ + up, 0 if way > 0 else 2), -1.5, 1.5, 0, 1.5, s, 'stair')
    q.quad((-1.5, ln + 1.5, up), (3, 0, 0), (0, 0, 2.5), 'night', ((0, 1), (1, 0), (0, -1)), 8); PLAN.spot(f'goal {name} {busy} spot @ {label.replace(" ", "_")}', s, *(q.o + q.spin((0, ln + .8, 0)))[:2]); near(frm, z); near(z, s); return p
OUT_SW = way_out(BX, 7., 12, -1, 'out_sw', 'hall', 'street_sw', 14, '14 St & Broadway'); OUT_SE = way_out((c0 + c1) / 2, c1 - c0, -7, -1, 'out_se', 'corridor', 'street_se', 20, '14 St & 4 Av'); OUT_N = way_out(BX, 7., 152, 1, 'out_n', 'north', 'street_n', 9, '16 St')
wall(Q, (c1, -7), (c0, -7), CEIL, W, [(0, c1 - c0, 2.6)])
near('hall', 'gallery', 'link', 'west'); near('gallery', 'north'); near('link', 'corridor'); near('corridor', 'bridge_s', 'bridge_n'); near('bridge_s', 'bridge_n', 'lex_down', 'lex_up'); near('bridge_n', 'lex_down', 'lex_up'); near('corridor', 'lex_down')

# ---- trains.  letter, color, ring, ink, where it goes, which way, its row on the sheet of train signs, seats
T = lambda l, c, ring, ink, to, way, row, seats: (l, '#' + c, ring, ink, to.replace(' ', '_'), way.replace(' ', '_'), row, seats)
w = '#FFFFFF'; k = '#000000'; S = 3.75
SERV = {
    'l/west': [T('L', SL, 'circle', w, '8 Av', 'West Side', 0, 'blue')], 'l/east': [T('L', SL, 'circle', w, 'Canarsie-Rockaway Pkwy', 'Brooklyn', 1, 'blue')],
    'bway_down/local': [T('R', Y, 'circle', k, 'Bay Ridge-95 St', 'Downtown', 2, 'orange'), T('W', Y, 'circle', k, 'Whitehall St', 'Downtown', 3, 'orange')], 'bway_down/express': [T('N', Y, 'circle', k, 'Coney Island', 'Downtown', 4, 'orange'), T('Q', Y, 'circle', k, 'Coney Island', 'Downtown', 5, 'orange')],
    'bway_up/local': [T('R', Y, 'circle', k, 'Forest Hills-71 Av', 'Uptown', 6, 'orange'), T('W', Y, 'circle', k, 'Astoria-Ditmars Blvd', 'Uptown', 7, 'orange')], 'bway_up/express': [T('N', Y, 'circle', k, 'Astoria-Ditmars Blvd', 'Uptown', 8, 'orange'), T('Q', Y, 'circle', k, '96 St', 'Uptown', 9, 'orange')],
    'lex_down/local': [T('6', G, 'circle', w, 'Brooklyn Bridge', 'Downtown', 10, 'blue')], 'lex_down/express': [T('4', G, 'circle', w, 'Crown Hts-Utica Av', 'Downtown', 11, 'blue'), T('5', G, 'circle', w, 'Flatbush Av', 'Downtown', 12, 'blue')],
    'lex_up/local': [T('6', G, 'circle', w, 'Parkchester', 'Uptown', 13, 'blue'), T('6', G, 'diamond', w, 'Pelham Bay Park', 'Uptown', 14, 'blue')], 'lex_up/express': [T('4', G, 'circle', w, 'Woodlawn', 'Uptown', 15, 'blue'), T('5', G, 'circle', w, 'Eastchester-Dyre Av', 'Uptown', 16, 'blue')]}
def run(p, x, name, side, drives, zone, stop, busy): train(p, name, x, S, 8, side, drives, zone, ('14_St-Union_Sq', stop), LEN, SERV[name]); lit_train(cars, p, x, S, 8, side); PLAN.after.append((f'goal {name.replace("/", "_")} {busy} train {name}', stop, 0, 0))
run(P, -5.66, 'l/west', 1, -1, 'train_l1', 'l', 14); run(P, 5.66, 'l/east', -1, 1, 'train_l2', 'l', 20)
for room, x, d0, n, side, dr, b in ((bway, BX - BO, BD, 'bway_down', -1, -1, (9, 12)), (bway, BX + BO, BD, 'bway_up', 1, 1, (9, 12)), (lex, xd, DN, 'lex_down', -1, -1, (9, 16)), (lex, xu, UP, 'lex_up', 1, 1, (12, 15))):
    p = Part(room, x, d0, PL)
    for t, s, bz in (('local', side, b[0]), ('express', -side, b[1])): run(p, s * ((WIDE if room is bway else WL) / 2 + 1.66), f'{n}/{t}', -s, dr, f'train_{n.replace("bway_", "")}_{t}', n, bz)

# ---- benches, trash cans, clocks and the rest
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'union_sq_things.py')).read())

# ---- signs.  Every arrow is checked by the game's tests: follow it and you have to get closer
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'union_sq_signs.py')).read())

# ---- write it all down
zones = PLAN.names; link = {z: {z} for z in zones}
for a, b in NEXT: link[a].add(b); link[b].add(a)
for z in zones: PLAN.sees.append([z, *sorted(set().union(*(link[y] for y in link[z])) - {z})])
stairs = lambda t, n: [f'{t}{i + 1}' for i in range(n)]
PIECES = {'us_l': (low, ['l', 'train_l1', 'train_l2', 'w1', 'b1', 'b2', 'e1', 'e2', 'belt', 'im']), 'us_bway': (bway, ['bway_down', 'bway_up', *(z for z in zones if z.startswith(('train_down', 'train_up'))), *stairs('d', 5), *stairs('u', 5)]),
          'us_lex': (lex, ['lex_down', 'lex_up', *(z for z in zones if z.startswith('train_lex')), *stairs('x', 3), *stairs('y', 3)]), 'us_mezz': (mezz, ['hall', 'gallery', 'north', 'link', 'corridor', 'bridge_s', 'bridge_n', 'west', 's1', 's2', 'out_sw', 'out_se', 'out_n', 'st_sw', 'st_se', 'st_n'])}
os.makedirs(OUT, exist_ok=True); PLAN.pack(); PLAN.write(OUT + '/union_sq.plan', [f'piece {n} {" ".join(z)}' for n, (_, z) in PIECES.items()]); json.dump(BOARDS, open(OUT + '/boards.json', 'w')); print(len(BOARDS), 'boards', len(zones), 'zones', {n: len(r.q) for n, (r, _) in PIECES.items()}, flush=True)
if SPP: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'union_sq_light.py')).read())
