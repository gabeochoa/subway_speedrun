# Looks for black holes in Times Sq the way the game draws it: front faces only, and only the pieces each zone
# can see. Blender's own renders draw both sides of every sheet, which is how the first version's stair roofs
# and shaft walls looked solid here and were holes in the game.
#   blender -b --python tools/times_sq_check.py -- TEXTURE_DIR OUT_DIR
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['blender', '-b', '--python', 'x', '--', A[0], A[1], '0']; __file__ = HERE + '/times_sq.py'
exec(open(__file__).read())
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def tree(pieces):
    pts, faces = [], []
    for n in pieces:
        for P, U, W, m, *_ in ROOMS[n].q:
            k = len(pts); pts += [tuple(P), tuple(P + U), tuple(P + W)] if m.endswith('*') else [tuple(P), tuple(P + U), tuple(P + U + W), tuple(P + W)]; faces.append(tuple(range(k, len(pts))))
    return BVHTree.FromPolygons(pts, faces)
def hit(T, a, d):
    a, way, left = Vector(a), Vector(d).normalized(), 300.
    for _ in range(40):
        q, n, _, far = T.ray_cast(a, way, left)
        if q is None: return False
        if n.dot(way) < 0: return True
        a = q + way * .004; left -= far + .004
        if left <= 0: return False
    return False

# Every street has to bring its own light into the bake: screens under their own name, all five shops, and a real lamp beside
# the top of the stairs. Props are only plan lines, so a lamp that goes back to being one lights nothing.
dark = []
for n in EXIT:
    lamps = [math.hypot(x, d - STAIR[n].ln) for e, x, d in globals().get('STREET_LAMPS', []) if e == n]
    screens = sum(q[3] == 'ts_screen' for q in ROOMS[PIECE_OF[STAIR[n].upper]].q)
    shops = [k for e, k in globals().get('SHOPFRONTS', []) if e == n]
    print(f"{n:16} lamps {len(lamps)}, nearest {min(lamps, default=99):.1f} m from the stair top, {screens} screens, shops {shops}")
    vistas = [(k, m) for e, k, m in globals().get('VISTAS', []) if e == n]
    print(f"{n:16} vistas {vistas}")
    if len(vistas) < 4 or min(m for _, m in vistas) < 40 or not any(q[3] == 'ts_haze' for q in ROOMS[PIECE_OF[STAIR[n].upper]].q): dark.append(n + ' vistas')
    if len(lamps) < 3 or min(lamps, default=99) > 3.2 or screens < 10 or set(shops) != set(range(5)) or any(a == b for a, b in zip(shops, shops[1:])): dark.append(n)
if dark: raise SystemExit(f"a street has no light of its own: {dark}")

# The landings the two uptown 1 2 3 flights come up into in the 41 St hall, where the map's slit used to pinch
# the open pit to a metre. An enclosed flight has no landing beside its tiled bulkhead to measure, and the
# finger it lands in is only as wide as the stair for a step or two, so this measures the hall floor either
# side of the flight 1.6 m past its top, where somebody coming up has to be able to turn into the hall.
widths = []
for name in ('irt_up_upper0', 'irt_up_upper3'):
    st = STAIR[name]
    for start, way in ((st.x0 - .5, -1), (st.x1 + .5, 1)):
        w = 0
        while w < 20:
            q = st.p.put(start + way * w * .25, st.ln + 1.6)
            if (math.floor(q[0] / .25), math.floor(q[1] / .25)) not in PLAN.on[PLAN.sheet['upper_41']]: break
            w += 1
        widths.append(w * .25)
print('irt_up landing widths', widths)
if min(widths) < 2.5: raise SystemExit(f"the 41 St stair landing is pinched again: {widths}")

# The strip between a platform stair and a closed train door. Door sills take the cells at the platform
# edge, so what is counted here is platform floor alone, and a walker caught at the edge north of a sill
# needs the full strip to get round it. Seed 70 stood for 32 seconds beside the downtown 40 St stair.
def strip(name, zone):
    st, worst = STAIR[name], []
    for along in np.arange(1., st.ln - .4, .5):
        runs, start = [], None
        cells = []
        for x in np.arange(-3.5, 3.51, .125):
            q = st.p.put(float(x), float(along))[:2]; v = PLAN.on[PLAN.sheet[zone]].get((math.floor(q[0] / .25), math.floor(q[1] / .25)))
            cells.append(bool(v and v[0] == zone))
        for i, c in enumerate(cells + [False]):
            if c and start is None: start = i
            if not c and start is not None: runs.append((-3.5 + start * .125, (i - start) * .125)); start = None
        worst.append([max([w for a, w in runs if (a > 0) == (side > 0)] + [0]) for side in (1, -1)])
    return [round(min(w[i] for w in worst), 2) for i in (0, 1)]
strips = {n: strip(n, STAIR[n].lower) for n in ('bmt_down_40', 'bmt_down_40n', 'bmt_up_40', 'bmt_up_40n', 'irt_up_lower')}
print('platform stair strips', strips)
if min(strips['bmt_down_40']) < 1.5 or min(min(strips[n]) for n in ('bmt_down_40n', 'bmt_up_40n')) < 1.25 or min(strips['irt_up_lower']) < 1.35: raise SystemExit(f"a platform stair strip is pinched again: {strips}")

# An enclosed flight's flat soffit is the underside of the hall slab. In the same plane as the hall
# floor it shadowed that floor in the bake, a black rectangle over every such flight and no light at
# all measured in the 41 St hall. No old ceiling in a platform room may sit at a hall floor height.
flat = [(n, round(float(P[2]), 2), m) for n in ('ts_irt', 'ts_bmt') for P, U, W, m, *_ in ROOMS[n].q
    if m.rstrip('*') == 'ts_ceiling_old' and abs(np.cross(U, W)[2]) > .1 and abs(U[2]) < .001 and abs(W[2]) < .001
    and min(abs(float(P[2]) - h) for h in (7., 9.6, 11.)) < .03]
print('soffits in a hall floor', flat)
if flat: raise SystemExit(f"a stair soffit is in the hall floor again: {flat}")

# The shuttle is two rows of columns, and they must not take the platform away from the people on it.
# The middle stays wide enough for two streams and the leaning rails, the strip between a column and
# the yellow edge stays a boarding strip, and every sampled spot in both is still shuttle floor after
# the blocks go in. Track 4 is the north row and Track 1 the south, and no wooden bench or seat for
# one is back on the island.
p, ln, w = FRAME['shuttle']; rows = {q: [d for s, d in SHUTTLE_COLUMNS if s == q] for q in (-1, 1)}
print('shuttle columns', {q: len(v) for q, v in rows.items()}, 'row', SHUTTLE_ROW, 'plates', SHUTTLE_PLATES)
if min(map(len, rows.values())) < 19 or w / 2 - SHUTTLE_ROW - .20 < 1.15 or 2 * (SHUTTLE_ROW - .20) < 5.0: raise SystemExit(f"the shuttle columns are not two clear rows again: {rows}")
if any(abs(b - a - 4.57) > .02 for v in rows.values() for a, b in zip(v, v[1:]) if b - a < 6): raise SystemExit('the shuttle columns are off their bays')
if {s for s, _ in SHUTTLE_PLATES} != {-1, 1} or len(SHUTTLE_PLATES) < 8: raise SystemExit(f"a shuttle track has lost its plates: {SHUTTLE_PLATES}")
if any(z == 'shuttle' and (t.startswith('prop bench ') or t.startswith('stool shuttle')) for t, z, *_ in PLAN.after): raise SystemExit('a wooden bench is back on the shuttle')
shut = []
for d in np.arange(14., 93., 2.):
    for x in (-3.62, -1.70, 1.70, 3.62):
        q = p.put(x, float(d)); v = PLAN.on[PLAN.sheet['shuttle']].get((math.floor(q[0] / .25), math.floor(q[1] / .25)))
        if not v or v[0] != 'shuttle': shut.append((x, round(float(d), 1), v and v[0]))
print('shuttle clear spots shut', shut)
if shut: raise SystemExit(f"the shuttle columns or rails shut the platform: {shut[:12]}")

# Fare control has to work in the plan, not only look like gates. Shut every gate lane with a disc
# over its middle and the station falls into the paid side and the street mouths: every platform
# stair, escalator and shuttle mouth on a level is still one piece, so a transfer never meets a
# gate, and no street flight is in that piece. Open the lanes and every flight reaches it again.
# Each gate is also checked the way round it was hung, street side out and paid side in, because
# that vector is what makes entering need a tap and leaving free in the game.
def fare_components(sheet, shut=()):
    on, seen = PLAN.on[sheet], {}
    for c in on:
        if c in shut or c in seen: continue
        seen[c] = c; stack = [c]
        while stack:
            i, j = stack.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q in on and q not in shut and q not in seen: seen[q] = c; stack.append(q)
    return seen
def fare_cell(sheet, q):
    c = (math.floor(q[0] / .25), math.floor(q[1] / .25))
    if c in PLAN.on[sheet]: return c
    c = min(PLAN.on[sheet], key=lambda k: ((k[0] + .5) * .25 - q[0]) ** 2 + ((k[1] + .5) * .25 - q[1]) ** 2)
    return c if math.dist(((c[0] + .5) * .25, (c[1] + .5) * .25), q) < 1.0 else None
FARE_EXITS = {'north': ('ex_42_north',), '42_7w': ('ex_42_7w',), '41_7': ('ex_41_7',), '41_bway': ('ex_41_bway',),
    '42_bway': ('ex_42_bway',), 'irt_40': ('ex_40_7',), 'bmt_40': ('ex_40_bway_w', 'ex_40_bway_e')}
transfer = {'upper': [tuple(st.p.put(0, st.ln + 1.2)[:2]) for n, st in STAIR.items() if st.upper in UPPER_ROOMS and n not in EXIT] +
        [tuple(st.p.put(0, -1.2)[:2]) for n, st in STAIR.items() if n.startswith('shuttle_')],
    'irt_40': [tuple(STAIR[n].p.put(0, STAIR[n].ln + 1.2)[:2]) for n in ('irt_down_40', 'irt_up_40')],
    'bmt_40': [tuple(STAIR[n].p.put(0, STAIR[n].ln + 1.2)[:2]) for n in ('bmt_down_40', 'bmt_up_40', 'bmt_down_40n', 'bmt_up_40n')]}
paid, fare_bad = {}, []
for level, sheet, areas in (('upper', PLAN.sheet['hall42'], ('north', '42_7w', '41_7', '41_bway', '42_bway')),
        ('irt_40', PLAN.sheet['irt_40'], ('irt_40',)), ('bmt_40', PLAN.sheet['bmt_40'], ('bmt_40',))):
    gates = [(a, c, o) for a, c, o in FARE_GATES if PLAN.sheet[S.FARE[a]['rooms'][0]] == sheet]
    shut = {k for k in PLAN.on[sheet] if any(math.dist(((k[0] + .5) * .25, (k[1] + .5) * .25), c) < .55 for _, c, _ in gates)}
    closed, opened = fare_components(sheet, shut), fare_components(sheet)
    marks = [closed.get(fare_cell(sheet, q)) for q in transfer[level]]
    if len(set(marks)) != 1 or marks[0] is None: fare_bad.append((level, 'a transfer is gated', marks))
    paid[level] = marks[0]
    for area in areas:
        for n in FARE_EXITS[area]:
            foot = fare_cell(sheet, STAIR[n].f)
            if closed.get(foot) == paid[level]: fare_bad.append((n, 'the street walks in without a gate'))
            if opened.get(foot) != opened.get(fare_cell(sheet, transfer[level][0])): fare_bad.append((n, 'the gates do not let anybody in'))
        for a, c, o in gates:
            if a != area: continue
            if (math.floor(c[0] / .25), math.floor(c[1] / .25)) not in PLAN.on[sheet]: fare_bad.append((area, 'a gate lane has no floor', c))
            street = closed.get(fare_cell(sheet, (c[0] + o[0] * 1.35, c[1] + o[1] * 1.35)))
            inside_ = closed.get(fare_cell(sheet, (c[0] - o[0] * 1.35, c[1] - o[1] * 1.35)))
            if inside_ != paid[level] or street == paid[level] or street is None:
                fare_bad.append((area, 'a gate is the wrong way round or into a wall', tuple(round(v, 1) for v in c)))
    print('fare', level, len([g for g in gates if g[0] in areas]), 'gates,', len(transfer[level]), 'transfer mouths in one paid piece')
if set(FARE_EXITS) != {a for a in S.FARE if any(g[0] == a for g in FARE_GATES)} or fare_bad:
    raise SystemExit(f"fare control does not work in the plan: {fare_bad}")

# The ornamental fence is bars first: every stretch keeps its eleven-centimetre pitch and a
# chest-high ornament in every panel, and every old emergency gate is the mesh door with signs.
print('fare fences', [(round(ln, 2), round(pitch, 3), panels, ornaments) for ln, pitch, panels, ornaments in FARE_FENCES])
if len(FARE_FENCES) != 4 or any(not .10 <= pitch <= .12 or ornaments != panels for _, pitch, panels, ornaments in FARE_FENCES):
    raise SystemExit(f"the 40 St fence has lost its bars or ornaments: {FARE_FENCES}")
if sum(t.startswith('prop ts_emergency_gate ') for t, *_ in PLAN.after) != 5:
    raise SystemExit('an old emergency gate is not the mesh door')

# The lower mezzanine is rooms in the plan, not only in the pictures. The ramp throat, both
# cross passages, the corridor and the north side of the east well are one piece of floor;
# the utility rooms, the shut elevator and the escalator well are not floor at all. Both
# fixed stairs keep the long-flight width, leave the low ceiling at once and cut the hall
# floor only where headroom needs it, and their tops are already counted among the paid
# transfer mouths above, so neither one can land in a fare forecourt or a wall.
lower_cell = lambda s, t: (lambda q: (math.floor(q[0] / .25), math.floor(q[1] / .25)))(seven_xy(s, t))
lower_pieces = fare_components(PLAN.sheet['lower'])
lower_spots = {'ramp top': (74, 5), 'ramp throat': (90, 6.5), 'west stair foot': (83.5, 3.3), 'lower west': (96, 4),
    'downtown cross': (107.8, -10), 'uptown cross': (120.9, -10), 'corridor': (122, 5),
    'east stair foot': (130.5, 3.3), 'east well north': (138, -3.5)}
lower_marks = {n: lower_pieces.get(lower_cell(*q)) for n, q in lower_spots.items()}
lower_shut = {n: q for n, q in {'utility room': (100, -6), 'elevator': (117.5, -3.3), 'escalator well': (137, 0),
    'south of the corridor': (115, 9), 'north of the rooms': (115, -10)}.items() if lower_cell(*q) in PLAN.on[PLAN.sheet['lower']]}
fixed = {n: (round(STAIR[n].x1 - STAIR[n].x0, 2), OPENING[n][0], round(HOLE[n][0], 2), round(STAIR[n].ln, 2)) for n in FIXED}
print('lower rooms', LOWER_DRESS, 'fixed stairs', fixed, 'spots', list(lower_spots), 'shut', lower_shut)
if len(set(lower_marks.values())) != 1 or None in lower_marks.values() or lower_shut:
    raise SystemExit(f"the lower rooms do not join up, or a shut room is floor: {lower_marks} {lower_shut}")
if LOWER_DRESS.get('blocks') != 4 or LOWER_DRESS.get('columns', 0) < 12 or LOWER_DRESS.get('people', 0) < 12:
    raise SystemExit(f"the lower rooms have lost their utility rooms, columns or mosaic people: {LOWER_DRESS}")
if any(w < 2.7 or m > 1.0 or hole < 9.5 for w, m, hole, _ in fixed.values()):
    raise SystemExit(f"a fixed stair is narrow again, or cuts the hall floor the whole way: {fixed}")

# Nothing of the 1 2 3 tracks may hang in the lower rooms again, and their ceiling keeps
# its shape: cream beams west, flat east, one transverse lamp row clear of the boards.
under = [(m, round(float(c[2]), 2)) for P, U, W, m, *_ in ROOMS['ts_irt'].q
    for c in [P + U / 2 + W / 2] if inside(tuple(c[:2]), RING['lower']) and c[2] < S.LOWER + CLEAR['lower']]
boards_lower = [seven_st(at_[0], at_[1]) for _, at_, _, _, _, _, _, zone in READABLE if zone == 'lower']
cut_boards = [(args, tuple(round(float(v), 1) for v in q)) for args in LOWER_DRESS['fixtures'] for q in boards_lower
    if abs(args[0] - q[0]) < (.9 if args[3] else args[2] / 2) and abs(args[1] - q[1]) < (args[2] / 2 if args[3] else .9)]
print('lower ceiling', LOWER_DRESS['beams'], len(LOWER_DRESS['fixtures']), 'fixtures, track in the rooms', under[:6], 'boards cut', cut_boards)
if under or cut_boards or max(LOWER_DRESS['beams']) > 109 or len(LOWER_DRESS['fixtures']) != 18:
    raise SystemExit(f"the lower ceiling has the tracks or a lamp grid back in it: {under[:6]} {cut_boards} {LOWER_DRESS}")


# The rebuilt 42 St room has to stay the room in the walks: mosaic on the north and east
# walls, no invented shop, the mural over bays that are really open to Broadway, a shut
# glass elevator beside them, and the 40 St N Q R W stairs as open railed wells.
art = {m: sum(q[3] == m for q in ROOMS['ts_upper'].q) for m in ('ts_42_mosaic_east', 'ts_42_mosaic_ne', 'ts_42_mosaic_north', 'ts_mural')}
q42, ln42 = toward(ROOMS['ts_upper'], MURAL[0], MURAL[1], HIGH['hall42'])
bays = []
for a, b in zip(HALL42_DRESS['piers'], HALL42_DRESS['piers'][1:]):
    for o in (-0.8, 0.8):
        at_ = q42.put(o, (a + b) / 2)[:2]
        bays.append((math.floor(at_[0] / .25), math.floor(at_[1] / .25)) in PLAN.on[PLAN.sheet['hall42']])
elevator = (math.floor(38.4 / .25), math.floor(45.6 / .25)) in PLAN.on[PLAN.sheet['hall42']]
wells = {n: (n in ENCLOSED, round(HOLE[n][0], 2), round(OPENING[n][0], 2)) for n in ('bmt_down_40', 'bmt_up_40', 'bmt_down_40n', 'bmt_up_40n')}
mural = next((round(float(np.linalg.norm(q[1])), 2), round(float(np.linalg.norm(q[2])), 2)) for q in ROOMS['ts_upper'].q if q[3] == 'ts_mural')
print('42 hall', art, 'mural m', mural, 'shops', [q[0] for q in SHOPS if q[0] == 'hall42'], 'mural bays open', bays, 'elevator floor', elevator, '40 wells', wells)
if mural != (16.01, 1.8) or art != {'ts_42_mosaic_east': 1, 'ts_42_mosaic_ne': 2, 'ts_42_mosaic_north': 1, 'ts_mural': 1} or any(q[0] == 'hall42' for q in SHOPS) or not all(bays) or elevator or any(v[0] or v[1] != v[2] for v in wells.values()):
    raise SystemExit(f"the rebuilt room has lost its mosaic, gained a shop or walled the mural openings: {art} {bays} {wells}")

sees = {s[0]: [s[0]] + s[1:] for s in PLAN.sees}; cache = {}; total = miss = 0; bad = []
dirs = [(math.cos(p) * math.sin(i * math.pi / 8), math.cos(p) * math.cos(i * math.pi / 8), math.sin(p)) for p in (-.65, -.35, -.12, 0, .15, .38, .7) for i in range(16)]
for zone in PLAN.names:
    if zone.startswith('tr_'): continue
    cells = [(i, j, v[1]) for (i, j), v in PLAN.on[PLAN.sheet[zone]].items() if v[0] == zone and i % 12 == 0 and j % 12 == 0]
    if not cells: continue
    pieces = tuple(sorted({PIECE_OF[z] for z in sees[zone] if z in PIECE_OF})); T = cache.setdefault(pieces, tree(pieces))
    gone = sum(not hit(T, ((i + .5) * .25, (j + .5) * .25, h + 1.65), d) for i, j, h in cells for d in dirs)
    total += len(cells) * len(dirs); miss += gone
    if gone > max(12, .01 * len(cells) * len(dirs)): bad.append((zone, gone, len(cells) * len(dirs)))
    print(f"{zone:16} {gone:5} of {len(cells) * len(dirs):5} rays hit nothing")
# The Bryant Park passage has to meet the shuttle, however good it looks from inside either one.
cells = lambda z: np.array([[i * .25, j * .25] for (i, j), v in PLAN.on[PLAN.sheet[z]].items() if v[0] == z])
a, b = cells('shuttle'), cells('bryant'); gap = float(np.min(np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])))
print(f"black holes: {miss} of {total} rays ({100 * miss / total:.2f}%), shuttle to Bryant Park {gap:.2f} m")
print('escalators:', {n: (round(STAIR[n].h0, 2), round(STAIR[n].h1, 2), round(STAIR[n].up, 2), round(STAIR[n].ln, 2), STAIR[n].n) for n in ('seven_esc_w', 'seven_esc_e')})
if miss > .0025 * total or bad or gap > .26: raise SystemExit(f"black holes are back: {bad}")
