# 14 St-Union Sq, in New York.  Set out like the real one: the L at the bottom under 14 St, Broadway and Lexington
# crossing over it a floor up, and the mezzanine on top of all of them.  Heights come from the elevator rises, and the
# platform lengths and widths are the documented ones where anybody has published them.
#   blender -b --python tools/union_sq.py -- TEXTURE_DIR OUT_DIR [samples, 0 for the plan alone]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from station_kit import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
low, bway, lex, mezz = (Room(.40) for _ in range(4)); cars = Room(.2)
BX, LX = -28., 58.              # the middle of the Broadway tracks and of the Lexington tracks, metres east of the L's middle
IM, MZ, MX = 4.2, 8.05, 7.60   # the little mezzanine, Broadway's, and the IRT's a few steps lower
PL, PX = 4.94, 4.55            # Broadway is 3.11 below the mezzanine. Lexington is a little lower again
WIDE, WL = 5.69, 8.6; BO, LO = 3.55 + WIDE / 2, 3.55 + WL / 2; BO0 = BO
NB = 35; LEN = NB * BAY; LEN_B, LEN_X = 187.5, 160.   # the L, Broadway, and Lexington platforms
CEIL, TOP_B, TOP_X = 3.0, 2.72, 2.55                  # mezzanine ceiling, then the two platform ceilings under it
Y, G, SL = 'F6BC26', '009952', '7C858C'
NQRW, LEXI, ELL = ('N', 'Q', 'R', 'W'), ('4', '5', '6'), ('L',)
for z, s in (('l', 'L'), ('bway_down', 'P'), ('bway_up', 'P'), ('lex_down', 'P'), ('lex_up', 'P'), ('im', 'im'), ('hall', 'M'), ('gallery', 'M'), ('north', 'M'), ('link', 'M'), ('corridor', 'M'), ('bridge_s', 'M'), ('bridge_n', 'M'), ('west', 'M'), ('out_sw', 'M'), ('out_se', 'M'), ('out_n', 'M'), ('out_lw', 'M'), ('out_15', 'M'), ('out_zk', 'M'), ('out_pk', 'M'), ('out_pw', 'M')): PLAN.zone(z, s)
NEXT = []
def near(a, *b): NEXT.extend((a, c) for c in b)

# ---- the L: one island, 8 Av trains on the north side, Brooklyn trains on the south
P = Part(low, -LEN / 2, 0, 0, 3); at = lambda x: x + LEN / 2      # along the platform is east
W1 = Part(low, -46, 0, 0, 1); B1 = Part(low, BX - BO0 - 3.75, 0, 0, 3); B2 = Part(low, BX + BO0 + 7.95, 0, 0, 1); E1 = Part(low, 6, 0, 0, 3); E2 = Part(low, 36.3, 0, 0, 1)
feet = [(-1.5, 1.5, at(-64.2), at(-46)), (-1.2, 1.2, at(BX - BO0 - 3.75), at(BX - BO0 + 3.15)), (-1.2, 1.2, at(BX + BO0 + 1.05), at(BX + BO0 + 7.95)), (-1.6, 1.6, at(6), at(13.2)), (-1.75, 1.75, at(27.2), at(36.3))]
feet += [(-4., -1.2, at(x - 1.2), at(x + 1.2)) for x in (BX - BO0 + 2.1, BX + BO0 + 2.1)]   # their second flights climb through the L roof
island(P, 8., NB, 'l', feet, True, 'ochre', thick=.18, dark=True); track(P, -4., -1, LEN, 4.1, 'wall_l', 0, holes=[(at(x - 1.4), at(x + 1.4)) for x in (BX - BO0 + 2.1, BX + BO0 + 2.1)]); track(P, 4., 1, LEN, 4.1, 'wall_l', 0)
for p, a, b, ln, z in ((W1, -1.5, 1.5, 18.2, 'w1'), (B1, -1.2, 1.2, 6.9, 'b1'), (B2, -1.2, 1.2, 6.9, 'b2'), (E1, -1.6, 1.6, 7.2, 'e1')): PLAN.zone(z); housing(p, a, b, 0, ln, TOP, 'l', 'wall_plain'); foot(p, a, b, 'l', z)
shaft(W1, -1.5, 1.5, ((0, 4.6), (4.4, 0), (0, 3.45)), 'w1', middle=True); top(W1, -1.5, 1.5, 18.2, MZ, 'w1', 'west')
for p, x, z, up, turn in ((B1, BX - BO0 + 2.1, 'b1', 'bway_down', -1), (B2, BX + BO0 + 2.1, 'b2', 'bway_up', 1)):
    shaft(p, -1.2, 1.2, ((0, PL / 2), (.6, 0)), z); q = Part(low, x, 1.2, PL / 2); x0, x1 = -1.05, 1.05      # halfway up it turns to face uptown
    plate(p, -1.2, 1.2, 4.8, 6.9, PL / 2, 'floor_tile'); walk(p, -1.2, 1.2, 4.8, 6.9, z, PL / 2); roof(p, -1.2, 1.2, 4.8, 6.9, PL / 2 + 2.5); s = -turn
    wall(q, (x1, -2.4), (x0, -2.4), 2.5, 'wall_plain'); wall(q, *(((x1, 0), (x1, -2.4)) if s > 0 else ((x0, -2.4), (x0, 0))), 2.5, 'wall_plain'); roof(q, x0 - .3, x1 + .3, -2.6, .4, 2.5); lamp(q, 0, -1.2, 2.37, 2.5, True)
    shaft(q, x0, x1, ((0, PL / 2), (.6, 0)), z); top(q, x0, x1, 4.8, PL / 2, z, up); walk(q, x0 - 1.2, x1 + 1.2, 3.8, 10., up, PL / 2)
shaft(E1, -1.6, 1.6, ((0, IM),), 'e1'); top(E1, -1.6, 1.6, 7.2, IM, 'e1', 'im')
# by the escalator, a narrow stair
PLAN.zone('e2'); PLAN.zone('belt'); housing(E2, -1.75, 1.75, 0, 9.1, TOP, 'l', 'wall_plain'); treads(E2, -1.70, -.10, .95, 24, RISE); K = RISE / RUN
plate(E2, -1.75, 1.75, 0, .95, 0, 'floor_tile', holes=[(.02, 1.58, 0, .95)]); plate(E2, -1.75, 1.75, 8.15, 9.1, IM, 'floor_tile', holes=[(.02, 1.58, 8.15, 9.1)]); rail(E2, -1.62, .95, 8.15, 0, IM, -1); rail(E2, -.04, .95, 8.15, 0, IM)
for x, a, b in ((-1.75, 0, 9.1), (1.75, 9.1, 0)): E2.quad((x, a, -.3), (0, b - a, 0), (0, 0, IM + 2.9), 'wall_plain', ((0, 1), (9.1 / BAY, 0), (0, -(IM + 2.9) / TILE)), 32)
E2.quad((-1.75, 1.2, 2.5), (3.5, 0, 0), (0, -1.2, 0), 'ceiling_us', ((0, 0), (1.2, 0), (0, .4)), 28); E2.quad((-1.75, 8.2, IM + 2.5), (3.5, 0, 0), (0, -7., -IM), 'ceiling_us', ((0, 0), (1.2, 0), (0, 2.4)), 28); E2.quad((-1.75, 9.1, IM + 2.5), (3.5, 0, 0), (0, -.9, 0), 'ceiling_us', ((0, 0), (1.2, 0), (0, .3)), 28)
for d, h in ((1.6, 2.6), (4.2, 4.15), (6.8, 5.75)): lamp(E2, 0, d, h - .02, h + .1, True)
walk(E2, -1.70, -.10, 0, .95, 'e2'); walk(E2, -1.70, -.10, .95, 8.15, 'e2', 0, IM); walk(E2, -1.70, -.10, 8.15, 9.1, 'e2', IM); foot(E2, -1.70, -.10, 'l', 'e2', .01); top(E2, -1.70, -.10, 9.1, IM, 'e2', 'im', .01)
walk(E2, .30, 1.30, 0, .9, 'belt'); walk(E2, .30, 1.30, .9, 8.2, 'belt', 0, IM); walk(E2, .30, 1.30, 8.2, 9.1, 'belt', IM); foot(E2, .30, 1.30, 'l', 'belt', .01); top(E2, .30, 1.30, 9.1, IM, 'belt', 'im', .01)
v = E2.spin((0, .433, 0)); PLAN.rect('belt', 'belt', E2.area(.30, 1.30, .3, 8.8), f'{v[0]:.2f} {v[1]:.2f}'); block(E2, -.10, .30, 0, 1.2, 'l'); block(E2, 1.30, 1.75, 0, 1.2, 'l')
prop(E2, 'escalator', .8, .9, 'belt')

# ---- the little mezzanine over the L
X0, X1, D0, D1 = 13.2, 27.2, -6., 6.; I = Part(low, 0, 0, IM); ground(I, X0, X1, D0, D1, 'im'); roof(I, X0, X1, D0, D1, 2.6); services(I, X0 + .3, X1 - .3, D0 + .3, D1 - .3, 2.6, True)
wall(I, (X1, D0), (X0, D0), 2.6, 'wall_mezz'); wall(I, (X0, D0), (X0, D1), 2.6, 'wall_mezz', [(4.4, 7.6, 2.5)]); wall(I, (X0, D1), (X1, D1), 2.6, 'wall_mezz', [(1., 4.2, 2.5)]); wall(I, (X1, D1), (X1, D0), 2.6, 'wall_mezz', [(.5, 3.5, 2.5), (4.25, 7.75, 2.5)])
for x in (16.2, 20.2, 24.2):
    for d in (-3.2, .5, 4.2): lamp(I, x, d, 2.45, 2.6)
for x in (16.4, 24.0):
    for d in (-3.4, 3.4): column(I, x, d, 2.6, 'im', m='ochre', wide=.18)
framed(I, (22., D1), (23.6, D1), 'map', .75, 1.6); framed(I, (19.5, D0), (18.45, D0), 'poster_0')
S1, S2 = Part(mezz, 15.8, 6, IM), Part(mezz, 27.2, 4.0, IM, 3)
for p, a, b, z, up, lv in ((S1, -1.6, 1.6, 's1', 'link', MZ), (S2, -1.5, 1.5, 's2', 'corridor', MX)): PLAN.zone(z); shaft(p, a, b, ((0, (lv - IM) / 2), (11 - 2 * round((lv - IM) / 2 / RISE) * RUN, 0), (0, (lv - IM) / 2)), z, 'wall_mezz'); foot(p, a, b, 'im', z); top(p, a, b, 11., lv - IM, z, up)
near('l', 'w1', 'b1', 'b2', 'e1', 'e2', 'belt', 'train_l1', 'train_l2'); near('im', 'e1', 'e2', 'belt', 's1', 's2'); near('b1', 'bway_down'); near('b2', 'bway_up'); near('w1', 'west'); near('s1', 'link'); near('s2', 'corridor')

# ---- Broadway: two islands, locals on the outside, expresses in the middle
BD = 6.; holes_up = []; SW = 1.2; STRAIGHT = []; ARC_CARS = []; ARCS = []; TURNED = []; BWAY_TRAINS = []
def stair_set(room, x, h, spots, lower, tag, m, uppers, cut=True, ceil=TOP, top=MZ):
    """spots are (where the foot is, which way it climbs).  Gives back the holes, in real positions."""
    out = []
    for i, (d, way) in enumerate(spots):
        p = Part(room, x, d, h, 0 if way > 0 else 2); z = f'{tag}{i + 1}'; q = open_stairs(p, -SW, SW, top - h, lower, uppers[i], z, m, ceil=ceil, cut=cut); near(lower, z); near(z, uppers[i])
        if q: a = p.area(*q); out.append((a[0], a[2], a[1], a[3]))
    return out
SPOTS = ((16., 1), (40., -1), (48., 1), (132., -1), (150., 1)); UPS = ('hall', 'hall', 'hall', 'gallery', 'north')   # three stairs south, two north, and the elevator between them
for x, name, side, tag in ((BX - BO, 'bway_down', -1, 'd'), (BX + BO, 'bway_up', 1, 'u')):
    h = stair_set(bway, x, PL, SPOTS, name, tag, 'wall_plain', UPS, ceil=TOP_B); holes_up += h; p = Part(bway, x, BD, PL); near(name, *(f'train_{name[5:]}_{t}' for t in ('local', 'w', 'express')))
    island(p, WIDE, 42, name, [(a - x, b - x, c - BD, d - BD) for a, b, c, d in h], True, 'grass', flat=True, T=TOP_B, inset=1.07, length=LEN_B); track(p, side * WIDE / 2, side, LEN_B, 4.1, 'wall_bway', 1, T=TOP_B); track(p, -side * WIDE / 2, -side, LEN_B, 3.55, T=TOP_B)
    for d, gap in ((0., (WIDE / 2 - 1.05, WIDE / 2 + 1.05, 2.5)), (LEN_B, None)): wall(p, *(((-WIDE / 2, d), (WIDE / 2, d)) if d else ((WIDE / 2, d), (-WIDE / 2, d))), TOP_B, 'wall_plain', [gap] if gap else [])
M = Part(bway, BX, BD, PL)
for i in range(round(LEN_B / 1.5) + 1): M.box(-.12, .12, i * 1.5 - .1, i * 1.5 + .1, -1.15, TOP_B + .3, 'iron', 1, 'h+h-', 12)

# ---- Lexington: the two platforms are not level with each other.  Both have their stairs at the front of the train
DN, UP = -20., -95.; LEX_SPOTS = {'lex_down': ((11.1, -1), (27.9, 1), (43.1, -1)), 'lex_up': ((11.1, -1), (27.9, 1), (-4.1, 1))}; VOID = (LX - LO - WL / 2 - 4.1, LX + LO + WL / 2 + 4.1, -10., 50.)    # over this part the roof is up at the mezzanine's
for x, d0, name, side, spots, tag in ((LX - LO, DN, 'lex_down', -1, LEX_SPOTS['lex_down'], 'x'), (LX + LO, UP, 'lex_up', 1, LEX_SPOTS['lex_up'], 'y')):
    ups = ('bridge_s', 'bridge_n', 'bridge_n' if name == 'lex_down' else 'bridge_s'); a = len(lex.q); stair_set(lex, x, PX, spots, name, tag, 'wall_plain', ups, cut=False, ceil=TOP_X, top=MX); STRAIGHT.append((a, len(lex.q))); p = Part(lex, x, d0, PX); near(name, *(f'train_{name}_{t}' for t in ('local', 'express')))
    island(p, WL, 36, name, [], True, 'navy', floor='floor_lex', T=TOP_X, length=LEN_X, cut_h=MX - PX + CEIL - .15, skip=[(-WL / 2, WL / 2, VOID[2] - d0, VOID[3] - d0)]); track(p, side * WL / 2, side, LEN_X, 4.1, 'wall_lex', None, half=1.33, T=TOP_X, abandoned=True); track(p, -side * WL / 2, -side, LEN_X, 3.55, half=1.33, T=TOP_X)
    for d in (0., LEN_X): wall(p, *(((-WL / 2, d), (WL / 2, d)) if d else ((WL / 2, d), (-WL / 2, d))), TOP_X, 'wall_plain')
    for a, b in (((UP - BORE, DN - BORE),) if name == 'lex_up' else ((UP + LEN_X + BORE, DN + LEN_X + BORE),)): wall(Part(lex, LX, 0, PX), *(((0, a), (0, b)) if name == 'lex_up' else ((0, b), (0, a))), TOP_X + .3, 'stair', low=-1.15, den=12)
M = Part(lex, LX, 0, PX)
for i in range(round((UP + LEN_X - DN) / 1.5) + 1): d = DN + i * 1.5; M.box(-.12, .12, d - .1, d + .1, -1.15, (MX - PX + CEIL if VOID[2] < d < VOID[3] else TOP_X + .3), 'iron', 1, 'h+h-', 12)

# ---- the mezzanine
_a = len(mezz.q)
Q = Part(mezz, 0, 0, MZ); QX = Part(mezz, 0, 0, MX); x0, x1 = BX - BO - 2.6, BX + BO + 2.6; MEZZ_N = 158.   # 146 m of it. South is wide, north is not as wide
MEZZ = ((12, 66, BO + 2.6), (66, 116, 8.3), (116, MEZZ_N, 8.0)); wall_x = lambda d: BX + next(w for c, e, w in MEZZ if d < e + .1)
for c, d, w in MEZZ:
    z = 'hall' if c < 66 else 'gallery'
    ground(Q, BX - w, BX + w, c, min(d, 134) if c < 134 else d, z, 'floor_mezz', holes_up) if c < 134 else None
    if d > 134: ground(Q, BX - w, BX + w, max(c, 134), d, 'north', 'floor_mezz', holes_up)
    roof(Q, BX - w, BX + w, c, d, CEIL, 'ceiling_mezz'); services(Q, BX - w + .3, BX + w - .3, c + 1, d - 1, CEIL)
    for q, r in cuts(c, d):
        for k in range(5): lamp(Q, BX - w + (k + .5) * 2 * w / 5, (q + r) / 2, CEIL - .48, CEIL, ln=2.5, holes=holes_up)
        beam(Q, BX - w, BX + w, q - .09, q + .09, CEIL)
W = 'wall_mezz'; side = lambda a, b, c, d, gaps=(): wall(Q, (a, b), (c, d), CEIL, W, gaps)
side(x1, 12, x0, 12, [((x1 - x0) / 2 - 3.5, (x1 - x0) / 2 + 3.5, 2.6)])
for c, d, w in MEZZ:
    side(BX - w, c, BX - w, d, [(16.4, 20., 2.4)] if c == 12 else [(21.5, 26.5, 2.6)] if c == 116 else []); side(BX + w, d, BX + w, c, [(d - 24.05, d - 17.95, 2.85)] if c == 12 else [(13.5, 18.5, 2.6)] if c == 66 else [])
    border(Q, BX - w, BX - w + .45, c + (20.2 if c == 12 else 0), d); border(Q, BX + w - .45, BX + w, c + (12.2 if c == 12 else 0), d)
    if c > 12:
        old = next(v for a, e, v in MEZZ if e == c)
        side(BX - old, c, BX - w, c); side(BX + w, c, BX + old, c)
side(BX - 8.0, MEZZ_N, BX + 8.0, MEZZ_N, [(8.0 - 3.5, 8.0 + 3.5, 2.6)])
for x in (BX - 3.6, BX + 3.6):
    for d in np.arange(16.5, MEZZ_N - 2, 4.5): column(Q, x, d, CEIL, 'hall' if d < 66 else 'gallery' if d < 134 else 'north', m='grass', wide=.17, notice=int(d // 4.5) if int(d // 4.5) % 2 else None)
TURNED.append((_a, len(mezz.q)))
# the wide way across to Lexington, sloping down the whole way, red tile band and all
a0, a1, L0, L1 = x1 - 2, 38.2, 17.95, 24.05; LINK_Z = lambda x: (MX - MZ) * min(1, max(0, (x - 24) / 6))
R = Part(mezz, a0, 0, MZ, 3)
for a, b in ((a0, 24), (24, 30), (30, a1)): walk(R, -L1, -L0, a - a0, b - a0, 'link', LINK_Z(a), LINK_Z(b))
for a, b in cuts(a0, a1, at=(24, 30)):
    Q.quad((a, L0, LINK_Z(a)), (b - a, 0, LINK_Z(b) - LINK_Z(a)), (0, L1 - L0, 0), 'floor_mezz', (((a - a0) / BAY, 0), ((b - a) / BAY, 0), (0, (L1 - L0) / BAY)), 40)
    Q.quad((a, L1, 2.85 + LINK_Z(a)), (b - a, 0, LINK_Z(b) - LINK_Z(a)), (0, L0 - L1, 0), 'ceiling_mezz', ((a / 3, L1 / 3), ((b - a) / 3, 0), (0, (L0 - L1) / 3)), 34)
    for y0, y1 in ((L0, L0 + .45), (L1 - .45, L1)): Q.quad((a, y0, LINK_Z(a) + .004), (b - a, 0, LINK_Z(b) - LINK_Z(a)), (0, y1 - y0, 0), 'floor_edge', ((0, 0), ((b - a) / BAY, 0), (0, .1)), 26)
ground(Q, 14.2, 17.4, 16., L0 + .6, 'link', 'floor_mezz')   # the stair from the little mezzanine actually lands in the corridor
wall(Q, (a1, L0), (a0, L0), 2.85, 'wall_red', [(a1 - 17.4, a1 - 14.2, 2.5)], low=-.5); wall(Q, (a0, L1), (a1, L1), 2.85, 'wall_red', low=-.5)
services(Q, a0 + 1, a1 - 1, L0 + .3, L1 - .3, 2.85, True)
for q, r in cuts(a0, a1):
    if q > a0 + 1: column(Part(mezz, 0, 0, MZ + LINK_Z(q)), q, 21, 2.85, 'link', m='navy' if q > 12 else 'grass', wide=.17)
    lamp(Q, (q + r) / 2, 18.7, 2.38 + LINK_Z((q + r) / 2), 2.85 + LINK_Z((q + r) / 2), True, 2.5); lamp(Q, (q + r) / 2, 21, 2.32 + LINK_Z((q + r) / 2), 2.85 + LINK_Z((q + r) / 2), True, 3.8); lamp(Q, (q + r) / 2, 23.3, 2.38 + LINK_Z((q + r) / 2), 2.85 + LINK_Z((q + r) / 2), True, 2.5); beam(Q, q - .09, q + .09, L0, L1, 2.85 + LINK_Z(q))
# over the Lexington tracks: a corridor down the west side and two bridges, with the trains right there below
c0, c1 = 38.2, VOID[0]; e1 = VOID[1]; SB, NBR = (1., 6.), (33., 38.)
ground(QX, c0, c1, -7, 44, 'corridor', 'floor_mezz'); roof(QX, c0, c1, -7, 44, CEIL, 'ceiling_mezz'); services(QX, c0 + .3, c1 - .3, -6, 43, CEIL); wall(QX, (c0, -7), (c0, 44), CEIL, 'wall_red', [(9.5, 12.5, 2.5), (24.95, 31.05, 2.85)]); wall(QX, (c0, 44), (c1, 44), CEIL, 'wall_red')
for d in np.arange(-4.75, 44, 4.5): lamp(QX, (c0 + c1) / 2, d, CEIL - .48, CEIL, ln=2.5); beam(QX, c0, c1, d + 2.16, d + 2.34, CEIL); any(b[0] - .3 < d + 2.25 < b[1] + .3 for b in (SB, NBR)) or column(QX, c1 - .45, d + 2.25, CEIL, 'corridor', m='navy', wide=.17)
for a, b in ((-7, SB[0]), (SB[1], NBR[0]), (NBR[1], 44)): iron_fence(QX, (c1, a), (c1, b), 'corridor', girder=(2.30, CEIL))
xd, xu = LX - LO, LX + LO
for (a, b), z, south, north in ((SB, 'bridge_s', (xu,), (xd, xu)), (NBR, 'bridge_n', (xd, xu), (xd,))):
    ground(QX, c1, e1, a, b, z, 'floor_mezz'); plate(QX, c1, e1, a, b, -.95, 'ceiling_us', True); [QX.quad(P0, U, (0, 0, .95), 'cream', ((0, 0), (9, 0), (0, .3)), 16) for P0, U in (((c1, a, -.95), (e1 - c1, 0, 0)), ((e1, b, -.95), (c1 - e1, 0, 0)))]
    for d, gaps in ((a, south), (b, north)):
        s = c1
        for g in sorted(gaps): railing(QX, (s, d), (g - SW - .12, d), z); s = g + SW + .12
        railing(QX, (s, d), (e1, d), z)
for d in np.arange(-2, 48, 9.):   # riveted girders over the cut, dark art panels between them
    QX.box(c1, e1, d - .09, d + .09, CEIL - .55, CEIL, 'cream', 1.2, 'h+', 18)
    for x in np.arange(c1 + 3, e1 - 2, 7.5): QX.box(x - 1.5, x + 1.5, d - .13, d + .13, CEIL - .52, CEIL - .06, 'wall_old', 1, 'h+h-', 18)
v0, v1 = VOID[2], VOID[3]; V7 = Part(mezz, 0, 0, PX); H7 = MX - PX + CEIL
roof(V7, c1, e1, v0, v1, H7); wall(V7, (e1, v1), (e1, v0), H7, 'wall_old', [(12., 17., MX - PX + 2.6), (44., 49., MX - PX + 2.6)], low=TOP_X, lift=.4); wall(V7, (e1, v0), (c1, v0), H7, 'wall_old', low=TOP_X, lift=.4); wall(V7, (c1, v1), (e1, v1), H7, 'wall_old', low=TOP_X, lift=.4); wall(V7, (c1, 44), (c1, v1), H7, 'wall_old', low=TOP_X, lift=.4); wall(V7, (c1, v0), (c1, -7), H7, 'wall_old', low=TOP_X, lift=.4); wall(V7, (c1, -7), (c1, 44), MX - PX, 'cream', low=TOP_X)
for x in (LX - 10, LX - 3.4, LX + 3.4, LX + 10):
    for d in np.arange(v0 + 2.5, v1, 4.5): lamp(V7, x, d, H7 - .45, H7, ln=3.4)
# the L's own mezzanine at the west end, and the quiet way round from it
w0, w1 = -68., -64.2; ground(Q, -74, w1, -7, 9, 'west', 'floor_tile'); ground(Q, w0, w1, 9, 32, 'west', 'floor_tile'); ground(Q, w1, x0, 28.4, 32, 'west', 'floor_tile'); walk(Q, x0, x0 + 4, 28.4, 32, 'west')
roof(Q, -74, w1, -7, 9, CEIL, 'ceiling_mezz'); roof(Q, w0, w1, 9, 32, 2.4, 'ceiling_us'); roof(Q, w1, x0, 28.4, 32, 2.4, 'ceiling_us')
for d in np.arange(9.5, 32, 1.5): beam(Q, w0, w1, d - .07, d + .07, 2.4)
for x in np.arange(w1 + 1, x0, 1.5): beam(Q, x - .07, x + .07, 28.4, 32, 2.4)
wall(Q, (w1, -7), (-74, -7), CEIL, 'wall_plain', [(2.8, 7.8, 2.6)]); wall(Q, (-74, -7), (-74, 9), CEIL, 'wall_plain'); wall(Q, (-74, 9), (w0, 9), CEIL, 'wall_plain'); wall(Q, (w0, 9), (w0, 32), 2.4, 'wall_plain'); wall(Q, (w0, 32), (x0, 32), 2.4, 'wall_plain'); wall(Q, (x0, 28.4), (w1, 28.4), 2.4, 'wall_plain'); wall(Q, (w1, 28.4), (w1, -7), CEIL, 'wall_plain', [(26.9, 29.9, 2.4)])
for cx in (-71.5, -67.):
    for d in (-3.5, 5.5): column(Q, cx, d, CEIL, 'west', m='ochre', wide=.18)
for d in (-5, 0, 5, 8):
    for cx in (-71.5, -66.5): lamp(Q, cx, d, CEIL - .48, CEIL, ln=2.2)
services(Q, -73.7, -64.5, -6, 8, CEIL)
for d in np.arange(10, 32, 4.8):
    for x in (w0 + .38, w1 - .38): lamp(Q, x, d, 2.28, 2.4, ln=2.4)
for x in np.arange(w1 + 2, x0, 4.8):
    for d in (28.8, 31.6): lamp(Q, x, d, 2.28, 2.4, True, 2.4)
for x in (w0 + .18, w1 - .42): conduits(Q, x, 9, 32, 2.38, sizes=(.03, .03))
# ways out to the street
def way_out(x, w, d, way, z, frm, name, busy, label, paint='grass', main=False, high=False, lv=MZ, kind='sidewalk', turn=None):
    """A fare hall of its own, then stairs up to the street. The main one has seven readers
    split by a column, the ornate fence, a booth and a countdown you can read before paying."""
    turn = (0 if way > 0 else 2) if turn is None else turn; p = Part(mezz, x, d, lv, turn); ground(p, -w / 2, w / 2, 0, 10, z, 'floor_mezz'); roof(p, -w / 2, w / 2, 0, 10, CEIL, 'ceiling_mezz'); wall(p, (-w / 2, 0), (-w / 2, 10), CEIL, W); wall(p, (w / 2, 10), (w / 2, 0), CEIL, W); wall(p, (-w / 2, 10), (w / 2, 10), CEIL, W, [(w / 2 - 1.5, w / 2 + 1.5, 2.5)])
    groups = ((-3.9, 3), (.1, 4)) if main else ((.7, 2),) if high else ((-2.5, 5),)
    for a, n in groups: turnstiles(p, 4, a, n, z, way)
    lo, hi = groups[0][0], groups[-1][0] + groups[-1][1]
    if high:
        for cx in (-2.45, -.85):
            prop(p, 'high_turnstile', cx, 4, z, 180 if way < 0 else 0)
            for a, b in ((cx - .78, cx - .38), (cx + .38, cx + .78)): block(p, a, b, 3.2, 4.8, z)
            v = p.spin((0, 1, 0)); PLAN.spot(f'gate @ {v[0]:.0f} {v[1]:.0f}', z, *(p.o + p.spin((cx, 4, 0)))[:2])
        lo = -3.23; fence(p, -.07, .56, 4, z)
    for a, b in ((-w / 2, lo - .14), (hi + .14, w / 2)):
        fence(p, a, b, 4, z)
        for c in np.arange(a + 1.35, b, 2.7): prop(p, 'fence_circle', c, 4, z)
    if main: fence(p, -.76, -.04, 4, z)
    lane(p, lo, hi, 2.4, 5.6, z)
    for cx, cd in ((-.4, 4), (-w / 2 + 2.2, 1.2), (w / 2 - 2.2, 1.2), (-w / 2 + 2.2, 7.6), (w / 2 - 2.2, 7.6)) if main else ((-w / 2 + 1.8, 1.2), (w / 2 - 1.8, 7.6)):
        column(p, cx, cd, CEIL, z, m=paint, wide=.17)
    prop(p, 'booth', w / 2 - 1.35, 1.8, z, 180, (2.6, 1.7))
    prop(p, 'bench', -w / 2 + 1.4, 5.1, z, 90, (2.44, .7))
    if main: prop(p, 'clock', -w / 2 + 1.6, 4, 'lex_down')
    prop(p, 'help', -w / 2 + .25, 6.5, z, 90, (.46, .32)); prop(p, 'bin', w / 2 - .5, 6.2, z, 0, (.62, .62))
    for i, k in enumerate((0, 1, 2)): prop(p, f'ad_{k}', -w / 2 + .02, .8 + i * 1.18, z, 90)
    prop(p, 'red_recess', w / 2 - .02, 8.6, z, 270); prop(p, 'door_b', -w / 2 + .02, 8.8, z, 90)
    for y in (1.5, 4., 6.5, 9.):
        for cx in (-w / 4, w / 4): lamp(p, cx, y, CEIL - .48, CEIL, ln=2.2)
    for cx in (-w / 2 + .4, .8, w / 2 - .7): conduits(p, cx, 0, 10, CEIL - .05)
    if kind == 'building':
        for cx in (-3.3, 3.3): prop(p, 'escalator', cx, 6.0, z)
    s, u = 'st_' + z[4:], 'up_' + z[4:]; q = Part(mezz, *(p.o + p.spin((0, 10, 0)))[:2], lv, turn); ln = street(q, -1.5, 1.5, MZ + 3.81 - lv, s, u, kind); services(p, -w / 2 + .3, w / 2 - .3, .5, 9.5, CEIL); foot(q, -1.5, 1.5, z, s)
    PLAN.spot(f'goal {name} {busy} spot @ {label.replace(" ", "_")} {u}', s, *(q.o + q.spin((0, ln - 1.4, 0)))[:2]); near(frm, z); near(z, s); near(s, u); return p
OUT_SW = way_out(-26.8, 10., 13, -1, 'out_sw', 'hall', 'street_sw', 14, '14 St & Broadway', kind='park'); OUT_SE = way_out((c0 + c1) / 2, 12., -7, -1, 'out_se', 'corridor', 'street_se', 20, '14 St & 4 Av', 'navy', True, lv=MX); OUT_N = way_out(-57.1, 10., 154, 1, 'out_n', 'north', 'street_n', 9, '16 St', kind='park')
wall(QX, (c1, -7), (c0, -7), CEIL, W, [(0, c1 - c0, 2.6)])
OUT_LW = way_out(-69.5, 9., -7, -1, 'out_lw', 'west', 'street_lw', 8, '14 St & Broadway', 'ochre', high=True)
ground(QX, e1, 81.5, 33, 38, 'bridge_n', 'floor_mezz'); roof(QX, e1, 81.5, 33, 38, CEIL, 'ceiling_mezz'); wall(QX, (81.5, 33), (e1, 33), CEIL, W); wall(QX, (e1, 38), (81.5, 38), CEIL, W, [(1.5, 6.5, 2.6)]); wall(QX, (81.5, 38), (81.5, 33), CEIL, W); services(QX, e1 + .3, 81.2, 33.3, 37.7, CEIL, True)
for x in (76, 79.5): lamp(QX, x, 35.5, CEIL - .16, CEIL, True, 2.2)
OUT_15 = way_out(77.75, 8., 38, 1, 'out_15', 'bridge_n', 'street_15', 6, '15 St', 'navy', high=True, lv=MX, kind='building')
ground(QX, e1, 82.5, 1, 6, 'bridge_s', 'floor_mezz'); roof(QX, e1, 82.5, 1, 6, CEIL + .6, 'ceiling_mezz'); wall(QX, (82.5, 6), (e1, 6), CEIL + .6, W); wall(QX, (e1, 1), (82.5, 1), CEIL + .6, W, [(2., 7., 2.6)]); wall(QX, (82.5, 1), (82.5, 6), CEIL + .6, W); services(QX, e1 + .3, 82.2, 1.3, 5.7, CEIL + .6, True)
for x in (76, 80): lamp(QX, x, 3.5, CEIL + .12, CEIL + .6, True, 2.2)
OUT_ZK = way_out(78.75, 9., 1, -1, 'out_zk', 'bridge_s', 'street_zk', 12, '14 St & 4 Av', 'navy', lv=MX, kind='building')
near('hall', 'gallery', 'link', 'west'); near('gallery', 'north'); near('link', 'corridor'); near('corridor', 'bridge_s', 'bridge_n'); near('bridge_s', 'bridge_n', 'lex_down', 'lex_up'); near('bridge_n', 'lex_down', 'lex_up'); near('corridor', 'lex_down')

OUT_PK = way_out(-37.5, 8., 100, 1, 'out_pk', 'gallery', 'street_pk', 7, '15 St & Union Sq', high=True, kind='park', turn=3)

OUT_PW = way_out(-60.5, 8., 136, 1, 'out_pw', 'north', 'street_16w', 6, '16 St & Union Sq West', high=True, kind='park', turn=1)

# ---- trains.  letter, color, ring, ink, where it goes, which way, its row on the sheet of train signs, seats
T = lambda l, c, ring, ink, to, way, row, seats: (l, '#' + c, ring, ink, to.replace(' ', '_'), way.replace(' ', '_'), row, seats)
w = '#FFFFFF'; k = '#000000'
SERV = {
    'l/west': [T('L', SL, 'circle', w, '8 Av', 'West Side', 0, 'r160')], 'l/east': [T('L', SL, 'circle', w, 'Canarsie-Rockaway Pkwy', 'Brooklyn', 1, 'r160')],
    'bway_down/local': [T('R', Y, 'circle', k, 'Bay Ridge-95 St', 'Downtown', 2, 'r160')], 'bway_down/w': [T('W', Y, 'circle', k, 'Whitehall St', 'Downtown', 3, 'r68')], 'bway_down/express': [T('N', Y, 'circle', k, 'Coney Island', 'Downtown', 4, 'r68'), T('Q', Y, 'circle', k, 'Coney Island', 'Downtown', 5, 'r68')],
    'bway_up/local': [T('R', Y, 'circle', k, 'Forest Hills-71 Av', 'Uptown', 6, 'r160')], 'bway_up/w': [T('W', Y, 'circle', k, 'Astoria-Ditmars Blvd', 'Uptown', 7, 'r68')], 'bway_up/express': [T('N', Y, 'circle', k, 'Astoria-Ditmars Blvd', 'Uptown', 8, 'r68'), T('Q', Y, 'circle', k, '96 St', 'Uptown', 9, 'r68')],
    'lex_down/local': [T('6', G, 'circle', w, 'Brooklyn Bridge', 'Downtown', 10, 'r142')], 'lex_down/express': [T('4', G, 'circle', w, 'Crown Hts-Utica Av', 'Downtown', 11, 'r142'), T('5', G, 'circle', w, 'Flatbush Av', 'Downtown', 12, 'r142')],
    'lex_up/local': [T('6', G, 'circle', w, 'Parkchester', 'Uptown', 13, 'r142'), T('6', G, 'diamond', w, 'Pelham Bay Park', 'Uptown', 14, 'r142')], 'lex_up/express': [T('4', G, 'circle', w, 'Woodlawn', 'Uptown', 15, 'r142'), T('5', G, 'circle', w, 'Eastchester-Dyre Av', 'Uptown', 16, 'r142')]}
SHARE = {'bway_down/w': 'bway_down/local', 'bway_up/w': 'bway_up/local'}   # the W stops on the R's track, in older cars
def run(p, edge, name, side, drives, zone, stop, busy, length=LEN):
    """A train beside the platform edge at this x."""
    kind = SERV[name][0][-1]; long, half, _, n = CARS[kind]; n = 10 if kind == 'r160' and stop.startswith('bway') else 8 if kind in ('r160', 'r68') else n; x = edge - side * (half + GAP); start = (length - n * long + BETWEEN) / 2; train(p, name, x, start, kind, side, drives, zone, ('14_St-Union_Sq', stop), length, SERV[name], n, shared=name in SHARE or name in SHARE.values()); a = len(cars.q); name in SHARE or lit_train(cars, p, x, start, kind, side, n)
    if name in SHARE: PLAN.after.append((f'share {name} {SHARE[name]}', stop, 0, 0))
    if stop.startswith('lex'): ARC_CARS.append((a, len(cars.q))); ARCS.append((name, (p.o + p.spin((x, start, 0)))[:2]))
    if stop.startswith('bway'): BWAY_TRAINS.append((name, (a, len(cars.q))))
    PLAN.after.append((f'goal {name.replace("/", "_")} {busy} train {name}', stop, 0, 0))
run(P, -4., 'l/west', 1, -1, 'train_l1', 'l', 14); run(P, 4., 'l/east', -1, 1, 'train_l2', 'l', 20)
for room, x, d0, n, side, dr, b, h, length in ((bway, BX - BO, BD, 'bway_down', -1, -1, (5, 12), PL, LEN_B), (bway, BX + BO, BD, 'bway_up', 1, 1, (5, 12), PL, LEN_B), (lex, xd, DN, 'lex_down', -1, -1, (9, 16), PX, LEN_X), (lex, xu, UP, 'lex_up', 1, 1, (12, 15), PX, LEN_X)):
    p = Part(room, x, d0, h)
    for t, s, bz in (('local', side, b[0]), *([('w', side, 4)] if room is bway else []), ('express', -side, b[1])): run(p, s * (WIDE if room is bway else WL) / 2, f'{n}/{t}', -s, dr, f'train_{n.replace("bway_", "")}_{t}', n, bz, length)

PLAN.nest('P', train_up_local=6.25, train_up_w=14.5, train_down_local=43.5, train_down_w=51.75)   # between Broadway and Lexington

THINGS = len(mezz.q)
# ---- benches, trash cans, clocks and the rest
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'union_sq_things.py')).read())

# ---- signs.  Every arrow is checked by the game's tests: follow it and you have to get closer
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'union_sq_signs.py')).read())

# Nothing may cover a sign or a clock. Service pieces that fall in the space in front
# of one, eight metres out and from its bottom to its top, come out again.
def blocked(room, quad):
    P, U, W = quad[:3]; pts = [P, P + U, P + W, P + U + W]
    for r, c, side, fwd, half, lo, hi, z in READABLE:
        if r is not room or max(q[2] for q in pts) < lo or min(q[2] for q in pts) > hi: continue
        local = [((q - c) @ side, (q - c) @ fwd) for q in pts]
        if min(q[0] for q in local) < half and max(q[0] for q in local) > -half and min(q[1] for q in local) < 8 and max(q[1] for q in local) > -8 and not (max(q[1] for q in local) < .2 and min(q[1] for q in local) > -.2): return z, c
    return None
pieces = [(room, q) for room, a, b in SERVICES for q in room.q[a:b]]
bad = {id(q) for room, q in pieces if blocked(room, q)}
for room in {r for r, *_ in SERVICES}: room.q = [(P, V(0, 0, 0), V(0, 0, 0), m, uv, den) if id(q) in bad else q for q in room.q for P, U, W, m, uv, den in [q]]   # degenerate, so recorded ranges keep their indices
for room, q in pieces:
    if id(q) not in bad and blocked(room, q): z, c = blocked(room, q); raise SystemExit(f'a pipe covers a sign or clock in {z} at {c}')

# ---- the Lexington curve. Everything above was built straight, then bent around one centre
# west of the station, tangent under the cut so the stairs still meet the bridges.
RAD, TANGENT = 300., 20.
def on_curve(q):
    r = RAD + q[0] - LX; t = (q[1] - TANGENT) / RAD
    return V(LX - RAD + r * math.cos(t), TANGENT + r * math.sin(t), q[2] if len(q) > 2 else 0)
bend(lex, on_curve, STRAIGHT)
keep = cars.q; cars.q = [q for i, q in enumerate(keep) if any(a <= i < b for a, b in ARC_CARS)]; bend(cars, on_curve); bent_cars = cars.q
cars.q = [q for i, q in enumerate(keep) if not any(a <= i < b for a, b in ARC_CARS)] + bent_cars
curved = {'lex_down', 'lex_up'} | {z for z in PLAN.names if z.startswith('train_lex')}
def quad_rows(pts):
    """A four-sided plan shape, cut into quarter-metre rows the plan can hold. Rows sit
    on the plan's own grid, so shapes that share an edge fill every cell between them."""
    out = []; lo, hi = min(q[1] for q in pts), max(q[1] for q in pts)
    for d in np.arange(math.floor(lo / .25) * .25, hi, .25):
        y = d + .125; xs = []
        if not lo < y < hi: continue
        for p, q in zip(pts, pts[1:] + pts[:1]):
            if (p[1] - y) * (q[1] - y) < 0: xs.append(p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]))
        if len(xs) >= 2: out.append((min(xs), d, max(xs), d + .25))
    return out
def bent_rects(a):
    """A plan rectangle on the curve, as short axis-aligned slices the plan can hold."""
    x0, d0, x1, d1 = a; out = []
    for d in np.arange(d0, d1 - 1e-6, 2.):
        e = min(d1, d + 2.); out += quad_rows([on_curve((x, y)) for x, y in ((x0, d), (x1, d), (x1, e), (x0, e))])
    return out or [a]
rows, floors = [], []
for kind, z, a, rest in PLAN.rows:
    if z not in curved or kind in ('hop', 'twin') or (kind == 'floor' and a[3] - a[1] <= 1.1) or (kind == 'block' and a[3] - a[1] > 3):
        rows.append((kind, z, a, rest))
        if kind == 'floor': floors.append(next(f for f in PLAN.floors if f[0] == z and f[1:5] == tuple(a)))
        continue
    if kind.startswith('door'):
        c = on_curve(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2)); w, l = (a[2] - a[0]) / 2 + .08, (a[3] - a[1]) / 2
        rows.append((kind, z, (c[0] - w, c[1] - l, c[0] + w, c[1] + l), rest)); continue
    old = next((f for f in PLAN.floors if f[0] == z and f[1:5] == tuple(a)), None) if kind == 'floor' else None
    for b in bent_rects(a):
        rows.append((kind, z, b, rest))
        if old: floors.append((z, *b, *old[5:]))
PLAN.rows, PLAN.floors = rows, floors + [f for f in PLAN.floors if f[0] not in curved]
after = []
for text, z, x, d in PLAN.after:
    if z in curved and '@' in text:
        q = on_curve((x, d)); t = math.degrees((d - TANGENT) / RAD)
        if text.startswith('prop '):
            head, tail = text.split('@ ', 1); turn, rest = tail.split(' ', 1); text = f"{head}@ {(float(turn) - t) % 360:.0f} {rest}"
        x, d = q[0], q[1]
    after.append((text, z, x, d))
PLAN.after = after
for name, (x, d) in ARCS: PLAN.after.append((f"arc {name} {-1 / (RAD + x - LX):.7f} {-math.degrees((d - TANGENT) / RAD):.3f}", 'lex_down', 0, 0))

# ---- Broadway cuts diagonally. Platforms, tracks and mezzanine turn as one block around
# the corridor mouth; the exits stay square with the street, where the turned walls meet them.
ANGLE = math.radians(12)
def turned(q):
    x, d = q[0] - BX, q[1] - 18
    return V(BX + x * math.cos(ANGLE) - d * math.sin(ANGLE), 18 + x * math.sin(ANGLE) + d * math.cos(ANGLE), q[2] if len(q) > 2 else 0)
def spin_quads(room, keep):
    room.q = [(turned(P), turned(P + U) - turned(P), turned(P + W) - turned(P), m, uv, den) if keep(i, P, U, W) else (P, U, W, m, uv, den) for i, (P, U, W, m, uv, den) in enumerate(room.q)]
spin_quads(bway, lambda *a: True)
# lit Broadway cars were appended before the bent Lexington ones, in their old places at the front
spin_quads(cars, lambda i, P, U, W: any(a <= i < b for _, (a, b) in BWAY_TRAINS))
spin_quads(mezz, lambda i, P, U, W: any(a <= i < b for a, b in TURNED) or (i >= THINGS and -45 < P[0] < -12 and P[1] > 8))
turned_zones = {'bway_down', 'bway_up', 'hall', 'gallery', 'north'} | {z for z in PLAN.names if z.startswith(('train_down', 'train_up'))} | {f'{t}{i}' for t in 'du' for i in range(1, 6)}
def poly_rects(a): return quad_rows([turned((x, d)) for x, d in ((a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3]))]) or [a]
rows, floors = [], []
for kind, z, a, rest in PLAN.rows:
    if z not in turned_zones or (kind in ('floor', 'hop', 'twin') and z.startswith('bway') and a[3] < 14 and a[3] - a[1] < 8):   # the L stairs' aprons and edges stay square, or the hop back lands nowhere
        rows.append((kind, z, a, rest))
        if kind == 'floor' and z in turned_zones: floors.append(next(f for f in PLAN.floors if f[0] == z and f[1:5] == tuple(a)))
        continue
    if kind.startswith('door'):
        c = turned(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2)); w, l = (a[2] - a[0]) / 2 + .12, (a[3] - a[1]) / 2 + .05
        rows.append((kind, z, (c[0] - w, c[1] - l, c[0] + w, c[1] + l), rest)); continue
    old = next((f for f in PLAN.floors if f[0] == z and f[1:5] == tuple(a)), None) if kind == 'floor' else None
    for b in poly_rects(a):
        r = rest
        if old and old[5] != old[6]:   # a stair, sliced: each row keeps the height it really has
            cx, cd = (b[0] + b[2]) / 2 - BX, (b[1] + b[3]) / 2 - 18; od = 18 - cx * math.sin(ANGLE) + cd * math.cos(ANGLE); t = min(1, max(0, (od - a[1]) / (a[3] - a[1]) if a[3] != a[1] else 0)); h = old[5] + (old[6] - old[5]) * t
            g = .04 if old[6] > old[5] else -.04; r = f'{h - g:.3f} {h + g:.3f} d {z}'
            rows.append((kind, z, b, r)); floors.append((z, *b, h - g, h + g, 'd')); continue
        rows.append((kind, z, b, r))
        if old: floors.append((z, *b, *old[5:]))
PLAN.rows, PLAN.floors = rows, floors + [f for f in PLAN.floors if f[0] not in turned_zones]
after = []
for text, z, x, d in PLAN.after:
    if z in turned_zones and '@' in text:
        q = turned((x, d))
        if text.startswith('prop '):
            head, tail = text.split('@ ', 1); turn, rest = tail.split(' ', 1); text = f"{head}@ {(float(turn) - 12) % 360:.0f} {rest}"
        elif text.startswith('sign '):
            head, tail = text.split('@ ', 1); v = tail.split(' '); fx, fd = float(v[0]), float(v[1]); text = f"{head}@ {fx * math.cos(ANGLE) - fd * math.sin(ANGLE):.3f} {fx * math.sin(ANGLE) + fd * math.cos(ANGLE):.3f} {' '.join(v[2:])}"
        elif text.startswith('gate '):
            v = [float(v) for v in text.split('@ ', 1)[1].split()]; text = f"gate @ {v[0] * math.cos(ANGLE) - v[1] * math.sin(ANGLE):.3f} {v[0] * math.sin(ANGLE) + v[1] * math.cos(ANGLE):.3f}"
        x, d = q[0], q[1]
    after.append((text, z, x, d))
PLAN.after = after
for name, _ in BWAY_TRAINS: PLAN.after.append((f"arc {name} 0 -12", 'bway_down', 0, 0))

# A stair has to be open across its width on every row of cells. A notch where two
# turned shapes meet squeezes everybody through one side, and no render shows it.
for z in [f'{t}{i}' for t, n in (('d', 5), ('u', 5), ('x', 3), ('y', 3)) for i in range(1, n + 1)]:
    rects = [a for kind, q, a, _ in PLAN.rows if kind == 'floor' and q == z]
    lo, hi = min(a[1] for a in rects), max(a[3] for a in rects)
    for d in np.arange(math.floor(lo / .25) * .25, hi, .25):
        y = d + .125
        if y < lo + .75 or y > hi - .75: continue
        cells = sorted({k for a in rects if a[1] <= y < a[3] for k in range(math.ceil(a[0] / .25 - .5), math.ceil(a[2] / .25 - .5))})
        runs = [len(list(g)) for _, g in __import__('itertools').groupby(enumerate(cells), lambda t: t[1] - t[0])] if cells else [0]
        if max(runs) * .25 < 2 * SW - .25: raise SystemExit(f'stair {z} is pinched at d {y:.2f}: {max(runs)} cells open, {cells}')

# ---- write it all down
zones = PLAN.names; link = {z: {z} for z in zones}
for a, b in NEXT: link[a].add(b); link[b].add(a)
for z in zones: PLAN.sees.append([z, *sorted(set().union(*(link[y] for y in link[z])) - {z})])
stairs = lambda t, n: [f'{t}{i + 1}' for i in range(n)]
PIECES = {'us_l': (low, ['l', 'train_l1', 'train_l2', 'w1', 'b1', 'b2', 'e1', 'e2', 'belt', 'im']), 'us_bway': (bway, ['bway_down', 'bway_up', *(z for z in zones if z.startswith(('train_down', 'train_up'))), *stairs('d', 5), *stairs('u', 5)]),
          'us_lex': (lex, ['lex_down', 'lex_up', *(z for z in zones if z.startswith('train_lex')), *stairs('x', 3), *stairs('y', 3)]), 'us_mezz': (mezz, ['hall', 'gallery', 'north', 'link', 'corridor', 'bridge_s', 'bridge_n', 'west', 's1', 's2', 'out_sw', 'out_se', 'out_n', 'out_lw', 'out_15', 'out_zk', 'out_pk', 'out_pw', 'st_sw', 'st_se', 'st_n', 'st_lw', 'st_15', 'st_zk', 'st_pk', 'st_pw', 'up_sw', 'up_se', 'up_n', 'up_lw', 'up_15', 'up_zk', 'up_pk', 'up_pw'])}
PIECES.update({z: (r, [z]) for z, r in STREETS.items()})
os.makedirs(OUT, exist_ok=True); PLAN.pack()
SHINE = [f'shine us_l 0 {TOP - .56} {BAY} 1000 0 0 .62 .07 0 {1000 - 3.55} 2 .07 0 3.55 2 .07',
         f'shine us_bway {PL} {TOP_B - .22} {2 * BO} {BAY} ' + ' '.join(f'{(BX + BO + o) % (2 * BO):.3f} {(BD + 2.25) % BAY} .07 {l}' for o, l in ((0, .62), (-WIDE / 2 + .45, 2), (WIDE / 2 - .45, 2))),
         f'shine us_lex {PX} {TOP_X - .56} {2 * LO} {BAY} ' + ' '.join(f'{(LX + LO + o) % (2 * LO):.3f} {(DN + 2.25) % BAY} .07 {l}' for o, l in ((0, .62), (-WL / 2 + .45, 2), (WL / 2 - .45, 2))),
         f'shine us_mezz {MZ} {CEIL - .16} {2 * (BO + 3.4) / 5} {BAY} {(BX - BO - 3.4 + (BO + 3.4) / 2.5) % (2 * (BO + 3.4) / 5):.3f} {14.25 % BAY} .07 1.25']
PLAN.write(OUT + '/union_sq.plan', SHINE + [f'piece {n} {" ".join(z)}' for n, (_, z) in PIECES.items()] + [f'car {n} {c[0]} {c[1]} ' + ' '.join(map(str, c[2])) for n, c in CARS.items()] + [f'chair {n} {x:.3f} {d:.3f} {a} {b}' for n in CARS for x, d, a, b in chairs(n)]); json.dump(BOARDS, open(OUT + '/boards.json', 'w')); print(len(BOARDS), 'boards', len(zones), 'zones', {n: len(r.q) for n, (r, _) in PIECES.items()}, flush=True)
if SPP: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'union_sq_light.py')).read())
