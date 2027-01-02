# 14 St-Union Sq, in New York, laid out from a scan of the real one.  union_sq_map.py has every outline, stair and gate line, and
# this builds them.  Everything is in metres, x east along 14 St and d uptown, and heights are above the L platform.
#   blender -b --python tools/union_sq.py -- TEXTURE_DIR OUT_DIR [samples, 0 for the plan alone, -1 for rooms with no light in them]
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from station_kit import *
import csv, station_kit, union_sq_boardfaces, union_sq_map as S
station_kit.SIGN_COLS = 4; station_kit.BOARD_CLAIMS = union_sq_boardfaces.claims; station_kit.BOARD_PROMISES = union_sq_boardfaces.promises
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
low, bway, lex, mezz = (Room(.40) for _ in range(4)); cars = Room(.2)
at = lambda p: S.place(*p)
def uv(x, d): c, s = math.cos(S.TILT), math.sin(S.TILT); return (x * c + d * s) / S.UNIT + S.U0, (x * s - d * c) / S.UNIT + S.V0
def mid(a, b): return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
def turned(a, b): (x0, d0), (x1, d1) = at(a), at(b); return math.atan2(x0 - x1, d1 - d0)       # which way it is from a to b on the map
RING = {n: clockwise([at(p) for p in o]) for n, (o, _, _) in S.ROOMS.items()}; HIGH = {n: (lambda x, d, h=h: float(h(*uv(x, d)))) for n, (_, h, _) in S.ROOMS.items()}
for n, (_, _, s) in S.ROOMS.items(): PLAN.zone(n, s)
STAIR = {}
for n, (a, b, c, e, lo, hi) in {**S.STAIRS, **S.MOVING}.items(): a, b, c, e = map(at, (a, b, c, e)); STAIR[n] = Stair(n, a, b, c, e, HIGH[lo](*mid(a, b)), HIGH[hi](*mid(c, e)), lo, hi); STAIR[n].n = S.STEPS.get(n, STAIR[n].n); PLAN.zone(n, PLAN.sheet[lo] if n in ('w3', 'w4', 'z1', 'z2', 'z3') else None)   # most of them get a sheet to themselves, because they stand on the floor they start from
NEXT = [(n, st.lower) for n, st in STAIR.items()] + [(n, st.upper) for n, st in STAIR.items()]
HOLES = {n: [] for n in RING}; WALLED = []; MOUTHS = {n: [] for n in RING}
for st in STAIR.values(): MOUTHS[st.lower].append((st, False)); MOUTHS[st.upper].append((st, True))
NQRW, LEXI, ELL = ('N', 'Q', 'R', 'W'), ('4', '5', '6'), ('L',)
UPTOWN, ALONG_LEX, GRID = turned(S.B(70, 800), S.B(70, 200)), turned((697.8, 817.6), (603.6, 654.6)), 0.

# ---- ceilings
def over_bway(u, v): return S.bway(u, v) + 6.30 - .35 * min(1, max(0, (S.south_of(u, v) - 671.7) / 17.6))
def over_lex(u, v): return 11.03 + .0118 * max(0, min(811 - v, 120)) + .0028 * max(0, 691 - v)      # one roof over the 4 5 6 mezzanine and the open cut next to it
CLEAR = dict(bridge_n=2.8, north_out=2.35, out_pw=2.45, link=2.8, link_e=2.8, out_pk=2.7, west_n=2.6, west_s=2.5, west=2.8, out_lw=2.8, west_landing=2.5, little=2.2, little_landing=2.4, gallery_d=2.66, gallery_u=2.74, b1_mid=2.35, b1_low=2.35, b2_mid=2.4, b2_low=2.35)
def lid(n):
    if n in ('north', 'strip', 'head', 'ramp', 'hall'): return lambda x, d: over_bway(*uv(x, d))
    if n in CLEAR: return lambda x, d: HIGH[n](x, d) + CLEAR[n]
    return lambda x, d: over_lex(*uv(x, d))
LID = {n: lid(n) for n in RING}; SLAB = .16                                  # how thick a floor is.  The 4 5 6 only just fit under theirs

# ---- Lexington.  Both platforms follow one line, and past the end of one its tracks run on beside the other
SX = S.LEX; SOUTH, NORTH = -14., S.ENDS['lex_down'][1] + 10.; LOW_X = 3.05
S.ENDS['lex_down'] = (88.5, S.ENDS['lex_down'][1] - .3); WX = {'lex_down': 6.4, 'lex_up': 6.0}; TRACK = 4.1
def taper(f, s0, t0, s1, t1): return lambda s: f(min(max(s, min(s0, s1)), max(s0, s1))) if (s - s0) * (s1 - s0) >= 0 else t0 + (f(s0) - t0) * max(0., 1 - abs(s - s0) / 34)
E = {n: list(S.EDGES[n]) for n in S.EDGES}; E['lex_up'][1] = taper(S.EDGES['lex_up'][1], 163., 3.75, -50, 0)
def frame(n):
    w, e = E[n]; X = WX[n] / 2; s0 = S.ENDS[n][0]; gap = S.EXPRESS
    def out(x, s):
        a, b = w(s), e(s)
        if x < -X: return a + (x + X) * (a / gap if n == 'lex_up' else 1.)
        if x > X: return b + (x - X) * (-b / gap if n == 'lex_down' else 1.)
        return a + (x + X) * (b - a) / (2 * X)
    def back(x, d):
        s, t = SX.find(x, d); a, b = w(s), e(s)
        return (-X + (t - a) / (a / gap if n == 'lex_up' else 1.) if t < a else X + (t - b) / (-b / gap if n == 'lex_down' else 1.) if t > b else -X + (t - a) * 2 * X / (b - a)), s - s0
    return Bent(lex, lambda q: SX.put(q[1] + s0, out(q[0], q[1] + s0), q[2] + S.lex_at(q[1] + s0)), back, lambda x, d: float(S.lex(*uv(x, d))))
PX = {n: frame(n) for n in WX}; LX = {n: S.ENDS[n][1] - S.ENDS[n][0] for n in WX}
side_ring = lambda a, b, f, g: [tuple(SX.put(s, f(s))[:2]) for s in np.arange(a, b + .1, 2.)] + [tuple(SX.put(s, g(s))[:2]) for s in np.arange(a, b + .1, 2.)[::-1]]
WEST, EAST = (lambda s: E['lex_down'][0](s) - TRACK), (lambda s: E['lex_up'][1](s) + TRACK)
FOOT = side_ring(SOUTH, NORTH, WEST, EAST); CUT_S = 98.; CUT_N = CUT_S + 2 * int((SX.find(*at((513.7, 524)))[0] + 2.5 - CUT_S) / 2); CUT = side_ring(CUT_S, CUT_N, lambda s: WEST(s) - .35, EAST)    # all of it, and the part with no roof until the mezzanine's
ABOVE = [n for n in RING if PLAN.sheet[n] == 'M' and any(inside(p, FOOT) for p in RING[n]) or n in ('bridge_n', 'main')]
lexh = lambda x, d: float(S.lex(*uv(x, d)))
SOFT = 2.88; SOFTENED = ('gallery_d', 'gallery_u', 'bridge_n'); soft = lambda x, d: lexh(x, d) + SOFT     # where the tracks are open to the roof, the platforms have a low ceiling of their own
SOFFIT = [side_ring(SX.find(*at((578.4, 732.5)))[0], CUT_N, *E['lex_down']), side_ring(CUT_S, S.ENDS['lex_up'][1], *E['lex_up'])]
def under(n, x, d): return min(HIGH[n](x, d) - SLAB, soft(x, d)) if n in SOFTENED else HIGH[n](x, d) - SLAB
def over(x, d):
    """What is over somebody on the 4 5 6 platforms."""
    in_ = any(inside((x, d), r) for r in SOFFIT)
    tops = [under(n, x, d) if in_ else HIGH[n](x, d) - SLAB for n in ABOVE if inside((x, d), RING[n]) and not any(inside((x, d), h) for h in HOLES[n])]
    if tops: return min(tops)  # the lowest floor over you, not the first ring that happens to contain you
    return soft(x, d) if in_ and inside((x, d), CUT) else over_lex(*uv(x, d)) if inside((x, d), CUT) else lexh(x, d) + LOW_X
SHUT = [[at(p) for p in o] for o in ([(708, 829), (721, 811), (729, 820), (713, 833)], [(580, 585), (626, 585), (642, 632), (622, 646), (609.5, 631), (600, 628)], [(553.4, 670.0), (558.8, 666.7), (609.5, 632), (604, 624), (576, 642), (549, 662)], [(591.8, 748.5), (599.5, 761.3), (613.3, 765.8), (619.3, 761.8), (638.4, 793.2), (646, 789), (622, 750), (597, 741)])]   # behind the booth, round the way out to 15 St, along the north of the crossing and beside the stairs at 14 St there are walls, and no view of the tracks
def in_the_open(x, d): return inside((x, d), CUT) and not any(inside((x, d), RING[n]) for n in ABOVE) and not any(inside((x, d), o) for o in SHUT)

TILES = TILES_ = {n: a for a, ns in ((UPTOWN, ('north_out', 'north', 'strip', 'head', 'ramp', 'hall', 'out_pw')), (turned((371, 694), (434, 667)), ('link',)), (turned((434, 667), (516, 687)), ('link_e',)), (turned((516, 687), (615, 637)), ('bridge_n',)), (ALONG_LEX, ('cut', 'main', 'gallery_u', 'out_se', 'out_15')), (turned((541, 657), (520, 560)), ('gallery_d',)), (UPTOWN, ('b1_mid', 'b2_mid'))) for n in ns}
# stairs up from the 4 5 6: through the floor of the walk over it, or beside it in the open
def bare_stairs(room, st, floor):
    p = st.stand(room); x0, x1, ln, k = st.x0, st.x1, st.ln, st.k; treads(p, x0, x1, 0, st.n, st.up / st.n, run=ln / st.n); up = lambda x, d: st.step(x, d) + .06
    for x, way in ((x0 - .10, -1), (x1 + .10, 1)): a, b = (p.put(x, d)[:2] for d in (0, ln)[::way]); upright(room, a, b, floor, up, 'wall_plain', 32); a, b = (p.put(x + .10 * way, d)[:2] for d in (0, ln)[::-way]); upright(room, a, b, lambda x, d: st.step(x, d) - .3, up, 'steel', 24); p.quad((min(x, x + .10 * way) if way < 0 else x - .10, 0, .06), (.10, 0, 0), (0, ln, k * ln), 'steel', ((0, 0), (.1, 0), (0, ln)), 20); stair_rails(p, x + .05 * way, 0, ln, 0, k * ln)
    a, b = (p.put(x, ln)[:2] for x in (x1 + .1, x0 - .1)); upright(room, a, b, floor, up, 'wall_plain', 32); beneath(st, st.lower, .2)
def shaft(st, hole, above, lid, rings):
    """Where stairs come up beside a room instead of in it: walls round the hole, from the floor to the ceiling, and a ceiling."""
    p = st.p; n = st.upper; at_ = lambda x, d: p.put(x, d)[:2]; d0, d1 = (f(p.back(*c)[1] for c in hole) for f in (min, max)); slab(mezz, [hole, *rings], lambda i: i[0] and not any(i[1:]), lid, 'ceiling_mezz', TILES_.get(n, 0.), True, 30); slab(mezz, [[at_(st.x0, st.ln - .01), at_(st.x1, st.ln - .01), at_(st.x1, st.ln + .22), at_(st.x0, st.ln + .22)], *rings], lambda i: i[0] and not any(i[1:]), above, 'floor_mezz', TILES_.get(n, 0.), den=30); d1 += .14   # the edge of the room is not quite straight on to the stairs
    for a, b, o in ((at_(st.x0, d0), at_(st.x0, d1), at_(st.x0 - .35, (d0 + d1) / 2)), (at_(st.x1, d1), at_(st.x1, d0), at_(st.x1 + .35, (d0 + d1) / 2)), (at_(st.x1, d0), at_(st.x0, d0), at_(0, d0 - .35))):
        if not any(inside(o, r) for r in rings): upright(mezz, a, b, lambda x, d: above(x, d) - .35, lid, 'wall_mezz', 32, above)
def on_floor(n, skip=None): return lambda x, d: inside((x, d), RING[n]) and not any(inside((x, d), h) for h in HOLES[n] if h is not skip)
LOW_HOLES = []
for n in ('x2', 'x4', 'x5', 'y1', 'y2', 'y3', 'y4'):
    st = STAIR[n]; u = st.upper; HOLES[u].append(open_stairs(lex, mezz, st, lexh, lambda x, d, u=u: under(u, x, d), HIGH[u], beside=on_floor(u)))
for n in ('x1', 'x3'): bare_stairs(lex, STAIR[n], lexh)
HOLES['main'].append(open_stairs(low, mezz, STAIR['k1'], HIGH['little'], LID['little'], HIGH['main'], beside=on_floor('main'), walled=True))   # and down toward the L
HOLES['little'].append([tuple(STAIR['k2'].p.put(x, d)[:2]) for x, d in ((STAIR['k2'].x0 - .05, STAIR['k2'].ln - 1.6), (STAIR['k2'].x1 + .05, STAIR['k2'].ln - 1.6), (STAIR['k2'].x1 + .05, STAIR['k2'].ln), (STAIR['k2'].x0 - .05, STAIR['k2'].ln))]); guard(STAIR['k2'], 'little', STAIR['k2'].ln - 1.6, STAIR['k2'].ln)
st = STAIR['y5']; h = open_stairs(lex, mezz, st, lexh, lambda x, d: lexh(x, d) + LOW_X, HIGH['main'], beside=lambda x, d: False); LOW_HOLES.append(h); shaft(st, h, HIGH['main'], LID['main'], [RING['main']])

# the platforms, their tracks, and what is over them
def taken(x, d, room=.35, on=None):
    """Is there a staircase or a wall on this spot already?"""
    return any(st.x0 - room - .1 < q[0] < st.x1 + room + .1 and -room < q[1] < st.ln + room + .2 for st in STAIR.values() if on is None or on in (st.lower, st.upper) for q in [st.p.back(x, d)]) or any(inside((x, d), r) for r in WALLED)
def solid(room, ring, low_, high_, m, zones=(), den=32):
    """A closed box, seen from outside."""
    ring = clockwise(ring)[::-1]; [upright(room, a, b, low_, high_, m, den) for a, b in pairs(ring)]; WALLED.append(ring); [PLAN.block(z, ring) for z in zones]
solid(lex, [at(p) for p in S.SIGNAL_ROOM], lexh, over, 'wall_plain', ['lex_down'])   # the signal room, under the crossing
UPWARD = []   # where the columns of the 4 5 6 stand: they go on up through the mezzanine
for n in PX:
    p, W, L, s0 = PX[n], WX[n], LX[n], S.ENDS[n][0]; X = W / 2; a, b = SOUTH - s0, NORTH - s0; half = CARS['r142'][1]; outer = -1 if n == 'lex_down' else 1
    for sgn in (-1, 1):
        far = sgn * (X + (TRACK if sgn == outer else S.EXPRESS)); bed(p, *sorted((sgn * X, far)), sgn * (X + half + GAP + .06), a, b, sgn); lip(p, sgn * X, sgn, 0, L)
        for s, t in ((a, 0), (L, b)): wall(p, *(((sgn * X, t), (sgn * X, s)) if sgn < 0 else ((sgn * X, s), (sgn * X, t))), 0, 'stair', low=-1.15, den=8)
        [cap(p, *sorted((sgn * X, far)), d, way, 3.2) for d, way in ((b, 1), (a, -1))]
    island(p, W, L, n, 'floor_lex')
    for s, t in ((a, 0), (L, b)): plate(p, -X, X, s, t, -.02, 'dark', den=6)     # the same strip past the ends, where nobody goes
    for d in (0, L): upright(lex, *(p.put(x, d)[:2] for x in ((X, -X) if d == 0 else (-X, X))), lexh, over, 'wall_plain', 30)
    for i in range(1, int(L / 4.57)):
        d = i * 4.57; w = E[n][1](d + s0) - E[n][0](d + s0)
        for sgn in (-1, 1):
            x = sgn * X * (1 - 2 * (2.4 if n == 'lex_up' and sgn < 0 else 1.07) / w); q = p.put(x, d); w > 3.6 and UPWARD.append(tuple(q[:2]))
            if w > 3.6 and not taken(q[0], q[1], on=n): column(p, x, d, min(over(*q[:2]), over_lex(*uv(*q[:2]))) - q[2], n, m='navy', name=i % 2, notice=i if i % 7 == 3 + sgn else None)
    for i in range(int(L / BAY)):
        d = (i + .5) * L / int(L / BAY); w = E[n][1](d + s0) - E[n][0](d + s0)
        for x, o, ln, across in (*((k * X * (1 - .9 / w), o, 1.95, False) for k in (-1, 1) for o in (-1.12, 1.12)), (0, 0, 2.4, True)):
            q = p.put(x, d + o); h = min(3.0, over(*q[:2]) - q[2])
            if w > 2.6 and not taken(q[0], q[1], .1, on=n): lamp(p, x, d + o, h - (.26 if across else .20), h, across, ln, parts=1); n == 'lex_down' and x > 0 and p.box(x + .17, x + .19, d + o - 1.1, d + o + 1.1, h - .30, h, 'dark', 1, 'h+', 10)   # a plate behind the lamps keeps their light off the express tracks
def wall_top(x, d): s, t = SX.find(x, d); return min(lexh(x, d) + 3.05, over(*SX.put(s, t * .96)[:2]))
def far_side(f, name, way):
    """The tiled wall across the local track, up to whatever roof there is."""
    s = np.arange(SOUTH, NORTH, 2.); P = [tuple(SX.put(v, f(v))[:2]) for v in s]
    for a, b in zip(P, P[1:]):
        a, b = (b, a) if way < 0 else (a, b); upright(lex, *((b, a)), lambda x, d: lexh(x, d) - 1.15, lexh, 'stair', 10); upright(lex, b, a, lexh, wall_top, name, 24); upright(lex, b, a, wall_top, lambda x, d: wall_top(x, d) if any(inside(SX.put(SX.find(x, d)[0], SX.find(x, d)[1] * k)[:2], RING[n]) for k in (.96, 1., 1.06) for n in ABOVE) else over_lex(*uv(x, d)) + .3 if inside((x, d), CUT) or inside(SX.put(SX.find(x, d)[0], SX.find(x, d)[1] * .97)[:2], CUT) else wall_top(x, d), 'wall_old', 12)
    for v in np.arange(SOUTH + 1, NORTH - 1, 1.524): p = Place(lex, *SX.put(v, f(v))[:2], lexh(*SX.put(v, f(v))[:2]), math.atan2(-SX.smooth_way(v)[0], SX.smooth_way(v)[1])); p.box(*sorted((0, -way * .10)), -.05, .05, -1.15, wall_top(*p.o[:2]) - p.o[2], 'iron', 1, 'h+h-', 12)
far_side(WEST, 'wall_lex', -1); far_side(EAST, 'wall_lex', 1)
for v in np.arange(SOUTH + 1, NORTH - 1, 1.524):   # black columns between the express tracks
    q = SX.put(v, 0); p = Place(lex, q[0], q[1], lexh(*q[:2]), math.atan2(-SX.smooth_way(v)[0], SX.smooth_way(v)[1])); p.box(-.18, .18, -.16, .16, -1.15, over(*q[:2]) - p.o[2], 'iron', 1, 'h+h-', 12)
    if v + 1.524 > NORTH - 1: continue
    e = SX.put(v + 1.524, 0); r, ln = toward(lex, tuple(q[:2]), tuple(e[:2]), lexh); top = min(over(*c[:2]) - lexh(*c[:2]) for c in (q, e, SX.put(v + .76, 0)))
    for w, lo, hi in ((.10, -.12, .14), (.07, .86, 1.00), (.09, top - .36, top - .16)): r.box(-w, w, 0, ln, lo, hi, 'iron', 1, 'd+d-', 8)
    for k, z in enumerate(np.arange(1.22, 2.40, .115)): o = .16 if k % 2 else -.16; r.box(o - .035, o + .035, 0, ln, z, z + .06, 'dark', 1, 'd+d-', 6)   # cables
n_above = [RING[n] for n in ABOVE]; slab(lex, [FOOT, CUT, *n_above, *LOW_HOLES], lambda i: i[0] and not any(i[1:]), lambda x, d: lexh(x, d) + LOW_X, 'ceiling_us', ALONG_LEX, True, 24)
slab(mezz, [CUT, *(RING[n] for n in ('main', 'cut', 'out_se', 'bridge_n'))], lambda i: i[0] and not any(i[1:]), lambda x, d: over_lex(*uv(x, d)), 'iron', ALONG_LEX, True, 16)   # black steel over the open tracks
for n in ABOVE:
    if n not in SOFTENED: slab(lex, [RING[n], FOOT, *HOLES[n]], lambda i: i[0] and i[1] and not any(i[2:]), lambda x, d, n=n: HIGH[n](x, d) - SLAB, 'ceiling_us', ALONG_LEX, True, 24); continue
    slab(lex, [RING[n], FOOT, *SOFFIT, *HOLES[n]], lambda i: i[0] and i[1] and not any(i[2:]), lambda x, d, n=n: HIGH[n](x, d) - SLAB, 'ceiling_us', ALONG_LEX, True, 24)
    for r in SOFFIT: slab(lex, [RING[n], r, *HOLES[n]], lambda i: i[0] and i[1] and not any(i[2:]), lambda x, d, n=n: under(n, x, d), 'ceiling_us', ALONG_LEX, True, 24)
OPENINGS = [STAIR['x1'].p.area(STAIR['x1'].x0 - .35, STAIR['x1'].x1 + .35, -.2, STAIR['x1'].ln + .4)]
for r in SOFFIT:
    for h, m, down in ((soft, 'ceiling_us', True), (lambda x, d: soft(x, d) + .30, 'dark', False)): slab(lex, [r, CUT, *n_above, *OPENINGS, *(STAIR[n].p.area(STAIR[n].x0 - .15, STAIR[n].x1 + .15, -.4, STAIR[n].ln + .4) for n in ('z1', 'z2', 'z3'))], lambda i: i[0] and i[1] and not any(i[2:]), h, m, ALONG_LEX, down, 24 if down else 8)
    for a, b in pairs(clockwise(r)):   # and its edges, up to whatever floor is over it
        for s, t in cuts(0, math.dist(a, b), 1.) if math.dist(a, b) > .05 else ():
            e, f = ((a[0] + (b[0] - a[0]) * k / math.dist(a, b), a[1] + (b[1] - a[1]) * k / math.dist(a, b)) for k in (s, t)); m = mid(e, f); n = next((n for n in ABOVE if inside(m, RING[n])), None)
            if (n is None and inside(m, CUT)) or n in SOFTENED: upright(lex, f, e, lambda x, d, n=n: under(n, x, d) if n else soft(x, d), lambda x, d, n=n: HIGH[n](x, d) - SLAB if n else soft(x, d) + .30, 'cream', 14)
for o in OPENINGS: [upright(lex, a, b, soft, lambda x, d: soft(x, d) + .30, 'cream', 14) for a, b in pairs(clockwise(o))]
for v, w in ((CUT, 1),):   # where the roof steps up at the two ends of the cut
    for s, way in ((CUT_S, -1), (CUT_N, 1)):
        P = [tuple(SX.put(s, t)[:2]) for t in np.linspace(WEST(s) - .4, EAST(s), 12)]
        for a, b in zip(P, P[1:]):
            m = mid(a, b); q = SX.put(SX.find(*m)[0] - way * .3, SX.find(*m)[1])
            if in_the_open(*q[:2]): upright(lex, *((a, b) if way > 0 else (b, a)), lambda x, d: lexh(x, d) + LOW_X, lambda x, d: over_lex(*uv(x, d)), 'wall_old', 16)

for a, b, side in S.PLATES:   # steel plates that slide out to the trains where the platform bends away from them
    s, t = SX.find(*at(a))[0], SX.find(*at(b))[0]; k_ = max(1, round(abs(t - s) / 2.6)); f = E['lex_down'][side]; v = 1.3 if side == 0 else -1.3; c = [np.array((*q[:2], lexh(*q[:2]) + .011)) for q in (SX.put(s, f(s)), SX.put(t, f(t)), SX.put(t, f(t) + v), SX.put(s, f(s) + v))]; pic = ((0, k_), (0, 0), (1, 0), (1, k_)); up_ = np.cross(c[1] - c[0], c[3] - c[0])[2] > 0; lex.face(*(c if up_ else c[::-1]), 'gap', pic if up_ else pic[::-1], 24)

# ---- Broadway: two islands, locals on the outside, expresses in the middle, all of it falling to the south
FALL = .006733 / S.UNIT; SPAN = {'bway_down': (45.5, 173, 869.9), 'bway_up': (95.9, 171, 875)}; WB = 23.8 * S.UNIT; STEP_S = 676.   # the roof comes down where the mezzanine does
bwayh = lambda x, d: float(S.bway(*uv(x, d))); over_b = lambda x, d: float(S.ramp(*uv(x, d)))
HOLES['ramp'] = HOLES['hall'] = HOLES['head'] = HOLES['north'] = HOLES['strip'] = []   # one floor, really
BWAY_ROOMS = ('north_out', 'north', 'strip', 'head', 'ramp', 'hall', 'link'); on_bway = lambda x, d: any(inside((x, d), RING[n]) for n in BWAY_ROOMS) and not any(inside((x, d), h) for h in HOLES['hall'])
BROADWAY_ROOMS = ('north_out', 'north', 'strip', 'head', 'ramp', 'hall'); MEZZ_COLUMNS = []   # the inner row of each platform goes on up through the mezzanine
past = lambda n, sgn: 5.2 if n == 'bway_down' and sgn > 0 else 15.   # how far the tracks go on.  The landing on the way down to the L is in the way of one
DECK = {}; COLUMNS = [r for r in csv.DictReader(open(HERE + '/union_sq_props.tsv'), delimiter='\t') if r['kind'] == 'column']
for n, (t, s0, s1) in SPAN.items():
    x, d = at(S.B(t, s1)); DECK[n] = p = Place(bway, x, d, float(S.bway(*S.B(t, s1))), UPTOWN, FALL); L = (s1 - s0) * S.UNIT; X = WB / 2; up = {}
    for st in STAIR.values():
        if st.lower != n: continue
        T = 2.65 if st.name[0] in 'ms' else 3.15; h = open_stairs(bway, mezz, st, bwayh, lambda x, d, T=T: bwayh(x, d) + T, over_b, beside=on_bway); HOLES['hall'].append(h); shaft(st, h, over_b, lambda x, d: over_bway(*uv(x, d)), [RING[r] for r in BWAY_ROOMS]); q = [p.back(*c) for c in h]; up[st.name] = (min(c[0] for c in q), max(c[0] for c in q), min(c[1] for c in q), max(c[1] for c in q))
        if st.name in ('s3', 's4', 'n2'):   # a lamp over the way down; n2 bakes black without one
            r_ = st.stand(mezz); [lamp(r_, 0, d_, H_ - .26, H_, True, 1.9) for d_ in (st.ln * .45, st.ln * .85) for H_ in [over_bway(*uv(*r_.put(0, d_)[:2])) - st.h0]]
    cut = (s1 - STEP_S) * S.UNIT; outer = -1 if n == 'bway_down' else 1; inn = (70.7 - t) * S.UNIT * -outer - X
    for a, b, T in ((0, cut, 2.65), (cut, L, 3.15)):
        roof(p, WB, a, b, T, holes=list(up.values())); wall_ = 'wall_bway'
        for sgn in (-1, 1):
            far = sgn * (X + (TRACK if sgn == outer else inn)); a1, b1 = a - (past(n, sgn) if a == 0 else 0), b + (15 if b == L else 0); lo, hi = sorted((sgn * X, far)); over_track(p, lo, hi, a1, b1, T + .16); lip(p, sgn * X, sgn, max(a, 0), min(b, L), T)
            if sgn == outer: track_wall(p, far, sgn, a1, b1, T + .16, 'wall_bway', 1 if a else None, post='steel', braces=True)
    p.quad((X + 4.2, cut, 2.65), (-WB - 8.4, 0, 0), (0, 0, .66), 'ceiling_us', ((0, 0), (4, 0), (0, .2)), 12)   # and the step in it
    for sgn in (-1, 1):
        far = sgn * (X + (TRACK if sgn == outer else inn)); lo, hi = sorted((sgn * X, far)); end = -past(n, sgn); bed(p, lo, hi, sgn * (X + 1.5 + GAP), end, L + 15, sgn, bway=True); [cap(p, lo, hi, d, way, 3.4) for d, way in ((L + 15, 1), (end, -1))]
        for s, e in ((end, 0), (L, L + 15)): wall(p, *(((sgn * X, e), (sgn * X, s)) if sgn < 0 else ((sgn * X, s), (sgn * X, e))), 3.4, 'stair', low=-1.15, den=8)
        if sgn != outer and n == 'bway_down':
            for i in range(int((L + 20) / 1.524)): d = -10 + i * 1.524; p.box(far - .12, far + .12, d - .1, d + .1, -1.15, 2.82 if d < cut else 3.32, 'iron', 1, 'h+h-', 12)
    island(p, WB, L, n, 'floor_bway'); wall(p, (-X, L), (X, L), 3.15, 'wall_plain'); g = p.back(*STAIR['b2a'].t)[0]; hw = STAIR['b2a'].x1
    wall(p, (X, 0), (-X, 0), 2.65, 'wall_plain', [(X - 3.18, X - .51, 2.6) if n == 'bway_down' else (X - g - hw, X - g + hw, 2.6)])   # through to the stairs down to the L
for r in COLUMNS:
    q = at((float(r['u']), float(r['v'])))
    if '_express_' in r['id']: p = DECK['bway_up' if 'uptown' in r['id'] else 'bway_down']; x, d = p.back(*q); MEZZ_COLUMNS.append(tuple(p.put(math.copysign(WB / 2 - 1.07, x), d)[:2]))
MEZZ_COLUMNS += [at(q) for q in (*S.MIDDLE_ROW, *S.CORRIDOR, *S.CURB_ROW)]
for r in COLUMNS:   # where the scan has them
    q = at((float(r['u']), float(r['v'])))
    if r['id'].startswith(('col_uptown', 'col_downtown')):
        n = 'bway_up' if 'uptown' in r['id'] else 'bway_down'; p = DECK[n]; x, d = p.back(*q); x = math.copysign(WB / 2 - 1.07, x); i = int(r['id'][-2:]); t = p.put(x, d)
        if .5 < d < (SPAN[n][2] - SPAN[n][1]) * S.UNIT - .5:
            if not taken(t[0], t[1], .2, on=n) and not any(inside(t[:2], [at(c) for c in o]) for o in S.PLATFORM_ROOMS.values()): column(p, x, d, 2.65 if d < (SPAN[n][2] - STEP_S) * S.UNIT else 3.15, n, m='grass', name=i % 2, notice=i if i % 6 == 2 else None)
# the way on from the end of the downtown platform, and the rooms that stand on the uptown one
E1 = [at(S.B(t, s)) for t, s in ((47.4, 869.9), (57.4, 869.9), (57.4, 882.8), (47.4, 882.8))]; slab(bway, [E1], lambda i: i[0], bwayh, 'floor_bway', UPTOWN); slab(bway, [E1], lambda i: i[0], lambda x, d: bwayh(x, d) + 2.6, 'ceiling_us', UPTOWN, True); PLAN.floor('bway_down', E1, bwayh)
for a, b in ((E1[1], E1[2]), (E1[3], E1[0])): upright(bway, a, b, bwayh, lambda x, d: bwayh(x, d) + 2.6, 'wall_plain')
s, t = (E1[2], E1[3]), sorted(((STAIR['b1a'].x0, 1), (STAIR['b1a'].x1, -1)), key=lambda v: math.dist(E1[2], STAIR['b1a'].p.put(v[0], STAIR['b1a'].ln)[:2]))
for k, (x, _) in enumerate(t): e = tuple(STAIR['b1a'].p.put(x, STAIR['b1a'].ln)[:2]); upright(bway, *((s[0], e) if k == 0 else (e, s[1])), bwayh, lambda x, d: bwayh(x, d) + 2.6, 'wall_plain')   # and on both sides of the way down
for o in S.PLATFORM_ROOMS.values(): solid(bway, [at(p) for p in o], bwayh, lambda x, d: bwayh(x, d) + 3.15, 'wall_plain', ['bway_up'])

# ---- the L, straight along 14 St
LEN, WL, TL = 156.3, 6.65, 3.3; P = Part(low, -LEN / 2, 0, 0, 3); XL = WL / 2; LS = 15.
mine = lambda ring: (lambda q: (min(c[0] for c in q), max(c[0] for c in q), min(c[1] for c in q), max(c[1] for c in q)))([P.back(*c) for c in ring])
box = lambda u0, v0, u1, v1: [at(p) for p in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
CASES = [box(172.6, 847.4, 220.7, 855.7), box(340.3, 843.9, 362.2, 856.0), box(387.4, 847.9, 404.9, 859.2), box(499., 847.6, 561., 859.0), box(461.4, 848.4, 482., 854.6), box(591.6, 850.2, 602.4, 861.)]   # what stands on the platform round the feet of the stairs
THROUGH = [mine(c) for c in (box(172.6, 843, 220.7, 878.2), CASES[1], CASES[2], CASES[3], box(340.3, 838, 362.2, 846), box(393, 838, 404.9, 850), box(524, 838, 538, 849), box(470., 848.4, 520., 854.6), CASES[5])]   # and where the roof is open for them
island(P, WL, LEN, 'l'); shut = lambda x0, x1, d0, d1: not any(x0 < h[1] and x1 > h[0] and d0 < h[3] and d1 > h[2] for h in THROUGH)
for i in range(int(LEN / BAY)):
    b_ = LEN / int(LEN / BAY); d = (i + .5) * b_; plate(P, -XL, XL, i * b_, (i + 1) * b_, TL, 'ceiling_us', True, THROUGH, 20)
    i and shut(-XL, XL, i * b_ - .24, i * b_ + .24) and P.box(-XL, XL, i * b_ - .23, i * b_ + .23, TL - .13, TL, 'cream', 1.2, 'h+x+x-', 14)
    for x in (-XL + .95, XL - .95): shut(x - .2, x + .2, d - b_ / 2, d + b_ / 2) and P.box(x - .15, x + .15, d - b_ / 2, d + b_ / 2, TL - .20, TL, 'cream', 1.2, 'h+d+d-', 14)
    [lamp(P, x, d + o, TL - .24, TL, False, 1.95, THROUGH, parts=1) for x in (-XL + .45, XL - .45) for o in (-1.12, 1.12)]; lamp(P, 0, d, TL - .42, TL, True, 2.5, THROUGH, house=3.6, parts=1)
UP_THROUGH = [STAIR[n].p.area(STAIR[n].x0 - .12, STAIR[n].x1 + .12, (TL - 2.15) / STAIR[n].k if n in ('w1', 'w2', 'b1c', 'b2c') else -.3, STAIR[n].ln + .3) for n in ('w1', 'w2', 'w3', 'b1b', 'b1c', 'b2b', 'b2c', 'k2', 'k3', 'k4')] + [STAIR['belt'].p.area(-.90, .90, -.3, STAIR['belt'].ln + .3)] + [RING[n] for n in ('west_landing', 'b1_low', 'b2_low', 'little_landing')]
for t in THROUGH:   # closed again, right up to the stairs
    for lo, hi, m in ((-99, -XL, 'iron'), (-XL, XL, 'ceiling_us'), (XL, 99, 'iron')):
        lo, hi = max(lo, t[0]), min(hi, t[1]); hi - lo > .03 and slab(low, [[tuple(P.put(x, d)[:2]) for x, d in ((lo, t[2]), (hi, t[2]), (hi, t[3]), (lo, t[3]))], *UP_THROUGH], lambda i: i[0] and not any(i[1:]), lambda x, d: TL, m, 0., True, 16)
for sgn in (-1, 1):
    lo, hi = sorted((sgn * XL, sgn * (XL + TRACK))); bed(P, lo, hi, sgn * (XL + 1.5 + GAP), -LS, LEN + LS, sgn); over_ = [t for t in THROUGH if t[1] > lo and t[0] < hi]; plate(P, lo, hi, -LS, LEN + LS, TL + .2, 'iron', True, over_, 12); lip(P, sgn * XL, sgn, 0, LEN, TL); track_wall(P, sgn * (XL + TRACK), sgn, 0, LEN, TL + .2, 'wall_l', 0)
    for s, e in ((-LS, 0), (LEN, LEN + LS)): track_wall(P, sgn * (XL + TRACK), sgn, s, e, TL + .2, 'stair', stripe=False); wall(P, *(((sgn * XL, e), (sgn * XL, s)) if sgn < 0 else ((sgn * XL, s), (sgn * XL, e))), TL + .2, 'stair', low=-1.15, den=8)
    [cap(P, lo, hi, d, way, TL + .2) for d, way in ((LEN + LS, 1), (-LS, -1))]
wall(P, (-XL, LEN), (XL, LEN), TL, 'wall_plain'); wall(P, (XL, 0), (-XL, 0), TL, 'wall_plain')
OPEN_LANDINGS = {'b1_low': ('b1c', 'b1b'), 'b2_low': ('b2c', 'b2b')}
for i, ring in enumerate(CASES): WALLED.append(ring); i in (1, 2) or PLAN.block('l', ring, 0., [st.p.area(st.x0, st.x1, -.1, APRON) for st in STAIR.values() if st.lower == 'l' and st.name != 'belt'])
for n, (foot, on) in OPEN_LANDINGS.items(): PLAN.block('l', RING[n]); beneath(STAIR[foot], 'l'); st = STAIR[on]; PLAN.block('l', st.p.area(st.x0 - .12, st.x1 + .12, -.1, max(0., (2.05 - st.h0 + .3) / st.k)))   # and where there is no room to walk under the flight above it
for i in range(1, int(LEN / 4.572)):
    for sgn in (-1, 1):
        d = i * 4.572; q = P.put(sgn * (XL - .95), d)
        if not taken(q[0], q[1], .2, on='l') and not any(inside(q[:2], c) for c in CASES): column(P, sgn * (XL - .95), d, TL - .05, 'l', m='ochre', wide=.18, name=i % 2)
def casing(ring, top, mouths=()):
    """The tiled outside of some stairs that stand on the L platform, with a way in at each mouth."""
    ring = clockwise(ring)[::-1]
    for a, b in pairs(ring):
        ln = math.dist(a, b); gaps = [g for m in mouths for g in [on_line(a, b, *m, .4)] if g]; s = 0.; go = lambda k: (a[0] + (b[0] - a[0]) * k / ln, a[1] + (b[1] - a[1]) * k / ln)
        for g, h in [*sorted(gaps), (ln, ln)]: upright(low, go(s), go(g), 0., top, 'wall_plain', 32); s = h
        for g, h in gaps: upright(low, go(g), go(h), 2.6, top, 'wall_plain', 32)
for i, feet in ((3, ('k3', 'k4')),): casing(CASES[i], TL, [STAIR[f].mouth(False) for f in feet])
casing(CASES[5], TL); casing(box(187.9, 847.4, 202.5, 855.7), 2.79)   # and a store room under the west landing
def through_the_roof(st): return (TL - 2.15) / st.k   # how far along the stairs the roof of the platform has to open
def half_open(st, lid1, bars_=False):
    """Stairs with nothing round them but railings, until they go up through the roof of the platform."""
    p = st.stand(low); x0, x1, ln, k = st.x0, st.x1, st.ln, st.k; m = through_the_roof(st); at_ = lambda x, d: p.put(x, d)[:2]; side = lambda x, d: st.step(x, d) + .10; lid_ = lambda x, d: TL + (lid1 - TL) * min(1, max(0, (st.p.back(x, d)[1] - m) / (ln - m)))
    treads(p, x0, x1, 0, st.n, st.up / st.n, run=ln / st.n); handrails(p, st)
    for x, way in ((x0, 1), (x1, -1)):
        o = x - way * .12; upright(low, *(at_(x, d) for d in (0, ln)[::way]), lambda x, d: st.step(x, d) - .3, side, 'steel', 24); upright(low, *(at_(o, d) for d in (0, ln)[::-way]), 0., side, 'wall_plain', 30)
        upright(low, *(at_(o, d) for d in (m, ln)[::way]), lambda x, d: max(TL - .01, st.step(x, d) - .3), lid_, 'wall_plain', 30); p.quad((min(x, o), 0, .10), (.12, 0, 0), (0, ln, k * ln), 'steel', ((0, 0), (.1, 0), (0, ln)), 20); pickets(low, at_(x - way * .06, 0), at_(x - way * .06, ln), lambda x, d: st.step(x, d) + .08, h=.95) if bars_ else stair_rails(p, x - way * .06, 0, ln, 0, k * ln)
    p.quad((x0 - .12, ln, lid1), (x1 - x0 + .24, 0, 0), (0, m - ln, TL - lid1), 'ceiling_us', ((0, 0), (.6, 0), (0, .8)), 28); lamp(p, 0, (m + ln) / 2, (TL + lid1) / 2 - .14, (TL + lid1) / 2, True, min(1.24, x1 - x0 - .3))
for n in ('w1', 'w2'): half_open(STAIR[n], LID[STAIR[n].upper](*STAIR[n].t))
for n in ('b1c', 'b2c'): half_open(STAIR[n], LID[STAIR[n].upper](*STAIR[n].t), True)
for n in ('k3', 'k4'): st = STAIR[n]; flight(low, st, 2.6, LID[st.upper](*st.t))
for n in ('w3', 'w4'):   # the ceiling stays up over these, and drops at the foot, with the station's name on it
    st = STAIR[n]; room = low if n == 'w3' else mezz; hi, lo_ = LID[st.upper](*st.t), LID[st.lower](*st.f); flight(room, st, hi, hi, 'wall_mezz'); a, b = (tuple(st.p.put(x, -.29)[:2]) for x in (st.x1, st.x0)); upright(room, a, b, lo_, hi, 'wall_mezz', 30); ln = math.dist(a, b); tablet(Place(room, 0, 0, 0, 0), mid(a, b), ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln), 3, lo_ + .35, 1.7)
for n in ('b1b', 'b2b', 'b1a', 'b2a', 'k2'):
    st = STAIR[n]; hi = LID[st.upper](*st.t) if not st.upper.startswith('bway') else st.h1 + 2.6; flight(low, st, LID[st.lower](*st.f), hi, 'wall_plain', above=TL - .01 if n in ('b1b', 'b2b') else -99.)
def soffit(st, ends=(0, 0)):
    """The underside of stairs that cross over somewhere people can look up."""
    p = st.stand(low); x0, x1, ln = st.x0 - .12, st.x1 + .12, st.ln; p.quad((x0, ln, st.up - .3), (x1 - x0, 0, 0), (0, -ln, -st.up), 'ceiling_us', ((0, 0), (.6, 0), (0, 1)), 24)
    for x, way in ((x0, -1), (x1, 1)):
        a, b = (p.put(x, d)[:2] for d in (0, ln)[::way])
        if st.name == 'k2': upright(low, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: st.step(x, d) + 2.6, 'wall_plain', 26); continue
        upright(low, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: st.step(x, d) + .1, 'cream', 26); i = x - way * .12; upright(low, *(p.put(i, d)[:2] for d in (0, ln)[::-way]), lambda x, d: st.step(x, d) - .05, lambda x, d: st.step(x, d) + .1, 'steel', 20); p.quad((min(x, i), 0, .10), (.12, 0, 0), (0, ln, st.up), 'steel', ((0, 0), (.1, 0), (0, ln)), 16)
        e = min(ln, max(.3, (TL - st.h0 - .2) / st.k)); pickets(low, p.put(x - way * .06, 0)[:2], p.put(x - way * .06, e)[:2], lambda x, d: st.step(x, d) + .08, h=.95)
for n in ('b1b', 'b2b', 'k2'): soffit(STAIR[n])
for n in ('b1b', 'b2b', 'k2', 'w3'):   # and between the roof of the platform and the bottom of the stairs
    st = STAIR[n]; p = st.p; x0, x1 = st.x0 - .12, st.x1 + .12; top_ = lambda x, d, st=st: max(TL, st.step(x, d) - .28); low_end = max(.05, (TL + .28 - st.h0) / st.k); [upright(low, p.put(*a)[:2], p.put(*b)[:2], TL - .01, top_, 'iron', 14) for a, b in (((x0, low_end), (x0, st.ln + .3)), ((x1, st.ln + .3), (x1, low_end)), ((x0, st.ln + .3), (x1, st.ln + .3)))]
for n, z in (('west_landing', 2.79),):   # the landing hangs over the platform and the Brooklyn track
    r = RING[n]; slab(low, [r], lambda i: i[0], lambda x, d: z, 'ceiling_us', 0., True, 20); [upright(low, b, a, z, TL + .25, 'cream', 20) for a, b in pairs(r)]

# ---- the ways up to the street: every flight, and the landings between them
EXITS = {}
for g, e in S.STREETS.items():
    me = 'st_' + e['name'][7:]; PLAN.zone(me, 'M'); h = HIGH[e['frm']](*mid(at(e['flights'][0][0]), at(e['flights'][0][1]))); steps = []; last = None
    for f in e['flights']:
        a, b, c, d = map(at, f[:4]); top = f[4] if len(f) > 4 else e['to']; st = Stair(me, a, b, c, d, h, top, e['frm'] if not steps else me, me); steps.append(st); h = top
    MOUTHS[e['frm']].append((steps[0], False)); EXITS[e['name']] = (e, me, steps)
# A street flight carries its own sloped roof, so a hall ceiling, its beams and its lamps must
# leave the shaft alone. The halls mostly stop at the mouth here, but a beam embeds itself .55 m
# past the ring and a diagonal ring edge leaves ceiling slivers over the first steps.
SHAFTS = [st.p.area(st.x0, st.x1, 0., st.ln) for _, _, steps in EXITS.values() for st in steps]
def in_shaft(x, d, grow=.3):
    return any(st.x0 - grow < q[0] < st.x1 + grow and -grow < q[1] < st.ln + grow for _, _, steps in EXITS.values() for st in steps for q in [st.p.back(x, d)])

def hung(n, a, b, rail_=True):
    """The edge of a landing over the platform: tiles under it, a steel edge, and a railing on top."""
    ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); m = mid(a, b); a, b = (b, a) if inside((m[0] + u[1] * .2, m[1] - u[0] * .2), RING[n]) else (a, b)
    upright(low, a, b, 0., lambda x, d: HIGH[n](x, d) - .42, 'wall_plain', 30); upright(low, a, b, lambda x, d: HIGH[n](x, d) - .42, lambda x, d: HIGH[n](x, d) + .05, 'cream', 24); rail_ and pickets(low, a, b, lambda x, d: HIGH[n](x, d) + .02)
for n, (foot, on) in OPEN_LANDINGS.items(): hung(n, *STAIR[on].mouth(False), False)

# ---- rooms: floor, ceiling, and walls wherever nothing else begins
W = 'wall_mezz'; WALLS = dict(link='wall_red', link_e='wall_red', out_15='wall_plain', west_landing='wall_plain', little='wall_plain', little_landing='wall_plain', b1_mid='wall_plain', b1_low='wall_plain', b2_mid='wall_plain', b2_low='wall_plain')
PIECE = {n: low if n in ('west_landing', 'little', 'little_landing') or n[0] == 'b' and n[1] in '12' else mezz for n in RING if n not in ('l', *SPAN, *PX)}
FLAT = [n for n in PIECE]; STAIR_SIDE = side_ring(CUT_S - 4, CUT_N, lambda s: E['lex_up'][0](s) - 4, lambda s: E['lex_up'][0](s) + 2.75)
def lengths(n, v, along=True):
    """Where a straight line runs inside a room: along it, v to the right of the middle of the map, or across it, v uptown."""
    a = TILES.get(n, 0.); c, s = math.cos(a), math.sin(a); R = [(p[0] * c + p[1] * s, p[1] * c - p[0] * s) for p in RING[n]]; k, o = (0, 1) if along else (1, 0); x = sorted(p[o] + (q[o] - p[o]) * (v - p[k]) / (q[k] - p[k]) for p, q in pairs(R) if (p[k] > v) != (q[k] > v)); return list(zip(x[::2], x[1::2]))
def spread(n, along=True): a = TILES.get(n, 0.); c, s = math.cos(a), math.sin(a); X = [p[0] * c + p[1] * s if along else p[1] * c - p[0] * s for p in RING[n]]; return min(X), max(X)
def openings(n, a, b):
    """The parts of a wall that are not there: (from, to, how high the ceiling on the other side is, or None for all the way up)."""
    out = []
    for m in FLAT:
        if m == n or PLAN.sheet[m] != PLAN.sheet[n]: continue
        for p, q in pairs(RING[m]):
            s = on_line(a, b, p, q)
            if s and abs(HIGH[m](*mid(p, q)) - HIGH[n](*mid(p, q))) < .5: out.append((*s, LID[m]))
    for st, top in MOUTHS[n]:
        s = on_line(a, b, *st.mouth(top), .7)
        if s: out.append((*s, None))
    s = n == 'out_se' and on_line(a, b, at(S.BOOTH_FRONT[0]), at(S.BOOTH_FRONT[1]), .3)
    if s: out.append((*s, lambda x, d: HIGH['out_se'](x, d) + 2.27))
    ln = math.dist(a, b); u = ((b[0] - a[0]) / max(ln, 1e-6), (b[1] - a[1]) / max(ln, 1e-6))
    for h in HOLES[n]:   # stairs that come up right beside the room have a railing there and no wall
        for s in [on_line(a, b, p, q) for p, q in pairs(h)]:
            if s and inside((a[0] + u[0] * sum(s) / 2 - u[1] * .3, a[1] + u[1] * sum(s) / 2 + u[0] * .3), h): out.append((*s, None))
    return out
MARGIN = .62
def margin(n, a, b, out):
    """Two darker tiles along the foot of every wall and fence."""
    ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
    for i, (s, t) in enumerate(cuts(0, ln, 1.8)):
        P = [(a[0] + u[0] * k - out[0] * w, a[1] + u[1] * k - out[1] * w) for k, w in ((s, 0), (t, 0), (t, MARGIN), (s, MARGIN))][::-1]; in_ = [(p[0] + (a[0] + u[0] * (s + t) / 2 - out[0] * .3 - p[0]) * .1, p[1] + (a[1] + u[1] * (s + t) / 2 - out[1] * .3 - p[1]) * .1) for p in P]
        if all(inside(p, RING[n]) for p in in_) and not any(inside(p, h) for h in HOLES[n] for p in in_): PIECE[n].face(*((*p, HIGH[n](*p) + .004 + .0007 * (i % 3)) for p in P), 'floor_edge', [(k / BAY, w / BAY) for k, w in ((s, 0), (t, 0), (t, MARGIN), (s, MARGIN))][::-1], 24)
for n in FLAT:
    room, ring, m = PIECE[n], RING[n], WALLS.get(n, W); floor = 'floor_mezz' if room is mezz else 'floor_edge' if n in ('b1_mid', 'b2_mid') else 'floor_tile'; holes = [h for h in HOLES[n]]; slab(room, [ring, *holes], lambda i: i[0] and not any(i[1:]), HIGH[n], floor, TILES.get(n, 0.)); PLAN.floor(n, ring, HIGH[n], holes=holes)
    if n == 'gallery_u':   # low concrete over the stairs, and the black steel of the open cut over the way past them
        slab(room, [ring, STAIR_SIDE, *SHAFTS], lambda i: i[0] and i[1] and not any(i[2:]), LID[n], 'ceiling_mezz', TILES[n], True, 34); slab(room, [ring, STAIR_SIDE, *SHAFTS], lambda i: i[0] and not i[1] and not any(i[2:]), lambda x, d: LID['gallery_u'](x, d) + .42, 'iron', TILES[n], True, 30)
        for v in np.arange(CUT_S, S.ENDS['lex_up'][1] + 1, 1.5):
            a, b = (tuple(SX.put(k, E['lex_up'][0](k) + 2.75)[:2]) for k in (v, v + 1.5)); inside(mid(a, b), ring) and upright(room, b, a, LID[n], lambda x, d: LID['gallery_u'](x, d) + .43, 'cream', 20)
    elif room is mezz:  # shallow vaults between beams, all beige paint
        slab(room, [ring, *SHAFTS], lambda i: i[0] and not any(i[1:]), lambda x, d: LID[n](x, d) + .13 * math.sin(math.pi * ((x / 1.8) % 1)), 'ceiling_mezz', TILES.get(n, 0.), True, 34, step=.6)
    else: slab(room, [ring, *SHAFTS], lambda i: i[0] and not any(i[1:]), LID[n], 'ceiling_mezz' if room is mezz else 'ceiling_us', TILES.get(n, 0.), True, 34)
    for a, b in pairs(ring):
        ln = math.dist(a, b); go = lambda k: (a[0] + (b[0] - a[0]) * k / ln, a[1] + (b[1] - a[1]) * k / ln); gone = sorted(openings(n, a, b), key=lambda o: o[0]); s = 0.
        if ln < .01 or any(on_line(a, b, at(p), at(q), .12) for p, q in S.LOW_FENCES): continue
        out = (-(b[1] - a[1]) / ln, (b[0] - a[0]) / ln); m = WALLS.get(n, W) if n not in ('link', 'link_e') or out[1] > 0 else W   # only their north side has the colored band
        for g, h, other in [*gone, (ln, ln, None)]:
            if g > s + .02:   # what is left, as wall or as fence, whichever is on the other side
                k = max(1, round((g - s) / .5)); kind = [in_the_open(*(c + o * .3 for c, o in zip(go(s + (g - s) * (i + .5) / k), out))) for i in range(k)]; i = 0
                while i < k:
                    e = i
                    while e < k and kind[e] == kind[i]: e += 1
                    c, d = go(s + (g - s) * i / k), go(s + (g - s) * e / k)
                    if kind[i]: iron_fence(room, c, d, HIGH[n], (n,), LID[n], columns=0 if n in ('gallery_d', 'gallery_u') else 4.2); n in SOFTENED and upright(room, d, c, LID[n], lambda x, d, n=n: max(LID[n](x, d) + .45, over_lex(*uv(x, d)) + .02 if n == 'bridge_n' else 0), 'cream', 16); upright(lex, d, c, lambda x, d, n=n: HIGH[n](x, d) - SLAB, lambda x, d, n=n: HIGH[n](x, d) + .08, 'cream', 16)
                    else:
                        upright(room, c, d, (lambda x, d: TL - .01) if n in OPEN_LANDINGS else HIGH[n], LID[n], m); n in OPEN_LANDINGS and hung(n, c, d); far = tuple(k + o * .3 for k, o in zip(mid(c, d), out))
                        if inside(far, CUT) and not any(inside(far, RING[o]) for o in ABOVE): upright(lex, *(tuple(k + o * .08 for k, o in zip(p, out)) for p in (d, c)), lambda x, d, n=n: HIGH[n](x, d) - SLAB, lambda x, d, n=n: LID[n](x, d) + .02, 'iron', 10)   # its back, from the tracks.  In the very same place as its front it would keep the light off it
                    i = e
            if other and h > g:
                lower = lambda x, d, o=other: min(o(x, d), LID[n](x, d)); upright(room, go(max(g, s)), go(h), lower, LID[n], m, lift=HIGH[n])
            s = max(s, h)
    if room is mezz and any(inside(p, FOOT) for p in ring):   # the edge of this floor, from the platforms
        for a, b in pairs(ring): upright(lex, b, a, lambda x, d, n=n: HIGH[n](x, d) - SLAB, lambda x, d, n=n: max(HIGH[n](x, d) - .02, lexh(x, d) + LOW_X if inside((x, d), FOOT) and not inside((x, d), CUT) else 0), 'cream', 12)
for n in FLAT:  # the dark band: one straight strip along every wall and fence, and none where one room is open to the next
    if PIECE[n] is not mezz: continue
    for a, b in pairs(RING[n]):
        ln = math.dist(a, b)
        if ln < .2: continue
        out = (-(b[1] - a[1]) / ln, (b[0] - a[0]) / ln); go = lambda k: (a[0] + (b[0] - a[0]) * k / ln, a[1] + (b[1] - a[1]) * k / ln); s = 0.
        for g, h, _ in [*sorted(openings(n, a, b), key=lambda o: o[0]), (ln, ln, None)]:
            for s_, g_ in cuts(s, g, 1.2) if g - s > .2 else ():
                c, d = go(s_), go(g_); Q_ = [c, d, (d[0] - out[0] * .62, d[1] - out[1] * .62), (c[0] - out[0] * .62, c[1] - out[1] * .62)]
                if any(st.x0 - .05 < q[0] < st.x1 + .05 and -.05 < q[1] < st.ln + .05 for st in STAIR.values() if n in (st.lower, st.upper) for q in (st.p.back(*v) for v in Q_)): continue   # the band does not run over the top step
                PIECE[n].face(*((*q, HIGH[n](*q) + .007) for q in Q_[::-1]), 'floor_edge', [(q[0] / 4.5, q[1] / 4.5) for q in Q_[::-1]], 18)
            s = max(s, h)
for n in ('z1', 'z2', 'z3'):   # a few steps between the walks and the mezzanine
    st = STAIR[n]; p = st.stand(mezz); treads(p, st.x0, st.x1, 0, st.n, st.up / st.n, run=st.ln / st.n); handrails(p, st); h = lambda x, d, st=st: st.step(x, d) - .02
    for x, way in ((st.x0, -1), (st.x1, 1)): a, b = (p.put(x, d)[:2] for d in (0, st.ln)); railing(mezz, a, b, h, (st.lower, st.upper)); PLAN.block(n, st.p.area(*sorted((x, x + way * .1)), 0, st.ln), .02)
    e, f = LID[st.lower](*st.f), LID[st.upper](*st.t); slab(mezz, [st.p.area(st.x0 - .12, st.x1 + .12, -.12, st.ln + .12)], lambda i: i[0], lambda x, d, f=f: f, 'ceiling_mezz', TILES.get(st.upper, 0.), True, 30); a, b = (st.p.put(x, -.12)[:2] for x in (st.x0 - .12, st.x1 + .12)); [upright(mezz, *g, min(e, f), max(e, f), 'cream', 20) for g in ((a, b), (b, a))]   # level, and a step down at the foot
    p = st.stand(lex); p.quad((st.x0, st.ln, st.up - .3), (st.x1 - st.x0, 0, 0), (0, -st.ln, -st.up), 'ceiling_us', ((0, 0), (1, 0), (0, .3)), 20)
    for x in (st.x0 - .15, st.x1 + .15):   # the low ceiling over the platform stops round them
        a, b = (p.put(x, d)[:2] for d in (-.4, st.ln + .4)); [upright(lex, *g, lambda x, d, st=st: min(soft(x, d), st.step(x, d) - .3), lambda x, d, st=st: max(soft(x, d) + .3, st.step(x, d) - .02), 'cream', 14) for g in ((a, b), (b, a))]
solid(mezz, [at(p) for p in S.CLOSED['hall_e']], over_b, LID['hall'], W, ['hall'])
for n, (o, below, above) in S.ELEVATORS.items():
    r = [at(p) for p in o]; c = (sum(p[0] for p in r) / 4, sum(p[1] for p in r) / 4); a = {'bway_down': UPTOWN, 'l': 0., 'zk': turned((751.5, 791.5), (738.6, 800.6))}[n]
    for z, room in ((below, {'bway_down': bway, 'l': low}.get(below, mezz)), (above, mezz)):
        if z in HIGH: PLAN.block(z, r); prop(Place(room, *c, HIGH[z](*c), a), 'elevator_bway' if z == 'bway_down' else 'elevator', 0, 0, z); g_ = Place(room, *c, HIGH[z](*c), a); prop(g_, 'folding_gate', .15, -1.75, z); PLAN.block(z, g_.area(-.7, 1., -1.85, -1.2))   # none of them run
q, ln = toward(mezz, at(S.BOOTH_FRONT[0]), at(S.BOOTH_FRONT[1]), HIGH['out_se']); m = q.put(0, ln / 2); s = 1 if inside(q.put(.4, ln / 2)[:2], RING['out_se']) else -1; m = q.put(-s * .65, ln / 2); b_ = Place(mezz, *m[:2], m[2], math.atan2(q.s, q.c) + s * math.pi / 2); prop(b_, 'booth', 0, 0, 'out_se'); PLAN.block('out_se', b_.area(-1.22, 1.22, -.92, 0))

# ---- the long escalator from the L to 14 St & 4 Av.  It goes up
st = STAIR['belt']; b = st.stand(low); RUNS = 8.03 / math.tan(math.pi / 6); D0 = st.ln - .9 - RUNS; belt_h = lambda d: min(st.up, max(0., (d - D0) * math.tan(math.pi / 6))); bh = lambda x, d: belt_h(st.p.back(x, d)[1]); prop(b, 'escalator_long', 0, D0, 'belt'); on = b.area(-.5, .5, D0 - 1., D0 - 1. + APRON); PLAN.block('l', b.area(-.95, .95, D0 - .9, D0 + 5.2), 0., [on])   # further along there is room to walk under it
PLAN.floor('belt', b.area(-.5, .5, D0 - 1. - APRON, D0 - 1.), HIGH['l']); PLAN.floor('belt', b.area(-.5, .5, D0 - 1., st.ln), bh, 0, True); PLAN.hop('belt', 'l', b.area(-.5, .5, D0 - 1. - APRON, D0 - 1.)); PLAN.twin('belt', 'l', b.area(-.5, .5, D0 - 1. - APRON, D0 + 1.5)); PLAN.floor('l', on, bh); PLAN.hop('l', 'belt', on); PLAN.twin('l', 'belt', b.area(-.5, .5, D0 - 3.5, D0 - 1. + APRON))
PLAN.floor('belt', b.area(-.5, .5, st.ln, st.ln + APRON), HIGH['main']); PLAN.hop('belt', 'main', b.area(-.5, .5, st.ln, st.ln + APRON)); PLAN.twin('belt', 'main', b.area(-.5, .5, st.ln - 2.5, st.ln + APRON)); PLAN.floor('main', b.area(-.5, .5, st.ln - APRON, st.ln), bh); PLAN.hop('main', 'belt', b.area(-.5, .5, st.ln - APRON, st.ln)); PLAN.twin('main', 'belt', b.area(-.5, .5, st.ln - APRON, st.ln + 2.5))
v = b.spin((0, .433, 0)); PLAN.mark('belt', 'belt', b.area(-.5, .5, D0 - .5, st.ln - .3), f'{v[0]:.2f} {v[1]:.2f}'); DM = (470. - 447.5) * S.UNIT; up_lid = lambda x, d: min(LID['main'](*st.t), bh(x, d) + 2.75)   # the roof of the platform opens at DM
for x, way in ((-.83, 1), (.83, -1)): upright(low, *(b.put(x, d)[:2] for d in (DM, st.ln)[::way]), lambda x, d: max(TL - .01, bh(x, d) - .6), up_lid, 'wall_plain', 30, at=(D0 + RUNS - DM, D0 + RUNS - 1 - DM)); [hoop(low, b.put(x * 1.3, D0 - k - 1.05)[:2], b.put(x * 1.3, D0 - k)[:2], HIGH['l'], ('l',)) for k in (1.2, 2.4)]
upright(low, b.put(.83, DM)[:2], b.put(-.83, DM)[:2], TL - .01, up_lid, 'ceiling_us', 26)
for i in range(7): s, t = (DM + (st.ln - DM) * k / 7 for k in (i, i + 1)); z0, z1 = (up_lid(*b.put(0, d)[:2]) for d in (s, t)); b.quad((-.83, t, z1), (1.66, 0, 0), (0, s - t, z0 - z1), 'ceiling_us', ((0, 0), (.6, 0), (0, .7)), 26); lamp(b, 0, (s + t) / 2, (z0 + z1) / 2 - .16, (z0 + z1) / 2, True, 1.2)

# ---- piers left from the first station
def pier(at_, bearing, long, wide):
    """Pebbles in cement, and on its long sides some of the tile the first station had."""
    q = at(at_); v_ = at_[1]; n = 'cut'; p = Place(mezz, *q, HIGH[n](*q), -math.radians(bearing) + S.TILT); h = min(LID[n](*p.put(x, d)[:2]) for x in (-wide / 2, wide / 2) for d in (-long / 2, long / 2)) - p.o[2]; p.box(-wide / 2, wide / 2, -long / 2, long / 2, -.05, h + .04, 'speckle', 1.5, 'h-h+', 30); p.box(-wide / 2 - .02, wide / 2 + .02, -long / 2 - .02, long / 2 + .02, 0, .12, 'dark', 1, 'h-', 16)
    for s in (1,) if v_ < 740 else (): e, f = ((s * (wide / 2 + .006), v) for v in ((-long / 2 + .14, long / 2 - .14)[::s])); a, b = (p.put(*v, .16) for v in (e, f)); p.room.quad(a, b - a, (0, 0, 2.28), 'wall_old', ((.13 * (s + 2), .95), ((long - .28) / BAY, 0), (0, -2.28 / TILE)), 40)
    PLAN.block(n, p.area(-wide / 2, wide / 2, -long / 2, long / 2), .10); WALLED.append(p.area(-wide / 2 - .1, wide / 2 + .1, -long / 2 - .1, long / 2 + .1))
for v in S.PIERS: pier(*v)
for (a, *_), (b, *_) in zip(S.PIERS, S.PIERS[1:]):   # red posts between them, and the red beam they hold up
    q, ln = toward(mezz, at(a), at(b), HIGH['cut'])
    for m in [at(c) for c in S.RED_POSTS if on_line(at(a), at(b), at((c[0] - 1, c[1] - 2)), at((c[0] + 1, c[1] + 2)), 1.2)]: r = Place(mezz, *m[:2], HIGH['cut'](*m[:2]), 0); r.box(-.045, .045, -.045, .045, 0, LID['cut'](*m[:2]) - r.o[2] - .30, 'red_steel', .6, 'h-', 20); PLAN.block('cut', r.area(-.05, .05, -.05, .05), .10)
    s, t = (q.put(0, v)[:2] for v in (.3, ln - .3)); mezz_rod = Place(mezz, 0, 0, 0, 0); mezz_rod.rod((*s, LID['cut'](*s) - .37), (*t, LID['cut'](*t) - .37), .07, 'red_steel', 4, 12)

# ---- what hangs from the ceilings, and then the lamps, wherever that leaves room for them
def beams(n, at, deep, wide, m='ceiling_mezz'):
    """Concrete beams across a room."""
    p = Place(PIECE[n], 0, 0, 0, TILES.get(n, 0.))
    for y in at:
        for x0, x1 in lengths(n, y, False):
            if x1 - x0 < .6: continue
            h = min(LID[n](*p.put(x, y)[:2]) for x in (x0 + .1, x1 - .1))
            a_, b_ = x0 - (0. if in_shaft(*p.put(x0 - .55, y)[:2], 0.) else .55), x1 + (0. if in_shaft(*p.put(x1 + .55, y)[:2], 0.) else .55)   # a beam embeds itself in a wall, never in a street shaft
            p.box(a_, b_, y - wide / 2, y + wide / 2, h - deep, h + .06, m, 1.5, 'h+x-x+', 18)
def pipes(n, x, sizes, m='cream', drop=.13, trim=.06):
    """A bundle of pipes the length of a room, as many pieces as the room has there."""
    p = Place(PIECE[n], 0, 0, 0, TILES.get(n, 0.)); lid_ = lambda u, v: LID[n](*p.put(u, v)[:2]); o = 0.
    for r_ in sizes:
        o += r_
        for y0, y1 in lengths(n, x + o):
            for s, t in cuts(y0 + trim, y1 - trim, 7.) if y1 - y0 > 1 else (): p.rod((x + o, s, lid_(x + o, s) - drop - r_), (x + o, t, lid_(x + o, t) - drop - r_), r_, m, 5 if r_ < .05 else 8, 8)
        o += r_ + .014
HUNG = {id(r): len(r.q) for r in (low, bway, lex, mezz)}; exec(open(HERE + '/union_sq_pipes.py').read())
def lights(n, along, apart, ln=2.4):
    """Rows of tubes across a room, each in the middle between two beams.  They hang under the pipes, and out of the way of any boxes."""
    a = TILES.get(n, 0.); c, s = math.cos(a), math.sin(a); R = [(p[0] * c + p[1] * s, p[1] * c - p[0] * s) for p in RING[n]]; x0, x1, d0, d1 = min(p[0] for p in R), max(p[0] for p in R), min(p[1] for p in R), max(p[1] for p in R); k = max(1, round((x1 - x0) / apart)); m = max(1, round((d1 - d0) / along)); room = PIECE[n]
    low_ = LID[n](*RING[n][0]) - HIGH[n](*RING[n][0]) < 2.7
    for i in range(k):
        for j in range(m):
            x, d = x0 + (i + .5) * (x1 - x0) / k, d0 + (j + .5) * (d1 - d0) / m
            if n in BEAMED: d = d0 + 1.562 + BEAMED[n] * round((d - d0 - 1.562) / BEAMED[n])
            for lg, over_, on in (*((ln, o, e) for o in (0, .45, -.45, .9, -.9) for e in (0, 1.524, -1.524)), *((1.24, o, 0) for o in (0, .6, -.6, 1.2, -1.2) if ln > 1.3)):
                put = lambda u, v: ((x + over_ + u) * c - (d + on + v) * s, (x + over_ + u) * s + (d + on + v) * c); fits = lambda e: all(inside(put(u * (lg / 2 + e), v * .16), RING[n]) for u in (-1, 0, 1) for v in (-1, 1)); line = [put(q * (lg / 2 + .2) / 3, 0) for q in range(-3, 4)]
                if not fits(.13) or any(in_shaft(*p) for p in line) or any(inside(p, r) for r in WALLED for p in line) or crowded(room, line, .5, BOXES) or low_ and crowded(room, line): continue
                q = put(0, 0); h = LID[n](*q); below = not low_ and crowded(room, line); lamp(Place(room, *q, 0, a), 0, 0, h - (.22 if low_ else .45 if below else .36), h, True, lg, house=lg + 2 * next(e for e in (.52, .34, .13) if fits(e)), stays=.3 if below else 0.); claim(room, line, BOXES); break
for n, along, apart, ln in (('north_out', 3.2, 3.6, 1.6), ('north', 4.5, 4.2, 2.6), ('strip', 3.7, 3.4, 2.6), ('head', 3., 3.8, 2.6), ('ramp', 3., 3.4, 2.6), ('hall', 3.8, 3.8, 2.6), ('out_pw', 3.2, 3.2, 1.8), ('link', 3.2, 3.4, 2.6), ('out_pk', 2.6, 2.6, 1.8), ('link_e', 3.2, 3.4, 2.6), ('out_15', 3., 2.6, 1.8), ('main', 3.6, 3.6, 2.4), ('out_sw', 2.8, 2.6, 1.8), ('out_se', 3.6, 3.6, 2.2), ('west_n', 2.8, 2.6, 1.6), ('west', 3.2, 3., 2.2), ('out_lw', 2.8, 2.8, 1.8), ('west_landing', 2.6, 2.2, 1.4), ('little', 2.6, 2.4, 1.4), ('little_landing', 1.8, 2.4, 1.2), ('b1_mid', 2., 2., 1.), ('b1_low', 2., 2., 1.), ('b2_mid', 2.6, 2., 1.), ('b2_low', 2., 2., 1.)): lights(n, along, apart, ln)
def row(n, line, every, ln, across=True, drop=.16, lid_=None):
    """Lamps every so far along a line on the map, for the places too narrow or too odd for lights()."""
    P = [at(p) for p in line]; long = [0.]; [long.append(long[-1] + math.dist(a, b)) for a, b in zip(P, P[1:])]; k = max(1, round(long[-1] / every))
    for i in range(k):
        s = (i + .5) * long[-1] / k; j = max(j for j in range(len(P) - 1) if long[j] <= s); t = (s - long[j]) / (long[j + 1] - long[j]); m = tuple(P[j][c] + (P[j + 1][c] - P[j][c]) * t for c in (0, 1)); f = HIGH[n](*m); h = (lid_ or LID[n](*m)) - f; lamp(Place({'l': low, 'bway_down': bway}.get(n) or PIECE[n], *m, f, math.atan2(P[j][0] - P[j + 1][0], P[j + 1][1] - P[j][1])), 0, 0, h - drop, h, across, ln)
row('bway_down', [S.B(52.4, 872.5), S.B(52.4, 881)], 3., 1.8, True, .13, bwayh(*at(S.B(52.4, 876))) + 2.6); row('bridge_n', [(549, 682), (613, 638.5)], 2.7, 2.5, True, .16); row('bridge_n', [(514, 685), (546, 671)], 3., 2.4, True, .16); row('west_landing', [(191.5, 846), (191, 875)], 2.6, 1.24); row('west_s', [(275.2, 793.5), (274.5, 846)], 2.5, 2.35, False, .14); row('b1_mid', [(347, 826), (357, 834)], 2., 1.2); row('b1_low', [(355, 846), (356, 854)], 3, 1.2); row('b2_low', [(400, 850), (400, 858)], 3, 1.2); row('little_landing', [(521, 853), (540, 853.6)], 2.6, 1.24); row('little', [(545, 836), (558, 836.4)], 2.4, 1.1)
row('gallery_u', [tuple(uv(*SX.put(s, (E['lex_up'][0](s) + 2.75 + min(E['lex_up'][1](s), 9.2)) / 2)[:2])) for s in np.arange(S.ENDS['lex_up'][1] - 9, CUT_S + 20, -4.)], 2.9, 2.3, False, .30); row('gallery_d', [(514, 541), (515.6, 553), (519.4, 566), (526, 590), (532, 613), (541, 656)], 3., 1.15); row('main', [(588.6, 752), (596, 765), (604, 777), (614, 792)], 3., 1.3); row('main', [(521, 847), (521, 860)], 2.2, 1.2); row('main', [(528, 836), (541, 860)], 3.4, 2.); row('cut', [(577, 799), (586, 811)], 2.6, 1.6)
for v in (846.4, 859.2): row('l', [(188.5, v), (201.5, v)], 1.8, 1.24, False, .13, 2.79)
q, ln = toward(mezz, at((512, 693)), at((566, 800)), HIGH['cut'])   # two rows by the open cut, one on each side of the piers
for i in range(12):
    for x in (-1.72, 1.72): m = q.put(x, (i + .5) * ln / 12); h = LID['cut'](*m[:2]) - HIGH['cut'](*m[:2]); inside(m[:2], RING['cut']) and lamp(Place(mezz, *m[:2], HIGH["cut"](*m[:2]), math.atan2(q.s, q.c)), 0, 0, h - .30, h, True, 1.9)
def fill_dark(n, least=.45, most=9):
    """Hangs a short lamp in any corner of a room that the others leave much darker than the rest of it."""
    room = PIECE[n]; a = TILES.get(n, 0.); R = RING[n]; xs, ds = [p[0] for p in R], [p[1] for p in R]; free = lambda x, d: inside((x, d), R) and not in_shaft(x, d) and not any(inside((x, d), h) for h in HOLES[n]) and not any(inside((x, d), r) for r in WALLED)
    others = [(p, q) for m in FLAT if m != n and PLAN.sheet[m] == PLAN.sheet[n] for p, q in pairs(RING[m])]; W_ = np.array([(*p, *q) for p, q in pairs(R) if not any(on_line(p, q, *o) for o in others)])   # the walls light cannot get through
    spots = np.array([(x, d) for x in np.arange(min(xs) + .4, max(xs), 1.) for d in np.arange(min(ds) + .4, max(ds), 1.) if free(x, d)])
    if len(spots) < 6 or not len(W_): return
    F = np.array([HIGH[n](*p) + 1. for p in spots]); L = np.array([c for c in LAMPS if min(xs) - 8 < c[0] < max(xs) + 8 and min(ds) - 8 < c[1] < max(ds) + 8])
    def light(c):
        """What one lamp gives every spot."""
        k = (spots[:, 0] - c[0]) ** 2 + (spots[:, 1] - c[1]) ** 2 + (c[2] - F) ** 2; near = np.flatnonzero((k < 70) & (c[2] > F)); e = np.zeros(len(spots))
        if not len(near): return e
        p, q, r, s_ = spots[near][:, None], np.array(c[:2])[None, None], W_[None, :, :2], W_[None, :, 2:]; side = lambda p, q, r: (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
        behind = ((side(p, q, r) * side(p, q, s_) < 0) & (side(r, s_, p) * side(r, s_, q) < 0)).any(1); e[near] = np.where(behind, 0, (c[2] - F[near]) ** 2 / k[near] ** 2); return e
    up_there = [q for q in BOXES.get(id(room), ()) if min(xs) - 2 < q[0] < max(xs) + 2 and min(ds) - 2 < q[1] < max(ds) + 2]; in_way = np.array([c[:2] for c in L] + [(q[0], q[1], ) for q in MEZZ_COLUMNS] + up_there); gap_ = np.array([1.6] * len(L) + [.95] * len(MEZZ_COLUMNS) + [.85] * len(up_there)); clear_ = np.array([bool((np.hypot(*(in_way - s).T) > gap_).all()) for s in spots])   # not into another lamp, or through a column
    E_ = sum((light(c) for c in L), np.zeros(len(spots))); usual = float(np.median(E_)); added = 0; skip = np.zeros(len(spots), bool); room_for = np.array([all(free(x + u, d + v) for u, v in ((.9, 0), (-.9, 0), (0, .9), (0, -.9))) for x, d in spots])
    while added < most and not skip.all():
        i = int(np.argmin(np.where(skip, 1e9, E_)))
        if E_[i] > least * usual: break
        near = np.flatnonzero(room_for & clear_ & (np.hypot(*(spots - spots[i]).T) < 1.9))
        if not len(near): skip[i] = True; continue
        p = tuple(float(v) for v in spots[near[int(np.argmin(E_[near]))]]); h = LID[n](*p); tall = h - HIGH[n](*p) > 2.7; below = tall and crowded(room, [p], .9); lamp(Place(room, *p, 0, a), 0, 0, h - (.45 if below else .36 if tall else .22), h, True, 1.25, parts=1, stays=.3 if below else 0.); E_ += 2.5 * light((*p, h - .29)); skip[i] = True; clear_ &= np.hypot(*(spots - np.array(p)).T) > 1.8; added += 1   # two tubes, longer than one of the pieces the others are counted in
    if added: print('lamps added in', n, added, flush=True)
LAMPS = [tuple(q[0] + (q[1] + q[2]) / 2) for q in mezz.q if q[3] == 'lamp' and q[1][2] == 0 and q[2][2] == 0 and np.cross(q[1], q[2])[2] < 0]
for n in ('north_out', 'north', 'strip', 'head', 'hall', 'out_pw', 'link', 'out_pk', 'link_e', 'bridge_n', 'out_15', 'cut', 'main', 'out_sw', 'out_se', 'gallery_d', 'gallery_u'): fill_dark(n, most=16 if n in ('main', 'north', 'hall', 'out_se') else 9)
P_ = Place(mezz, 0, 0, 0, 0)
line = [SX.put(s, E['lex_up'][0](s) + 2.4)[:2] for s in np.arange(CUT_S + 1, S.ENDS['lex_up'][1] - 1, 1.6)]
for a, b in zip(line, line[1:]):   # the plate girder along its columns
    if not (inside(a, RING['gallery_u']) and inside(b, RING['gallery_u'])): continue
    g, ln = toward(mezz, a, b, LID['gallery_u']); g.box(-.03, .03, 0, ln, -.46, .02, 'cream', 1.2, 'd+d-h+h-', 18); g.box(-.16, .16, 0, ln, -.49, -.46, 'cream', 1.2, 'd+d-', 18); g.box(-.10, .10, ln - .02, ln, -.46, .02, 'cream', 1.2, 'h+h-', 14)
for o, r_ in ((3.02, .03), (3.11, .02), (3.21, .036), (3.31, .02), (3.41, .028), (3.51, .02), (5.1, .045), (5.23, .03)):   # and along the walk over the uptown 4 5 6, following its bend
    line = [SX.put(s, E['lex_up'][0](s) + o)[:2] for s in np.arange(CUT_S + 1, S.ENDS['lex_up'][1] - 1, 2.)]
    for a, b in zip(line, line[1:]): inside(a, RING['gallery_u']) and inside(b, RING['gallery_u']) and P_.rod((*a, LID['gallery_u'](*a) + .30 - r_), (*b, LID['gallery_u'](*b) + .30 - r_), r_, 'cream', 5, 8)
lo, hi = spread('west_s', False); x0 = spread('west_s')[0]
q = Place(mezz, 0, 0, 0, TILES.get('west_s', 0.)); under_ = lambda x, y: LID['west_s'](*q.put(x, y)[:2])
for x in x0 + 1.02 + np.arange(4) * .37:   # ribs down the length of the passage
    for y0, y1 in lengths('west_s', x):
        for s, t in cuts(y0 + .02, y1 - .02, 3.):
            for (a, da), (b, db) in (((x + .035, .055), (x - .035, .055)), ((x - .035, .055), (x - .05, -.01)), ((x + .05, -.01), (x + .035, .055))): mezz.face(*(tuple(q.put(*v[:2])[:2]) + (v[2],) for v in ((a, s, under_(a, s) - da), (b, s, under_(b, s) - db), (b, t, under_(b, t) - db), (a, t, under_(a, t) - da))), 'ceiling_mezz', ((0, 0), (.03, 0), (.03, 1), (0, 1)), 16)
pipes('west_s', spread('west_s')[1] - .34, (.03, .02, .03, .02), 'cream', .09)
OVERHEAD += [(r, HUNG[id(r)], len(r.q)) for r in (low, bway, lex, mezz)]
def beside_hole(q, n):
    """The columns by the stairs stand right against the railings, not in them."""
    a = TILES.get(n, 0.); far_ = lambda p, a, b: (lambda k: math.dist(p, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)))(min(1, max(0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / max(math.dist(a, b) ** 2, 1e-9))))
    return next((p for o in (0, .12, -.12, .24, -.24, .36, -.36) for p in [(q[0] + math.cos(a) * o, q[1] + math.sin(a) * o)] if not any(inside(p, h) or min(far_(p, *e) for e in pairs(h)) < .20 for h in HOLES[n])), None)
for q in MEZZ_COLUMNS:
    n = next((n for n in FLAT if PLAN.sheet[n] == 'M' and inside(q, RING[n])), None); q = n and beside_hole(q, n)
    if not q or any(math.dist(q, x[:2]) < .6 for st in STAIR.values() if st.upper == n for x in st.mouth(True)) or any(st.x0 - m_ < o[0] < st.x1 + m_ and -.3 < o[1] < st.ln + 1.2 for st in STAIR.values() if st.upper == n for o in [st.p.back(*q)] for m_ in [.3 if o[1] > st.ln - .2 else .08]): continue
    column(Place(mezz, *q, HIGH[n](*q), TILES.get(n, 0.)), 0, 0, LID[n](*q) - HIGH[n](*q), n, m='navy' if uv(*q)[0] > 403 and uv(*q) and not any(math.dist(uv(*q), c) < 3 for c in S.CURB_ROW) else 'grass', wide=.17)
    if any(math.dist(uv(*q), c) < 4.5 for c in S.WRAPPED) or n == 'strip': prop(Place(mezz, *q, HIGH[n](*q), TILES.get(n, 0.)), 'column_wrap', 0, 0, n)
def more_columns(n, spots, m, room=1.9, near=1.6, **how):
    """Columns nobody scanned, set out the way they are in the videos, wherever they are not in the way."""
    for q in spots:
        edge = min(off_line(q, a, b) for a, b in pairs(RING[n])) if inside(q, RING[n]) else 0
        if edge < min(.75, near) or any(inside(q, h) or min(off_line(q, a, b) for a, b in pairs(h)) < .24 for h in HOLES[n]) or any(math.dist(q, (st.t if top else st.f)[:2]) < room for st, top in MOUTHS[n]) or any(off_line(q, at(a), at(b)) < room for f in S.FARE.values() for a, b in f['banks']) or any(math.dist(q, w) < near for w in STANDING) or any(inside(q, r) for r in WALLED) or any(min(off_line(q, at(a), at(b)) for a, b in zip(e, e[1:])) < .5 for e in S.RAMP_RAILS): continue
        STANDING.append(q); column(Place(mezz, *q, HIGH[n](*q), ALONG_LEX if m == 'navy' else 0.), 0, 0, LID[n](*q) - HIGH[n](*q), n, m=m, **{'wide': .17, **how})
def off_line(p, a, b): k = min(1, max(0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / max(math.dist(a, b) ** 2, 1e-9))); return math.dist(p, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
STANDING = [*MEZZ_COLUMNS]; along_ = lambda a, b, every: [at((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k)) for k in [max(1, round(math.dist(a, b) / every))] for i in range(k + 1)]
more_columns('main', [at(q) for q in S.YELLOW], 'ochre', near=.5); more_columns('main', [at(q) for r_ in S.CLOSE_ROWS for q in r_], 'navy', near=.5, wide=.12); more_columns('main', [at(q) for q in S.STOUT], 'navy', near=.6); more_columns('out_se', [at(q) for q in S.ROUND], 'navy', near=.6, round_=True); more_columns('main', UPWARD, 'navy'); more_columns('main', [tuple(SX.put(S.ENDS['lex_down'][0] + i * 4.57, E['lex_down'][0](S.ENDS['lex_down'][0] + i * 4.57) + 1.07 - k * 5.1)[:2]) for i in range(1, 14) for k in range(1, 6)], 'navy'); more_columns('out_se', along_((772, 858), (788, 872), 18) + along_((752, 822), (776, 806), 18), 'navy', round_=True); more_columns('west', along_((228, 859), (280, 859), 17.5), 'tan', rivets=False); more_columns('out_lw', along_((252, 886), (276, 886), 18), 'tan', rivets=False); more_columns('gallery_u', UPWARD, 'navy', plain=True); more_columns('gallery_d', UPWARD, 'navy', plain=True); more_columns('north_out', along_((121, 190), (137, 236), 18) + along_((152, 216), (170, 212), 18), 'grass')
ring = clockwise([at(p) for p in S.PARK_CURB]); curb_ = lambda x, d: HIGH['link'](x, d) + .13; slab(mezz, [ring], lambda i: i[0], curb_, 'dark', 0., False, 20); slab(mezz, [ring], lambda i: i[0], LID['link'], 'ceiling_mezz', TILES['link'], True, 30); [upright(mezz, b, a, HIGH['link'], curb_, 'dark', 20) for a, b in pairs(ring)]
a, b, c = map(at, ((433.4, 650.0), (411.0, 659.5), (391.2, 667.9))); grille(mezz, a, b, curb_); railing(mezz, b, c, curb_)   # the grille first, then plain steel rails
for e in S.RAMP_RAILS: [railing(mezz, at(a), at(b), HIGH['main'], ('main',)) for a, b in zip(e, e[1:])]   # the way round to the L elevator
for n in FLAT:   # rooms that share an edge meet, even where that falls between two cells
    for m in FLAT:
        if n < m and PLAN.sheet[n] == PLAN.sheet[m]:
            for a, b in pairs(RING[n]):
                for s in [on_line(a, b, p, q) for p, q in pairs(RING[m])]:
                    if s: q, ln = toward(BLANK, a, b); PLAN.floor(n, q.area(-.2, .2, *s), HIGH[n], fill=True); NEXT.append((n, m))
for k, f in S.FARE.items(): zs = f['rooms']; fare_line(mezz, HIGH[zs[0]], zs, [at(p) for p in f['line']], [(at(a), at(b)) for a, b in f['banks']], [at(p) for p in f['tall']], RING[zs[0]], k in ('se', 'lw'), pair=2.4 if k=='lw' else None)
for n, st in STAIR.items():
    if n != 'belt': climb(st, n, st.lower, st.upper, HIGH[st.lower], HIGH[st.upper])
def reserve(a, b):
    """Nothing else gets hung on this piece of wall."""
    for w in list(FLAT_WALLS):
        s = on_line(w[0], w[1], a, b, .15)
        if not s: continue
        FLAT_WALLS.remove(w); ln = math.dist(w[0], w[1]); go = lambda k: (w[0][0] + (w[1][0] - w[0][0]) * k / ln, w[0][1] + (w[1][1] - w[0][1]) * k / ln); FLAT_WALLS.extend((go(k), go(l), w[2] + (w[3] - w[2]) * k / ln, w[2] + (w[3] - w[2]) * l / ln, w[4]) for k, l in ((0., s[0]), (s[1], ln)) if l - k > .5)
for a, b in THIN: reserve(*((a, b) if any(on_line(w[0], w[1], a, b, .15) for w in FLAT_WALLS) else (b, a)))
for n in ('s3', 's4'):   # the doorways in the south wall have red steel round them, and a piece of the first station beside them
    for a, b in pairs(RING['hall']):
        s = on_line(a, b, *STAIR[n].mouth(True), .7)
        if not s: continue
        q, ln = toward(mezz, a, b, HIGH['hall']); top = LID['hall'](*q.put(0, sum(s) / 2)[:2]) - q.put(0, sum(s) / 2)[2]
        for k in (s[0] - .14, s[1]): q.box(-.05, .09, k, k + .14, 0, top, 'red_steel', .6, 'h-h+', 20)
        q.box(-.05, .09, s[0] - .14, s[1] + .14, top - .15, top, 'red_steel', .6, 'h+', 20); k = s[1] + .42 if ln - s[1] > 1.8 else s[0] - 1.42; e, f = (q.put(0, v)[:2] for v in (k, k + 1.))
        old_wall(Place(mezz, 0, 0, 0, 0), e, f, HIGH['hall'](*mid(e, f)) + .25, 1.95); reserve(e, f); print('red frame', n, 'opening %.2f m, panel at %.1f of %.1f' % (s[1] - s[0], k, ln), flush=True)

# ---- the streets
STREET_KIND = {'pavilion': 'park', 'rail': 'sidewalk', 'building': 'building'}
def globe(q, x, d, h, r):
    """The lamp at the top of the stairs: green over white."""
    ring = lambda t: [(x + r * math.cos(t) * math.cos(a), d + r * math.cos(t) * math.sin(a), h + r * math.sin(t)) for a in np.arange(12) * math.pi / 6]
    for lo, hi, m in ((-1.35, -.8, 'lamp'), (-.8, -.35, 'lamp'), (-.35, .06, 'lamp'), (.06, .5, 'grass'), (.5, 1.0, 'grass'), (1.0, 1.45, 'grass')):
        A, B = ring(lo), ring(hi)
        for i in range(12): k = (i + 1) % 12; q.room.face(*(q.put(*v) for v in (A[i], A[k], B[k], B[i])), m, ((0, .1), (.1, .1), (.1, 0), (0, 0)), 8)
def doorway(q, x0, x1, b, roof_):
    """An entrance that belongs to a building: stone round it, tile inside, a lamp, and a wall over the way down."""
    X0, X1, T = x0 - .06, x1 + .06, 2.98
    for lo, hi, x, way in ((X0 - .42, X0, X0, 1), (X1, X1 + .42, X1, -1)): q.box(lo, hi, -5, b + .06, 0, T + .55, 'slate', 1.2, 'h-', 14); s, e = (0., b) if way > 0 else (b, 0.); q.quad((x + way * .006, s, 0), (0, e - s, 0), (0, 0, T), 'wall_plain', ((0, 1), (b / 3, 0), (0, -T / 3)), 30)
    q.box(X0 - .42, X1 + .42, -5, b + .10, T, T + .55, 'slate', 1.2, '', 14); q.box(X0 - .50, X1 + .50, b - .30, b + .22, T + .55, T + .63, 'steel', 1, 'h-', 12); q.quad((X1, .01, max(0., roof_)), (X0 - X1, 0, 0), (0, 0, T - max(0., roof_)), 'wall_plain', ((0, 1), ((X1 - X0) / 3, 0), (0, -(T - max(0., roof_)) / 3)), 30); lamp(q, 0, b * .55, T - .16, T, True, 1.24)
def street_rails(q, x0, x1, a, b, which=0, plain=False):
    """The green iron round the hole in the sidewalk: a curb, panels of bars between heavy posts, a board that says Subway on each side,
    a globe on each corner of the mouth, and the name of the station where you face it going down, with a lit picture over it.  plain ones are only the railing."""
    words = lambda P, U, W, u0, v0, u1, v1, m='entrance': q.quad(P, U, W, m, ((u0, v1), (u1 - u0, 0), (0, v0 - v1)), 40); X0, X1, A = x0 - .14, x1 + .14, a - .14
    for s, e in (((X0, b), (X0, A)), ((X0, A), (X1, A)), ((X1, A), (X1, b))):
        r, ln = toward(q, q.put(*s), q.put(*e), lambda x, d: q.o[2]); n = max(1, round(ln / 1.07)); w = ln / n; r.box(-.12, .12, -.05, ln + .05, 0, .13, 'stair', 1, 'h-', 12)
        for z, t, up in ((.18, .025, .05), (.86, .020, .035), (1.05, .055, .06)): r.box(-t, t, 0, ln, z, z + up, 'grass', 1, 'd+d-', 14)
        for i in range(n):
            for k in range(1, 8): r.box(-.010, .010, i * w + w * k / 8 - .012, i * w + w * k / 8 + .012, .23, .86, 'grass', 1, 'h+h-', 8)
            for k in range(6): c = i * w + w * (k + .5) / 6; [r.rod((0, c + u * .055, .90), (0, c + u * .012, 1.045), .010, 'grass', 4, 8) for u in (-1, 1)]   # and a row of points under the top rail
        for i in range(n + 1): r.box(-.062, .062, i * w - .062, i * w + .062, .13, 1.17, 'grass', 1, 'h-', 14); r.box(-.080, .080, i * w - .080, i * w + .080, 1.17, 1.21, 'grass', 1, 'h-', 12)
    if plain: return
    ln = min(1.6, b - A - .3); m = (A + b) / 2; hh = ln * .2598
    for x, s in ((X0 - .075, -1), (X1 + .075, 1)): q.box(min(x, x - s * .03), max(x, x - s * .03), m - ln / 2, m + ln / 2, .50, .50 + hh, 'dark', 1, 'x-' if s < 0 else 'x+', 14); words((x, m - s * ln / 2, .50), (0, s * ln, 0), (0, 0, hh), 0, 922 / 1536, 1, 1188 / 1536)
    w = min(1.7, X1 - X0 - .10); hh = w * .5586; d = A + .075; q.box(-w / 2 - .03, w / 2 + .03, A - .02, d - .004, .14, .20 + hh, 'dark', 1, 'h-', 14); words((w / 2, d, .17), (-w, 0, 0), (0, 0, hh), 0, 330 / 1536, 1, 902 / 1536)
    top = max(1.40, .32 + hh); tall = w * .44; k = which % 8; q.box(-w / 2 - .05, w / 2 + .05, A - .06, d, top - .05, top + tall + .05, 'dark', 1, 'd+', 14); words((w / 2 + .05, d, top - .05), (-w - .1, 0, 0), (0, 0, tall + .1), .02, .02, .98, .10, 'dark'); words((w / 2, d + .006, top), (-w, 0, 0), (0, 0, tall), k % 4 / 4 + .004, k // 4 / 2 + .006, k % 4 / 4 + .246, k // 4 / 2 + .30, 'ads')
    for x in (-w / 2 + .12, w / 2 - .12): q.box(x - .035, x + .035, A - .035, A + .035, 1.1, top, 'grass', 1, 'h+h-', 10)
    for x in (X0, X1): q.tube((x, b, 1.21), 'h', .040, 1.22, 'grass', 10, 12); q.tube((x, b, 2.41), 'h', .080, .06, 'grass', 10, 10); globe(q, x, b, 2.64, .19)
def street(st, me, out, kind, to, roof_):
    """The last flight, open to the sky, and the corner it comes up on.  Up there people go off both ways, under the sheds round
    somebody's building work, and out of the game."""
    p = st.stand(mezz); x0, x1, ln, up, k = st.x0, st.x1, st.ln, st.up, st.k; head = 2.4; mouth = max(0., (up - head) / k); far = 20.; wide = 20.; PLAN.zone(out); top = lambda x, d: min(to, st.step(x, d) + head)
    treads(p, x0, x1, 0, st.n, up / st.n, run=ln / st.n); handrails(p, st); p.quad((x0, -.3, -.006), (x1 - x0, 0, 0), (0, .3, 0), 'floor_tile', ((0, 0), (.6, 0), (0, .1)), 24)
    for x, way in ((x0, 1), (x1, -1)):
        a, b = (p.put(x, d)[:2] for d in (-.3, ln)[::way]); upright(mezz, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: top(x, d) if p.back(x, d)[1] < mouth + .01 else to + .02, W, 30, st.step, (.3, .3 + mouth, ln - mouth, ln))
    if mouth > .05:
        p.quad((x0, mouth, up), (x1 - x0, 0, 0), (0, -mouth, head - up), 'ceiling_us', ((0, 0), ((x1 - x0) / 3, 0), (0, mouth / 3)), 28)
        if roof_ - st.h0 > head + .02: p.quad((x0, 0, head), (x1 - x0, 0, 0), (0, 0, roof_ - st.h0 - head), W, ((0, 1 - head / TILE), ((x1 - x0) / BAY, 0), (0, -(roof_ - st.h0 - head) / TILE)), 28)   # the brow between the roof's low edge and the hall ceiling
        lamp(p, 0, mouth * .45, k * mouth * .45 + head - .13, k * mouth * .45 + head, True, min(1.24, x1 - x0 - .3)); p.box(x0, x1, mouth - .12, mouth, up - .36, up + .02, 'iron', 1, 'x+x-', 20)
    else: upright(mezz, p.put(x1, 0)[:2], p.put(x0, 0)[:2], roof_, to, W, 20)
    if kind != 'building':   # black paint round the top of it
        for x, s, e in ((x0 + .006, mouth, ln), (x1 - .006, ln, mouth)): p.quad((x, s, up - .95), (0, e - s, 0), (0, 0, .95), 'dark', ((0, 0), (abs(e - s) / 2, 0), (0, .4)), 24)
    q = Place(STREETS.setdefault(out, Room(.4)), *st.f, to, math.atan2(-st.u[0], st.u[1])); curb = ln + (9. if kind == 'park' else 3.6)      # its own piece, so shop signs don't show through the open cut
    plate(q, -wide, wide, -5, curb, 0, 'sidewalk', holes=[(x0, x1, mouth, ln)], den=9); plate(q, -wide, wide, curb, far, -.16, 'road', den=5); q.quad((-wide, curb, -.16), (2 * wide, 0, 0), (0, 0, .16), 'sidewalk', ((0, 0), (10, 0), (0, .04)), 6)
    if kind == 'park':
        for a, b in ((-wide, -5.6), (5.6, wide)): plate(q, a, b, -5, curb, .025, 'lawn', den=7)
        for x in (-13, -8.4, 8.8, 14): [prop(q, 'tree', x + (d % 3), d, out, int(x * 37 + d * 11) % 360) for d in (ln - 2, ln + 3.5, ln + 7.5)]
        for x, t in ((-6, 90), (6, 270), (-9, 0), (9, 180)): prop(q, 'bench_park', x, ln + 2.2, out, t)
        prop(q, 'canopy', 0, ln, out); street_rails(q, x0, x1, mouth, ln, plain=True)
    elif kind == 'building': doorway(q, x0, x1, ln, roof_ - to); prop(q, 'building_front', -12, ln - 1, out, 180); prop(q, 'building_front', 12, ln - 1, out, 180); prop(q, 'planter', -4.5, ln + 2.8, out); prop(q, 'planter', 3.2, ln + 2.8, out)
    else: street_rails(q, x0, x1, mouth, ln, sum(out.encode()))
    off = (sum(out.encode()) % 40) / 100; band = 3 if kind == 'park' else 2 if kind == 'building' else sum(out.encode()) % 2
    plate(q, 10.5, wide, -5, curb, -.15, 'road', den=5)   # the corner itself: a cross street, crosswalks both ways, parked cars and a light
    for x in np.arange(11.2, 19, 1.1): plate(q, x, x + .55, curb - 3.2, curb - .4, -.13, 'cream', den=6)
    for d in np.arange(curb + .6, far - 1, 1.1): plate(q, 7.2, 10.2, d, d + .55, -.13, 'cream', den=6)
    for x, n in ((-14, 'car_dark2'), (-8.5, 'car_taxi'), (-3, 'car_suv'), (3.5, 'car_dark2')): prop(q, n, x + off * 4, curb + 7.5, out, 90)
    prop(q, 'traffic_light', 10.2, curb - .4, out, 180); prop(q, 'traffic_light', -10, curb - .4, out, 0)
    for D, s in ((far, 1), (-5., -1)): q.quad((-wide * s, D, -.16), (2 * wide * s, 0, 0), (0, 0, 18), 'street_front', ((off if s > 0 else .37 + off, (band + 1) / 4), (1, 0), (0, -.25)), 2)
    for s in (-1, 1): a, b = (far, -5.) if s > 0 else (-5., far); q.quad((wide * s, a, -.16), (0, b - a, 0), (0, 0, 18), 'street_front', ((.2 if s > 0 else .6, (band + 1) / 4), ((far + 5) / 48, 0), (0, -.25)), 2)
    q.quad((-wide, far, 17.8), (2 * wide, 0, 0), (0, -5 - far, 0), 'sky', ((0, 1), (1, 0), (0, -1)), 2)
    for s in (-1, 1):   # a plywood tunnel round the building work
        a, b = sorted((s * 11., s * 17.)); d0, d1 = ln - .6, ln + 3.2; q.box(a, b, d0, d1, 2.55, 2.70, 'grass', 1.2, '', 10); q.box(a, b, d1 - .06, d1, 0, 3.7, 'grass', 1.2, 'h-', 10); q.box(a, b, d0, d0 + .06, 0, 3.7, 'grass', 1.2, 'h-', 10); q.box(*sorted((s * 11., s * 11.08)), d0, d1, 2.55, 3.7, 'grass', 1.2, 'h-', 10); q.quad((s * 17, d0 if s < 0 else d1, 0), (0, (d1 - d0) * (1 if s < 0 else -1), 0), (0, 0, 2.6), 'dark', ((0, 0), (1, 0), (0, 1)), 8)
        for d in (d0 + .12, d1 - .12): q.tube((s * 11.1, d, 0), 'h', .03, 2.55, 'steel', 6, 10)
        PLAN.spot(f'away {out} @', out, *q.put(s * 15.5, ln + 1.3)[:2])
    for x, t in ((-6.5, 0), (6.5, 180), (-13, 0), (13, 180)): prop(q, 'street_lamp', x, ln + 2.6, out, t)
    prop(q, 'kiosk_street', 7, ln+1.5, out); prop(q, 'bike', 8.5, ln+1.2, out, 90); prop(q, 'bike', -8.8, ln+.8, out, 90); prop(q, 'hydrant', -4.4, ln + 2.7, out); prop(q, 'bike_rack', 8.5, ln + 1.2, out, 90); prop(q, 'bin', -7.5, ln + 1.0, out); prop(q, 'bike_rack', -8.8, ln + .8, out, 90)
    walk(q, -16.5, 16.5, ln, ln + 3.0, out)
BUSY = dict(street_pw=13, street_pk=14, street_16w=6, street_16=8, street_lw=6, street_sw=6, street_4w=4, street_4e=5, street_se=6, street_see=5, street_zk=14, street_15=6)   # more on the wide ones
for name, (e, me, steps) in EXITS.items():
    out = 'up_' + name[7:]; lid0 = LID[e['frm']](*steps[0].f); NEXT += [(me, e['frm']), (me, out)]
    for i, st in enumerate(steps):
        last = i == len(steps) - 1; high1 = (lambda x, d, h=st.h1: h)
        if last: street(st, me, out, STREET_KIND[e['kind']], e['to'], lid0); PLAN.after.append((f'goal {name} {BUSY[name]} spot @ {e["at"].replace(" ", "_")} {out}', me, *map(float, st.p.put(0, st.ln - 1.4)[:2]))); climb(st, me, me, out, None, high1); break
        climb(st, me, me, me, None, None); lid1 = st.h1 + min(2.45, max(2.15, e['to'] - .02 - st.h1)); flight(mezz, st, lid0, lid1, W); up = steps[i + 1]; ring = clockwise(hull([*st.mouth(True), *up.mouth(False)])); h = st.h1
        if len(ring) > 2 and max(p[0] for p in ring) - min(p[0] for p in ring) > .1:
            slab(mezz, [ring], lambda i: i[0], lambda x, d, h=h: h, 'floor_tile', UPTOWN * 0); slab(mezz, [ring, *SHAFTS], lambda i: i[0] and not any(i[1:]), lambda x, d, l=lid1: l, 'ceiling_us', 0., True); PLAN.floor(me, ring, high1); m = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)); lamp(Place(mezz, *m, h, math.atan2(-st.u[0], st.u[1])), 0, 0, lid1 - h - .13, lid1 - h, True, min(1.24, st.x1 * 2 - .3))
            for a, b in pairs(ring): any(on_line(a, b, *m, .1) for m in (st.mouth(True), up.mouth(False))) or upright(mezz, a, b, h, lid1, W)
        lid0 = lid1

# ---- trains.  letter, color, ring, ink, where it goes, which way, its row on the sheet of train signs, seats
Y, G, SL = 'F6BC26', '009952', '7C858C'; w, k = '#FFFFFF', '#000000'; T = lambda l, c, ring, ink, to, way, row, seats: (l, '#' + c, ring, ink, to.replace(' ', '_'), way.replace(' ', '_'), row, seats)
SERV = {
    'l/west': [T('L', SL, 'circle', w, '8 Av', 'West Side', 0, 'r160')], 'l/east': [T('L', SL, 'circle', w, 'Canarsie-Rockaway Pkwy', 'Brooklyn', 1, 'r160')],
    'bway_down/local': [T('R', Y, 'circle', k, 'Bay Ridge-95 St', 'Downtown', 2, 'r160')], 'bway_down/w': [T('W', Y, 'circle', k, 'Whitehall St', 'Downtown', 3, 'r68')], 'bway_down/express': [T('N', Y, 'circle', k, 'Coney Island', 'Downtown', 4, 'r68'), T('Q', Y, 'circle', k, 'Coney Island', 'Downtown', 5, 'r46')],
    'bway_up/local': [T('R', Y, 'circle', k, 'Forest Hills-71 Av', 'Uptown', 6, 'r160')], 'bway_up/w': [T('W', Y, 'circle', k, 'Astoria-Ditmars Blvd', 'Uptown', 7, 'r68')], 'bway_up/express': [T('N', Y, 'circle', k, 'Astoria-Ditmars Blvd', 'Uptown', 8, 'r68'), T('Q', Y, 'circle', k, '96 St', 'Uptown', 9, 'r46')],
    'lex_down/local': [T('6', G, 'circle', w, 'Brooklyn Bridge', 'Downtown', 10, 'r142')], 'lex_down/express': [T('4', G, 'circle', w, 'Crown Hts-Utica Av', 'Downtown', 11, 'r142'), T('5', G, 'circle', w, 'Flatbush Av', 'Downtown', 12, 'r142')],
    'lex_up/local': [T('6', G, 'circle', w, 'Parkchester', 'Uptown', 13, 'r142'), T('6', G, 'diamond', w, 'Pelham Bay Park', 'Uptown', 14, 'r142')], 'lex_up/express': [T('4', G, 'circle', w, 'Woodlawn', 'Uptown', 15, 'r142'), T('5', G, 'circle', w, 'Eastchester-Dyre Av', 'Uptown', 16, 'r142')]}
SHARE = {'bway_down/w': 'bway_down/local', 'bway_up/w': 'bway_up/local'}   # the W stops on the R's track, in older cars
def run(p, edge, name, side, L, drives, zone, stop, busy, off=0.):
    kind = SERV[name][0][-1]; n = 10 if kind == 'r160' and stop.startswith('bway') else 8 if kind in ('r160', 'r68') else CARS[kind][3]; both = name in SHARE or name in SHARE.values(); r = train(p, name, edge, side, L, kind, drives, zone, ('14_St-Union_Sq', stop), SERV[name], n, both, off); name in SHARE or lit_train(cars, r, kind, n); NEXT.append((stop, zone))
    if both: PLAN.tuck[zone] = PLAN.sheet[stop]
    if name in SHARE: PLAN.after.append((f'share {name} {SHARE[name]}', stop, 0., 0.))
    PLAN.after.append((f'goal {name.replace("/", "_")} {busy} train {name}', stop, 0., 0.))
run(P, -XL, 'l/west', 1, LEN, -1, 'train_l1', 'l', 14); run(P, XL, 'l/east', -1, LEN, 1, 'train_l2', 'l', 20)
for n, side, dr, b in (('bway_down', -1, -1, (5, 12)), ('bway_up', 1, 1, (5, 12)), ('lex_down', -1, -1, (9, 16)), ('lex_up', 1, 1, (12, 15))):
    p, wide, L, off = (DECK[n], WB, (SPAN[n][2] - SPAN[n][1]) * S.UNIT, 0.) if n in DECK else (PX[n], WX[n], LX[n], .06)
    for t, s, bz in (('local', side, b[0]), *([('w', side, 4)] if n in DECK else []), ('express', -side, b[1])): run(p, s * wide / 2, f'{n}/{t}', -s, L, dr, f'train_{n.replace("bway_", "")}_{t}', n, bz, off)

# ---- benches, trash cans, clocks, signs and the rest
place, ROOMS = S.place, S.ROOMS; ROOM_PIECE = {**PIECE, 'l': low, **{n: bway for n in SPAN}, **{n: lex for n in PX}}   # for the two files that dress it: which Room each room is drawn in
for f in ('things', 'signs'): os.path.exists(f'{HERE}/union_sq_{f}.py') and '--bare' not in A and exec(open(f'{HERE}/union_sq_{f}.py').read(), dict(globals()))

# ---- write it all down
zones = PLAN.names; link = {z: {z} for z in zones}
for a, b in NEXT: link[a].add(b); link[b].add(a)
OPEN_CUT = ['lex_down', 'lex_up', 'gallery_d', 'gallery_u', 'bridge_n', 'cut', 'main', *(z for z in zones if z.startswith('train_lex') or z[0] in 'xyz' and z[1:].isdigit())]
OPEN_BWAY = [*SPAN, *(z for z in zones if z.startswith(('train_down', 'train_up')))]   # Broadway's two platforms look across the tracks at each other
for z in zones: PLAN.sees.append([z, *sorted(set().union(*(link[y] for y in link[z]), *(o for o in (OPEN_CUT, OPEN_BWAY) if z in o)) - {z})])
own = {z: ('us_bway' if z in SPAN or z[0] in 'nms' and z[1:].isdigit() or z.startswith(('train_down', 'train_up')) else 'us_lex' if z in PX or z[0] in 'xy' and z[1:].isdigit() or z.startswith('train_lex') else z if z.startswith('up_') else 'us_l' if PIECE.get(z) is low or PLAN.sheet[z] in 'LK' or z in ('b1a', 'b1b', 'b2a', 'b2b', 'w3', 'belt') else 'us_mezz') for z in zones}
ROOMS_ = {'us_l': low, 'us_bway': bway, 'us_lex': lex, 'us_mezz': mezz, **STREETS}; PIECES = {n: (r, [z for z in zones if own[z] == n]) for n, r in ROOMS_.items()}
if len(BOARDS) > 256: raise SystemExit(f'{len(BOARDS)} boards, and there is room for 256 on the sheet')
os.makedirs(OUT, exist_ok=True); PLAN.pack()
def lie(n, f, angle): h = f(0., 0.); return f'lie {n} {-math.degrees(angle):.3f} {f(1., 0.) - h:.5f} {f(0., 1.) - h:.5f}', h
across = lambda q, a: q[0] * math.cos(a) + q[1] * math.sin(a)
(lb, hb), (lx, hx), (lm, hm) = lie('us_bway', bwayh, UPTOWN), lie('us_lex', lambda x, d: S.lex_at(150) + (S.lex_at(151) - S.lex_at(150)) * ((x - SX.at(150)[0]) * SX.smooth_way(150)[0] + (d - SX.at(150)[1]) * SX.smooth_way(150)[1]), ALONG_LEX), lie('us_mezz', over_b, UPTOWN)
gap = 50.4 * S.UNIT; c = across(DECK['bway_down'].o, UPTOWN); cx = across(SX.at(110), ALONG_LEX) + (E['lex_up'][0](110) + E['lex_up'][1](110)) / 2
SHINE = [f'shine us_l 0 {TL - .3} {BAY} 1000 0 0 1.0 .07 0 {1000 - XL + .45} 2 .07 0 {XL - .45} 2 .07', f'shine us_bway {hb:.3f} 2.9 {gap:.3f} {BAY} ' + ' '.join(f'{(c + o) % gap:.3f} {BAY / 2} .07 {l}' for o, l in ((0, .62), (-WB / 2 + .45, 2), (WB / 2 - .45, 2))), lb,
         f'shine us_lex {hx:.3f} 2.7 13.2 {BAY} ' + ' '.join(f'{(cx + o) % 13.2:.3f} {BAY / 2} .07 {l}' for o, l in ((0, .62), (-2.55, 2), (2.55, 2))), lx, f'shine us_mezz {hm:.3f} 2.7 3.6 3.6 1.8 1.8 1.2 .07', lm]
PLAN.write(OUT + '/union_sq.plan', SHINE + [f'piece {n} {" ".join(z)}' for n, (_, z) in PIECES.items()] + [f'car {n} {c[0]} {c[1]} ' + ' '.join(map(str, c[2])) for n, c in CARS.items()] + [f'chair {n} {x:.3f} {d:.3f} {a} {b}' for n in CARS for x, d, a, b in chairs(n)] + [f'place {z} {n.replace(" ", "_")}' for n, zs in S.PLACES.items() for z in zs]); json.dump(BOARDS, open(OUT + '/boards.json', 'w')); print(len(BOARDS), 'boards', len(zones), 'zones', {n: len(r.q) for n, (r, _) in PIECES.items()}, flush=True)
if '--look' in A: exec(open(HERE + '/union_sq_look.py').read()); look_about()
if SPP: exec(open(HERE + '/union_sq_light.py').read())
