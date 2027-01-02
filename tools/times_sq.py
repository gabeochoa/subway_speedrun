# Times Sq-42 St. times_sq_map.py has the traced platforms and halls, textures_times_sq.py paints everything with a
# ts_ name, and this builds every platform, track, stair, exit, train and honest stair sign in that map. It borrows
# kit functions without changing Union Sq or the engine.
#   blender -b --python tools/times_sq.py -- TEXTURE_DIR OUT_DIR [0 for the plan alone, -1 for flat rooms, samples for light]
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from station_kit import *
import station_kit, times_sq_map as S
def treads(p, x0, x1, d0, n, rise, h0=0., run=.30):
    """Times Sq steps, in place of the kit's for this station only. Yellow is not every step: the walks show
    three bands, on the bottom step, the landing edge a third of the way up and the top step, each the whole riser and
    five centimetres over the top, worn through the middle where everybody walks. Every other step is plain
    worn gray concrete with a dull edge. A straight flight has no flat landing in it, so its band goes on
    that step, where the landing edge reads from the platform under the hanging board."""
    # One surface for each part of a step. Paint used to sit 4 mm over the riser and the
    # tread, and the dull edge 4 mm over every other tread, which flickered both ways.
    w = x1 - x0
    for i in range(n):
        d, z = d0 + i * run, h0 + i * rise; band = i in (0, round(n / 3), n - 1); nose = min(.05 if band else .03, run * .6)
        if band: p.quad((x0, d - .004, z), (w, 0, 0), (0, 0, rise), 'step_paint', ((0, 1), (1, 0), (0, -1)), 30)
        else: p.quad((x0, d, z), (w, 0, 0), (0, 0, rise), 'tread', ((0, 0), (w / 1.6, 0), (0, .12)), 30)
        p.quad((x0, d + nose, z + rise), (w, 0, 0), (0, run - nose, 0), 'tread', ((0, .3 + .2 * nose / run), (w / 1.6, 0), (0, .2 * (run - nose) / run)), 30)
        if band: p.quad((x0, d - .004, z + rise + .004), (w, 0, 0), (0, nose + .004, 0), 'step_paint', ((0, 1), (1, 0), (0, -1)), 30)
        else: p.box(x0, x1, d - .012, d + nose, z + rise - .012, z + rise + .004, 'dark', 1, 'h-x+x-d+', 12)
station_kit.treads = treads   # the kit's open stair too, so the 7, lower, shuttle and street flights in this station all read the same way
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 0
at = lambda p: S.place(*p)
mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
RING = {n: clockwise([at(p) for p in o]) for n, (o, _, _) in S.ROOMS.items()}
HIGH = {n: (lambda x, d, h=h: float(h(S.U0 + x * S.PX, S.V0 - d * S.PX))) for n, (_, h, _) in S.ROOMS.items()}
for _, ((a, b, c, e, lo, hi), _, _) in S.EXITS.items(): HIGH[hi] = lambda x, d: S.STREET
for n, (_, _, s) in S.ROOMS.items(): PLAN.zone(n, s)

STAIR, EXIT = {}, {}
for n, (a, b, c, e, lo, hi) in S.STAIRS.items():
    a, b, c, e = map(at, (a, b, c, e)); STAIR[n] = Stair(n, a, b, c, e, HIGH[lo](*mid(a, b)), HIGH[hi](*mid(c, e)), lo, hi); PLAN.zone(n)
for n, ((a, b, c, e, lo, hi), label, busy) in S.EXITS.items():
    a, b, c, e = map(at, (a, b, c, e)); STAIR[n] = Stair(n, a, b, c, e, HIGH[lo](*mid(a, b)), S.STREET, lo, hi); EXIT[n] = label, busy; PLAN.zone(n); PLAN.zone(hi)
NEXT = [(n, st.lower) for n, st in STAIR.items()] + [(n, st.upper) for n, st in STAIR.items()]
NEXT += [('hall42_w', 'hall42'), ('hall42', 'north_ent'), ('hall42', 'upper_bway'), ('hall42', 'upper_7ave'),
    ('upper_7ave', 'upper_41'), ('upper_41', 'upper_bway'), ('lower', 'pa_ramp'), ('pa_ramp', 'pa_passage'), ('shuttle', 'bryant')]

UPPER_ROOMS, LOWER_ROOMS = ('hall42_w', 'hall42', 'north_ent', 'upper_bway', 'upper_41', 'upper_7ave'), ('lower', 'pa_ramp', 'pa_passage')
PIECE_OF = {**{n: 'ts_upper' for n in UPPER_ROOMS}, **{n: 'ts_lower' for n in LOWER_ROOMS}, 'irt_40': 'ts_40', 'bmt_40': 'ts_40',
    'shuttle': 'ts_shuttle', 'bryant': 'ts_shuttle', 'irt_down': 'ts_irt', 'irt_up': 'ts_irt', 'bmt_down': 'ts_bmt', 'bmt_up': 'ts_bmt', 'seven': 'ts_seven'}
for n, st in STAIR.items(): PIECE_OF[n] = 'ts_' + st.upper if n in EXIT else PIECE_OF[st.lower]
for n in EXIT: PIECE_OF[STAIR[n].upper] = 'ts_' + STAIR[n].upper
ROOMS = {n: Room(.32) for n in sorted(set(PIECE_OF.values()))}
room_of = lambda n: ROOMS[PIECE_OF[n]]
CLEAR = {n: 3.2 for n in RING}; CLEAR.update(seven=3., hall42_w=2.80, hall42=3.32, north_ent=3.62, upper_bway=2.86, upper_41=2.76, upper_7ave=2.68, lower=2.62, pa_ramp=2.78, pa_passage=2.72, bryant=3.00, irt_40=2.96, bmt_40=2.84)
# The lower rooms in the 7's own frame: s metres east from its west end, t metres south of its
# middle, as in the map. A Place in that frame takes x for t, d for s and an absolute height.
SEVEN_A, SEVEN_B = at(S.PLATFORMS['seven'][0]), at(S.PLATFORMS['seven'][1])
seven_place = lambda room: toward(room, SEVEN_A, SEVEN_B)[0]
seven_xy = lambda s, t: tuple(seven_place(BLANK).put(t, s)[:2])
seven_st = lambda x, d: seven_place(BLANK).back(x, d)[::-1]
seven_ring = lambda s0, t0, s1, t1: [seven_xy(s, t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
# White utility rooms north of the wells, between the cross passages, and the elevator between
# the 7 stairs. Without them the lower level is a floor plate again, however straight its walls are.
LOWER_BLOCKS = ((94.8, -7.6, 104.6, -4.4), (111.0, -7.6, 116.8, -4.4), (124.1, -7.6, 132.5, -4.4),
    (134.5, -7.6, 140.6, -5.4))
LOWER_ELEVATOR = (116.3, -5.0, 118.1, -1.7)
def in_lower_block(x, d, room=0.):
    s, t = seven_st(x, d)
    return any(s0 - room < s < s1 + room and t0 - room < t < t1 + room for s0, t0, s1, t1 in (*LOWER_BLOCKS, LOWER_ELEVATOR))
# A stair only needs a hole where somebody on it would hit the slab, and the two slabs over a platform flight
# are not at one height. The platform ceiling is cut where the kit's open stair cut it, but the hall floor
# over the bottom of an enclosed flight stays floor until there is only the headroom under it that the sloped
# soffit then keeps all the way to the mouth. Cutting both by the ceiling mouth was what turned every hall
# stair into a long railed pit with the platform on show. The Broadway flights come up in the open wells over
# the tracks and keep the long hole and its rails, and so do the 7, the lower mezzanine and the exits. The
# shuttle's two short flights rise 1.2 m in the open hall, so only its platform floor is cut, by the traced
# diagonal itself, and no ceiling is.
PLATFORM_FLIGHTS = {n for n, st in STAIR.items() if st.lower in ('irt_down', 'irt_up', 'bmt_down', 'bmt_up')}
# The 40 St N Q R W stairs are open wells with low steel rails in the walk, not tiled
# bulkheads, so they keep their long holes with the Broadway flights.
ENCLOSED = {n for n in PLATFORM_FLIGHTS if STAIR[n].upper not in ('upper_bway', 'bmt_40')}
SOFFIT = 2.20   # over the steps, low the way the walks have it, with room for its tiled fascia under a hall ceiling
def mouth(st): return min(st.ln - 1., max(.2, (CLEAR[st.lower] - 1.98) / st.k))
FIXED = ('lower_41_w', 'lower_41_e')
OPENING = {n: (0., st.ln) if n.startswith('shuttle_') else (.8, st.ln) if n in FIXED else (mouth(st), st.ln) for n, st in STAIR.items()}
# A fixed stair to the 41 St hall leaves the low lower ceiling almost at once, but the hall floor
# over it stays floor until there is only headroom under it. Cutting that floor by the ceiling
# mouth would open a fifteen-metre pit in the hall beside each escalator.
HOLE = {n: (min(st.ln - 1.2, max(OPENING[n][0], st.ln - (2.30 if n in FIXED else SOFFIT) / st.k)), st.ln)
    if n in ENCLOSED or n in FIXED else OPENING[n] for n, st in STAIR.items()}
stair_ring = lambda n, grow=0., at=None: STAIR[n].p.area(STAIR[n].x0 - grow, STAIR[n].x1 + grow, (at or OPENING)[n][0], (at or OPENING)[n][1])
MAP_HOLES = {n: [[at(p) for p in h] for h in S.HOLES.get(n, [])] for n in RING}
FLOOR_HOLES = {n: MAP_HOLES[n] + [stair_ring(k, at=HOLE) for k, st in STAIR.items() if st.upper == n] for n in RING}
# A street flight carries its own sloped roof from just before its foot, so the hall ceiling must
# leave the whole shaft alone. Cutting it only at the headroom mouth left the flat hall slab below
# that roof for the first metre or so, and its triangulation showed as white shards over the steps.
LID_HOLES = {n: [st.p.area(st.x0, st.x1, -.3, st.ln) if k in EXIT else stair_ring(k) for k, st in STAIR.items() if st.lower == n and not k.startswith('shuttle_')] for n in RING}
SHAFTS = {n: [st.p.area(st.x0 - .65, st.x1 + .65, -.95, st.ln + .65) for k, st in STAIR.items() if k in EXIT and st.lower == n] for n in RING}   # grown: a tray hangs .58 m past the line overhead() tests, and a lamp trough past its own test points
# The east escalator comes up through the lower rooms in its own railed well. It is nobody's stair
# there, so the floor is cut round it and the ceiling only where the steps reach it.
FLOOR_HOLES['lower'].append(seven_ring(133.7, -1.92, 140.7, 1.92)); LID_HOLES['lower'].append(seven_ring(140.2, -1.92, 140.7, 1.92))
# The top-down rings cut a slit where a flight hides the hall under it, and a straight flight from a platform
# does not always meet that slit squarely. These ends landed in the slit itself: about a metre of floor past
# the top step, then a wall, with the hall off to one side through a gap one person wide. A real landing goes
# there instead, three metres deep and a metre wider than the flight on each side, with its own floor, ceiling
# and walls where the surveyed ring has none. The values are (foot, top) depths in metres.
LANDINGS = {'bmt_up_upper1': (0., 3.0), 'bmt_down_upper2': (0., 3.0), 'ex_40_bway_w': (3.0, 0.)}
LANDING_WIDE = 1.0
near_stair = lambda n, x, d, room=0.: any(st.x0 - room < q[0] < st.x1 + room and -room < q[1] < st.ln + room for st in STAIR.values() if n in (st.lower, st.upper) for q in [st.p.back(x, d)])
def beside(zone, x, d):
    """Is there floor of this level at a spot? Halls on a sheet meet, but a platform is only itself."""
    if zone in S.PLATFORMS or zone == 'shuttle': return inside((x, d), RING[zone])
    return any(inside((x, d), RING[o]) for o in RING if PLAN.sheet[o] == PLAN.sheet[zone] and o not in S.PLATFORMS)
def plugs(n, a, b):
    """Would this piece of hall wall stand across somebody on the stairs? The surveyed rings run down the side of
    a stair slot and over the bottom of a flight as well as across its mouth, and only the last kind may go. The
    middle of the piece decides, because a wall that only clips a stair corner with one end is still the wall
    closing the hall beside that stair."""
    for k, st in STAIR.items():
        if n == 'lower' and k == 'seven_esc_e':
            q = st.p.back((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if st.x0 - .12 < q[0] < st.x1 + .12 and q[1] > st.ln - 14: return True   # the escalator leaves the lower rooms through their east wall
        if n not in (st.lower, st.upper): continue
        lo, hi = (-.25 if k in FIXED else 0., st.ln) if n == st.lower else (HOLE[k][0], st.ln + (.3 if k in ENCLOSED else 0.))
        rects = [(st.x0 + .18, st.x1 - .18, lo, hi)]; foot, top = LANDINGS.get(k, (0., 0.))
        if foot and n == st.lower: rects.append((st.x0 - LANDING_WIDE + .18, st.x1 + LANDING_WIDE - .18, -foot, 0.))
        if top and n == st.upper: rects.append((st.x0 - LANDING_WIDE + .18, st.x1 + LANDING_WIDE - .18, st.ln, st.ln + top))
        for t in (.5,):
            q = st.p.back(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if any(x0 < q[0] < x1 and a_ < q[1] < b_ for x0, x1, a_, b_ in rects): return True
    return False
HALL_WALLS, COLUMNS = {}, []

# Fare lines worked out before the halls, because a column in a turnstile lane shuts that lane and a
# ticket machine against a fence is in the way of everybody sorting themselves out at it. A plain
# fence can meet a column, the way the real ones do, so only the things in a line keep columns off.
FARE_WIDE = {'tall': 1.54, 'booth': 2.5, 'emergency': 1.5, 'glass_gate': 1.6}
def fare_span(item):
    return (item[1], item[2]) if item[0] == 'gap' else (item[1] - (item[2] * .95 + .28 if item[0] == 'bank' else FARE_WIDE[item[0]]) / 2,
        item[1] + (item[2] * .95 + .28 if item[0] == 'bank' else FARE_WIDE[item[0]]) / 2)
FARE_LINES = []
for area, f in S.FARE.items():
    for a, b, style, items in f['lines']:
        a, b = at(a), at(b); ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); n = (-u[1], u[0]); o = at(f['out'])
        if (o[0] - a[0]) * n[0] + (o[1] - a[1]) * n[1] < 0: n = (-n[0], -n[1])
        FARE_LINES.append(dict(area=area, rooms=f['rooms'], a=a, b=b, ln=ln, u=u, out=n, style=style, items=items))
fare_at = lambda line, t: (line['a'][0] + line['u'][0] * t, line['a'][1] + line['u'][1] * t)
def near_fare(zone, x, d, room, things=False):
    for line in FARE_LINES:
        if PLAN.sheet[zone] != PLAN.sheet[line['rooms'][0]]: continue
        spans = [fare_span(i) for i in line['items'] if i[0] != 'gap'] if things and line['style'] != 'wall' else [(0., line['ln'])]
        for s, t in spans:
            a, b = fare_at(line, s), fare_at(line, t); k = min(1, max(0, ((x - a[0]) * (b[0] - a[0]) + (d - a[1]) * (b[1] - a[1])) / max(math.dist(a, b) ** 2, 1e-9)))
            if math.dist((x, d), (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)) < room: return True
    return False

# What each part is made of, from the footage: floor, wall, ceiling, columns. No two halls share a face now. The
# rebuilt shuttle end is dark and clean with round charcoal columns, Broadway keeps its teal rosettes, 41 St is
# glass block, the 7 Avenue side keeps the old IRT work, and the passages each have their own stripe.
LOOK = {'hall42_w': ('ts_42_floor', 'ts_main_wall', 'ts_ceiling_old', 'ts_cream'),
    'hall42': ('ts_42_floor', 'ts_new_wall', 'ts_ceiling_new', 'ts_charcoal'),
    'north_ent': ('ts_42_floor', 'ts_entry_wall', 'ts_ceiling_new', 'ts_charcoal'),
    'upper_bway': ('ts_bway_floor', 'ts_bway_hall', 'ts_40_ceiling', 'ts_cream'),
    'upper_41': ('ts_hall_floor', 'ts_41_wall', 'ts_ceiling_old', 'ts_cream'),
    'upper_7ave': ('ts_hall_floor', 'ts_irt_hall', 'ts_ceiling_old', 'ts_cream'),
    'irt_40': ('ts_40_floor', 'ts_irt_40_wall', 'ts_40_ceiling', 'ts_cream'),
    'bmt_40': ('ts_40_floor', 'ts_bmt_40_wall', 'ts_40_ceiling', 'ts_cream'),
    'lower': ('ts_lower_floor', 'ts_passage_wall', 'ts_40_ceiling', 'ts_green'),
    'pa_ramp': ('ts_passage_floor', 'ts_pa_wall', 'ts_ceiling_old', 'ts_green'),
    'pa_passage': ('ts_passage_floor', 'ts_pa_wall', 'ts_40_ceiling', 'ts_green'),
    'bryant': ('ts_shuttle_floor', 'ts_bryant_wall', 'ts_dark_ceiling', 'ts_charcoal'),
    'shuttle': ('ts_shuttle_floor', 'ts_shuttle_wall', 'ts_shuttle_ceiling', 'ts_charcoal'),
    'seven': ('ts_floor', 'ts_seven_wall', 'ts_dark_ceiling', 'ts_green'),
    **{n: ('ts_floor', 'ts_irt_wall', 'ts_ceiling', 'ts_green') for n in ('irt_down', 'irt_up')},
    **{n: ('ts_floor', 'ts_bmt_wall', 'ts_ceiling', 'ts_green') for n in ('bmt_down', 'bmt_up')}}
TABLET = {'irt_down': 2, 'irt_up': 3, 'bmt_down': 0, 'bmt_up': 0, 'seven': 1, 'shuttle': 0}
# Ceiling height, which way its steel runs, what its columns are, how wide they are, how deep the low beams hang,
# the bay they repeat on, and what the steel is painted. Manhattan's grid runs 29 degrees east of north here and
# Broadway only 13, so a Broadway hall's columns and beams visibly refuse to line up with the halls beside it.
# Heights are from the footage: the old mezzanines are oppressively low, the rebuilt end breathes a little, and
# the north entrance is the one tall room in the station.
FACE = {'hall42_w': (2.80, -29, 'cream', .17, .34, 4.8, 'ts_cream'), 'hall42': (3.32, -29, 'round', .17, .30, 4.57, 'ts_gray'),
    'north_ent': (3.62, -29, 'round', .17, .34, 5.6, 'ts_charcoal'), 'upper_bway': (2.86, -13, 'cream', .20, .52, 4.57, 'ts_cream'),
    'upper_41': (2.76, -29, 'cream', .15, .32, 4.8, 'ts_cream'), 'upper_7ave': (2.68, -29, 'cream', .17, .36, 4.57, 'ts_cream'),
    'lower': (2.62, -29, 'green', .18, .36, 4.57, 'ts_green'), 'pa_ramp': (2.78, -29, None, .15, .28, 4.57, 'ts_cream'),
    'pa_passage': (2.72, -29, None, .15, .46, 4.57, 'ts_cream'), 'bryant': (3.00, -29, None, .15, .42, 4.57, 'ts_charcoal'),
    'irt_40': (2.96, -29, 'cream', .17, .34, 4.57, 'ts_white'), 'bmt_40': (2.84, -13, 'cream', .19, .38, 4.57, 'ts_white')}
HALLS = [n for n in RING if n not in S.PLATFORMS and n != 'shuttle']
MURAL = (at((3321, 1643)), at((3622, 1615)))   # the hall's south edge, over the openings to Broadway
MURAL_Q, MURAL_LN = toward(BLANK, MURAL[0], MURAL[1])   # across is south into Broadway, along is east
MURAL_LID = MURAL_Q.area(-3.4, .25, -1., MURAL_LN + 1.)   # its ceiling steps up there, or a 1.8 m mural cannot be seen
# The light tile keeps to that raised bay and the openings. A rectangle reaching 10.6 m into the
# hall, and metres past either end, met the dark 7 Av floor at the surveyed ring cut and the dark
# 42 St floor in open space, so it read as a level seam rather than a change of hall.
MURAL_FRONT = MURAL_Q.area(-3.4, .2, -1., MURAL_LN + 1.)
def mural_at(x, d, deep=10.6):
    q = MURAL_Q.back(x, d); return -deep < q[0] < .3 and -3. < q[1] < MURAL_LN + 5.
def near_mural(x, d, room=1.2):
    a, b = MURAL; k = min(1, max(0, ((x - a[0]) * (b[0] - a[0]) + (d - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
    return math.dist((x, d), (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)) < room

# Every drawn piece of hall wall, worked out before anything is drawn, because a shop opening has to be cut out
# of its wall and a mosaic has to know where the shops went. A segment is its ring edge and how far along it runs,
# which is also what keeps the tile running along a wall instead of starting again every 1.2 m.
WALLS = {}
for n in HALLS:
    WALLS[n] = []
    for a, b in pairs(RING[n]):
        ln = math.dist(a, b)
        if ln < .02: continue
        u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); out = (-u[1], u[0])
        for s, t in cuts(0, ln, 1.2):
            p = (a[0] + u[0] * s, a[1] + u[1] * s); q = (a[0] + u[0] * t, a[1] + u[1] * t); m = mid(p, q)
            if any(inside((m[0] + out[0] * .35, m[1] + out[1] * .35), RING[o]) for o in RING if o != n and PLAN.sheet[o] == PLAN.sheet[n] and o not in S.PLATFORMS): continue
            if plugs(n, p, q): continue
            WALLS[n].append((a, b, s, t))
    HALL_WALLS[n] = [(a, b, (a[0] + (b[0] - a[0]) * s / math.dist(a, b), a[1] + (b[1] - a[1]) * s / math.dist(a, b)),
        (a[0] + (b[0] - a[0]) * t / math.dist(a, b), a[1] + (b[1] - a[1]) * t / math.dist(a, b))) for a, b, s, t in WALLS[n]]
def stretches_of(n):
    """Whole stretches of drawn wall: where one starts, which way it runs, and how far along its edge it goes."""
    out = []
    for a, b, s, t in WALLS[n]:
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        if out and out[-1][:2] == (a, u) and s - out[-1][3] < .02: out[-1] = (a, u, out[-1][2], t)
        else: out.append((a, u, s, t))
    return out
STRETCHES = {n: stretches_of(n) for n in HALLS}
along_wall = lambda a, u, s, off=0.: (a[0] + u[0] * s + u[1] * off, a[1] + u[1] * s - u[0] * off)   # off is into the hall

# Shops. The mural, the glass and the mosaic already own a few walls, so those spots are spoken for first. A shop
# then wants a long stretch with real floor in front of it, nothing behind it for the depth of the recess, and no
# stair anywhere near either end. Nobody scanned these spots; the kinds are the ones in the footage.
SPOKEN = []
for n, a, b in (('hall42', (3321, 1643), (3622, 1615)), ('hall42', (4142, 1030), (4291, 1321)), ('hall42', (4291, 1321), (4455, 1535)), ('north_ent', (3693, 1145), (3772, 825)), ('bryant', (5750, 2468), (6273, 2752))):
    a, b = at(a), at(b); SPOKEN.append((n, mid(a, b), math.dist(a, b) / 2))
SHOP_WIDE = (6.4, 5.6, 6.0, 5.2, 4.6)   # news, records, coffee, books, shuttered
SHOPS = []
for n, kinds in {'hall42_w': (0, 1, 4), 'hall42': (3, 0, 2), 'north_ent': (0,), 'upper_bway': (1, 4), 'upper_41': (0, 3, 2),
        'upper_7ave': (4,), 'irt_40': (4,), 'bmt_40': (0,)}.items():
    for kind in kinds:
        w = SHOP_WIDE[kind]; best = None
        for a, u, s, t in STRETCHES[n]:
            if t - s < w + 2.4: continue
            for c in np.arange(s + w / 2 + 1.2, t - w / 2 - 1.1, 2.2):
                q = along_wall(a, u, c); ends = [along_wall(a, u, c + k) for k in (-w / 2, 0, w / 2)]
                if any(near_stair(n, *e, 1.6) for e in ends) or any(math.dist(q, m) < r + w / 2 + 1 for z, m, r in SPOKEN if z == n): continue
                if any(math.dist(q, along_wall(sa, su, (s0 + s1) / 2)) < 13 for _, sa, su, s0, s1, _ in SHOPS): continue
                front = [along_wall(a, u, c + k, o) for k in (-w / 2 + .4, 0, w / 2 - .4) for o in (.9, 2.2)]
                if not all(inside(e, RING[n]) and not any(inside(e, h) for h in FLOOR_HOLES[n]) for e in front): continue
                back = [along_wall(a, u, c + k, -o) for k in (-w / 2, 0, w / 2) for o in (1.0, 2.8)]
                if any(inside(e, RING[o]) for e in back for o in RING if PLAN.sheet[o] == PLAN.sheet[n]): continue
                if any(st.x0 - .6 < st.p.back(*e)[0] < st.x1 + .6 and -.6 < st.p.back(*e)[1] < st.ln + .6 for e in back for st in STAIR.values()): continue
                score = (t - s) + min([math.dist(q, along_wall(sa, su, (s0 + s1) / 2)) for _, sa, su, s0, s1, _ in SHOPS] + [25], default=25) * .35
                if best is None or score > best[0]: best = (score, a, u, float(c - w / 2), float(c + w / 2))
        if best: SHOPS.append((n, best[1], best[2], best[3], best[4], kind))
# The shops nobody scanned that stood where the walks have gates, glass or a booth. They go rather
# than move: a newsstand in the north entrance and one in the 41 St glass, one at the 42 St and
# 7 Avenue booth, books across the shuttle emergency exit, and news in the 40 St N Q R W hall.
# And no shop at all in the rebuilt 42 St room: the walks have mosaic, glass and gates
# on its walls, and the two invented ones stood at the mosaic and the shuttle approach.
SHOPS = [q for q in SHOPS if q[0] not in ('hall42', 'upper_41', 'upper_7ave', 'upper_bway') and (q[0], q[5]) not in (('north_ent', 0), ('hall42_w', 0), ('upper_41', 0), ('bmt_40', 0))]
print('shops', [(n, k, round(s1 - s0, 1)) for n, _, _, s0, s1, k in SHOPS], flush=True)

def wall_material(n, u):
    # Glass belongs to a wall, not a zone. The inward normal says which side this is:
    # north at 41 St, east in the 7 Avenue arm, and west beside the Broadway wells.
    inn = (u[1], -u[0])
    if n == 'upper_41': return 'ts_41_wall'   # the whole 41 St hall is glass, corner included
    if n == 'upper_7ave': return 'ts_41_wall' if inn[0] < -.05 else 'ts_irt_hall'
    if n == 'upper_bway': return 'ts_41_wall' if inn[0] > .05 else 'ts_bway_hall'
    return LOOK[n][1]
def wall_piece(n, room, a, u, s, t, lo, hi):
    """Hall wall from lo to hi, with the tile's own height and its place along the wall both kept. Over 3.02 m the
    tile would start again, so a tall hall gets a plain course up there instead."""
    if t - s < .03 or hi - lo < .02: return
    if lo < 3.02 < hi: wall_piece(n, room, a, u, s, t, lo, 3.02); wall_piece(n, room, a, u, s, t, 3.02, hi); return
    p, q = along_wall(a, u, s), along_wall(a, u, t); first = len(room.q)
    upright(room, p, q, lambda x, d, n=n, lo=lo: HIGH[n](x, d) + lo, lambda x, d, n=n, hi=hi: HIGH[n](x, d) + hi,
        wall_material(n, u) if lo < 3.02 else 'ts_cream', 28, HIGH[n])
    for i in range(first, len(room.q)): room.q[i][4][0][0] += s / BAY
def shop(n, room, a, u, s0, s1, kind):
    """A real opening: the wall is cut, and behind it there is a recess with a counter and stock, or glass, or a
    shutter. Local d runs behind the wall, so the hall is at negative d."""
    w, clear = s1 - s0, CLEAR[n]; top = min(2.48, clear - .16); deep = .34 if kind == 4 else 2.6
    c = along_wall(a, u, (s0 + s1) / 2); p = Place(room, *c, HIGH[n](*c), math.atan2(u[1], u[0])); X = w / 2
    wall_piece(n, room, a, u, s0, s1, top, clear)   # the lintel keeps the hall's frieze running over the shop
    for x in (-X, X): p.box(x - .10, x + .10, -.07, .09, 0, top, 'ts_block' if kind != 4 else 'ts_charcoal', .6, 'h+h-', 20)
    p.box(-X, X, -.09, .07, top - .42, top, 'ts_charcoal', 1, 'h+h-', 16); p.box(-X, X, -.10, .14, 0, .035, 'steel', 1, 'h-', 12)
    if kind < 4: p.quad((-X, -.095, top - .42), (w, 0, 0), (0, 0, .42), 'ts_shop_sign', ((0, (kind + 1) / 4), (1, 0), (0, -.25)), 36)
    p.quad((-X, 0, .012), (w, 0, 0), (0, deep, 0), 'ts_floor', ((0, 0), (w / 4.5, 0), (0, deep / 4.5)), 18)
    p.quad((-X, deep, top - .02), (w, 0, 0), (0, -deep, 0), 'ts_charcoal', ((0, 0), (w / 3, 0), (0, -deep / 3)), 12)
    if kind == 4:
        p.quad((-X + .08, deep, .03), (w - .16, 0, 0), (0, 0, top - .45), 'ts_shutter', ((0, 1), (1, 0), (0, -1)), 30)
        for x in (-X / 3, X / 3): p.box(x - .035, x + .035, .04, .12, 0, top - .42, 'ts_charcoal', .5, 'h+h-', 14)
    else:
        uv = ((kind % 2 / 2, (kind // 2 + 1) / 2), (.5, 0), (0, -.5))
        p.quad((-X, deep, 0), (w, 0, 0), (0, 0, top - .02), 'ts_shop', uv, 42)
        p.quad((-X, 0, 0), (0, deep, 0), (0, 0, top - .02), 'ts_shop', uv, 30)
        p.quad((X, deep, 0), (0, -deep, 0), (0, 0, top - .02), 'ts_shop', uv, 30)
        for z in (.62, 1.10, 1.58, 2.02):
            if z < top - .5: p.box(-X + .14, X - .14, deep - .40, deep - .04, z, z + .035, 'steel', .8, 'h-', 14)
        if kind in (0, 2):   # an open counter, with papers, boxes and a till on it
            p.box(-X + .22, X - (1.05 if kind == 0 else .25), .52, 1.14, 0, 1.0, 'brushed', .7, 'h-', 20)
            p.box(-X + .18, X - (1.0 if kind == 0 else .2), .47, 1.19, 1.0, 1.05, 'ts_charcoal', .7, 'h-', 16)
            for i, x in enumerate(np.arange(-X + .7, X - 1.4, .72)): p.box(x - .20, x + .20, .66, .98, 1.05, 1.12 + (i % 3) * .035, 'ts_cream', .4, 'h-', 12)
            p.box(X - 1.55, X - 1.15, .78, 1.06, 1.05, 1.30, 'ts_charcoal', .4, 'h-', 12)
        else:                # glass, mullions and low bins behind it
            p.quad((-X + .08, .14, .08), (w - .16, 0, 0), (0, 0, top - .50), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
            for x in np.arange(-X + .08, X, w / 4): p.box(x - .035, x + .035, .06, .16, 0, top - .42, 'ts_charcoal', .5, 'h+h-', 14)
            p.box(-X, X, .06, .16, 0, .10, 'ts_charcoal', .5, 'h-', 12)
            for x in np.arange(-X + .55, X - .4, 1.05): p.box(x - .46, x + .46, .55, 1.25, 0, .86, 'ts_charcoal', .7, 'h-', 16); p.box(x - .42, x + .42, .60, 1.20, .86, .92, 'ts_cream', .4, 'h-', 10)
        lamp(p, 0, 1.25, top - .20, top, True, min(2.6, w - 1.2))
        for x, d, h in ((-X + .42, 1.75, .44), (-X + .46, 1.72, .86), (X - .40, 1.85, .40)): p.box(x - .26, x + .26, d - .20, d + .20, h - .42, h, 'wood', .5, 'h-', 12)
    if kind == 4:   # the sides of a shallow shutter recess still need closing
        p.quad((-X, 0, 0), (0, deep, 0), (0, 0, top), 'ts_charcoal', ((0, 0), (.2, 0), (0, 1)), 12)
        p.quad((X, deep, 0), (0, -deep, 0), (0, 0, top), 'ts_charcoal', ((0, 0), (.2, 0), (0, 1)), 12)

def runs(ok, lo, hi):
    """The stretches of a line, sampled every .25 m, where ok(t) holds for at least a metre."""
    out, start = [], None
    for t in np.arange(lo, hi + .25, .25):
        if ok(t) and start is None: start = t
        if not ok(t) and start is not None: out.append((start, t - .25)); start = None
    if start is not None: out.append((start, hi))
    return [(a + .06, b - .06) for a, b in out if b - a > 1.0]
def frame_of(n, room): return Place(room, 0, 0, 0, math.radians(FACE[n][1]))
def overhead(n, room, ring, clear, skip):
    """Low steel over a hall, in that hall's own frame: girders through the column rows, joists across them, and
    pipes beside them. The ramp only gets joists across it, each at the height the slope has reached there."""
    _, _, _, _, deep, grid, mat = FACE[n]; f = frame_of(n, room); first = len(room.q)
    pipe = 'steel' if n in ('hall42', 'north_ent', 'bryant', 'irt_40', 'bmt_40') else 'ts_cream' if n == 'lower' else mat
    free = lambda x, d: inside((x, d), ring) and not any(inside((x, d), r) for r in skip)
    at_ = lambda x, d: tuple(f.put(x, d)[:2]); local = [f.back(*q) for q in ring]
    xs, ds = [q[0] for q in local], [q[1] for q in local]
    beam_x = lambda a, b, d, h, k: (f.box(a, b, d - .012, d + .012, h - k, h + .02, mat, 1.2, 'h+x+x-', 14),
        f.box(a, b, d - .13, d + .13, h - k - .025, h - k, mat, 1.2, 'h+x+x-', 14))
    beam_d = lambda x, a, b, h, k: (f.box(x - .012, x + .012, a, b, h - k, h + .02, mat, 1.2, 'h+d+d-', 14),
        f.box(x - .11, x + .11, a, b, h - k - .025, h - k, mat, 1.2, 'h+d+d-', 14))
    if n != 'pa_ramp':
        for d in np.arange(math.ceil(min(ds) / grid) * grid, max(ds), grid):
            for a, b in runs(lambda x, d=d: free(*at_(x, d)), min(xs), max(xs)):
                h = HIGH[n](*at_((a + b) / 2, d)) + clear; beam_x(a, b, d, h, deep)
                for x in np.arange(math.ceil(a / 2.4) * 2.4, b, 2.4): f.box(x - .012, x + .012, d - .11, d + .11, h - deep, h, mat, .8, 'h+h-', 10)
            for a, b in runs(lambda x, d=d: free(*at_(x, d + .52)), min(xs), max(xs)):
                h = HIGH[n](*at_((a + b) / 2, d)) + clear
                # A fat main, conduits beside it in their own metal rather than the beams' paint, and a tray
                # with sides. The main hall and the lower mezzanine also get the boxes and sprinkler drops
                # that make a ceiling read as one, instead of beams with nothing between them.
                drop = .25 if n == 'lower' else .16
                for o, r, m in ((.42, .058, pipe), (.56, .034, pipe), (.65, .026, 'steel'), (.72, .020, pipe)): f.tube((a, d + o, h - drop - r), 'x', r, b - a, m, 7, 8)
                f.box(a, b, d + .84, d + 1.10, h - drop - .07, h - drop - .03, 'ts_charcoal', 1.2, 'h+', 8)
                for o in (.84, 1.085): f.box(a, b, d + o, d + o + .015, h - drop - .07, h - drop + .02, 'steel', 1.2, 'h+h-', 8)
                for x in np.arange(a + 2, b - 1, 3.6):
                    f.tube((x, d + .56, h - drop - .10), 'h', .009, drop + .10, 'steel', 4, 8); f.tube((x, d + .97, h - drop - .07), 'h', .009, drop + .07, 'steel', 4, 8)
                    if n in ('hall42', 'lower'): f.tube((x + 1.8, d + .42, h - drop - .34), 'h', .012, .24, 'steel', 5, 8); f.box(x + 1.76, x + 1.84, d + .38, d + .46, h - drop - .37, h - drop - .34, 'dark', .4, '', 8)
                if n in ('hall42', 'lower'):
                    for x in np.arange(a + 3.5, b - 2, 7.2): f.box(x - .17, x + .17, d + .86, d + 1.08, h - drop - .24, h - drop - .05, 'steel', .7, 'h+', 10); f.tube((x, d + .97, h - drop - .42), 'h', .014, .18, 'dark', 5, 8)
    for x in np.arange(math.ceil(min(xs) / grid) * grid, max(xs), grid):
        for a, b in runs(lambda d, x=x: free(*at_(x, d)), min(ds), max(ds)):
            h = HIGH[n](*at_(x, (a + b) / 2)) + clear; beam_d(x, a, b, h, deep * .72 if n != 'pa_ramp' else deep)
        if n in ('hall42', 'lower'):
            # Conduits across the hall too, lower than the ones they cross, the way they have to be.
            for a, b in runs(lambda d, x=x: free(*at_(x + .52, d)), min(ds), max(ds)):
                h = HIGH[n](*at_(x, (a + b) / 2)) + clear; drop = .40 if n == 'lower' else .34
                for o, r, m in ((.44, .042, pipe), (.55, .028, 'steel'), (.63, .022, pipe)): f.tube((x + o, a, h - drop - r), 'd', r, b - a, m, 7, 8)
                for d in np.arange(a + 2, b - 1, 4.5): f.tube((x + .54, d, h - drop - .08), 'h', .009, drop + .08, 'steel', 4, 8)
    OVERHEAD.append((room, first, len(room.q)))   # the bake lifts these with the ceiling, or they come out black under it
def draw_column(p, clear, zone, kind, wide, name=None, notice=None):
    """A hall's own column. The rebuilt room has two kinds, the way the walks do: round
    columns dark to waist height and cream over it at the fare lines and the shuttle, and
    dark riveted I columns with Y braces to the girders in the mosaic room itself."""
    if kind in ('round', 'round_cream'):   # in front of the mural the cream goes to the floor, with no dark foot
        foot = 'ts_cream' if kind == 'round_cream' else 'ts_charcoal'
        p.tube((0, 0, 0), 'h', wide, 1.28, foot, 18, 24); p.tube((0, 0, 1.28), 'h', wide, clear - 1.28, 'ts_cream', 18, 24)
        ring = 'ts_cream' if kind == 'round_cream' else 'steel'
        for z, r, t, m in ((0, wide + .07, .05, ring), (.05, wide + .035, .10, foot), (1.235, wide + .018, .09, ring),
                (clear - .42, wide + .035, .05, ring), (clear - .10, wide + .06, .10, foot)): p.tube((0, 0, z), 'h', r, t, m, 18, 14)
        zone and block(p, -wide - .02, wide + .02, -wide - .02, wide + .02, zone); return
    mat = 'ts_green' if kind == 'green' else 'ts_charcoal' if kind in ('charcoal', 'dark_steel') else 'ts_cream'
    column(p, 0, 0, clear, zone, m=mat, name=0 if zone == 'upper_bway' else name, wide=wide, notice=None if zone == 'upper_bway' else notice)
    if zone == 'upper_bway':
        # The walk's cream columns have a stepped, flared foot and a collar under the
        # beams. This only dresses columns the plan already places.
        for x, d, lo, hi in ((.235, .185, 0, .055), (.218, .170, .055, .16), (.205, .158, .16, .30), (.225, .175, clear - .38, clear - .29)):
            p.box(-x, x, -d, d, lo, hi, 'ts_cream', .8, 'h-' if lo == 0 else 'h+h-', 20)
    if kind == 'bway':
        # Broadway steel is blue below and cream above, unlike the green 1 2 3 columns.
        for a, b in ((-.136, -.104), (.104, .136)): p.box(-wide - .004, wide + .004, a, b, 0, 1.42, 'ts_blue', 1, 'h+h-', 28)
        p.box(-.015, .015, -.112, .112, 0, 1.42, 'ts_blue', 1, 'h+h-d+d-', 28)
        p.box(-wide - .04, wide + .04, -.17, .17, 0, .11, 'ts_blue', 1, 'h-', 16)
    if kind == 'dark_steel':
        for way in (-1, 1):   # the Y under the girder, and a smaller knee brace across it
            p.rod((0, way * .10, clear - 1.02), (0, way * .92, clear - .24), .052, 'ts_charcoal', 6, 14)
            p.box(-.13, .13, way * .92 - .07, way * .92 + .07, clear - .34, clear - .10, 'ts_charcoal', .6, 'h+h-', 12)
            p.rod((way * .10, 0, clear - .80), (way * .62, 0, clear - .22), .040, 'ts_charcoal', 6, 12)
        p.box(-.20, .20, -.20, .20, clear - .38, clear - .30, 'ts_charcoal', .6, 'h+h-', 12)
    if kind in ('cream', 'green', 'dark_steel', 'bway'):
        up = clear - .30
        faces = ((0, 1.42, 'ts_rivets_blue'), (1.42, up, 'ts_rivets_cream')) if kind == 'bway' else ((0, up, 'ts_rivets_dark' if kind == 'dark_steel' else 'ts_rivets_' + kind),)
        for lo, hi, face in faces:
            off = .139 if kind == 'bway' and lo == 0 else .133
            p.quad((-wide, -off, lo), (2 * wide, 0, 0), (0, 0, hi - lo), face, ((0, hi / 2.6), (1, 0), (0, -(hi - lo) / 2.6)), 26)
            p.quad((wide, off, lo), (-2 * wide, 0, 0), (0, 0, hi - lo), face, ((0, hi / 2.6), (1, 0), (0, -(hi - lo) / 2.6)), 26)


def bway_railing(room, a, b, high, zones=()):
    """Broadway's dark vertical bars and bright handrail, with no concrete wall under it."""
    q, ln = toward(room, a, b, high)
    if ln < .25: return
    q.box(-.055, .055, 0, ln, 0, .07, 'iron', 1, 'h-', 14)
    q.rod((0, 0, .12), (0, ln, .12), .016, 'iron', 6, 12)
    q.rod((0, 0, 1.07), (0, ln, 1.07), .028, 'brushed', 8, 16)
    for d in np.arange(0, ln + .001, .115): q.tube((0, min(ln, float(d)), .07), 'h', .010, 1.0, 'iron', 5, 10)
    n = max(1, round(ln / 1.35))
    for i in range(n + 1): q.box(-.032, .032, max(0, ln * i / n - .032), min(ln, ln * i / n + .032), 0, 1.09, 'iron', .8, 'h-', 14)
    for z in zones: PLAN.block(z, q.area(-.05, .05, 0, ln))

# ---- halls and passages. Surveyed rings on a level meet at zone cuts; drawn slabs keep only the new part,
# and a wall segment goes missing wherever another hall on that sheet is already outside it or it plugs a stair.
built = []; HALL_LAMPS = []
for n in HALLS:
    room, ring, clear = room_of(n), RING[n], CLEAR[n]; earlier = [RING[m] for m in built if PLAN.sheet[m] == PLAN.sheet[n]]
    turn = math.radians(FACE[n][1])
    lid = LID_HOLES[n] + ([MURAL_LID] if n == 'hall42' else [])
    if n == 'hall42':   # light small tile under the mural's raised ceiling and through the openings, dark stone elsewhere
        slab(room, [ring, MURAL_FRONT, *earlier, *FLOOR_HOLES[n]], lambda i: i[0] and not i[1] and not any(i[2:]), HIGH[n], LOOK[n][0], turn)
        slab(room, [ring, MURAL_FRONT, *earlier, *FLOOR_HOLES[n]], lambda i: i[0] and i[1] and not any(i[2:]), HIGH[n], 'ts_bway_floor', math.radians(-13))
    else: slab(room, [ring, *earlier, *FLOOR_HOLES[n]], lambda i: i[0] and not any(i[1:]), HIGH[n], LOOK[n][0], turn)
    slab(room, [ring, *earlier, *lid], lambda i: i[0] and not any(i[1:]), lambda x, d, n=n: HIGH[n](x, d) + CLEAR[n], LOOK[n][2], turn, True, 26)
    # The lower ceiling is a flat pale slab in the walks, with its own cream beams west and
    # green steel round its wells, below. A beam grid over the whole level made it a black field.
    if n not in ('lower','pa_passage'): overhead(n, room, ring, clear, earlier + lid + SHAFTS[n] + [stair_ring(k, .3, HOLE) for k in ENCLOSED if STAIR[k].upper == n])   # a beam does not cross a stair soffit, or a street shaft
    PLAN.floor(n, ring, HIGH[n], holes=FLOOR_HOLES[n])
    mine = [s for s in SHOPS if s[0] == n]
    for a, b, s, t in WALLS[n]:
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); parts = [(s, t)]
        for _, sa, su, s0, s1, _ in mine:
            if sa == a: parts = [q for p, q_ in parts for q in ((p, min(q_, s0)), (max(p, s1), q_)) if q[1] - q[0] > .03]
        holes = []
        for line in FARE_LINES:   # glass emergency doors are let into their wall, with the tile still over them
            if line['style'] != 'doors' or n not in line['rooms'] or max(abs((q[0] - a[0]) * u[1] - (q[1] - a[1]) * u[0]) for q in (line['a'], line['b'])) > .15: continue
            s0, s1 = sorted((q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1] for q in (line['a'], line['b']))
            if min(t, s1) - max(s, s0) > .03:
                holes.append((max(s, s0), min(t, s1))); parts = [q for p, q_ in parts for q in ((p, min(q_, s0)), (max(p, s1), q_)) if q[1] - q[0] > .03]
        for p, q in parts: wall_piece(n, room, a, u, p, q, 0, clear)
        for p, q in holes: wall_piece(n, room, a, u, p, q, 2.34, clear)
    for _, a, u, s0, s1, kind in mine: shop(n, room, a, u, s0, s1, kind)
    for h in MAP_HOLES[n]:
        # The Broadway cut is a real well over the tracks: rails round it, then tiled shaft walls all the way down
        # to the roof of the level below, which is cut by the same ring when the platforms are built. A stretch
        # that would cross the stair coming up through it is left to that stair's own shaft.
        for a, b in pairs(h): (bway_railing if n == 'upper_bway' else railing)(room, a, b, HIGH[n], (n,))
        low = S.BMT + CLEAR['bmt_down']
        for a, b in pairs(clockwise(h)):
            ln = math.dist(a, b)
            for s, t in cuts(0, ln, 1.):
                p = (a[0] + (b[0] - a[0]) * s / ln, a[1] + (b[1] - a[1]) * s / ln); q = (a[0] + (b[0] - a[0]) * t / ln, a[1] + (b[1] - a[1]) * t / ln)
                plugs(n, p, q) or upright(room, p, q, low, HIGH[n], 'ts_bmt_wall', 24)
    # Columns where the girders cross the joists, and lamps in the middle of each bay, all in the hall's own frame.
    # Columns keep well out of corridors and stair mouths, where a crowd needs the whole width. A column a couple
    # of metres past a stair top is enough to turn two streams of people into one standing queue.
    _, _, kind, wide, _, grid, _ = FACE[n]; f = frame_of(n, room); local = [f.back(*q) for q in ring]
    xs, ds = [q[0] for q in local], [q[1] for q in local]; at_ = lambda x, d: tuple(f.put(x, d)[:2])
    if kind and n != 'lower':   # the lower columns stand on the wells, below, not wherever a grid crosses a room
        for lx in np.arange(math.ceil(min(xs) / grid) * grid, max(xs), grid):
            for ld in np.arange(math.ceil(min(ds) / grid) * grid, max(ds), grid):
                x, d = at_(lx, ld)
                if inside((x, d), ring) and not any(inside((x, d), r) for r in earlier) and all(beside(n, *at_(lx + a, ld + b)) for a, b in ((2.3, 0), (-2.3, 0), (0, 2.3), (0, -2.3))) and not any(inside((x, d), h) for h in FLOOR_HOLES[n] + LID_HOLES[n]) and not near_stair(n, x, d, 3.0) and not near_fare(n, x, d, .85 if n == 'hall42' else 1.15, True) and not (n == 'hall42' and near_mural(x, d)):
                    here = 'dark_steel' if n == 'hall42' and 47 < x < 68 and d < 64 else 'round_cream' if n == 'hall42' and mural_at(x, d) else kind
                    draw_column(Place(room, x, d, HIGH[n](x, d), turn), 4.02 if n == 'hall42' and mural_at(x, d, 3.4) else clear, n, here, wide, int(abs(lx + ld)) % 2 if here not in ('round', 'round_cream', 'dark_steel') else None,
                        int(abs(lx * 3 + ld)) % 4 if int(abs(lx + ld * 2)) % 6 == 2 else None); COLUMNS.append((n, float(x), float(d)))
    if n not in ('pa_ramp', 'pa_passage', 'bryant', 'lower'):   # the lower lamps are its own transverse rows, below
        for lx in np.arange((math.floor(min(xs) / grid) + .5) * grid, max(xs), grid):
            for ld in np.arange((math.floor(min(ds) / grid) + .5) * grid, max(ds), grid):
                # Long tube rows in the rebuilt room, Broadway and the 40 St N Q R W hall, two to a
                # bay and nearly the whole bay long. Narrow irt_40 keeps its own fittings, or
                # whole stretches lose theirs to the long rows' ends.
                rows = [(0., o, grid - .7) for o in (-grid / 2 + .58, grid / 2 - .58)] if n in ('hall42', 'upper_bway', 'bmt_40') else [(0., o, grid - .9) for o in (-grid / 4, grid / 4)] if n == 'north_ent' else [(o, 0., grid / 2 - .25) for o in (-grid / 4, grid / 4)]
                for ox, od, ln in rows:
                    q = at_(lx + ox, ld + od)
                    for ln in (ln, ln * .55) if n in ('hall42', 'upper_bway', 'bmt_40') else (ln,):   # a narrow stretch gets a shorter tube, never none
                        if all(inside(at_(lx + ox + k, ld + od), ring) and not any(inside(at_(lx + ox + k, ld + od), r) for r in earlier + lid + SHAFTS[n]) for k in (-ln / 2 + .2, 0, ln / 2 - .2)) and not near_stair(n, *q, .1):
                            drop = .42 if n == 'north_ent' else .22; HALL_LAMPS.append((n, q)); lamp(Place(room, *q, HIGH[n](*q), turn), 0, 0, clear - drop, clear, True, ln); break
    built.append(n)

# Where two halls of different heights meet, the taller one looks at a bulkhead, not into the void over the lower
# ceiling. The owner of a spot is the first ring that covers it, because that is whose ceiling got drawn there, so
# walking every ring edge and asking who owns each side finds the seams the slabs really made.
def bulkheads():
    order, seen = HALLS, []
    owner = lambda sheet, q: next((n for n in order if PLAN.sheet[n] == sheet and inside(q, RING[n])), None)
    for n in order:
        for a, b in pairs(RING[n]):
            ln = math.dist(a, b)
            if ln < .1: continue
            u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); normal = (-u[1], u[0])
            for s, t in cuts(0, ln, .6):
                m = (a[0] + u[0] * (s + t) / 2, a[1] + u[1] * (s + t) / 2)
                o1 = owner(PLAN.sheet[n], (m[0] + normal[0] * .22, m[1] + normal[1] * .22))
                o2 = owner(PLAN.sheet[n], (m[0] - normal[0] * .22, m[1] - normal[1] * .22))
                if not o1 or not o2 or o1 == o2 or any(math.dist(m, q) < .28 for q in seen): continue
                h1, h2 = HIGH[o1](*m) + CLEAR[o1], HIGH[o2](*m) + CLEAR[o2]
                if abs(h1 - h2) < .04: continue
                seen.append(m); p, q = (a[0] + u[0] * s, a[1] + u[1] * s), (a[0] + u[0] * t, a[1] + u[1] * t)
                if plugs(o1, p, q) or plugs(o2, p, q): continue
                hi, lo, tall = max(h1, h2), min(h1, h2), o1 if h1 > h2 else o2
                # upright is seen from its right, which is the -normal side of p to q
                p, q = (q, p) if h1 > h2 else (p, q); room = room_of(tall)
                upright(room, p, q, lo + .07, hi, FACE[tall][6], 16); upright(room, p, q, lo, lo + .07, 'ts_charcoal', 12)
bulkheads()
# The bay grid skips a lamp wherever its ends would clip a ring or a hole, and a narrow
# end of a hall could lose every lamp that way. The east end of 40 St came out pitch
# black, with a black corner in the 41 St hall for the same reason. Any drawn floor
# with no lamp within four and a half metres gets one of its own now.
for n in HALLS:
    if n in ('pa_ramp', 'pa_passage', 'bryant', 'lower'): continue
    room, ring, clear = room_of(n), RING[n], CLEAR[n]; f = frame_of(n, room); local = [f.back(*q) for q in ring]
    xs, ds = [q[0] for q in local], [q[1] for q in local]
    for lx in np.arange(min(xs), max(xs), 1.5):
        for ld in np.arange(min(ds), max(ds), 1.5):
            q = tuple(f.put(lx, ld)[:2])
            if not inside(q, ring) or any(inside(q, h) for h in FLOOR_HOLES[n] + LID_HOLES[n]) or any(inside(tuple(f.put(lx + k, ld)[:2]), h) for k in (-1.08, 0., 1.08) for h in SHAFTS[n]) or near_stair(n, *q, .4): continue   # the whole trough, not only its middle, stays out of a street shaft
            if any(m == n and math.dist(q, o) < (2.6 if n in ('bmt_40', 'irt_40', 'upper_41') else 4.5) for m, o in HALL_LAMPS): continue
            HALL_LAMPS.append((n, q)); lamp(Place(room, *q, HIGH[n](*q), math.radians(FACE[n][1])), 0, 0, clear - .22, clear, True, 1.9)

# ---- platform frames, with the shuttle kept on its traced curve
def curved(room, pts, h):
    p = np.array(pts, 'f8'); p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); total = cum[-1]
    def centre(s):
        i = min(len(p) - 2, max(0, int(np.searchsorted(cum, s) - 1))); u = (p[i + 1] - p[i]) / (cum[i + 1] - cum[i]); return p[i] + u * (s - cum[i]), u
    def f(q):
        c, u = centre(q[1]); return np.array((c[0] + u[1] * q[0], c[1] - u[0] * q[0], h + q[2]))
    samples = [(s, *centre(s)) for s in np.arange(-20, total + 20, .5)]
    def back(x, d):
        s, c, u = min(samples, key=lambda v: (x - v[1][0]) ** 2 + (d - v[1][1]) ** 2); q = np.array((x, d)) - c
        return float(q[0] * u[1] - q[1] * u[0]), float(s + q @ u)
    return Bent(room, f, back, lambda x, d: h), float(total)
FRAME = {}
for n, (a, b, w, h, _) in S.PLATFORMS.items():
    p, ln = toward(room_of(n), at(a), at(b), lambda x, d, h=h: h); FRAME[n] = p, ln, w
FRAME['shuttle'] = (*curved(ROOMS['ts_shuttle'], [at(p) for p in S.SHUTTLE_LINE], S.SHUTTLE), S.SHUTTLE_WIDE)

def local_box(p, ring):
    q = [p.back(*c[:2]) for c in ring]; return min(c[0] for c in q), max(c[0] for c in q), min(c[1] for c in q), max(c[1] for c in q)
def tile_angle(p, a=0., b=10.):
    u = p.put(0, b)[:2] - p.put(0, a)[:2]; return math.atan2(-u[0], u[1])
OVAL = MAP_HOLES['upper_bway'][0]
def track_roof(n, p, lo, hi, a, b, up):
    """The dark roof over a track, cut by the Broadway well where the well really comes through it."""
    ob = local_box(p, OVAL) if n.startswith('bmt') else None
    if not ob or ob[1] <= lo or ob[0] >= hi or ob[3] <= a or ob[2] >= b: over_track(p, lo, hi, a, b, up); return
    h = float(p.put(0, 0)[2]) + up; holes = [OVAL, *[stair_ring(k) for k, st in STAIR.items() if st.lower == n]]
    slab(p.room, [p.area(lo, hi, a, b), *holes], lambda i: i[0] and not any(i[1:]), lambda x, d: h, 'iron', tile_angle(p), True, 12)
    for d in np.arange(a + .75, b, 1.5):
        if not any(inside(tuple(p.put(q, d)[:2]), r) for q in (lo, (lo + hi) / 2, hi) for r in holes): p.box(lo, hi, d - .06, d + .06, up - .22, up, 'iron', 1, 'h+x+x-', 10)
def end_wall(n, p, x, d, clear):
    """A platform end, with a gap only where a stair really runs through it."""
    spans = [(-x, x)]
    for st in STAIR.values():
        if n not in (st.lower, st.upper): continue
        a, b, c, e = local_box(p, st.p.area(st.x0, st.x1, 0, st.ln))
        if c - .1 < d < e + .1: spans = [q for s, t in spans for q in ((s, min(t, a)), (max(s, b), t)) if q[1] - q[0] > .05]
    for a, b in spans:
        wall(p, *(((a, d), (b, d)) if d else ((b, d), (a, d))), clear + .16, 'iron')
        if b - a > 2.0:   # a shut service door explains the end; a lit tile plug doesn't
            c = (a + b) / 2; off = -.035 if d else .035
            p.quad((c - .48, d + off, 0), (.96 if d else -.96, 0, 0) if d else (.96, 0, 0), (0, 0, 2.14), 'ts_charcoal', ((0, 1), (1.2, 0), (0, -2.68)), 20) if d else p.quad((c + .48, d + off, 0), (-.96, 0, 0), (0, 0, 2.14), 'ts_charcoal', ((0, 1), (1.2, 0), (0, -2.68)), 20)
# ---- the shuttle. The walks show a steel arcade, not a centre row of posts: two rows of riveted black
# columns on the old 4.57 m bays, plate girders over them, knee braces up into the ceiling, cream
# panels between the steel, and lamps in every bay. The traced island is 8.6 m wide, narrower than the
# rebuilt room in the walks, so the rows stand 2.88 m from the middle. That leaves the whole middle for
# walking and a metre and a quarter between a column and the yellow edge for boarding, and a column
# that would stand in either west flight is left out while its girder carries on over the stair.
SHUTTLE_ROW = 2.88
SHUTTLE_COLUMNS, SHUTTLE_PLATES = [], []
def shuttle_bays():
    return [7.0 + 4.57 * i for i in range(21)]
def shuttle_lamp(p, x, d, ln, across=False):
    """A slim suspended strip with the diffuser showing, not a trough. The old troughs threw everything
    down and kept the cream ceiling in the dark, which is why the floor measured three times its
    ceiling. These spill a little of their light up round the spine, the way the strips in the walks do."""
    a, b = (ln / 2, .027) if across else (.027, ln / 2); p.box(x - a, x + a, d - b, d + b, 2.830, 2.905, 'lamp', 1, '', 10)
    a, b = (ln / 2 - .07, .016) if across else (.016, ln / 2 - .07); p.box(x - a, x + a, d - b, d + b, 2.905, 2.965, 'ts_charcoal', .8, 'h+', 10)
    for s in (-1, 1):
        q = (x + s * ln / 2, d) if across else (x, d + s * ln / 2); p.box(q[0] - .045, q[0] + .045, q[1] - .045, q[1] + .045, 2.835, 2.960, 'ts_charcoal', .5, '', 10)
        q = (x + s * ln * .36, d) if across else (x, d + s * ln * .36); p.tube((q[0], q[1], 2.96), 'h', .010, .24, 'steel', 5, 8)
def shuttle_roof(p, ln, x, clear):
    plate(p, -x, x, 0, ln + 4.5, clear, LOOK['shuttle'][2], True, den=34)
    # Cream panel runners, a little below the painted panels, so the ceiling is made of something at
    # the distance a player reads it from and not only a picture with seams in it.
    for q in (-1.44, 0., 1.44): p.box(q - .026, q + .026, 0, ln + 2.8, clear - .030, clear, 'ts_cream', 1.2, 'h+', 12)
    for d in np.arange(2.43, ln + 2.0, 1.523):
        if min(abs(d - b) for b in shuttle_bays()) < .30: continue
        for a, b in ((-x, -SHUTTLE_ROW - .20), (-SHUTTLE_ROW + .20, SHUTTLE_ROW - .20), (SHUTTLE_ROW + .20, x)):
            p.box(a, b, d - .026, d + .026, clear - .030, clear, 'ts_cream', 1.2, 'h+', 12)
    for sign in (-1, 1):
        q = sign * SHUTTLE_ROW
        p.box(q - .016, q + .016, 1.5, ln + 2.8, 2.82, clear, 'ts_charcoal', 1.2, 'h+', 16)   # the girder web
        p.box(q - .18, q + .18, 1.5, ln + 2.8, 2.775, 2.82, 'ts_charcoal', 1.2, 'h+', 16)     # and its bottom flange
        for d in np.arange(4.715, ln + 2.4, 2.285): p.box(q - .15, q + .15, d - .013, d + .013, 2.82, clear - .03, 'ts_charcoal', .8, 'h+', 12)
        for d in np.arange(2.0, ln + 2.6, .46):   # rivet heads down the face of the web the platform sees
            for z in (2.905, 3.105): p.box(*sorted((q - sign * .016, q - sign * .036)), d - .013, d + .013, z - .013, z + .013, 'ts_charcoal', .3, '', 6)
        p.tube((sign * 2.57, .5, 3.095), 'd', .021, ln + 2.3, 'iron', 6, 8); p.tube((sign * 2.48, .5, 3.045), 'd', .013, ln + 2.3, 'iron', 5, 8)
        for d in shuttle_bays(): p.tube((sign * 2.53, d + .8, 3.06), 'h', .008, .14, 'steel', 4, 8)
    for d in [2.43, *shuttle_bays(), ln + 2.55]:
        # Only outside the girders. Between them the cream panels run flat in the walks, and the
        # knee braces disappear up into them, so a black beam across every bay was our invention.
        for a, b in ((-x, -SHUTTLE_ROW), (SHUTTLE_ROW, x)):
            p.box(a, b, d - .014, d + .014, 2.94, clear, 'ts_charcoal', 1.2, 'h+x+x-', 14)
            p.box(a, b, d - .10, d + .10, 2.905, 2.94, 'ts_charcoal', 1.2, 'h+x+x-', 14)
    # Two strips a bay, clear of the braces at the columns, or the cream between one strip and the
    # next came out in dark bands. The edge strips run the other way, over the yellow edge.
    for d in np.arange(3.57, ln + 1.0, 2.285): shuttle_lamp(p, 0, float(d), 4.40, True)
    for d in np.arange(4.715, ln + 1.0, 4.57):
        for sign in (-1, 1): shuttle_lamp(p, sign * 3.78, float(d), 2.70)
def shuttle_column(p, sign, d, i):
    x = sign * SHUTTLE_ROW; SHUTTLE_COLUMNS.append((sign, float(d)))
    p.box(x - .21, x + .21, d - .19, d + .19, 0, .032, 'ts_charcoal', .7, 'h-', 14)
    p.box(x - .18, x + .18, d - .16, d + .16, .032, .10, 'ts_charcoal', .7, 'h-', 14)
    for s in (-1, 1):
        p.box(x - .17, x + .17, *sorted((d + s * .112, d + s * .14)), .03, 2.78, 'ts_charcoal', 1, 'h+h-', 24)
        for z in np.arange(.30, 2.70, .145):
            for o in (-.105, .105): p.box(x + o - .011, x + o + .011, *sorted((d + s * .14, d + s * .150)), z - .011, z + .011, 'ts_charcoal', .3, '', 6)
    p.box(x - .014, x + .014, d - .112, d + .112, .03, 2.78, 'ts_charcoal', 1, 'h+h-d+d-', 24)
    for a in (-1, 1):
        for b in (-1, 1): p.box(x + a * .048 - .031, x + a * .048 + .031, d + b * .082 - .030, d + b * .082 + .030, .03, 2.78, 'ts_charcoal', .8, 'h+h-', 16)
    p.box(x - .22, x + .22, d - .20, d + .20, 2.73, 2.785, 'ts_charcoal', .7, '', 14)
    p.box(x - .13, x + .13, d - .016, d + .016, 2.20, 2.60, 'ts_charcoal', .8, '', 14)   # the gusset the braces land on
    p.rod((x, d, 2.27), (x - sign * .88, d, 3.04), .038, 'ts_charcoal', 6, 12)
    p.rod((x, d, 2.27), (x + sign * .78, d, 2.98), .034, 'ts_charcoal', 6, 12)
    if i % 4 == 2: SHUTTLE_PLATES.append((sign, float(d)))
    else:
        for s in (-1, 1):
            p.quad((x + s * .15, d + s * .166, 1.62), (-s * .30, 0, 0), (0, 0, .42), 'plates', ((0, i % 2 / 4 + .25), (1, 0), (0, -.25)), 50)
            if i % 6 == 3: p.quad((x + s * .118, d + s * .168, 1.16), (-s * .236, 0, 0), (0, 0, .355), 'notice', (((i + (s > 0)) % 4 / 4, 1), (.25, 0), (0, -1)), 50)
    block(p, x - .20, x + .20, d - .17, d + .17, 'shuttle')
def shuttle_lean(p, d):
    """The stainless leaning rails that took the wooden benches away: two bars, so either side can use
    one, with nothing to sit on and the whole platform still to walk round them."""
    for x in (-.24, .24):
        p.rod((x, d - 1.65, 1.02), (x, d + 1.65, 1.02), .027, 'brushed', 9, 12)
        for e in (-1.35, 1.35):
            p.rod((x, d + e, .02), (x, d + e, 1.02), .021, 'brushed', 8, 12); p.tube((x, d + e, 0), 'h', .090, .020, 'steel', 10, 10)
    for e in (-1.65, 1.65): p.rod((-.24, d + e, 1.02), (.24, d + e, 1.02), .024, 'brushed', 8, 12)
    for e in (-1.35, 1.35): p.rod((-.24, d + e, .18), (.24, d + e, .18), .013, 'brushed', 7, 10)
    block(p, -.31, .31, d - 1.72, d + 1.72, 'shuttle')
def shuttle_railing(p, pts):
    """Black iron rails of the kind round the west track ends in the walks: a heavy top bar, three bars
    under it, and posts with ball tops, rather than the stainless tube of a stair well."""
    for (x, d), (x2, d2) in zip(pts, pts[1:]):
        for z, r in ((1.08, .025), (.82, .014), (.56, .014), (.30, .014)): p.rod((x, d, z), (x2, d2, z), r, 'iron', 7, 10)
        n = max(1, round(math.hypot(x2 - x, d2 - d) / 1.15))
        for i in range(n + 1):
            qx, qd = x + (x2 - x) * i / n, d + (d2 - d) * i / n
            p.tube((qx, qd, 0), 'h', .029, 1.13, 'iron', 8, 10); p.tube((qx, qd, 1.13), 'h', .048, .055, 'iron', 8, 8); p.tube((qx, qd, 0), 'h', .086, .025, 'iron', 10, 8)
def shuttle_door(p, x, d, wide=.95, slope=0.):
    """A dark service door in a wall that faces back down the platform, with its window, louver, kick
    plate and handle. slope is how far the wall moves along the platform for every metre across it."""
    def face(x0, x1, z0, z1, m, off=0.):
        p.quad((x0, d + slope * (x0 - x) - off, z0), (x1 - x0, slope * (x1 - x0), 0), (0, 0, z1 - z0), m, ((0, 1), ((x1 - x0) / .8, 0), (0, -(z1 - z0) / .8)), 22)
    face(x - wide / 2 - .075, x + wide / 2 + .075, 0, 2.22, 'dark', .018); face(x - wide / 2, x + wide / 2, .025, 2.14, 'ts_charcoal', .040)
    face(x - .165, x + .165, 1.44, 1.94, 'dark', .056); face(x - wide / 2 + .035, x + wide / 2 - .035, .035, .29, 'steel', .056)
    for z in np.arange(.40, .74, .072): face(x - .29, x + .29, float(z), float(z) + .026, 'dark', .058)
    for z in (.35, 1.05, 1.90): face(x - wide / 2 - .02, x - wide / 2 + .055, z, z + .13, 'steel', .065)
    q = x + wide / 2 - .14; p.rod((q, d + slope * (q - x) - .105, .90), (q, d + slope * (q - x) - .105, 1.14), .015, 'brushed', 7, 10)
def shuttle_portal(p, sign):
    """Where a shuttle track goes into the tunnel at the east end: a tiled bulkhead with one dark hole
    the train fits through, instead of a lit track running on past the passage to nothing. The hole is
    measured off the cars, and the signal the game stands past the platform stays in front of it."""
    d, c = 100.9, sign * 5.76; a, b = sorted((sign * 8.42, -3.45 if sign < 0 else 4.28)); lo, hi = max(a, c - 1.75), min(b, c + 1.75)
    spans = [(q, r, -1.15, 3.36) for q, r in ((a, lo), (hi, b)) if r - q > .03] + [(lo, hi, 2.92, 3.36)]
    for x0, x1, z0, z1 in spans:
        for lo_, hi_, m in ((z0, min(z1, 0.), 'iron'), (max(z0, 0.), z1, LOOK['shuttle'][1])):
            if hi_ - lo_ < .02: continue
            uv = ((x0 / BAY, 1 - lo_ / TILE), ((x1 - x0) / BAY, 0), (0, -(hi_ - lo_) / TILE)) if m != 'iron' else ((x0 / 3, 1), ((x1 - x0) / 3, 0), (0, -(hi_ - lo_) / 3))
            p.quad((x0, d, lo_), (x1 - x0, 0, 0), (0, 0, hi_ - lo_), m, uv, 18)
            p.quad((x1, d + .20, lo_), (x0 - x1, 0, 0), (0, 0, hi_ - lo_), 'iron', ((x0 / 3, 1), ((x1 - x0) / 3, 0), (0, -(hi_ - lo_) / 3)), 10)
    for q in (lo, hi): p.box(q - .095, q + .095, d - .06, d + .26, -1.15, 3.02, 'ts_charcoal', 1, '', 14)
    p.box(lo - .14, hi + .14, d - .09, d + .29, 2.92, 3.15, 'ts_charcoal', 1.2, '', 14)
    for q in np.arange(lo + .22, hi, .38): p.box(q - .018, q + .018, d - .125, d - .09, 3.015, 3.055, 'ts_slate', .3, '', 6)
    for q in np.arange(-.7, 2.9, .46):
        for x in (lo, hi): p.box(x - .018, x + .018, d - .095, d - .06, q - .018, q + .018, 'ts_slate', .3, '', 6)
def shuttle_ends(p, ln, x):
    # West, the two flights and the first doors take nearly all of both edges, and the trains come in
    # that way, so the iron rails go round the platform stubs that are really there: across the end
    # between the flights, and round the south track end as far as the first door. East of the last
    # door both edges are railed to the passage, which is where a player would otherwise walk off.
    shuttle_railing(p, [(-3.55, .28), (-.18, .28)]); shuttle_railing(p, [(2.95, .28), (4.02, .28), (4.02, 3.30)])
    # Iron round the old track ends in the hall as well, so they read as closed off
    # rather than an open pit beside the gates.
    for e in (-4.02, 4.02):
        shuttle_railing(p, [(e, -5.8), (e, .28)])
    shuttle_railing(p, [(-8.2, -5.8), (-4.02, -5.8)]); shuttle_railing(p, [(4.02, -5.8), (8.2, -5.8)])
    block(p, -3.55, -.18, .05, .45, 'shuttle'); block(p, 2.95, 4.3, .05, .45, 'shuttle'); block(p, 3.94, 4.3, .28, 3.30, 'shuttle')
    shuttle_railing(p, [(-4.02, 93.8), (-4.02, 99.3), (-3.30, 99.3)]); shuttle_railing(p, [(4.02, 93.8), (4.02, 99.25)])
    block(p, -4.3, -3.94, 93.8, 99.4, 'shuttle'); block(p, 3.94, 4.3, 93.8, 99.4, 'shuttle'); block(p, -4.3, -3.30, 99.1, 99.55, 'shuttle')
    for sign in (-1, 1): shuttle_portal(p, sign)
    p.quad((-4.3, 99.35, 0), (.98, 0, 0), (0, 0, 3.2), LOOK['shuttle'][1], ((0, 1), (.98 / BAY, 0), (0, -3.2 / TILE)), 26)
    p.quad((-3.32, 99.55, 0), (-.98, 0, 0), (0, 0, 3.2), 'iron', ((0, 1), (.4, 0), (0, -1)), 12)
    shuttle_door(p, -3.82, 99.35, .76)
    # The tiled wall where the Bryant Park passage narrows, which is the east wall a player meets.
    for q in (1.35, 2.75): shuttle_door(p, q, 103.14 - .102 * (q - .27), slope=-.102)

INNER = {'irt_down': 1, 'irt_up': -1, 'bmt_down': 1, 'bmt_up': -1}
def track_runs(n, p, lo, hi, a, b):
    """The 1 2 3 levels are squeezed over the lower rooms: a full-depth track there put its
    ties and rails at head height in the corridor, a black grid through the boards. Where a
    track crosses those rooms its invert shallows to just over their ceiling instead, dark
    bed, ties and steel and all, and goes back to full depth either side."""
    if not n.startswith('irt'): return [(a, b, -1.15)]
    over = lambda d: any(inside(tuple(p.put(x, d + o)[:2]), RING['lower']) for x in np.arange(lo, hi + .01, .5) for o in (-.6, 0., .6))
    cuts_, state = [a], over(a)
    for d in np.arange(a + .25, b, .25):
        if over(float(d)) != state: cuts_.append(float(d)); state = not state
    cuts_.append(b)
    return [(q, r, S.LOWER + CLEAR['lower'] + .04 - S.IRT if over((q + r) / 2) else -1.15) for q, r in zip(cuts_, cuts_[1:]) if r - q > .05]
for n, (p, ln, w) in FRAME.items():
    clear, x = CLEAR[n], w / 2; floor_holes = [local_box(p, r) for r in FLOOR_HOLES[n]]; lid_holes = [local_box(p, r) for r in LID_HOLES[n]]
    if n == 'shuttle':
        # The west end is cut by the two diagonal flights themselves. A rectangle round either one took most of
        # the platform with it. The east end runs on to the Bryant Park passage, which started 2.5 m past it.
        slab(p.room, [p.area(-x + .62, x - .62, 0, 14.), *FLOOR_HOLES[n]], lambda i: i[0] and not any(i[1:]), HIGH[n], LOOK[n][0], tile_angle(p, 0, 14.))
        plate(p, -x + .62, x - .62, 14., ln, 0, LOOK[n][0]); plate(p, -x, x, ln, ln + 2.8, 0, LOOK[n][0]); walk(p, -x, x, 0, ln + 2.8, n)
    else:
        plate(p, -x + .62, x - .62, 0, ln, 0, LOOK[n][0], holes=floor_holes); walk(p, -x, x, 0, ln, n)
        for a, b in ((-15., 0.), (ln, ln + 15.)):
            plate(p, -x, x, a, b, -.02, 'dark', den=6)   # the same strip past the ends, where nobody goes, roofed and capped with the tracks
            h = float(p.put(0, 0)[2]) + clear + .16
            slab(p.room, [p.area(-x, x, a, b), *(st.p.area(st.x0, st.x1, 0, st.ln) for st in STAIR.values() if n in (st.lower, st.upper))], lambda i: i[0] and not any(i[1:]), lambda x, d: h, 'iron', tile_angle(p), True, 8)
            d_ = a if a < 0 else b; wall(p, *(((x, d_), (-x, d_)) if d_ < 0 else ((-x, d_), (x, d_))), clear + .16, 'dark', low=-1.15, den=6)
    for a, b in cuts(0, ln, .93 if n == 'shuttle' else 3.72):
        for e in (-x, x - .62):
            if n == 'shuttle' and any(st.x0 - .05 < c[0] < st.x1 + .05 and 0 < c[1] < st.ln for st in STAIR.values() if st.upper == n for c in (st.p.back(*p.put(e + u, v)[:2]) for u in (0., .31, .62) for v in (a, (a + b) / 2, b))): continue   # the yellow strip stops round a flight, not only at its middle
            p.quad((e, a, .004), (.62, 0, 0), (0, b - a, 0), 'tactile', ((0, a / 1.24), (1, 0), (0, (b - a) / 1.24)))
    for k, st in STAIR.items():
        if st.upper == n: PLAN.block(n, st.p.area(st.x0, st.x1, OPENING[k][0], max(OPENING[k][0], st.ln - .55)), 0.)
    # Only a stair leaving a platform cuts its roof. One arriving from below comes up under a ceiling that is
    # still there. The Broadway well is the other real cut, patched back to its traced ring round the stair in it.
    ob = local_box(p, OVAL) if n.startswith('bmt') else None; patch = bool(ob and ob[0] < x and ob[1] > -x and ob[2] < ln and ob[3] > 0)
    hung = len(p.room.q)
    if n == 'shuttle': shuttle_roof(p, ln, x, clear)
    else: roof(p, w, 0, ln, clear, LOOK[n][2], holes=lid_holes + ([ob] if patch else []), lamps=(('edge', 3.9), ('middle', 2.4)))
    if n == 'seven':
        # The 7 is deep and its ceiling is mostly plant: a bundle each side of the middle lamps, a tray
        # over the columns, sprinkler drops and junction boxes, all stopping where a stair comes through.
        for sx in (-1, 1):
            for o, r, m in ((1.45, .062, 'ts_cream'), (1.60, .036, 'steel'), (1.70, .027, 'ts_cream'), (2.35, .045, 'steel'), (2.47, .026, 'ts_cream')):
                for a, b in cuts(0, ln, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                    over(sx * o - .1, sx * o + .1, a, b, lid_holes) or p.tube((sx * o, a, clear - .24 - r), 'd', r, b - a, m, 7, 8)
            for a, b in cuts(0, ln, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                if over(sx * 1.95 - .16, sx * 1.95 + .16, a, b, lid_holes): continue
                p.box(*sorted((sx * 1.82, sx * 2.08)), a, b, clear - .32, clear - .28, 'ts_charcoal', 1.2, 'h+', 8)
                for o in (1.82, 2.065): p.box(*sorted((sx * o, sx * (o + .015))), a, b, clear - .32, clear - .23, 'steel', 1.2, 'h+h-', 8)
            for d in np.arange(2.2, ln - 1, 3.6):
                if over(sx * 1.45 - .2, sx * 1.45 + .2, d - .2, d + .2, lid_holes): continue
                p.tube((sx * 1.58, d, clear - .36), 'h', .009, .36, 'steel', 4, 8); p.tube((sx * 1.45, d + 1.8, clear - .58), 'h', .012, .26, 'steel', 5, 8); p.box(sx * 1.45 - .04, sx * 1.45 + .04, d + 1.76, d + 1.84, clear - .61, clear - .58, 'dark', .4, '', 8)
            for d in np.arange(5., ln - 3, 9.):
                over(sx * 1.95 - .2, sx * 1.95 + .2, d - .3, d + .3, lid_holes) or (p.box(sx * 1.95 - .12, sx * 1.95 + .12, d - .20, d + .20, clear - .50, clear - .30, 'steel', .7, 'h+', 10), p.tube((sx * 1.95, d, clear - .68), 'h', .014, .18, 'dark', 5, 8))
        for d in np.arange(7., ln - 4, 9.14):
            if not over(-2.6, 2.6, d - .2, d + .2, lid_holes):
                for o, r in ((0, .040), (.11, .026)): p.tube((-2.6, d + o, clear - .42 - r), 'x', r, 5.2, 'ts_cream' if not o else 'steel', 7, 8)
    OVERHEAD.append((p.room, hung, len(p.room.q)))
    if patch:
        h = float(p.put(0, 0)[2]) + clear
        slab(p.room, [p.area(max(-x, ob[0]), min(x, ob[1]), max(0., ob[2]), min(ln, ob[3])), OVAL, *[p.area(*r) for r in lid_holes]], lambda i: i[0] and not any(i[1:]), lambda x, d: h, LOOK[n][2], tile_angle(p), True, 34)
    for sgn in (-1, 1):
        inner = INNER.get(n) == sgn; far = sgn * (x + (3.3 if n.startswith('irt') and inner else 4.0 if inner else 4.1)); lo, hi = sorted((sgn * x, far))
        track_roof(n, p, lo, hi, -6 if n == 'shuttle' else -15, ln + 15, clear + .16)
        for a, b, low in track_runs(n, p, lo, hi, -6 if n == 'shuttle' else -15, ln + 15):
            bed(p, lo, hi, sgn * (x + (1.63 if n.startswith('bmt') else 1.46)), a, b, sgn, bway=n.startswith('bmt'), low=low)
            lip(p, sgn * x, sgn, max(a, 0) if n == 'shuttle' else a, min(b, ln + 2.8) if n == 'shuttle' else b, clear, low)
            inner or track_wall(p, far, sgn, a, b, clear + .16, LOOK[n][1], tab=TABLET[n], post=LOOK[n][3], low=low)
        [cap(p, lo, hi, q, way, clear + .16) for q, way in ((ln + 15, 1), (-15, -1))]
        if n != 'shuttle':
            # A dark bulkhead with one train-sized hole, 8 m past each end. The signal
            # stands in front of it, and the lit track wall stops reading as a room.
            c = sgn * (x + (1.63 if n.startswith('bmt') else 1.46))
            for d, way in ((-8., -1), (ln + 8., 1)):
                for a, b, lo_, hi_ in ((lo, c - 1.75, -1.15, clear + .16), (c + 1.75, hi, -1.15, clear + .16), (c - 1.75, c + 1.75, 2.92, clear + .16)):
                    if b - a > .03 and hi_ - lo_ > .03:
                        q = ((a, d, lo_), (b - a, 0, 0)) if way > 0 else ((b, d, lo_), (a - b, 0, 0))
                        p.quad(q[0], q[1], (0, 0, hi_ - lo_), 'iron', ((a / 3, 1), ((b - a) / 3, 0), (0, -(hi_ - lo_) / 3)), 10)
                for q in (c - 1.75, c + 1.75): p.box(q - .09, q + .09, d - .08, d + .08, -1.15, 3.0, 'ts_charcoal', 1, '', 12)
    if n == 'shuttle': plate(p, -x, x, ln + 2.8, ln + 15, -.02, 'dark', den=6); shuttle_ends(p, ln, x)
    else: end_wall(n, p, x, ln, clear); end_wall(n, p, x, 0., clear)
    if n == 'shuttle':
        for i, q in enumerate(shuttle_bays()):
            for sgn in (-1, 1):
                if not near_stair(n, *p.put(sgn * SHUTTLE_ROW, q)[:2], .85): shuttle_column(p, sgn, q, i)
    for i, q in enumerate(np.arange(5.7, ln - 3, 4.57) if n != 'shuttle' else []):
        # A column keeps clear of the whole flight, not just the hole in the roof over the top of it.
        if not near_stair(n, *p.put(0, q)[:2], 2.2) and all(abs(q - t) > 1.1 for t in [*np.arange(28, ln, 48.), *np.arange(18, ln, 44.)]): draw_column(Place(p.room, *p.put(0, q)[:2], float(p.put(0, q)[2]), math.radians(p.heading(q))), clear, n, 'bway' if n.startswith('bmt') else 'green', .15, i % 2, i % 4 if i % 6 == 2 else None)
    for i, q in enumerate(np.arange(16., ln - 8, 27.4)):
        # A bench in the middle of the platform here and there, a bin by it, and seats people can actually use.
        q = next((float(q + o) for o in (0, 3, -3, 6, -6, 9, -9) if 8 < q + o < ln - 8 and not near_stair(n, *p.put(0, q + o)[:2], 4.0)), None)
        if q is None: continue
        if n == 'shuttle': shuttle_lean(p, float(q))
        else: prop(p, 'bench', 0, float(q), n, foot=(.65, 2.4))
        prop(p, 'bin', 1.15 if n == 'shuttle' else .75, float(q + 2.7 if n == 'shuttle' else q + 1.7), n, foot=(.6, .6)); prop(p, 'dome_cam', 0, float(q), n, h=clear - .06)  # a station camera over every platform, as there is
        for k in (-.9, -.3, .3, .9) if n != 'shuttle' else ():
            for s_ in (-1, 1): PLAN.spot(f'stool {n} @ ' + ' '.join(f'{c:.3f}' for c in (p.put(s_, q)[:2] - p.put(0, q)[:2])), n, *p.put(s_ * .25, q + k)[:2])
    # A clock or a name board that lands on a flight goes, rather than hanging in the stair somebody is reading
    # the Exit board over. The flights that turned round moved their feet into two of these spots.
    # Live cases in times_sq_signs.py, the shuttle included now.
    name = long_board(3.2, '|', 'Times Sq-42 St', '|')
    for q in np.arange(18, ln - 8, 44.):
        if n == 'shuttle': sign(p, 0, q, name, name, clear, 2.18, None, 3.2)

# The main hall and the shuttle are one concourse, but their surveyed rings stop a few metres apart round the
# track ends. The strip between them gets the hall's floor and ceiling, cut by both rings and by both flights.
p, ln, w = FRAME['shuttle']; strip = [p.area(-9., 9., -11., 7.), RING['hall42'], RING['shuttle'], *(STAIR[k].p.area(STAIR[k].x0 - .1, STAIR[k].x1 + .1, 0, STAIR[k].ln) for k in ('shuttle_w1', 'shuttle_w2'))]
slab(ROOMS['ts_upper'], strip, lambda i: i[0] and not any(i[1:]), lambda x, d: S.UPPER, LOOK['hall42'][0], tile_angle(p, 0, 14.))
slab(ROOMS['ts_upper'], strip[:3], lambda i: i[0] and not any(i[1:]), lambda x, d: S.UPPER + CLEAR['hall42'], LOOK['hall42'][2], tile_angle(p, 0, 14.), True, 26)

def aprons(st, room):
    """A little drawn floor where a flight lands, under the slab if the surveyed ring already has it. A landing
    from LANDINGS also gets its ceiling, a lamp, and walls on every side where the plan has no floor beyond it,
    so the alcove reads as part of the hall rather than a hole cut in its wall."""
    p = st.stand(room)
    for a, b, h, m in ((-.6, 0., 0., LOOK[st.lower][0]), (st.ln, st.ln + .8, st.up, LOOK[st.upper][0] if st.upper in LOOK else LOOK[st.lower][0])):
        p.quad((st.x0, a, h - .006), (st.x1 - st.x0, 0, 0), (0, b - a, 0), m, ((0, 0), ((st.x1 - st.x0) / 4.5, 0), (0, (b - a) / 4.5)), 24)
    for (a, b, h, zone, top), deep in zip(((-LANDINGS.get(st.name, (0., 0.))[0], 0., 0., st.lower, False),
            (st.ln, st.ln + LANDINGS.get(st.name, (0., 0.))[1], st.up, st.upper, True)), LANDINGS.get(st.name, (0., 0.))):
        if not deep: continue
        x0, x1, clear = st.x0 - LANDING_WIDE, st.x1 + LANDING_WIDE, CLEAR[zone]
        p.quad((x0, a, h - .007), (x1 - x0, 0, 0), (0, b - a, 0), LOOK[zone][0], ((0, 0), ((x1 - x0) / 4.5, 0), (0, (b - a) / 4.5)), 24)
        p.quad((x0, b, h + clear + .006), (x1 - x0, 0, 0), (0, a - b, 0), LOOK[zone][2], ((0, 0), ((x1 - x0) / 3, 0), (0, (b - a) / 3)), 26)
        floor_at = lambda q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[zone]]
        base = st.h1 if top else st.h0
        for x, way, out in ((x0, 1, -1), (x1, -1, 1)):
            for s, t in cuts(a, b, .6):
                # A finger of surveyed floor beside the landing is not an opening. The hall has to
                # carry on past the wall line before this side stays open, or the alcove looks into void.
                if not all(floor_at(st.p.put(x + out * k, (s + t) / 2)[:2]) for k in (.4, 1.1)): upright(room, *(tuple(st.p.put(x, d)[:2]) for d in (s, t)[::way]), base, base + clear, LOOK[zone][1], 28)
        far, out = (b, .4) if top else (a, -.4)
        for s, t in cuts(x0, x1, .6):
            if not floor_at(st.p.put((s + t) / 2, far + out)[:2]):
                q = [tuple(st.p.put(x, far)[:2]) for x in (s, t)]; upright(room, *(q if top else q[::-1]), base, base + clear, LOOK[zone][1], 28)
        # The shoulders where the wider landing meets the flight. Without them the alcove has a
        # hole into the void beside the shaft at each corner of the end step.
        shoulder, out = (a, -.4) if top else (b, .4)
        for lo, hi in ((x0, st.x0), (st.x1, x1)):
            for s, t in cuts(lo, hi, .5):
                if not floor_at(st.p.put((s + t) / 2, shoulder + out)[:2]):
                    q = [tuple(st.p.put(x, shoulder)[:2]) for x in (s, t)]; upright(room, *(q[::-1] if top else q), base, base + clear, LOOK[zone][1], 28)
        lamp(p, 0, (a + b) / 2, h + clear - .28, h + clear, True, 1.9)
def well_top(name, st, room):
    """Where a well or its landing comes up beside the surveyed floor instead of in it: a ceiling over that
    part, and walls from the floor to it round the stretches where the plan has no floor to rail off. The plan
    is the test, because a landing that only the climb put there still has people on it."""
    m, top, end = HOLE[name][0], st.h1 + CLEAR[st.upper], st.ln + .8
    rings = [RING[st.upper]] if st.upper in S.PLATFORMS else [RING[o] for o in RING if PLAN.sheet[o] == PLAN.sheet[st.upper] and o not in S.PLATFORMS]
    slab(room, [st.p.area(st.x0 - .12, st.x1 + .12, m, end), *rings], lambda i: i[0] and not any(i[1:]), lambda x, d: top, LOOK[st.upper][2], tile_angle(st.p, 0, st.ln), True, 26)
    floor_at = lambda q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[st.upper]]
    for x, way, out in ((st.x0, 1, -1), (st.x1, -1, 1)):
        if name.startswith('seven_esc') and x == st.x1: continue   # the fixed stair is that side of the well, not a bulkhead
        for a, b in cuts(max(0., m - 1.5), end, .8):
            if floor_at(st.p.put(x + out * .4, (a + b) / 2)[:2]): continue
            upright(room, *(st.p.put(x, d)[:2] for d in (a, b)[::way]), st.h1, top, LOOK[st.upper][1], 28)
    for a, b in cuts(st.x0, st.x1, .6):
        if not floor_at(st.p.put((a + b) / 2, end + .4)[:2]): upright(room, tuple(st.p.put(a, end)[:2]), tuple(st.p.put(b, end)[:2]), st.h1, top, LOOK[st.upper][1], 28)
    if not floor_at(st.p.put(0, m - .4)[:2]): upright(room, tuple(st.p.put(st.x1, m)[:2]), tuple(st.p.put(st.x0, m)[:2]), st.h1, top, LOOK[st.upper][1], 28)
def shaft_lamps(name, st, room):
    p, top = st.stand(room), st.h1 + CLEAR[st.upper] - st.h0
    for d in np.arange(OPENING[name][0] + 1.6, st.ln, 4.5): lamp(p, 0, float(d), top - .28, top, True, min(1.9, st.x1 - st.x0 - .4))
def escalator(name, st):
    """One of the 7's long banks, in an open well: two lanes between stainless balustrades, tiled cheeks on
    the platform, shaft walls and rails where it comes up in the hall. The game runs the steps themselves, so this
    draws only the combs, the balustrades and the dark truss under them, and the plan carries one steps line and
    one belt mark per lane, up on the right and down on the left. Both banks rise 11.0 m over 20.0 m."""
    room = room_of(st.lower); p = st.stand(room); x0, x1, ln, up, m = st.x0, st.x1, st.ln, st.up, OPENING[name][0]
    guard(st, st.upper, m, ln); beneath(st, st.lower)
    for a, b in ((x0, -1.44), (-.11, .11), (1.44, x1)): PLAN.block(st.name, st.p.area(a, b, 0., ln), 0.)
    for a, b, way in ((.11, 1.44, 'up'), (-1.44, -.11, 'down')):
        q = p.put((a + b) / 2, 0)
        PLAN.spot(f'steps {up:.2f} {ln:.2f} {way} @ {p.heading(0) % 360:.1f} {st.h0:.2f} {name}', name, q[0], q[1])
        v = p.spin((0, (1 if way == 'up' else -1) * .5 * ln / math.hypot(ln, up), 0))
        PLAN.mark('belt', name, st.p.area(a, b, .2, ln - .2), f'{v[0]:.2f} {v[1]:.2f}')
        for d, z in ((-.85, 0.), (ln, up)): p.box(a, b, d, d + .85, z - .02, z + .012, 'brushed', .7, 'h-', 24)   # comb plates, solid plates rather than a sheet just over the floor
        # Inner decks beside the metre-wide steps, so the wider bank does not leave a dark gap at each skirt.
        for lo, hi in ((a, a + .18), (b - .18, b)): p.quad((lo, 0., .03), (hi - lo, 0, 0), (0, ln, up), 'brushed', ((0, 0), (.2, 0), (0, ln / 1.2)), 18)
        # the dark well under the steps, and the truss under that, so you never see through the bank
        p.quad((a, -.2, -.38), (b - a, 0, 0), (0, ln + .4, up), 'dark', ((0, 0), (1, 0), (0, (ln + .4) / 3)), 10)
        p.quad((a, ln + .2, up - .86), (b - a, 0, 0), (0, -ln - .4, -up), 'iron', ((0, 0), (1, 0), (0, -(ln + .4) / 3)), 10)
        for k in range(1, 8):
            d, z = ln * k / 8, up * k / 8; p.box(a, b, d - .05, d + .05, z - .86, z - .38, 'iron', .8, 'd+d-', 8)
    prof = [(0., 0.), (ln, up)]   # balustrades stop where their plan blocks stop, so the approaches stay exactly as the trips have them
    for lo, hi in ((-1.78, -1.44), (-.11, .11), (1.44, 1.78)):
        for (d, z), (e, w) in zip(prof, prof[1:]):
            for x, way in ((lo, -1), (hi, 1)):
                P, U = ((x, d, z - .25), (0, e - d, w - z)) if way > 0 else ((x, e, w - .25), (0, d - e, z - w))
                p.quad(P, U, (0, 0, 1.12), 'brushed', ((0, 1), ((e - d) / 1.2, 0), (0, -1)), 24)
            p.quad((lo, d, z + .87), (hi - lo, 0, 0), (0, e - d, w - z), 'brushed', ((0, 0), (.3, 0), (0, (e - d) / 1.2)), 18)
            for x in (lo + .05, hi - .05) if lo < 0 < hi else ((lo + hi) / 2,): p.rod((x, d, z + .94), (x, e, w + .94), .042, 'prop_rubber', 8, 12)
        for d, z in (prof[0], prof[-1]): p.tube(((lo + hi) / 2, d, z - .1), 'h', .10, 1.0, 'brushed', 10, 16)
    ceil, above = st.h0 + CLEAR[st.lower], st.h1; d1 = min(ln - .02, max(m, (CLEAR[st.lower] - .12) / st.k)); a, b = x0 - .12, x1 + .12; at_ = lambda x, d: tuple(p.put(x, d)[:2])
    for x, way in ((x0, 1), (x1, -1)):
        run = lambda s, t: [at_(x, d) for d in (s, t)[::way]]
        # The south shaft wall stops where the fixed stair shares the well: west of the ramp
        # stair at the west bank, and past the lower rooms at the east one. A wall the whole
        # way hid each stair from the other side of its own escalator.
        shared = (7., ln) if name == 'seven_esc_w' and x == x1 else (m, 7.) if name == 'seven_esc_e' and x == x1 else None
        for a_, b_, lo, mat, lift in ((m, d1, ceil, 'cream', None), (d1, ln, lambda x, d: st.step(x, d) - .3, LOOK[st.lower][1], st.step)):
            parts = [(a_, b_)]
            if shared: parts = [q for p_, q_ in parts for q in ((p_, min(q_, shared[0])), (max(p_, shared[1]), q_)) if q[1] - q[0] > .03]
            for s_, t_ in parts: upright(room, *run(s_, t_), lo, above, mat, 20 if mat == 'cream' else 32, lift)
    for x, way in ((a, -1), (b, 1)):
        run = lambda s, t: [at_(x, d) for d in (s, t)[::way]]
        upright(room, *run(0, d1), st.h0, lambda x, d: st.step(x, d) + .12, LOOK[st.lower][1], 32); upright(room, *run(d1, ln + .12), st.h0, ceil, LOOK[st.lower][1], 32)
    upright(room, at_(b, ln + .12), at_(a, ln + .12), st.h0, ceil, LOOK[st.lower][1], 32); upright(room, at_(x1, m), at_(x0, m), ceil, above, 'cream', 30)
    for x, out in ((x0 - .06, -1), (x1 + .06, 1)):
        for s, t in cuts(m, ln, 2.):
            q = p.put(x + out * .35, (s + t) / 2)[:2]
            if (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[st.upper]]: railing(room_of(st.upper), at_(x, s), at_(x, t), lambda x, d: st.h1)
    if beside(st.upper, *p.put(0, m - .35)[:2]): railing(room_of(st.upper), at_(x0 - .06, m - .06), at_(x1 + .06, m - .06), lambda x, d: st.h1)
    aprons(st, room); well_top(name, st, room); shaft_lamps(name, st, room)
def open_flight(name, st):
    """The kit's open stair, for the 7 and the lower mezzanine: tiled cheeks, a brow where the ceiling stops,
    shaft walls through the void and rails round the hole in the floor above."""
    room = room_of(st.lower)
    open_stairs(room, room_of(st.upper), st, lambda x, d: st.h0, lambda x, d: st.h0 + CLEAR[st.lower], lambda x, d: st.h1, 'ts_plain_wall' if st.lower == 'lower' else LOOK[st.lower][1], beside=lambda x, d: beside(st.upper, x, d))
    aprons(st, room); well_top(name, st, room); shaft_lamps(name, st, room)
def platform_flight(name, st):
    """A 1 2 3 or N Q R W flight the way the walks meet it. From the platform it is steps, not a box: three yellow
    bands, two centre rails, steel stringers and tube rails over a tiled curb, on posts
    where it has climbed clear of the floor, so the flight can be read from beside its top as well as from its
    foot. The tiled back under the hall keeps a name tablet. Upstairs an enclosed flight is a walled mouth,
    not a railed pit: the hall floor runs over the bottom of it, tile cheeks carry a soffit that slopes with
    the steps from where that floor has to stop, and a DOWNTOWN TRAINS or UPTOWN TRAINS tablet sits on the
    soffit inside the mouth, under the hanging board. The cheeks carry on to the hall ceiling, so a
    bulkhead is read as a tiled wall rather than as a ramp left in the hall. The Broadway flights come up
    in the wells over the tracks, so those keep an open well and its rails instead of a bulkhead."""
    room = room_of(st.lower); p = st.stand(room); x0, x1, ln, k, up = st.x0, st.x1, st.ln, st.k, st.up; w = x1 - x0
    m, hole, ceil, shut = OPENING[name][0], HOLE[name][0], CLEAR[st.lower], name in ENCLOSED; at_ = lambda x, d: tuple(p.put(x, d)[:2])
    beneath(st, st.lower); guard(st, st.upper, hole, ln + .3 if shut else ln)
    treads(p, x0, x1, 0, st.n, up / st.n, run=ln / st.n)
    p.quad((x0, ln, up - .34), (w, 0, 0), (0, -ln, -up), 'ts_cream', ((0, 0), (w / 2, 0), (0, -ln / 3)), 12)   # the underside, so an open side never looks through the flight
    for x in (x0 + .07, x1 - .07): stair_rails(p, x, 0, ln, 0, up)
    for x in (-w / 6, w / 6): rail(p, x, 0, ln, 0, up)
    for x, way in ((x0 - .12, -1), (x1 + .12, 1)):
        run_ = lambda s, t, x=x, way=way: [at_(x, d) for d in (s, t)[::way]]
        upright(room, *run_(0, ln + .12), st.h0, lambda x, d: st.h0 + min(.48, max(.12, st.p.back(x, d)[1] * k + .12)), LOOK[st.lower][1], 30, None, (), .6)
    for x, way in ((x0 - .045, -1), (x1 + .045, 1)):
        upright(room, *[at_(x, d) for d in (0, ln)[::way]], lambda x, d: st.step(x, d) - .40, lambda x, d: st.step(x, d) + .07, 'iron', 20, lambda x, d: st.h0)
        for d in np.arange(2.8, ln - .5, 3.4):
            if k * d > 1.4: p.tube((x, float(d), 0), 'h', .045, k * d - .36, 'iron', 8, 12)
    upright(room, at_(x1 + .12, ln + .12), at_(x0 - .12, ln + .12), st.h0, st.h0 + ceil, LOOK[st.lower][1], 30)
    p.quad((.85, ln + .126, 1.32), (-1.7, 0, 0), (0, 0, .38), 'tablets', ((0, .5), (1, 0), (0, -.25)), 40)
    # The flat part is the underside of the hall slab, so it sits below the hall floor, not in it.
    # Drawn in the same plane it shadowed that floor in the bake and every enclosed flight put a
    # black rectangle in the hall over it, measured at no light at all in the 41 St hall.
    soffit = lambda d: up - .07 if d <= hole else up - .07 + (SOFFIT + .07) * (d - hole) / (ln - hole)
    for x, way in ((x0 + .015, 1), (x1 - .015, -1)):   # tile cheeks inside the shaft, to the floor or the soffit over it
        upright(room, *[at_(x, d) for d in (m, ln)[::way]], lambda x, d: st.step(x, d) - .3,
            lambda x, d: st.h0 + (soffit(st.p.back(x, d)[1]) if shut else up), 'ts_hall_wall', 30, lambda x, d: st.h0, (hole - m,) if shut else (), .55)
    upright(room, at_(x1, m), at_(x0, m), st.h0 + ceil, st.h1, 'ts_hall_wall', 28, lambda x, d: st.h0)   # the cut face of the platform ceiling
    if not shut:
        # Tile walls carry on over the hall floor to its ceiling. The cheeks alone
        # stopped at that floor, so halfway up you looked out over the tracks and
        # a train, and the track roof read as a black slab in the hall.
        if st.upper != 'upper_bway':
            for x, way in ((x0 - .14, 1), (x1 + .14, -1)):
                for a_, b_ in ((m, ln + .8), (ln + .8, m)):
                    upright(room, at_(x, a_), at_(x, b_), lambda x, d: st.step(x, d) - .3, st.h1 + 1.05, 'ts_hall_wall', 30, lambda x, d: st.h0, (), .55)
        for x, out in ((x0 - .06, -1), (x1 + .06, 1)):
            for s, t in cuts(m, ln, 2.):
                if beside(st.upper, *p.put(x + out * .35, (s + t) / 2)[:2]): (bway_railing if st.upper == 'upper_bway' else railing)(room_of(st.upper), at_(x, s), at_(x, t), lambda x, d: st.h1)
        if beside(st.upper, *p.put(0, m - .35)[:2]): (bway_railing if st.upper == 'upper_bway' else railing)(room_of(st.upper), at_(x0 - .06, m - .06), at_(x1 + .06, m - .06), lambda x, d: st.h1)
        aprons(st, room); well_top(name, st, room); shaft_lamps(name, st, room); return
    e, top = ln + .3, up + SOFFIT   # the mouth stands a little proud of the top step, the way a tiled bulkhead does
    if hole - m > .05: p.quad((x0, hole, up - .07), (w, 0, 0), (0, m - hole, 0), 'ts_ceiling_old', ((0, 0), (w / 3, 0), (0, (m - hole) / 3)), 24)
    p.quad((x0, ln, top), (w, 0, 0), (0, hole - ln, up - .07 - top), 'ts_hall_wall', ((0, 0), (w / 4.5, 0), (0, (hole - ln) / 4.5)), 30)
    p.quad((x0, e, top), (w, 0, 0), (0, ln - e, 0), 'ts_hall_wall', ((0, 0), (w / 4.5, 0), (0, (ln - e) / 4.5)), 30)
    # The cheeks go to the hall ceiling, the way the walks have them: a bulkhead that stopped at its own
    # sloped roof read as a ramp somebody had left in the hall, and the soffit belongs inside the mouth.
    lid = up + CLEAR[st.upper]
    for x, way in ((x0 - .12, -1), (x1 + .12, 1)):
        upright(room, *[at_(x, d) for d in (hole, e)[::way]], st.h1, st.h0 + lid, 'ts_hall_wall', 30)
    p.quad((x0 - .12, hole, up - .07), (w + .24, 0, 0), (0, 0, lid - up + .07), 'ts_hall_wall', ((0, (lid - up + .07) / 3.05), ((w + .24) / 4.5, 0), (0, -(lid - up + .07) / 3.05)), 28)
    p.quad((x1 + .12, e, top), (-w - .24, 0, 0), (0, 0, lid - top), 'ts_hall_wall', ((0, .2), ((w + .24) / 4.5, 0), (0, -.2)), 30)
    for a, b in ((x0 - .12, x0 + .015), (x1 - .015, x1 + .12)):   # the jambs either side of the mouth
        p.quad((b, e, up), (a - b, 0, 0), (0, 0, lid - up), 'ts_hall_wall', ((0, (lid - up) / 3.05), (.04, 0), (0, -(lid - up) / 3.05)), 26)
    which = 2 if st.lower.endswith('down') else 3   # on the soffit, where the hanging board over the mouth cannot hide it
    a, b = ln - .28, ln - .68; p.quad((.82, b, soffit(b) - .015), (-1.64, 0, 0), (0, a - b, soffit(a) - soffit(b)), 'tablets', ((0, (which + 1) / 4), (1, 0), (0, -.25)), 44)
    for d in np.arange(m + 1.0, ln - 1.2, 3.2):   # light in the shaft itself, or an enclosed flight bakes black
        d = max(float(d), m + 2.4)   # the first lamp clear of the brow board's eye down the flight: a metre in, its trough cut the top row at 40 St
        z = soffit(d); lamp(p, 0, d, z - .16, z, True, min(1.9, w - .4))
    aprons(st, room); well_top(name, st, room)
def fixed_flight(name, st):
    """A fixed stair beside a 7 escalator, from the low rooms to the 41 St hall. The escalator
    side stays open green truss, the way the walks read it, with the bank itself beyond it. Tile
    closes the south side, a flat soffit carries the hall floor over the bottom of the flight,
    and the hall is only cut where somebody on the steps needs the headroom. Rails go round
    that cut where there is hall floor, and a tiled bulkhead where the hall stops beside it."""
    room = room_of(st.lower); p = st.stand(room); x0, x1, ln, k, up = st.x0, st.x1, st.ln, st.k, st.up; w = x1 - x0
    m, hole = OPENING[name][0], HOLE[name][0]; at_ = lambda x, d: tuple(p.put(x, d)[:2])
    beneath(st, st.lower); guard(st, st.upper, hole, ln)
    treads(p, x0, x1, 0, st.n, up / st.n, run=ln / st.n)
    p.quad((x0, ln, up - .34), (w, 0, 0), (0, -ln, -up), 'ts_cream', ((0, 0), (w / 2, 0), (0, -ln / 3)), 12)
    for x in (x0 + .07, x1 - .07): stair_rails(p, x, 0, ln, 0, up)
    rail(p, 0, 0, ln, 0, up)
    for x, way in ((x0 - .035, -1), (x1 + .035, 1)):
        upright(room, *[at_(x, d) for d in (0, ln)[::way]], lambda x, d: st.step(x, d) - .42, lambda x, d: st.step(x, d) + .07, 'iron', 20, lambda x, d: st.h0)
    # Tile up the south side as far as a hand reaches, its joints level while the steps climb
    # under them, and a painted shaft over it to the soffit.
    upright(room, at_(x1 + .07, hole), at_(x1 + .07, -.1), lambda x, d: st.step(x, d) - .3,
        lambda x, d: min(st.h1 - .07, st.step(x, d) + 2.25), 'ts_plain_wall', 30, lambda x, d: st.h0, (), .55)
    upright(room, at_(x1 + .07, hole), at_(x1 + .07, -.1), lambda x, d: st.step(x, d) + 2.25, st.h1 - .07, 'ts_cream', 18, lambda x, d: st.h0, (), .55)
    upright(room, at_(x1 + .07, ln), at_(x1 + .07, hole), lambda x, d: st.step(x, d) - .3, lambda x, d: st.step(x, d) + .12, 'ts_plain_wall', 30, lambda x, d: st.h0, (), .55)
    # Green truss on the escalator side: posts on the stringer, both chords and the crosses
    # between them, stopping at the hall floor where the flight comes up through it.
    x = x0 + .02; posts = [float(d) for d in np.arange(0, ln, 2.5)] + [ln]; chord = lambda d: min(up - .07, k * d + 2.38)
    for d in posts: p.box(x - .055, x + .055, d - .055, d + .055, k * d - .34, chord(d), 'ts_green', .8, 'h+h-', 16)
    for a, b in zip(posts, posts[1:]):
        p.rod((x, a, k * a - .18), (x, b, chord(b) - .08), .042, 'ts_green', 6, 12)
        p.rod((x, a, chord(a) - .08), (x, b, k * b - .18), .032, 'ts_green', 6, 12)
        p.rod((x, a, chord(a)), (x, b, chord(b)), .050, 'ts_green', 6, 12)
        p.rod((x, a, k * a - .30), (x, b, k * b - .30), .050, 'ts_green', 6, 12)
    # The cut face of the low ceiling, the hall slab over the flight, its beams and pipes.
    # The soffit sits below the hall floor, never in it, for the reason the platform flights give.
    ceil = HIGH[st.lower](*at_(0, m)) + CLEAR[st.lower]
    upright(room, at_(x1, m), at_(x0, m), ceil, st.h1 - .07, 'ts_cream', 18, lambda x, d: st.h0)
    p.box(x0, x1, m - .07, m + .07, ceil - st.h0 - .02, ceil - st.h0 + .16, 'ts_charcoal', .8, 'x+x-', 14)
    p.quad((x0 - .08, hole + .2, up - .07), (w + .16, 0, 0), (0, m - hole - .4, 0), 'ts_ceiling_old', ((0, 0), ((w + .16) / 3, 0), (0, (m - hole - .4) / 3)), 24)
    for d in np.arange(m + 1.4, hole - .4, 3.6):
        p.box(x0 - .05, x1 + .05, float(d) - .09, float(d) + .09, up - .42, up - .08, 'ts_cream', 1.2, 'x+x-h+', 14)
        p.box(x0 - .05, x1 + .05, float(d) - .15, float(d) + .15, up - .46, up - .42, 'ts_cream', 1.2, 'x+x-', 14)
    for o, z, r, mat in ((.14, .20, .045, 'ts_cream'), (.26, .16, .030, 'steel'), (.34, .24, .024, 'ts_cream'), (.20, .34, .018, 'dark')):
        p.rod((x1 - o, m, up - z), (x1 - o, hole, up - z), r, mat, 6, 8)
    for d in np.arange(2.2, hole - .3, 3.4):
        z = min(up - .35, k * float(d) + 2.62); lamp(p, 0, float(d), z, up - .07, True, 1.9)
    # A ceiling over the part of the landing the surveyed hall does not cover, rails where
    # its floor is, and the bulkhead where it is not. No wall on the escalator side: that
    # well is the room the flight shares, and a wall there would shut both of them in.
    top, end = st.h1 + CLEAR[st.upper], ln + .8
    rings = [RING[o] for o in RING if PLAN.sheet[o] == PLAN.sheet[st.upper] and o not in S.PLATFORMS]
    slab(room, [st.p.area(x0 - .12, x1 + .12, hole, end), *rings], lambda i: i[0] and not any(i[1:]), lambda x, d: top, LOOK[st.upper][2], tile_angle(st.p, 0, st.ln), True, 26)
    floor_at = lambda q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[st.upper]]
    for x, way, out in ((x0, 1, -1), (x1, -1, 1)):
        for a, b in cuts(hole, ln, 1.5):
            if floor_at(st.p.put(x + out * .4, (a + b) / 2)[:2]): railing(room_of(st.upper), at_(x + out * .06, a), at_(x + out * .06, b), lambda x, d: st.h1)
            elif x == x1: upright(room, *(at_(x, d) for d in (a, b)[::way]), st.h1, top, LOOK[st.upper][1], 28)
    for a, b in cuts(x0, x1, .7):
        if floor_at(st.p.put((a + b) / 2, hole - .4)[:2]): railing(room_of(st.upper), at_(a, hole - .06), at_(b, hole - .06), lambda x, d: st.h1)
    for a, b in cuts(x0, x1, .6):
        if not floor_at(st.p.put((a + b) / 2, end + .4)[:2]): upright(room, at_(a, end), at_(b, end), st.h1, top, LOOK[st.upper][1], 28)
    aprons(st, room)
def shuttle_flight(name, st):
    """A short open flight in the main hall, with tiled cheeks and rails round the part of it that is already
    in the shuttle platform."""
    room = room_of(st.lower); p = st.stand(room); x0, x1, ln = st.x0, st.x1, st.ln; beneath(st, st.lower); guard(st, st.upper, 0, ln)
    treads(p, x0, x1, 0, st.n, st.up / st.n, run=ln / st.n); handrails(p, st); up = lambda x, d: st.step(x, d) + .06
    for x, way in ((x0 - .10, -1), (x1 + .10, 1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (0, ln)[::way]); upright(room, a, b, st.h0, up, LOOK[st.lower][1], 32)
        a, b = (tuple(p.put(x + .10 * way, d)[:2]) for d in (0, ln)[::-way]); upright(room, a, b, lambda x, d: st.step(x, d) - .3, up, 'steel', 24)
        p.quad((min(x, x + .10 * way), 0, .06), (.10, 0, 0), (0, ln, st.up), 'steel', ((0, 0), (.1, 0), (0, ln)), 20)
    frame, total, wide = FRAME['shuttle']
    for x, out in ((x0 - .06, -1), (x1 + .06, 1)):
        for s, t in cuts(0, ln, 1.5):
            q = frame.back(*p.put(x + out * .4, (s + t) / 2)[:2])
            if abs(q[0]) < wide / 2 - .2 and 0 < q[1] < total: railing(ROOMS['ts_shuttle'], tuple(p.put(x, s)[:2]), tuple(p.put(x, t)[:2]), lambda x, d: st.h1)
    for d in np.arange(2., ln, 4.5): lamp(p, 0, float(d), CLEAR[st.lower] - .28, CLEAR[st.lower], True, 1.9)
    aprons(st, room)
def exit_flight(name, st):
    """To the street the way Union Sq does it: a roof 2.4 m over the steps until it meets the sidewalk, shaft
    walls inside it, and a tiled box round the whole thing in the hall, so the ceiling hole is a mouth with a
    brow and not a slot into the sky. Returns where the roof stops and the open top begins."""
    room = room_of(name); p = st.stand(room); x0, x1, ln, up, head, m = st.x0, st.x1, st.ln, st.up, 2.4, OPENING[name][0]; mouth_ = max(0., (up - head) / st.k); beneath(st, st.lower)
    treads(p, x0, x1, 0, st.n, up / st.n, run=ln / st.n); handrails(p, st); top = lambda x, d: min(S.STREET, st.step(x, d) + head)
    glass_box = name == 'ex_42_bway'   # the rebuilt room's exit is glass, so the mosaic carries on behind it
    for x, way in ((x0, 1), (x1, -1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way])
        if glass_box:
            upright(room, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: st.step(x, d) + 1.0, 'ts_charcoal', 22, st.step, (.3, .3 + m, .3 + mouth_))
            upright(room, a, b, lambda x, d: st.step(x, d) + 1.0, lambda x, d: top(x, d) if p.back(x, d)[1] < mouth_ + .01 else S.STREET + .02, 'glass', 8, st.step, (.3, .3 + m, .3 + mouth_))
        else: upright(room, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: top(x, d) if p.back(x, d)[1] < mouth_ + .01 else S.STREET + .02, LOOK[st.lower][1], 30, st.step, (.3, .3 + m, .3 + mouth_))
    for x, way in ((x0 - .12, -1), (x1 + .12, 1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way])
        if glass_box:
            upright(room, a, b, st.h0, st.h0 + .92, 'ts_charcoal', 20)
            upright(room, a, b, st.h0 + .92, st.h0 + CLEAR[st.lower] - .12, 'glass', 8)
            upright(room, a, b, st.h0 + CLEAR[st.lower] - .12, st.h0 + CLEAR[st.lower], 'ts_charcoal', 14)
            for d in np.arange(-.3, ln + .1, 1.8): p.box(x - .045, x + .045, float(d) - .045, float(d) + .045, 0, CLEAR[st.lower], 'ts_charcoal', .6, 'h+h-', 12)
            for z in (.92, 1.08, 2.18): p.rod((x, -.3, z), (x, ln, z), .030 if z != 1.08 else .024, 'ts_charcoal' if z != 1.08 else 'brushed', 7, 10)
        else: upright(room, a, b, st.h0, st.h0 + CLEAR[st.lower], LOOK[st.lower][1], 28)
    if mouth_ > .05:
        p.quad((x0, mouth_, up), (x1 - x0, 0, 0), (0, -mouth_ - .3, head - up), LOOK[st.lower][2], ((0, 0), ((x1 - x0) / 3, 0), (0, mouth_ / 3)), 28)
        # The brow the hall ceiling used to hide: its slab stops at the shaft now, so the gap
        # between the roof's low edge and that ceiling needs a face of its own, jambs included.
        clear = CLEAR[st.lower]; p.quad((x0 - .12, -.3, head), (x1 - x0 + .24, 0, 0), (0, 0, clear - head), 'ts_charcoal' if glass_box else LOOK[st.lower][1], ((0, 1 - head / TILE), ((x1 - x0 + .24) / BAY, 0), (0, -(clear - head) / TILE)), 28)
        p.box(x0, x1, mouth_ - .12, mouth_, up - .36, up + .02, 'iron', 1, 'x+x-', 20)
        for d in np.arange(1.6, mouth_, 3.6): lamp(p, 0, float(d), st.k * d + head - .22, st.k * d + head, True, min(1.6, x1 - x0 - .4))
    for x, s, e in ((x0 + .006, mouth_, ln), (x1 - .006, ln, mouth_)): p.quad((x, s, up - .95), (0, e - s, 0), (0, 0, .95), 'dark', ((0, 0), (abs(e - s) / 2, 0), (0, .4)), 24)
    if name == 'ex_42_north':
        # The 43 St stair is the wide dark one in the walk: dark stone cheeks inside the
        # tile box, and a lit strip under every handrail all the way to the street.
        for x, way in ((x0 + .025, 1), (x1 - .025, -1)):
            a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way])
            upright(room, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: min(S.STREET, st.step(x, d) + 1.55), 'ts_charcoal', 22, st.step, (.3, .3 + m, .3 + mouth_))
            upright(room, a, b, lambda x, d: st.step(x, d) + 1.55, lambda x, d: min(S.STREET + .02, st.step(x, d) + 1.66), 'steel', 16, st.step, (.3, .3 + m, .3 + mouth_))
        for x in (x0 + .09, 0., x1 - .09):
            p.rod((x, -.15, .84), (x, ln + .1, up + .84), .013, 'lamp', 6, 10)
            p.rod((x, -.15, .30), (x, ln, up + .30), .020, 'ts_charcoal', 6, 10)
        lamp(p, 0, .4, CLEAR[st.lower] - .30, CLEAR[st.lower], True, 2.8)
    aprons(st, room); return mouth_

# ---- stairs and streets
EXIT_MOUTH = {}
for n, st in STAIR.items():
    climb(st, n, st.lower, st.upper, HIGH[st.lower], HIGH[st.upper])
    foot, top = LANDINGS.get(n, (0., 0.))
    if foot: PLAN.floor(st.lower, st.p.area(st.x0 - LANDING_WIDE, st.x1 + LANDING_WIDE, -foot, 0.), HIGH[st.lower], fill=True)
    if top: PLAN.floor(st.upper, st.p.area(st.x0 - LANDING_WIDE, st.x1 + LANDING_WIDE, st.ln, st.ln + top), HIGH[st.upper], fill=True)
    if n in EXIT: EXIT_MOUTH[n] = exit_flight(n, st)
    elif n.startswith('seven_esc'): escalator(n, st)
    elif n.startswith('shuttle_'): shuttle_flight(n, st)
    elif n in FIXED: fixed_flight(n, st)
    elif n in PLATFORM_FLIGHTS: platform_flight(n, st)
    else: open_flight(n, st)
# The streets keep the planes the screens were built for, about 14 m ahead of the stair top and 16 m to each side,
# and the real corner happens inside that box. Manhattan's grid runs 29 degrees east of north and Broadway only
# 13, so a Broadway corner is visibly acute and the 42 St exits get the bowtie: Seventh Avenue and 42 St in
# asphalt, with Broadway's plaza cutting across them on pavers.
STREETS = {'ex_42_7w': ('av', 'plaza', 1), 'ex_42_north': ('plaza', 'av', -1), 'ex_42_bway': ('plaza', 'av', 1),
    'ex_41_7': ('av', None, 1), 'ex_41_bway': ('bway', None, -1), 'ex_40_7': ('av', None, -1),
    'ex_40_bway_w': ('bway', None, 1), 'ex_40_bway_e': ('bway', None, -1)}
STREET_LAMPS, SHOPFRONTS, VISTAS = [], [], []   # lamps and shops for the check, and (exit, road, metres) for every street that carries on past the towers
def street(n, st, out):
    room = ROOMS[PIECE_OF[out]]; q = Place(room, *st.f, S.STREET, math.atan2(-st.u[0], st.u[1])); mouth_, ln = EXIT_MOUTH[n], st.ln
    seed = sum(n.encode()); main, extra, side = STREETS[n]; laid = [0]; stair_dir = math.degrees(math.atan2(st.u[0], st.u[1]))
    def road(kind, w):
        a = math.radians({'av': 29, 'bway': 13, 'plaza': 13, 'cross': 119}[kind] - stair_dir); u = (math.sin(a), math.cos(a))
        return kind, (side * 9., ln + 11.), u, (u[1], -u[0]), w
    roads = [road(main, 11.), road('cross', 9.)] + ([road(extra, 8.)] if extra else [])
    def ring_of(r):
        _, c, u, v, w = r
        return [tuple(q.put(c[0] + u[0] * s + v[0] * t, c[1] + u[1] * s + v[1] * t)[:2]) for s, t in ((-48, -w / 2), (48, -w / 2), (48, w / 2), (-48, w / 2))]
    # Where each road's middle leaves the box of towers. Those are the openings in its faces, and the
    # vistas below start there, so a road never runs into a shopfront.
    crossings = []
    for r in roads:
        kind, c, u, v, w = r; lo, hi = -1e9, 1e9
        for at_, by, a, b in ((c[0], u[0], -16.5, 16.5), (c[1], u[1], -5.5, ln + 14.2)):
            if abs(by) > 1e-6: lo, hi = max(lo, min((a - at_) / by, (b - at_) / by)), min(hi, max((a - at_) / by, (b - at_) / by))
        crossings.append((r, lo, hi))
    base, hole = q.area(-16.5, 16.5, -5.5, ln + 14.5), q.area(st.x0, st.x1, mouth_, ln)
    plaza = [ring_of(r) for r in roads if r[0] == 'plaza']; asphalt = [ring_of(r) for r in roads if r[0] != 'plaza']
    plate(q, -16.5, 16.5, -5.5, ln + 14.5, -.17, 'dark', holes=[(st.x0, st.x1, mouth_, ln)], den=5)   # under the curbs, where the slabs meet
    slab(room, [base, hole, *asphalt, *plaza], lambda i: i[0] and not any(i[1:]), lambda x, d: S.STREET, 'sidewalk', math.atan2(q.s, q.c), den=9)
    slab(room, [base, hole, *plaza, *asphalt], lambda i: i[0] and not any(i[1:1 + len(plaza) + 1]) and any(i[1 + len(plaza) + 1:]), lambda x, d: S.STREET - .14, 'road', den=5)
    if plaza: slab(room, [base, hole, *plaza], lambda i: i[0] and not i[1] and any(i[2:]), lambda x, d: S.STREET - .02, 'ts_plaza', den=9)
    def mark(c, u, v, long, wide, m='cream', z=-.115):
        """A painted mark, long along u, kept inside the box and out of the stair mouth."""
        if not (-16 < c[0] < 16 and -5 < c[1] < ln + 14) or (st.x0 - 1 < c[0] < st.x1 + 1 and mouth_ - 1 < c[1] < ln + 1): return
        p = (c[0] - u[0] * long / 2 + v[0] * wide / 2, c[1] - u[1] * long / 2 + v[1] * wide / 2)
        q.quad((*p, z), (u[0] * long, u[1] * long, 0), (-v[0] * wide, -v[1] * wide, 0), m, ((0, 0), (1, 0), (0, .2)), 6)
    for kind, c, u, v, w in roads:
        if kind == 'plaza': continue
        for t in np.arange(-34, 35, 3.2):   # lane dashes, and a yellow line down the middle
            if abs(t) > 6.5: mark((c[0] + u[0] * t, c[1] + u[1] * t), u, v, 1.7, .14, 'step_paint')
            if abs(t) > 6.5:
                for o in (-w / 4, w / 4): mark((c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o), u, v, 1.7, .12)
        toward_stair = 1 if u[0] * -c[0] + u[1] * (ln - c[1]) > 0 else -1
        for t in (toward_stair * 7.2, -toward_stair * 7.2):   # crosswalks on both sides of the corner
            for o in np.arange(-w / 2 + .8, w / 2 - .4, 1.05): mark((c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o), u, v, 2.7, .55)
    # Towers round the box, their faces where the screens go, with lit windows and shopfronts of their own and a
    # dark screen bay let into each big face. Heights and faces change from tower to tower and exit to exit. The
    # screens are ts_screen rather than the indoor ads, so the bake can let a billboard light the street under it
    # without a lit case in a passage doing the same to the hall.
    def tower(p, u, w, h, k):
        room.quad((*p, S.STREET - .15), (u[0] * w, u[1] * w, 0), (0, 0, h + .15), 'ts_tower', ((k % 4 / 4, 1), (.25, 0), (0, -(h + .15) / 40)), 3)
        room.quad((p[0], p[1], S.STREET + h), (u[0] * w, u[1] * w, 0), (-u[1] * 2.2, u[0] * 2.2, 0), 'dark', ((0, 0), (4, 0), (0, .5)), 3)   # a parapet's worth of roof
        # One of the five shops, in front of the tower's base with its sides and top returned to it. Stepping by
        # two through five means no two neighbours match and every street gets the lot, wherever it starts.
        kind = (seed + 2 * laid[0]) % 5; laid[0] += 1; SHOPFRONTS.append((n, kind)); inn = (u[1], -u[0]); a = (p[0] + inn[0] * .09, p[1] + inn[1] * .09)
        room.quad((*a, S.STREET - .12), (u[0] * w, u[1] * w, 0), (0, 0, 4.5), 'ts_shopfront', ((0, (kind + 1) / 5), (1, 0), (0, -1 / 5)), 18)
        room.quad((*a, S.STREET + 4.38), (u[0] * w, u[1] * w, 0), (-inn[0] * .09, -inn[1] * .09, 0), 'dark', ((0, 0), (4, 0), (0, .1)), 6)
        room.quad((*p, S.STREET - .12), (inn[0] * .09, inn[1] * .09, 0), (0, 0, 4.5), 'dark', ((0, 0), (.1, 0), (0, 1)), 6)
        b = (a[0] + u[0] * w, a[1] + u[1] * w); room.quad((*b, S.STREET - .12), (-inn[0] * .09, -inn[1] * .09, 0), (0, 0, 4.5), 'dark', ((0, 0), (.1, 0), (0, 1)), 6)
    def screen(p, u, w, lo, hi, k):
        room.quad((*p, S.STREET + lo - .18), (u[0] * (w + .36), u[1] * (w + .36), 0), (0, 0, hi - lo + .36), 'dark', ((0, 0), (1, 0), (0, 1)), 4)
        inn = (u[1], -u[0]); a = (p[0] + u[0] * .18 + inn[0] * .06, p[1] + u[1] * .18 + inn[1] * .06); room.quad((*a, S.STREET + lo), (u[0] * w, u[1] * w, 0), (0, 0, hi - lo), 'ts_screen', ((k % 4 / 4 + .004, k // 4 % 2 / 2 + .494), (.242, 0), (0, -.488)), 4)
    def face(a, b, towers, screens=True):
        """One side of the box, from a to b in stair coordinates, seen from inside it, with a hole in it
        wherever a road goes through. What is left gets towers of its own, so a stub beside an avenue
        still carries a shop and a screen rather than a slice of the tower that used to be there."""
        A, B = a, b; ln_ = math.dist(A, B); d = ((B[0] - A[0]) / ln_, (B[1] - A[1]) / ln_); parts = [(0., ln_)]
        for (kind, c, u, v, w), lo, hi in crossings:
            for t in (lo, hi):
                p = (c[0] + u[0] * t, c[1] + u[1] * t); s = (p[0] - A[0]) * d[0] + (p[1] - A[1]) * d[1]
                if abs((p[0] - A[0]) * d[1] - (p[1] - A[1]) * d[0]) > .3 or not -.1 < s < ln_ + .1: continue
                half = (w / 2 + 2.8) / max(.32, abs(u[0] * d[1] - u[1] * d[0]))
                parts = [q_ for x, y in parts for q_ in ((x, min(y, s - half)), (max(x, s + half), y)) if q_[1] - q_[0] > 2.6]
        a, b = tuple(q.put(*a)[:2]), tuple(q.put(*b)[:2]); u = ((b[0] - a[0]) / ln_, (b[1] - a[1]) / ln_); inn = (u[1], -u[0]); i = 0
        for x, y in parts:
            count = max(1, round((y - x) / 11))
            for k in range(count):
                s, w = x + (y - x) * k / count, (y - x) / count; h = towers[i % len(towers)][1] + (i * 7 % 5 - 2)
                p = (a[0] + u[0] * s, a[1] + u[1] * s); tower(p, u, w, h, seed + i * 2 + int(abs(a[0] + a[1])) % 3)
                if screens and w > 6.5:
                    for j, (o, sw, lo, hi) in enumerate(((.7, w * .52, 5.2, 13.6), (w * .62, w * .30, 6.4, 11.2)) if i % 2 == 0 and w > 9 else ((w * .18, w * .58, 4.6, 12.8),)):
                        screen((p[0] + u[0] * o + inn[0] * .22, p[1] + u[1] * o + inn[1] * .22), u, sw, lo, hi, seed + i * 3 + j)
                i += 1
    def vista(r, t0, way):
        """A road past the towers, 46 m of it: pavement and shops at first, then the same street most of
        the way to sky color, and the next blocks standing in the haze at the end of it. The ground sits a
        centimetre under the box's own where the two overlap at an angle, so nothing fights there."""
        kind, c, u, v, w = r; VISTAS.append((n, kind, 46))
        at_ = lambda t, o: (c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o)
        strip = lambda a, b, half, z, m, den: q.quad((*at_(a, half if way > 0 else -half), z), (u[0] * (b - a), u[1] * (b - a), 0), (-v[0] * 2 * half if way > 0 else v[0] * 2 * half, -v[1] * 2 * half if way > 0 else v[1] * 2 * half, 0), m, ((0, 0), (abs(b - a) / 4.5, 0), (0, 2 * half / 4.5)), den)
        for far0, far1, mats in ((0, 16, ('sidewalk', 'ts_plaza' if kind == 'plaza' else 'road')), (16, 46, ('ts_far_walk', 'ts_far_plaza' if kind == 'plaza' else 'ts_far_road'))):
            a, b = t0 + way * far0, t0 + way * far1
            strip(a, b, w / 2 + 2.9, -.01, mats[0], 7); strip(a, b, w / 2, -.03 if kind == 'plaza' else -.15, mats[1], 5)
            if kind != 'plaza':
                for t in np.arange(far0 + 2, far1 - 1, 3.2):
                    for o, m in ((0, 'step_paint'), (-w / 4, 'cream'), (w / 4, 'cream')):
                        p = at_(t0 + way * t, o); q.quad((p[0] - u[0] * .85 + v[0] * .07, p[1] - u[1] * .85 + v[1] * .07, -.125), (u[0] * 1.7, u[1] * 1.7, 0), (-v[0] * .14, -v[1] * .14, 0), m, ((0, 0), (1, 0), (0, .2)), 5)
        for side_ in (-1, 1):
            o = side_ * (w / 2 + 2.9)
            for j, (far0, far1, m) in enumerate(((0, 9, 'ts_tower'), (9, 17, 'ts_tower'), (17, 31, 'ts_far_tower'), (31, 46, 'ts_far_tower'))):
                a, b = t0 + way * far0, t0 + way * far1; h = (36, 42, 33, 40)[(j + seed + side_) % 4] if j < 2 else (38, 44)[j - 2]
                p, e = at_(a, o), at_(b, o)
                if (way > 0) == (side_ > 0): p, e = e, p   # seen from the road
                q.quad((*p, -.15), (e[0] - p[0], e[1] - p[1], 0), (0, 0, h + .15), m, (((seed + j * 2 + side_) % 4 / 4, 1), (.25, 0), (0, -(h + .15) / 40)), 3)
                if j < 2:   # shops and a screen on the part you can still read
                    inn = (-side_ * v[0], -side_ * v[1]); p2 = (p[0] + inn[0] * .09, p[1] + inn[1] * .09)
                    q.quad((*p2, -.12), (e[0] - p[0], e[1] - p[1], 0), (0, 0, 4.5), 'ts_shopfront', ((0, ((seed + j * 2 + side_) % 5 + 1) / 5), (1, 0), (0, -1 / 5)), 14)
                    mid = at_((a + b) / 2, o - side_ * .25); sw = min(5.2, abs(b - a) * .58); dir_ = (-side_ * u[0], -side_ * u[1])
                    p3 = (mid[0] - dir_[0] * sw / 2, mid[1] - dir_[1] * sw / 2)
                    q.quad((*p3, 5.4), (dir_[0] * sw, dir_[1] * sw, 0), (0, 0, 7.2), 'ts_screen', (((seed + j + side_) % 4 / 4 + .004, (seed + j) // 4 % 2 / 2 + .494), (.242, 0), (0, -.488)), 4)
            for t in (6, 15, 25, 36):   # lamps down the street, smaller and paler company as they go
                p = at_(t0 + way * t, side_ * (w / 2 + .7)); q.tube((*p, 0), 'h', .055, 4.7, 'grass', 8, 8)
                e = at_(t0 + way * t, side_ * (w / 2 - 1.2)); q.rod((*p, 4.55), (*e, 4.95), .035, 'grass', 6, 8); q.box(e[0] - .16, e[0] + .16, e[1] - .16, e[1] + .16, 4.78, 4.94, 'lamp', .5, '', 8)
        if kind != 'plaza':
            for t, o, name in ((10, w / 4, 'car_taxi'), (22, -w / 4, 'car_dark2'), (34, w / 4, 'car_white')):
                p = at_(t0 + way * t, o * way); prop(q, name, p[0], p[1], out, math.degrees(math.atan2(u[0] * way, u[1] * way)) + (0 if o > 0 else 180))
        p, e = at_(t0 + way * 46, -(w / 2 + 13)), at_(t0 + way * 46, w / 2 + 13)
        if way < 0: p, e = e, p
        q.quad((*p, -.2), (e[0] - p[0], e[1] - p[1], 0), (0, 0, 46), 'ts_haze', ((0, 1), (1, 0), (0, -1)), 2)
    front = ln + 14.2
    face((-16.5, front), (16.5, front), [(11, 34), (12, 44), (10, 30)])
    face((16.5, front), (16.5, -5.5), [(13, 38), (12, 29), (14, 42)])
    face((16.5, -5.5), (-16.5, -5.5), [(12, 31), (11, 40), (10, 35)], screens=False)
    face((-16.5, -5.5), (-16.5, front), [(14, 43), (12, 32), (13, 37)])
    for r, lo, hi in crossings: vista(r, lo, -1); vista(r, hi, 1)
    # City ground under everything past the box, so a look between two streets never falls into nothing.
    slab(room, [q.area(-85, 85, -85, ln + 85), base], lambda i: i[0] and not i[1], lambda x, d: S.STREET - .32, 'ts_far_road', math.atan2(q.s, q.c), den=3)
    # The sky is a long way off now, past the end of every street rather than a metre behind the towers.
    q.quad((-85, ln + 85, 47), (170, 0, 0), (0, -ln - 170, 0), 'sky', ((0, 1), (1, 0), (0, -1)), 2)
    for a, b in (((-85, ln + 85), (85, ln + 85)), ((85, ln + 85), (85, -85)), ((85, -85), (-85, -85)), ((-85, -85), (-85, ln + 85))):
        A, B = tuple(q.put(*a)[:2]), tuple(q.put(*b)[:2]); room.quad((*A, S.STREET - 2), (B[0] - A[0], B[1] - A[1], 0), (0, 0, 49), 'ts_haze', ((0, 1), (4, 0), (0, -1)), 2)   # the rest of the city, in the same haze
    # Green iron round the mouth, globes on the top corners, and the corner's own furniture and traffic.
    for sgn in (-1, 1):
        x = sgn * (st.x1 + .16)
        q.box(x - .11, x + .11, mouth_ - .1, ln + .1, 0, .13, 'stair', 1, 'h-', 10)
        for z, t in ((.20, .025), (.86, .02), (1.05, .05)): q.box(x - t, x + t, mouth_, ln, z, z + .05, 'grass', 1, 'd+d-', 10)
        for d in np.arange(mouth_, ln + .1, .36): q.box(x - .012, x + .012, d - .012, d + .012, .16, 1.05, 'grass', 1, 'h+h-', 6)
        for d in (mouth_, (mouth_ + ln) / 2, ln): q.box(x - .065, x + .065, d - .065, d + .065, .13, 1.20, 'grass', 1, 'h-', 10)
        q.tube((x, ln + .1, 1.2), 'h', .04, 1.2, 'grass', 10, 10)
        for k in range(6):
            t, r = k / 5, .19 * math.sin(math.pi * (.12 + .76 * k / 5)); q.tube((x, ln + .1, 2.42 + k * .07), 'h', r, .07, 'lamp' if k < 3 else 'grass', 12, 8)
        PLAN.spot(f'away {out} @', out, *q.put(sgn * 11, ln + 2)[:2])
    def street_lamp(x, d):
        """A lamp the bake can see. The prop it replaces only went on the plan, so its head glowed in the game
        and threw no light at all, which is why the ground round the stairs came out black."""
        STREET_LAMPS.append((n, x, d)); q.tube((x, d, 0), 'h', .17, .16, 'dark', 12, 10); q.tube((x, d, .10), 'h', .095, .62, 'grass', 12, 10); q.tube((x, d, 0), 'h', .055, 4.58, 'grass', 10, 10)
        pts = [(x, d, 4.34), (x, d + .42, 4.68), (x, d + 1.02, 4.86), (x, d + 1.72, 4.92)]
        for a, b in zip(pts, pts[1:]): q.rod(a, b, .038, 'grass', 8, 10)
        q.box(x - .19, x + .19, d + 1.56, d + 2.52, 4.80, 4.97, 'dark', .5, '', 12)   # the housing, with the lens under it
        q.box(x - .155, x + .155, d + 1.65, d + 2.43, 4.71, 4.815, 'lamp', 1, 'h+', 10)
        if d >= ln: block(q, x - .10, x + .10, d - .10, d + .10, out)
    street_lamp(st.x1 + 1.05, ln - .55)   # beside the top of the stairs, its head out over the apron people step onto
    for x in (-7., 7.): street_lamp(x, ln + 2.6)
    cars = 0
    for kind, c, u, v, w in roads:
        if kind == 'plaza': continue
        for t, o, name in ((-13, -w / 4, 'car_taxi'), (-19, w / 4, 'car_suv'), (15, w / 4, 'car_dark2'), (21, -w / 4, 'car_red'), (12.5, -w / 4, 'car_white')):
            x, d = c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o
            crossing = any(r is not roads[roads.index((kind, c, u, v, w))] and r[0] != 'plaza' and abs((x - r[1][0]) * r[3][0] + (d - r[1][1]) * r[3][1]) < r[4] / 2 + 2.5 and abs((x - r[1][0]) * r[2][0] + (d - r[1][1]) * r[2][1]) < 30 for r in roads)
            if not crossing and -14 < x < 14 and -3 < d < ln + 12.5 and not (-15.5 < x < 15.5 and ln - 1 < d < ln + 5.2) and cars < 5:
                prop(q, name, x, d, out, math.degrees(math.atan2(u[0], u[1])) + (0 if o > 0 else 180)); cars += 1
    for x, d, turn in ((side * 4.6, ln + 4.6, 180), (-side * 6.5, ln + 4.2, 0)): prop(q, 'traffic_light', x, d, out, turn)
    def on_road(x, d):
        # Furniture used to stand at the same stair coordinates at every exit, whatever
        # the roads there were doing, so planters and benches ended up in crosswalks.
        for kind, c, u, v, w in roads:
            if kind == 'plaza': continue
            t, o = (x - c[0]) * u[0] + (d - c[1]) * u[1], (x - c[0]) * v[0] + (d - c[1]) * v[1]
            if abs(o) < w / 2 + .8 and abs(t) < 30: return True
        return False
    for name, x, d, turn in (('hydrant', -4.4, ln + 2.7, 0), ('bin', 4.6, ln + 1.2, 0), ('bike_rack', 8.5, ln + 1.2, 90), ('bike', 8.5, ln + 1.2, 90), ('kiosk_street', -9.5, ln + 1.6, 0), ('newspaper_box', -6.2, ln + 1.0, 0), ('planter', -12.5, ln + 3.4, 0), ('planter', 12.5, ln + 3.4, 0), ('bench_park', -12.5, ln + 1.4, 180), ('barrier', side * 12.8, ln + 5.2, 20)):
        if name == 'barrier' or not on_road(x, d): prop(q, name, x, d, out, turn)
    PLAN.floor(out, q.area(-15, 15, ln, ln + 4.2), lambda x, d: S.STREET)
for n, (label, busy) in EXIT.items():
    st, out = STAIR[n], STAIR[n].upper; street(n, st, out)
    PLAN.after.append((f'goal {n} {busy} spot @ {label.replace(" ", "_")} {out}', n, *map(float, st.p.put(0, st.ln - 1.4)[:2])))

# Closed ends get bars and a plain sign, with no floor promised beyond what is drawn.
for n, a, b, words in (('pa_passage', (750, 1260), (660, 1400), 'A C E\npassage closed'), ('bryant', (6120, 2640), (6060, 2730), 'Bryant Park\npassage closed')):
    a, b = at(a), at(b); m = mid(a, b)
    # The gate has to span the corridor. Drawn between the two map points it left a way
    # round each end, into a blank corridor that promised more station.
    u = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
    a, b = (m[0] - u[0] * 7, m[1] - u[1] * 7), (m[0] + u[0] * 7, m[1] + u[1] * 7)
    bars(room_of(n), a, b, HIGH[n], (n,))
    sign(Place(room_of(n), *m, HIGH[n](*m), 0.), 0, 0, long_board(2.2, words), None, CLEAR[n], 2.05, None, 2.2)


# ---- fare lines at the street mouths. The map says where and what is in them. Turnstiles and high
# turnstiles are the kit's, so their lanes, readers and plan blocks are Union Square's proven ones:
# coming in from the street needs a tap in the last couple of steps, leaving is free, and no gate
# spot exists anywhere else in the station. Between them the rebuilt end gets black framed glass the
# way the walks have it, the old halls black bars, and the 40 St 1 2 3 corridor its ornamental fence.
# A booth stands in its line with its windows to the street side, and an emergency gate is shut.
FARE_GATES, FARE_FENCES = [], []
def fare_glass(room, line, s, t, gate=False, off=0., behind=False):
    """Black posts and rails with glass between them, or a pair of glass emergency doors with red bars. A gate
    in a fare line is glass all the way through. Doors in a wall get the little lit room the walks show."""
    a, b = [tuple(V(*fare_at(line, k)) + V(*line['out']) * off) for k in (s, t)]
    q, ln = toward(room, a, b, HIGH[line['rooms'][0]]); tall = 2.34 if gate else 2.28
    if behind:
        side = 1 if line['out'][0] * line['u'][1] - line['out'][1] * line['u'][0] > 0 else -1; deep = -side * 1.7; lo, hi = sorted((0., deep))
        q.box(lo, hi, 0, ln, -.02, .01, LOOK[line['rooms'][0]][0], 4.5, 'h-', 14); q.box(lo, hi, 0, ln, tall - .03, tall, 'ts_charcoal', 1, 'h+', 10)
        for d in (-.04, ln): q.box(lo, hi, d, d + .04, 0, tall, 'ts_cream', 1.2, 'h+h-', 12)
        q.quad((deep, 0 if side > 0 else ln, 0), (0, side * ln, 0), (0, 0, tall), LOOK[line['rooms'][0]][1], ((0, 1), (ln / BAY, 0), (0, -tall / TILE)), 24)
        q.quad((deep + side * .025, ln * .60 if side > 0 else ln * .60 + .95, 0), (0, side * .95, 0), (0, 0, 2.08), 'ts_charcoal', ((0, 0), (.7, 0), (0, 1)), 14)
        lamp(q, deep / 2, ln / 2, tall - .20, tall, False, 1.6)
    for d, w in ((0., ln), (ln, -ln)): q.quad((0, d, .14), (0, w, 0), (0, 0, tall - .24), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
    q.box(-.045, .045, 0, ln, 0, .13, 'ts_charcoal', .8, 'h-', 14); q.box(-.04, .04, 0, ln, tall - .07, tall, 'ts_charcoal', .8, '', 14)
    posts = [0., ln / 2, ln] if gate else [ln * i / max(1, round(ln / 1.5)) for i in range(max(1, round(ln / 1.5)) + 1)]
    for d in posts: q.box(-.042, .042, max(0, d - .042), min(ln, d + .042), 0, tall, 'ts_charcoal', .5, 'h-', 14)
    if gate:
        for x in (-.085, .055):
            for a_, b_ in ((.14, ln / 2 - .10), (ln / 2 + .10, ln - .14)): q.box(x, x + .03, a_, b_, 1.00, 1.09, 'red_steel', .5, '', 12)
        for d in (ln / 2 - .16, ln / 2 + .13): q.box(-.075, .075, d, d + .03, .92, 1.18, 'steel', .3, '', 10)
    return q
def fare_fence(room, a, b, high):
    """The 40 St 1 2 3 fence the walks pass: a heavy shoe and top frame, square black bars about
    eleven centimetres apart running the whole way between them, and a heavier post every panel.
    The bars come first. The ornament is only a chest-high pair of interlocking rings with scallops
    over and under them, all in the plane of the bars and tied to the bars either side, so nothing
    floats in a panel the way a loose circle did."""
    q, ln = toward(room, a, b, high); count = max(1, round(ln / .11)); pitch = ln / count
    q.box(-.046, .046, 0, ln, 0, .11, 'iron', .8, 'h-', 14)
    q.box(-.040, .040, 0, ln, 2.29, 2.46, 'iron', .8, '', 14); q.box(-.054, .054, 0, ln, 2.46, 2.495, 'iron', .8, '', 12)
    for i in range(1, count):
        d = i * pitch; q.box(-.013, .013, d - .013, d + .013, .04, 2.34, 'iron', .5, 'h+h-', 12)
    panels = max(1, math.ceil(ln / 2.6)); posts = sorted({round(count * j / panels) for j in range(panels + 1)})
    for i in posts:
        d = min(ln - .038, max(.038, i * pitch))
        q.box(-.039, .039, d - .036, d + .036, 0, 2.52, 'iron', .5, 'h-', 14)
        q.box(-.058, .058, d - .058, d + .058, 2.52, 2.56, 'iron', .4, '', 10)
        q.box(-.088, .088, d - .088, d + .088, 0, .028, 'iron', .4, 'h-', 10)
    def curve(pts):
        for e, f in zip(pts, pts[1:]): q.rod((0, e[0], e[1]), (0, f[0], f[1]), .0125, 'iron', 6, 8)
    def arc(c, z, r, a, b, n):
        curve([(c + r * math.cos(a + (b - a) * i / n), z + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)])
    ornaments = 0
    for a, b in zip(posts, posts[1:]):
        if (b - a) * pitch < 1.2: continue
        ornaments += 1
        c = round((a + b) / 2) * pitch
        for z in (1.09, 1.63): q.rod((0, c - 3 * pitch, z), (0, c + 3 * pitch, z), .011, 'iron', 6, 10)
        for s in (-1, 1):
            arc(c + s * .12, 1.36, .16, 0, 2 * math.pi, 36)
            arc(c + s * 1.5 * pitch, 1.63, 1.5 * pitch, math.pi, 2 * math.pi, 24)
            arc(c + s * 1.5 * pitch, 1.09, 1.5 * pitch, 0, math.pi, 24)
            q.rod((0, c + s * 3 * pitch, 1.36), (0, c + s * .255, 1.36), .011, 'iron', 6, 10)
        for d, z in ((c, 1.09), (c, 1.63), (c, 1.254), (c, 1.466), (c - 3 * pitch, 1.36), (c + 3 * pitch, 1.36)):
            q.box(-.022, .022, d - .022, d + .022, z - .034, z + .034, 'iron', .3, '', 8)
    FARE_FENCES.append((ln, pitch, len(posts) - 1, ornaments)); return q
for line in FARE_LINES:
    room, zones, high, out = room_of(line['rooms'][0]), line['rooms'], HIGH[line['rooms'][0]], line['out']
    if line['style'] == 'doors': fare_glass(room, line, 0, line['ln'], True, .07, True); continue
    if line['style'] == 'wall':
        base = high(*line['a']); upright(room, line['a'], line['b'], base, base + CLEAR[zones[0]], LOOK[zones[0]][1], 28)
        upright(room, line['b'], line['a'], base, base + CLEAR[zones[0]], LOOK[zones[0]][1], 28)
        q, _ = toward(room, line['a'], line['b'], high); [PLAN.block(z, q.area(-.07, .07, 0, line['ln'])) for z in zones]; continue
    taken = []
    for item in line['items']:
        kind, span = item[0], fare_span(item); taken.append(span)
        if kind == 'gap': continue
        c = fare_at(line, item[1]); p = Place(room, *c, high(*c), math.atan2(-out[0], out[1]))
        if kind == 'bank':
            gates(room, high, zones, c, V(*out), item[2])
            FARE_GATES += [(line['area'], fare_at(line, item[1] + (i - (item[2] - 1) / 2) * .95), out) for i in range(item[2])]
        elif kind == 'tall': tall_gate(room, high, zones, c, V(*out)); FARE_GATES.append((line['area'], c, out))
        elif kind == 'booth':
            prop(p, 'booth', 0, 0, zones[0], 180); [PLAN.block(z, p.area(-1.25, 1.25, -.78, .78), .04) for z in zones]
        elif kind == 'emergency':
            prop(p, 'ts_emergency_gate', 0, 0, zones[0]); [PLAN.block(z, p.area(-.75, .75, -.08, .08)) for z in zones]
        elif kind == 'glass_gate':
            q = fare_glass(room, line, *span, True); [PLAN.block(z, q.area(-.06, .06, 0, span[1] - span[0])) for z in zones]
    s = 0.
    for a_, b_ in [*sorted(taken), (line['ln'], line['ln'])]:
        if a_ - s > .12:
            a, b = fare_at(line, s), fare_at(line, a_)
            if line['style'] == 'glass':
                q = fare_glass(room, line, s, a_); [PLAN.block(z, q.area(-.05, .05, 0, a_ - s)) for z in zones]
            elif line['style'] == 'grille':
                q = fare_fence(room, a, b, high); [PLAN.block(z, q.area(-.05, .05, 0, a_ - s)) for z in zones]
            else: bars(room, a, b, high, zones)
        elif a_ > s:   # a hand's breadth between a cabinet and a booth is still shut in the plan
            q, _ = toward(room, fare_at(line, s), fare_at(line, a_), high); [PLAN.block(z, q.area(-.05, .05, 0, a_ - s)) for z in zones]
        s = max(s, b_)
print('fare gates', {a: sum(q[0] == a for q in FARE_GATES) for a in S.FARE}, flush=True)

# ---- what is special about the place. Walls are named by two map points in the ring's own order, so the inside is
# on the right and a panel can never end up facing into the concrete. Nothing here takes floor away.
PANELS = [(n, along_wall(a, u, (s0 + s1) / 2), (s1 - s0) / 2 + .4) for n, a, u, s0, s1, _ in SHOPS]
def panel(zone, a, b, z, tall, m, repeat=1, trim=(0., 0.), uv=None, frame='ts_slate', off=.04):
    a, b = V(*at(a)), V(*at(b)); ln = float(np.linalg.norm(b - a)); u = (b - a) / ln; n = V(u[1], -u[0]); a, b = a + u * trim[0], b - u * trim[1]; room, h = room_of(zone), HIGH[zone](*a)
    if frame: room.quad((* (a - u * .07 + n * (off - .015)), h + z - .07), (*(b - a + u * .14), 0), (0, 0, tall + .14), frame, ((0, 0), (2, 0), (0, 1)), 16)
    room.quad((*(a + n * off), h + z), (*(b - a), 0), (0, 0, tall), m, uv or ((0, 1), (repeat, 0), (0, -1)), 40); PANELS.append((zone, tuple((a + b) / 2), float(np.linalg.norm(b - a)) / 2))
    return room
# The rebuilt room's mosaic, floor to ceiling at the walks' scale: our own figures down
# the north entrance and round the east wall, broken only where the Broadway exit stair
# comes through it. The Bryant Park passage keeps its round mosaic.
panel('north_ent', (3693, 1145), (3772, 825), .06, 3.28, 'ts_42_mosaic_north', trim=(.6, .6), frame=None)
panel('hall42', (4142, 1030), (4291, 1321), .06, 3.08, 'ts_42_mosaic_ne', trim=(.3, 10.1), uv=((.015, 1), (.472, 0), (0, -1)), frame=None)
panel('hall42', (4142, 1030), (4291, 1321), .06, 3.08, 'ts_42_mosaic_ne', trim=(13.2, .2), uv=((.670, 1), (.320, 0), (0, -1)), frame=None)
panel('hall42', (4291, 1321), (4455, 1535), .06, 3.08, 'ts_42_mosaic_east', trim=(.2, .4), frame=None)
panel('bryant', (5750, 2468), (6273, 2752), .18, 2.45, 'ts_mosaic', 1, (1.5, 13.), frame=None)
def mural_openings():
    """Our own enamel mural where the walks put the art, over the openings to Broadway.
    A cream bulkhead carries it, cream riveted piers stand in the openings and nothing
    else does, so every bay under the mural is a way through to the wells. The glass
    elevator stands beside the east end, shut behind its yellow gate."""
    room, floor, clear, top = room_of('hall42'), S.UPPER, CLEAR['hall42'], 4.02
    q, ln = toward(room, MURAL[0], MURAL[1], HIGH['hall42'])
    q.box(-.20, .20, -.15, ln + .15, 2.08, top, 'ts_cream', 1.2, 'h+', 20)   # the bulkhead itself
    q.box(-.28, .26, -.15, ln + .15, 2.00, 2.12, 'ts_cream', 1.2, 'h+', 14)   # the cream beam it stands on
    # The ceiling steps up in front of it, in cream beams, the way the walk's does. Without
    # the step the hall's own lid cuts a 1.8 m mural down to a strip from anywhere back.
    q.box(-3.4, .20, -1., ln + 1., top, top + .08, 'ts_ceiling_new', 3., 'h+', 20)
    q.box(-3.46, -3.4, -1., ln + 1., clear - .02, top, 'ts_cream', 1.2, 'h+h-', 16)
    for s in (-1., ln + .88): q.box(-3.4, .20, s, s + .12, clear - .02, top, 'ts_cream', 1.2, 'h+h-', 16)
    for s in np.arange(1.4, ln, 4.57): q.box(-3.4, .10, float(s) - .10, float(s) + .10, top - .26, top, 'ts_cream', 1.2, 'h+', 14)
    lamp(q, -1.15, ln / 2, top - .20, top, False, ln - 1.2)   # one long tube row washing the mural, as in the walk
    for s in np.arange(1.2, ln, 2.3):   # conduit and a sprinkler main tight under the soffit
        q.tube((.34, float(s), 2.30), 'h', .010, .30, 'steel', 5, 8)
    for o, z, r, m in ((.34, 2.38, .042, 'steel'), (.46, 2.44, .026, 'dark'), (.34, 2.58, .020, 'steel')):
        q.rod((o, -.1, z), (o, ln + .1, z), r, m, 7, 8)
    piers = [0.4, 4.2, 7.8, 13.8, 17.9]   # a round hall column already stands just north of the wide middle bay
    for s in piers:
        at_ = tuple(q.put(0, s)[:2])
        draw_column(Place(room, *at_, floor, math.radians(-29)), 2.08, None, 'cream', .19)
        for z in ('hall42', 'upper_bway'): PLAN.block(z, q.area(-.22, .22, s - .22, s + .22), .02)
    # Tube rows in the soffit, one to a bay, so the openings are lit from over people's heads.
    for a, b in zip(piers, piers[1:]): lamp(q, 0, (a + b) / 2, 1.90, 2.00, False, min(2.6, b - a - .7))
    panel('hall42', (3622, 1615), (3321, 1643), 2.12, 1.80, 'ts_mural', trim=(1.1, 1.1), off=.235)   # 16 m by 1.8 m, measured in the walk
    PANELS.append(('hall42', tuple(q.put(0, ln / 2)[:2]), ln / 2))
    # The glass elevator. Stainless frames, glass all round, the cab shut inside it and
    # a yellow scissor gate across the doors, so no route is promised here either.
    e = Place(room, 38.4, 45.6, floor, math.radians(-13)); X, D = 1.18, 1.02
    e.box(-X - .06, X + .06, -D - .06, D + .06, 0, .07, 'ts_charcoal', .8, 'h-', 14)
    e.box(-X - .04, X + .04, -D - .04, D + .04, clear - .38, clear, 'brushed', .8, 'h+', 16)
    e.box(-X, X, -D, D, clear - .46, clear - .38, 'ts_charcoal', .8, 'h+', 12)
    for x in (-X, 0., X):
        for d in (-D, D): e.box(x - .045, x + .045, d - .045, d + .045, 0, clear - .34, 'brushed', .6, 'h+h-', 14)
    for d in (-D / 2, D / 2):
        for x in (-X, X): e.box(x - .045, x + .045, d - .04, d + .04, 0, clear - .34, 'brushed', .6, 'h+h-', 14)
    for z in (.10, 1.08, clear - .52):
        e.box(-X, X, -D - .035, -D + .035, z, z + .07, 'brushed', .7, 'h+h-', 12); e.box(-X, X, D - .035, D + .035, z, z + .07, 'brushed', .7, 'h+h-', 12)
        e.box(-X - .035, -X + .035, -D, D, z, z + .07, 'brushed', .7, 'h+h-', 12); e.box(X - .035, X + .035, -D, D, z, z + .07, 'brushed', .7, 'h+h-', 12)
    # glass on three sides, both faces of it
    for a, b in (((-X, -D), (X, -D)), ((X, -D), (-X, -D)), ((-X, D), (-X, -D)), ((-X, -D), (-X, D)),
            ((X, -D), (X, D)), ((X, D), (X, -D))):
        e.quad((a[0], a[1], .12), (b[0] - a[0], b[1] - a[1], 0), (0, 0, clear - .62), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
    e.box(-X + .16, X - .16, -D + .14, D - .30, .06, 2.42, 'ts_charcoal', .9, 'h-h+', 16)   # the cab, seen through the glass
    for a, b in ((-X + .22, -.035), (.035, X - .22)):   # its doors, to the hall
        e.quad((a, D - .28, .08), (b - a, 0, 0), (0, 0, 2.26), 'brushed', ((0, 2), (.7, 0), (0, -2)), 26)
        e.quad(((a + b) / 2 - .09, D - .265, 1.08), (.18, 0, 0), (0, 0, .72), 'dark', ((0, 1), (1, 0), (0, -1)), 14)
    e.quad((-X, D, .12), (2 * X, 0, 0), (0, 0, clear - .62), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
    e.box(X + .10, X + .24, D - .08, D + .02, .95, 1.38, 'ts_charcoal', .4, 'h-', 12)   # the call plate
    lamp(e, 0, 0, clear - .58, clear - .46, True, 1.7)
    gate = D + .30
    for x in (-X + .02, X - .02): e.tube((x, gate, 0), 'h', .035, 1.18, 'step_paint', 8, 14)
    for z in (.10, 1.14): e.rod((-X + .02, gate, z), (X - .02, gate, z), .026, 'step_paint', 7, 12)
    bars_ = [float(x) for x in np.linspace(-X + .06, X - .06, 13)]
    for a, b in zip(bars_, bars_[1:]):
        e.rod((a, gate, .12), (b, gate, 1.12), .016, 'step_paint', 6, 10)
        e.rod((a, gate, 1.12), (b, gate, .12), .016, 'step_paint', 6, 10)
    PLAN.block('hall42', e.area(-X - .08, X + .28, -D - .08, gate + .07), .04)
    PANELS.append(('hall42', (38.4, 45.6), 1.8))
    return dict(piers=piers, elevator=(38.4, 45.6), opening=2.00)
HALL42_DRESS = mural_openings()

def shuttle_approach():
    """The old track ends are still in the hall in the walks, low black iron round them
    and black columns in their rows, with black framed glass on the wall beside the
    emergency doors instead of a blank white panel."""
    room, clear = room_of('hall42'), CLEAR['hall42']
    p, _, _ = FRAME['shuttle']; low = S.UPPER - S.SHUTTLE
    def rail(pts):
        for (x, d), (x2, d2) in zip(pts, pts[1:]):
            for z, r in ((1.06, .026), (.80, .014), (.54, .014), (.28, .014)): p.rod((x, d, low + z), (x2, d2, low + z), r, 'iron', 7, 10)
            n = max(1, round(math.hypot(x2 - x, d2 - d) / 1.15))
            for i in range(n + 1):
                qx, qd = x + (x2 - x) * i / n, d + (d2 - d) * i / n
                p.tube((qx, qd, low), 'h', .029, 1.11, 'iron', 8, 10); p.tube((qx, qd, low + 1.11), 'h', .048, .055, 'iron', 8, 8)
    rail([(-8.2, -14.5), (-4.05, -14.5), (-4.05, -7.5)])
    rail([(4.05, -13.0), (4.05, -7.0)])
    PLAN.block('hall42', p.area(-4.18, -3.92, -14.5, -7.5), 0.); PLAN.block('hall42', p.area(3.92, 4.18, -13.0, -7.0), 0.)
    for x, ds in ((-4.05, (-14.0, -9.43, -4.86)), (4.05, (-12.0, -7.43))):
        for d in ds:
            at_ = tuple(p.put(x, d)[:2])
            if inside(at_, RING['hall42']): draw_column(Place(room, *at_, S.UPPER, math.radians(-29)), clear, 'hall42', 'dark_steel', .17)
    q, ln = toward(room, at((4144, 1468)), at((4357, 1777)), HIGH['hall42'])
    # The long panel sits .40 m further into the traced wall and stops at 10.0. It used to
    # stand in hall floor, and shuttle routes clipped its south end; moving the drawing
    # keeps every Times Sq trip bit for bit, where a plan block would not.
    for a, b, o in ((.2, 1.5, 0.), (5.3, 10., -.40)):
        q.box(.015 + o, .085 + o, a, b, .10, 2.72, 'ts_charcoal', 1.0, 'h+h-', 16)
        for x, s, t in ((.105 + o, a, b), (.115 + o, b, a)): q.quad((x, s, .18), (0, t - s, 0), (0, 0, 2.46), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
        for z in (.10, 1.08, 2.64): q.box(.07 + o, .14 + o, a, b, z, z + .08, 'ts_charcoal', .8, 'h+h-', 12)
        for d in np.arange(a, b + .1, 1.32): q.box(.065 + o, .145 + o, float(d) - .04, float(d) + .04, .06, 2.76, 'ts_charcoal', .6, 'h+h-', 12)
        lamp(q, .45, (a + b) / 2, clear - .30, clear, False, min(3.4, b - a - .4))
    PANELS.append(('hall42', tuple(q.put(0, 8.0)[:2]), 3.2))
shuttle_approach()
def ads(zone, a, b, first=5.):
    """Lit ad cases along a long blank wall, well apart, from the shared sheet of made-up ads."""
    ln = math.dist(at(a), at(b))
    for i, t in enumerate(np.arange(first, ln - 3, 8.5)):
        A, B = at(a), at(b); q = (A[0] + (B[0] - A[0]) * (t + .9) / ln, A[1] + (B[1] - A[1]) * (t + .9) / ln)
        if any(math.dist(q, m) < r + 1.2 for z, m, r in PANELS if z == zone): continue
        k = (i * 3 + len(zone)) % 8; u, v = k % 4 / 4, k // 4 / 2
        panel(zone, a, b, .85, 1.35, 'ads', trim=(t, ln - t - 1.8), uv=((u + .004, v + .494), (.242, 0), (0, -.488)), frame='steel')
ads('north_ent', (3693, 1145), (3772, 825), 3.); ads('upper_41', (2706, 2220), (3255, 2514))
# The lower rooms themselves. The ring gives the corridor and the cross passages; white utility
# rooms north of the wells, the elevator, green columns on the well lines and the truss round the
# east escalator are what stop it reading as one floor plate with straight walls. Coordinates are
# the 7 frame throughout: s east from its west end, t south of its middle. The ramp keeps its
# slope and its lamps, and loses the transverse strips no walk shows: a pipe bundle over its
# south wall, rails close on both sides, and the white column and shutter at its top instead.
LOWER_DRESS = {}
def lower_rooms():
    room = room_of('lower'); q = seven_place(room); floor, ceil = S.LOWER, S.LOWER + CLEAR['lower']
    wall = lambda a, b, lo=floor, hi=ceil, m='ts_passage_wall': upright(room, seven_xy(*a), seven_xy(*b), lo, hi, m, 28, lambda x, d: floor)
    def face(a, b, z0, z1, m, uv=None, den=28):
        q.quad((a[1], a[0], z0), (b[1] - a[1], b[0] - a[0], 0), (0, 0, z1 - z0), m, uv or ((0, 1), (1, 0), (0, -1)), den)
    def door(s, t, i=0):
        """A cream utility door flush in a north room's tile, the way the walks meet it: a
        hairline steel frame, a kick plate, a lever and one small notice, nothing standing
        proud of the wall and no black window or louver cut into it."""
        face((s - .56, t + .010), (s + .56, t + .010), floor, floor + 2.16, 'steel', ((0, 2), (1, 0), (0, -2)), 18)
        face((s - .505, t + .018), (s + .505, t + .018), floor + .015, floor + 2.105, 'ts_cream', ((0, 2), (.8, 0), (0, -2)), 24)
        face((s - .46, t + .024), (s + .46, t + .024), floor + .02, floor + .15, 'brushed', ((0, 1), (1, 0), (0, -1)), 14)
        face((s - .13, t + .024), (s + .13, t + .024), floor + 1.88, floor + 1.96, 'dark', ((0, 1), (1, 0), (0, -1)), 12)
        face((s - .10, t + .026), (s + .10, t + .026), floor + 1.34, floor + 1.60, 'notice', ((i % 4 / 4, 1), (.25, 0), (0, -1)), 42)
        q.box(t + .018, t + .065, s + .34, s + .40, floor + .97, floor + 1.08, 'dark', .4, '', 10)
        q.rod((t + .075, s + .37, floor + 1.025), (t + .075, s + .23, floor + 1.025), .011, 'brushed', 6, 10)
    def shutter(s0, s1, t):
        q.box(t - .03, t + .10, s0 - .09, s1 + .09, floor + 2.22, floor + 2.48, 'ts_charcoal', .8, 'h-d+d-', 16)
        for s in (s0, s1): q.box(t - .03, t + .09, s - .07, s + .07, floor, floor + 2.30, 'ts_charcoal', .6, 'h-', 14)
        face((s0, t + .045), (s1, t + .045), floor + .03, floor + 2.24, 'ts_shutter', ((0, 1), (1, 0), (0, -1)), 30)
        q.box(t + .03, t + .10, s0, s1, floor, floor + .09, 'steel', .8, 'h-d+d-', 12)
    for s0, t0, s1, t1 in LOWER_BLOCKS:
        wall((s0, t1), (s1, t1)); wall((s0, t0), (s0, t1)); wall((s1, t1), (s1, t0))
        q.box(t1 - .04, t1 + .05, s0, s1, ceil - .16, ceil, 'ts_green', 1.2, 'h+d+d-', 12)   # the steel the tile stops against
        PLAN.block('lower', seven_ring(s0, t0, s1, t1), .04)
    shutter(96.8, 100.0, -4.4); door(102.5, -4.4, 1); door(113.8, -4.4, 2)
    shutter(125.8, 129.0, -4.4); door(131.0, -4.4, 3); door(137.4, -5.4, 0)
    # The same flush cream door in the wall that closes the corridor east of the fixed stair.
    face((132.59, 5.64), (132.59, 6.76), floor, floor + 2.16, 'steel', ((0, 2), (1, 0), (0, -2)), 18)
    face((132.582, 5.695), (132.582, 6.705), floor + .015, floor + 2.105, 'ts_cream', ((0, 2), (.8, 0), (0, -2)), 24)
    face((132.576, 5.74), (132.576, 6.66), floor + .02, floor + .15, 'brushed', ((0, 1), (1, 0), (0, -1)), 14)
    face((132.576, 6.07), (132.576, 6.33), floor + 1.88, floor + 1.96, 'dark', ((0, 1), (1, 0), (0, -1)), 12)
    face((132.574, 6.10), (132.574, 6.30), floor + 1.34, floor + 1.60, 'notice', ((.25, 1), (.25, 0), (0, -1)), 42)
    q.box(6.54, 6.60, 132.515, 132.582, floor + .97, floor + 1.08, 'dark', .4, '', 10)
    q.rod((6.57, 132.505, floor + 1.025), (6.43, 132.505, floor + 1.025), .011, 'brushed', 6, 10)
    # The elevator between the 7 stairs. It does not run, and its yellow gate is shut across
    # the doors, so there is no route here for a board to promise and no board is hung for it.
    s0, t0, s1, t1 = LOWER_ELEVATOR
    face((s0, t0 + .10), (s1, t0 + .10), floor, ceil, 'ts_charcoal', ((0, 2), (2, 0), (0, -2)), 16)
    for s, a, b in ((s0, t0, t1), (s1, t1, t0)):   # glass sides, in stainless frames
        face((s, a), (s, b), floor + .12, ceil - .34, 'glass', ((0, 1), (1, 0), (0, -1)), 8)
        q.box(min(a, b), max(a, b), s - .045, s + .045, floor, floor + .12, 'brushed', .7, 'h-', 14)
        q.box(min(a, b), max(a, b), s - .045, s + .045, ceil - .34, ceil, 'brushed', .7, 'h+d+d-', 14)
        for t in np.linspace(t0, t1, 4): q.box(float(t) - .035, float(t) + .035, s - .05, s + .05, floor, ceil, 'brushed', .7, 'h+h-', 14)
    q.box(t1 - .08, t1 + .04, s0 - .05, s1 + .05, ceil - .42, ceil, 'brushed', .8, 'h+d+d-', 16)
    q.box(t1 - .05, t1 + .02, s0, s1, floor, floor + .05, 'steel', .8, 'h-d+d-', 12)
    for s in (s0 + .04, (s0 + s1) / 2, s1 - .04): q.box(t1 - .07, t1 + .04, s - .045, s + .045, floor, ceil - .38, 'brushed', .7, 'h+h-', 14)
    for a, b in ((s0 + .10, (s0 + s1) / 2 - .035), ((s0 + s1) / 2 + .035, s1 - .10)):
        face((a, t1 - .015), (b, t1 - .015), floor + .05, ceil - .46, 'brushed', ((0, 2), (.7, 0), (0, -2)), 24)
        face(((a + b) / 2 - .09, t1 - .005), ((a + b) / 2 + .09, t1 - .005), floor + 1.05, floor + 1.78, 'dark', ((0, 1), (1, 0), (0, -1)), 14)
    q.box(t1 + .02, t1 + .09, s1 + .10, s1 + .24, floor + .95, floor + 1.35, 'ts_charcoal', .4, 'h-', 12)   # the call plate, past the gate
    gate = t1 + .24
    for s in (s0 + .02, s1 - .02): q.tube((gate, s, floor), 'h', .035, 1.18, 'step_paint', 8, 14)
    for z in (.10, 1.14): q.rod((gate, s0 + .02, floor + z), (gate, s1 - .02, floor + z), .026, 'step_paint', 7, 12)
    bars = [float(s) for s in np.linspace(s0 + .06, s1 - .06, 13)]
    for a, b in zip(bars, bars[1:]):
        q.rod((gate, a, floor + .12), (gate, b, floor + 1.12), .016, 'step_paint', 6, 10)
        q.rod((gate, a, floor + 1.12), (gate, b, floor + .12), .016, 'step_paint', 6, 10)
    PLAN.block('lower', seven_ring(s0, t0, s1, gate + .06), .04)
    # Green columns on both well lines, clear of every stair foot and cross opening. A grid
    # over the whole level put them in utility rooms and in front of boards instead.
    columns = [(s, 2.05) for s in (96.5, 101.0, 104.8, 111.2, 115.8, 123.8, 128.2)] + \
        [(s, -2.05) for s in (96.5, 101.0, 104.8, 111.2, 115.8, 123.8, 128.2)]
    for i, (s, t) in enumerate(columns):
        draw_column(Place(room, *seven_xy(s, t), floor, math.radians(-29)), CLEAR['lower'], 'lower', 'green', .18,
            None, i % 4 if i % 5 == 2 else None)
    # Plate girders over the 7 wells, under the ceiling the wells are cut beside.
    for name in ('seven_lower_w', 'seven_lower_e'):
        st = STAIR[name]; a = seven_st(*st.f)[0] + OPENING[name][0] - .8; b = seven_st(*st.t)[0] + .6
        for t in (-1.52, 1.52):
            q.box(t - .10, t + .10, a, b, ceil - .40, ceil - .04, 'ts_green', 1.2, 'h+d+d-', 14)
            q.box(t - .17, t + .17, a, b, ceil - .44, ceil - .40, 'ts_green', 1.2, 'h+d+d-', 14)
        for s in (a + .4, b - .4): q.box(-1.52, 1.52, s - .08, s + .08, ceil - .34, ceil - .04, 'ts_green', 1.2, 'h+x+x-', 12)
    # The east escalator passes through a railed green truss well, not into the floor. Its
    # cheeks stop under this level, so the well gets its own walls down to them, rails round
    # the north and west, posts and crosses on the north line, and a brow where the bank
    # leaves through the east wall. Tile closes that wall under the fixed stair beside it.
    for a, b in (((133.7, -1.92), (140.7, -1.92)), ((140.7, 1.92), (133.7, 1.92)), ((133.7, 1.92), (133.7, -1.92))):
        wall(a, b, 2.55, floor + .02, 'ts_seven_wall')
    railing(room, seven_xy(133.5, -2.04), seven_xy(140.6, -2.04), lambda x, d: floor, ('lower',))
    railing(room, seven_xy(133.5, 1.88), seven_xy(133.5, -2.04), lambda x, d: floor, ('lower',))
    q.box(-2.16, -1.92, 133.4, 140.7, ceil - .42, ceil - .04, 'ts_green', 1.2, 'h+d+d-', 14)
    posts = [133.5, 135.9, 138.3, 140.55]
    for s in posts: q.box(-2.12, -1.96, s - .08, s + .08, floor, ceil - .04, 'ts_green', .8, 'h+h-', 16)
    for a, b in zip(posts, posts[1:]):
        q.rod((-2.04, a, floor + 1.12), (-2.04, b, ceil - .48), .042, 'ts_green', 6, 12)
        q.rod((-2.04, a, ceil - .48), (-2.04, b, floor + 1.12), .032, 'ts_green', 6, 12)
    wall((140.6, 1.92), (140.6, 4.75))
    q.box(-1.98, 1.98, 140.48, 140.66, ceil - .20, ceil, 'ts_green', 1.0, 'h+x+x-', 12)
    PLAN.block('lower', seven_ring(133.5, -2.10, 140.7, 1.92), .02)
    # Mosaic people on the south wall and in both cross passages: six of our own, life size
    # and solid, in groups with blank tile between them. They are spoken for before the
    # wall things below, so nothing stands in front of a figure.
    people = [(s, 7.79, 270, c) for s, c in ((98.2, 'a'), (100.7, 'b'), (111.8, 'f'), (114.3, 'c'), (124.9, 'd'), (127.9, 'e'))]
    people += [(105.45, -9.2, 180, 'c'), (105.45, -11.6, 180, 'a'), (110.15, -10.3, 0, 'e'),
        (118.75, -9.3, 180, 'd'), (118.75, -11.8, 180, 'f'), (123.25, -10.4, 0, 'b')]
    for s, t, turn, c in people:
        prop(q, f'ts_person_{c}', t, s, 'lower', turn=turn, h=floor)
        PANELS.append(('lower', seven_xy(s, t), 1.05 if c == 'd' else .85))
    # The ramp, contained south of the escalator and its fixed stair.
    ramp = lambda s, t=6.: HIGH['pa_ramp'](*seven_xy(s, t))
    for o, z, r, mat in ((.12, .18, .058, 'ts_cream'), (.24, .14, .046, 'ts_cream'), (.35, .20, .040, 'steel'),
            (.45, .15, .032, 'ts_cream'), (.54, .23, .028, 'ts_cream'), (.62, .18, .024, 'dark'),
            (.18, .34, .038, 'ts_cream'), (.30, .38, .030, 'steel'), (.42, .36, .026, 'ts_cream'),
            (.52, .42, .020, 'dark'), (.24, .52, .024, 'ts_cream'), (.38, .55, .018, 'steel')):
        pts = [(8.2 - o, float(s), ramp(float(s)) + CLEAR['pa_ramp'] - z) for s in np.arange(72., 94.1, 2.75)]
        for a, b in zip(pts, pts[1:]): q.rod(a, b, r, mat, 7, 8)
    for s in np.arange(74., 94., 4.5):
        z = ramp(float(s)) + CLEAR['pa_ramp']
        q.box(7.48, 8.2, float(s) - .025, float(s) + .025, z - .62, z - .58, 'steel', .7, 'h+h-x+', 8)
        q.tube((7.56, float(s), z - .62), 'h', .010, .62, 'steel', 5, 8)
    def rails(s0, s1, t):
        pts = [float(s) for s in np.arange(s0, s1 + .1, 2.2)]
        if pts[-1] < s1 - .2: pts.append(s1)
        for s in pts: q.tube((t, s, ramp(s, t)), 'h', .021, .92, 'brushed', 7, 12)
        for a, b in zip(pts, pts[1:]):
            for z, r in ((.92, .021), (.55, .015), (.22, .012)):
                q.rod((t, a, ramp(a, t) + z), (t, b, ramp(b, t) + z), r, 'brushed', 7, 12)
    rails(72.3, 93.8, 8.02); rails(72.3, 84.7, 2.20); rails(85.3, 93.8, 4.95)
    # The white column where the passage widens at the top, and a shutter in the south wall.
    s, t, h = 74.6, 4.95, ramp(74.6, 4.95)
    for a, b in (((s - .30, t + .30), (s + .30, t + .30)), ((s + .30, t - .30), (s - .30, t - .30)),
            ((s - .30, t - .30), (s - .30, t + .30)), ((s + .30, t + .30), (s + .30, t - .30))):
        upright(room, seven_xy(*a), seven_xy(*b), h - .05, h + CLEAR['pa_ramp'], 'ts_pa_wall', 28, lambda x, d: h)
    q.box(t - .37, t + .37, s - .37, s + .37, h + CLEAR['pa_ramp'] - .22, h + CLEAR['pa_ramp'], 'ts_cream', .7, 'h+', 14)
    PLAN.block('pa_ramp', seven_ring(s - .32, t - .32, s + .32, t + .32), .05)
    a, b = 75.8, 79.2
    q.face((8.16, b, ramp(b) + .04), (8.16, a, ramp(a) + .04), (8.16, a, ramp(a) + 2.24), (8.16, b, ramp(b) + 2.24),
        'ts_shutter', ((0, 1), (1, 1), (1, 0), (0, 0)), 30)
    for s in (a, b): q.box(8.08, 8.20, s - .07, s + .07, ramp(s), ramp(s) + 2.34, 'ts_charcoal', .6, 'h-', 14)
    q.rod((8.12, a, ramp(a) + 2.34), (8.12, b, ramp(b) + 2.34), .075, 'ts_charcoal', 8, 12)
    lamp(q, 6.5, 90.6, ramp(90.6) + CLEAR['pa_ramp'] - .28, ramp(90.6) + CLEAR['pa_ramp'], False, 2.4)
    # Conduit tight to the south ceiling edge and down both cross passages, where the
    # walks have it, and bins against two well columns.
    for o, z, r, mat in ((.16, .14, .040, 'ts_cream'), (.28, .11, .028, 'steel'), (.37, .18, .022, 'dark'), (.22, .30, .018, 'ts_cream')):
        q.rod((7.8 - o, 94.2, ceil - z), (7.8 - o, 132.4, ceil - z), r, mat, 7, 8)
    for s in (105.75, 119.05):
        for o, z, r, mat in ((0., .14, .036, 'ts_cream'), (.14, .11, .024, 'steel'), (.24, .19, .018, 'dark')):
            q.rod((-12.4, s + o, ceil - z), (-4.2, s + o, ceil - z), r, mat, 7, 8)
    for s, t in ((101.0, 2.68), (128.2, 2.68)): prop(q, 'bin', t, s, 'lower', foot=(.6, .6), h=floor)
    # Cream steel only where the walks have it, over the west corridor, with small brackets
    # to the south wall and the column line. East of it the ceiling is flat. One row of
    # broad transverse fixtures runs the corridor, between the beams where there are beams
    # and clear of every board. The 1 2 3 split board's bay gets a fixture either side of it,
    # because its beams shut the rest of the row out and one face baked near black; the
    # cross-passage rows stop north of their mouth boards. The cross passages get the same
    # fixtures across them, and the north aisle short ones of its own. A grid of little tubes in two rows was neither.
    beams = (96.8, 100.3, 103.8, 107.3)
    for s in beams:
        q.box(1.95, 7.8, s - .14, s + .14, ceil - .32, ceil, 'ts_cream', 1.2, 'h+', 16)
        q.box(1.95, 7.8, s - .20, s + .20, ceil - .365, ceil - .32, 'ts_cream', 1.2, 'h+', 16)
        for t in (3.2, 4.7, 6.2): q.box(t - .025, t + .025, s - .18, s + .18, ceil - .32, ceil - .04, 'ts_cream', .7, 'h+h-', 10)
        q.rod((7.72, s, ceil - .80), (6.82, s, ceil - .35), .046, 'ts_cream', 6, 12)
        q.box(7.68, 7.80, s - .16, s + .16, ceil - .90, ceil - .60, 'ts_cream', .6, 'h+h-', 12)
        q.rod((2.08, s, ceil - .72), (2.88, s, ceil - .35), .040, 'ts_cream', 6, 12)
    def fixture(s, t, ln, across=True):
        a, b = (ln / 2, .17) if across else (.17, ln / 2); c, d = (ln / 2 - .09, .115) if across else (.115, ln / 2 - .09)
        q.box(t - a, t + a, s - b, s + b, ceil - .155, ceil - .025, 'ts_cream', 1.2, 'h+', 16)
        q.box(t - c, t + c, s - d, s + d, ceil - .178, ceil - .148, 'lamp', 1, 'h+', 12)
        q.box(t - (.014 if across else .12), t + (.014 if across else .12), s - (.12 if across else .014), s + (.12 if across else .014), ceil - .182, ceil - .148, 'steel', .4, '', 8)
        for o in (-ln / 3, ln / 3): q.tube((t + o if across else t, s if across else s + o, ceil - .025), 'h', .012, .025, 'steel', 5, 8)
    fixtures = [(s, 4.7, 4.4, True) for s in (98.6, 100.85, 103.0, 105.6, 110.0, 114.6, 119.2, 123.8, 128.0)]
    fixtures += [(s, t, 3.2, False) for s in (107.8, 121.0) for t in (-11.2, -8.8, -6.4)]
    fixtures += [(112.5, -3.2, 1.9, True), (126.5, -3.2, 1.9, True), (137.5, -3.8, 2.3, True)]
    for args in fixtures: fixture(*args)
    LOWER_DRESS.update(blocks=len(LOWER_BLOCKS), columns=len(columns), people=len(people), elevator=LOWER_ELEVATOR,
        well=(133.5, -2.10, 140.7, 1.92), ramp_column=(74.6, 4.95), beams=beams, fixtures=fixtures)
lower_rooms()
def lamps_along(zone, a, b, every=4., offsets=(0.,)):
    """Rows of tubes down a corridor. The hall grid is axis-aligned, so a diagonal passage can slip between it."""
    a, b = V(*a), V(*b); ln = float(np.linalg.norm(b - a)); u = (b - a) / ln; n = V(-u[1], u[0]); clear = CLEAR[zone]
    for t in np.arange(2., ln - 1, every):
        for o in offsets:
            c = a + u * t + n * o
            if inside(tuple(c), RING[zone]): lamp(Place(room_of(zone), *c, HIGH[zone](*c), math.atan2(-u[0], u[1])), 0, 0, clear - .28, clear, False, 2.4)

# Port Authority barrel vaults, one arc after another across the passage.
_a,_b=V(-80.,24.5),V(-145.,62.); _u=(_b-_a)/np.linalg.norm(_b-_a); _n=V(-_u[1],_u[0]); _room=room_of('pa_passage')
for _t in np.arange(-4,76,2.4):
    for _i in range(8):
        _d=_t+_i*.35; _c=_a+_u*_d; _z=HIGH['pa_passage'](*_c)+2.10+.55*math.sin(math.pi*(_i+.5)/8)
        _p=_c-_n*5.2; _room.quad((*_p,_z),(*(_n*10.4),0),(*(_u*.35),.35*math.pi/8*math.cos(math.pi*(_i+.5)/8)),'ts_cream',((0,0),(2,0),(0,.1)),20)
    _c=_a+_u*_t; _room.quad((*(_c-_n*5.2),HIGH['pa_passage'](*_c)+2.05),(*(_n*10.4),0),(*(_u*.3),0),'ts_cream',((0,0),(2,0),(0,.1)),16)
    _c=_a+_u*(_t+1.4); lamp(Place(_room,*_c,HIGH['pa_passage'](*_c),math.atan2(-_u[0],_u[1])+math.pi/2),0,0,2.55,2.72,False,2.4)




lamps_along('pa_ramp', (-56., 14.5), (-77., 25.5), 3.5, (-1.5, 1.5)); lamps_along('bryant', (166., -13.5), (196., -29.5), 3.)
for _q in ((-34.6, 24.6), (-31., 22.), (-37., 27.)):
    lamp(Place(room_of('upper_41'), *_q, HIGH['upper_41'](*_q), math.radians(-29)), 0, 0, CLEAR['upper_41'] - .22, CLEAR['upper_41'], True, 2.4)
# Eight poem boards over the passage. The real plaques sit flat on the beams, but every
# beam here has pipe bundles across its free stretch, so a flat plaque loses its words.
a, b = V(-82., 26.), V(-128., 52.5); u = (b - a) / np.linalg.norm(b - a); n = V(-u[1], u[0]); room = room_of('pa_passage')
for i in range(8):
    c = a + (b - a) * (i + .5) / 8; z = HIGH['pa_passage'](*c) + 2.02
    for way in (1, -1):
        P = c - n * .85 * way + u * .025 * way
        room.quad((*P, z), (*(n * 1.7 * way), 0), (0, 0, .34), 'ts_poem', ((0, (i + 1) / 8), (1, 0), (0, -1 / 8)), 40)
    for o in (-.65, .65): room.tube((*(c + n * o), z + .34), 'h', .010, CLEAR['pa_passage'] - 2.36, 'steel', 5, 10)

# Mosaic plaques let into the friezes, and the big name tablets where a hall is tall enough to carry one. They go
# only on drawn wall, clear of shops, art and stairs, and the props below keep off them in turn.
def wall_quad(n, a, u, c, w, lo, tall, m, uv, off=.035):
    q = along_wall(a, u, c - w / 2, off); room_of(n).quad((*q, HIGH[n](*q) + lo), (u[0] * w, u[1] * w, 0), (0, 0, tall), m, uv, 42)
    PANELS.append((n, along_wall(a, u, c), w / 2 + .3))
def free_wall(n, a, u, c, w):
    q = along_wall(a, u, c)
    return not near_stair(n, *q, 1.2) and not (n == 'lower' and in_lower_block(*q, .25)) and not any(math.dist(q, m) < r + w / 2 + .5 for z, m, r in PANELS if z == n)
for n, kind, lo in (('hall42_w', 0, 2.10), ('upper_bway', 1, 2.14), ('upper_7ave', 0, 2.04), ('irt_40', 0, 2.08), ('bmt_40', 2, 2.12), ('pa_passage', 3, 1.92)):
    for a, u, s, t in STRETCHES[n]:
        for c in np.arange(s + 4.5, t - 3, 13.5):
            if n == 'pa_passage' and math.dist(along_wall(a, u, c), (-105.78, 47.09)) < 3.41:
                # the brass poster row hangs here, a thing of its own file: slide the plaque along the
                # same wall until 40 cm are free between it and the row, and 40 cm at the wall's end
                slid = [c + o for o in sorted(np.arange(-6, 6.01, .05), key=abs)
                        if s + .73 <= c + o <= t - .73 and math.dist(along_wall(a, u, c + o), (-105.78, 47.09)) >= 3.41 and free_wall(n, a, u, c + o, .66)]
                if slid: c = slid[0]
                else:
                    # no room on this stretch: the next stretch of the same wall, past the stair
                    nxt = [(aa, uu, (ss + tt) / 2) for aa, uu, ss, tt in STRETCHES[n]
                           if aa == a and uu == u and ss > t and tt - ss >= 1.46 and free_wall(n, aa, uu, (ss + tt) / 2, .66)]
                    if not nxt: continue
                    a, u, c = nxt[0]
            if free_wall(n, a, u, c, .66): wall_quad(n, a, u, float(c), .66, lo, .66, 'ts_mosaics', ((kind / 4, 1), (.25, 0), (0, -1)))
for n, w, lo in (('north_ent', 3.4, 2.72), ('hall42_w', 2.5, 1.72), ('hall42', 2.5, 1.86), ('upper_41', 2.5, 1.78)):
    # the longest clear stretch gets the name, once per hall
    spots = [(t - s, a, u, c) for a, u, s, t in STRETCHES[n] if t - s > w + 3 for c in np.arange(s + w / 2 + 1.5, t - w / 2 - 1.4, 2.0) if free_wall(n, a, u, c, w)]
    if spots:
        _, a, u, c = max(spots); wall_quad(n, a, u, float(c), w, lo, w * .30, 'ts_tablets', ((0, .5), (1, 0), (0, -.25)))

# ---- what stands in the halls. Times Sq had nineteen clocks and nothing else, which is why every hall read as
# an empty tiled box. Wall things go only on wall the builder really drew, in whole stretches of it, clear of
# the mural, the glass, the mosaics and every stair mouth. Nobody scanned these spots, so the kinds and the
# spacing are the ones in the footage, and the plan says whether there is floor in front of a spot. Anything deep
# enough to take floor away also needs a clear corridor in front of it, or a bank of machines narrows a hall that
# a trainload has to get through.
WIDE = {'machine': (.95, .28), 'map_case': (1.25, .07), 'notice_case': (1.65, .07), 'cabinet': (.9, 0), 'ad_0': (1.15, 0), 'ad_1': (1.15, 0), 'ad_2': (1.15, 0), 'ad_wide_0': (2.8, 0), 'ad_wide_1': (2.8, 0), 'shutter': (3.3, .02), 'hoarding': (3.7, .03), 'newsstand': (3.1, .74), 'emergency': (.45, 0), 'plain_door': (1.1, .03), 'glass_case': (1.03, .07), 'red_recess': (.42, 0), 'newspaper_rack': (1.25, .26)}
KINDS = ('ad_wide_0', 'map_case', 'machine', 'ad_0', 'notice_case', 'hoarding', 'ad_1', 'plain_door', 'ad_wide_1', 'cabinet', 'machine', 'ad_2', 'glass_case', 'map_case', 'ad_0', 'emergency', 'notice_case', 'red_recess')
QUIET = ('ad_0', 'notice_case', 'plain_door', 'ad_1', 'emergency', 'map_case', 'cabinet')
on_floor = lambda n, q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[n]]
mouths = lambda n: [tuple(v) for st in STAIR.values() for v in ((st.f,) if st.lower == n else (st.t,) if st.upper == n else ())]
placed = []
for n, walls in HALL_WALLS.items():
    if n in ('pa_ramp','pa_passage'): continue   # mosaic, and a ramp nobody puts a ticket machine on
    by_edge = {}
    for a, b, p, q in walls: by_edge.setdefault((a, b), []).append((math.dist(a, p), math.dist(a, q)))
    stretches = []
    for (a, b), parts in by_edge.items():
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        for s, t in sorted(parts):
            if stretches and stretches[-1][:2] == (a, u) and s - stretches[-1][3] < .02: stretches[-1] = (a, u, stretches[-1][2], t)
            else: stretches.append((a, u, s, t))
    kinds, k = (('ad_0','ad_1','ad_2','glass_case') if n=='pa_passage' else QUIET if n in ('lower', 'bryant') else KINDS), len(n)
    for a, u, s, t in stretches:
        inn = (u[1], -u[0])
        if wall_material(n, u) == 'ts_41_wall' and n in ('upper_41', 'upper_7ave', 'upper_bway'): continue   # glass carries niches, not posters or machines
        for at_ in np.arange(s + 1.6, t - 1.2, 3.6 if kinds is KINDS else 2.2 if n=='pa_passage' else 4.6):
            name = kinds[k % len(kinds)]; k += 1; w, off = WIDE[name]
            if at_ - w / 2 < s + .25 or at_ + w / 2 > t - .25:
                if t - s < w + .5 or at_ > s + 2: continue
                at_ = (s + t) / 2
            q = (a[0] + u[0] * at_, a[1] + u[1] * at_); front = (q[0] + inn[0] * (off + .8), q[1] + inn[1] * (off + .8))
            if not on_floor(n, front) or (name in ('machine', 'newsstand', 'newspaper_rack') and not on_floor(n, (q[0] + inn[0] * (off + 2.6), q[1] + inn[1] * (off + 2.6)))) or (n == 'lower' and in_lower_block(*front, .25)) or near_stair(n, *q, .7) or near_fare(n, *q, 1.7) or any(math.dist(q, m) < 3.4 for m in mouths(n)) or any(math.dist(q, c) < r + w / 2 + .6 for z, c, r in PANELS if z == n) or any(math.dist(q, o) < 2.7 for o in placed): continue
            for o in (0., 1.05, -1.05) if name == 'machine' and s + .8 < at_ - 1.05 and at_ + 1.05 < t - .8 else (0.,):
                c = (q[0] + u[0] * o, q[1] + u[1] * o); place = Place(room_of(n), c[0] + inn[0] * off, c[1] + inn[1] * off, HIGH[n](*c), math.atan2(inn[0], -inn[1])); prop(place, name, 0, 0, n)
                if name in ('machine', 'newsstand', 'newspaper_rack'): PLAN.block(n, place.area(-w / 2, w / 2, -.35, .35), .05)
            placed.append(q)
for i, (n, x, d) in enumerate(COLUMNS):
    # Bins and help points stand against columns, cameras hang by them, and a totem only where the hall is wide.
    room, h = room_of(n), HIGH[n](x, d)
    if i % 5 == 2: prop(Place(room, x, d, h, 0.), 'dome_cam', .35, 0, n, h=CLEAR[n] - .06)
    name = 'bin' if i % 9 == 0 else 'help' if i % 17 == 8 else 'info_totem' if i % 23 == 11 else None
    if name and not (name != 'bin' and n == 'hall42' and math.dist((x, d), (64.7, 48.7)) < 5.0) and on_floor(n, (x + .62, d)) and not near_stair(n, x + .62, d, 4.0) and not near_fare(n, x + .62, d, 1.3): prop(Place(room, x, d, h, 0.), name, .62, 0, n, foot=(.6, .6) if name == 'bin' else (.4, .6))

# ---- trains. Fourteen berths, the N, R and W taking turns on the BMT locals, and one sign row shared by both shuttle tracks.
RED, PURPLE, YELLOW, GRAY, WHITE, BLACK = 'EE352E', 'B933AD', 'F6BC26', '808183', '#FFFFFF', '#000000'
T = lambda l, c, ink, to, way, row, cars: (l, '#' + c, 'circle', ink, to.replace(' ', '_'), way.replace(' ', '_'), row, cars)
SERV = {
    'shuttle/north': [T('S', GRAY, WHITE, 'Grand Central', 'Grand Central', 0, 'r62s')],
    'shuttle/south': [T('S', GRAY, WHITE, 'Grand Central', 'Grand Central', 0, 'r62s')],
    'irt_down/local': [T('1', RED, WHITE, 'South Ferry', 'Downtown', 1, 'r62')],
    'irt_down/express': [T('2', RED, WHITE, 'Flatbush Av', 'Downtown', 2, 'r142'), T('3', RED, WHITE, 'New Lots Av', 'Downtown', 3, 'r62')],
    'irt_up/express': [T('2', RED, WHITE, 'Wakefield-241 St', 'Uptown', 4, 'r142'), T('3', RED, WHITE, 'Harlem-148 St', 'Uptown', 5, 'r62')],
    'irt_up/local': [T('1', RED, WHITE, 'Van Cortlandt Park-242 St', 'Uptown', 6, 'r62')],
    'seven/queens': [T('7', PURPLE, WHITE, 'Flushing-Main St', 'Queens', 7, 'r142'), ('7', '#'+PURPLE, 'diamond', WHITE, 'Flushing-Main_St', 'Queens', 17, 'r142')],
    'seven/yards': [T('7', PURPLE, WHITE, '34 St-Hudson Yards', 'Hudson Yards', 8, 'r142')],
    # At Times Sq the N stops on the local track with the R and W, and the Q has the express to itself. Union Sq
    # really is the other way, with the N and Q on the express. The N runs the W's eight older cars, so it takes
    # turns in that berth; one track timetable cycles R, W, N, and trains can't stand in a berth at once.
    'bmt_down/local': [T('R', YELLOW, BLACK, 'Bay Ridge-95 St', 'Downtown', 9, 'r160')],
    'bmt_down/w': [T('W', YELLOW, BLACK, 'Whitehall St', 'Downtown', 10, 'r68'), T('N', YELLOW, BLACK, 'Coney Island', 'Downtown', 11, 'r68')],
    'bmt_down/express': [T('Q', YELLOW, BLACK, 'Coney Island', 'Downtown', 12, 'r46')],
    'bmt_up/express': [T('Q', YELLOW, BLACK, '96 St', 'Uptown', 14, 'r46')],
    'bmt_up/local': [T('R', YELLOW, BLACK, 'Forest Hills-71 Av', 'Uptown', 15, 'r160')],
    'bmt_up/w': [T('W', YELLOW, BLACK, 'Astoria-Ditmars Blvd', 'Uptown', 16, 'r68'), T('N', YELLOW, BLACK, 'Astoria-Ditmars Blvd', 'Uptown', 13, 'r68')],
}
BERTHS = [('shuttle/north', -1, 1, 6, 12), ('shuttle/south', 1, 1, 6, 12),
    ('irt_down/local', -1, -1, 10, 10), ('irt_down/express', 1, -1, 10, 16), ('irt_up/express', -1, 1, 10, 16), ('irt_up/local', 1, 1, 10, 10),
    ('seven/queens', 1, 1, 10, 16), ('seven/yards', -1, -1, 10, 14),
    ('bmt_down/local', -1, -1, 10, 8), ('bmt_down/w', -1, -1, 8, 7), ('bmt_down/express', 1, -1, 8, 15),
    ('bmt_up/express', -1, 1, 8, 15), ('bmt_up/local', 1, 1, 10, 8), ('bmt_up/w', 1, 1, 8, 7)]
SHARE = {'bmt_down/w': 'bmt_down/local', 'bmt_up/w': 'bmt_up/local'}; cars_room = Room(.2)   # stand-ins, so the light knows a train is in
FLOOR = {'bmt_down/express': 'r68', 'bmt_up/express': 'r68'}   # the Q's newer cars keep the older train's length and doors, so the express floor doesn't move
for name, edge, drives, cars, busy in BERTHS:
    stop = name.split('/')[0]; p, ln, w = FRAME[stop]; kind = FLOOR.get(name, SERV[name][0][-1]); zone = 'tr_' + name.replace('/', '_'); both = name in SHARE or name in SHARE.values()
    r = train(p, name, edge * w / 2, -edge, ln, kind, drives, zone, ('Times_Sq-42_St', stop), SERV[name], cars, both, .28 if both else 0.); name in SHARE or lit_train(cars_room, r, kind, cars)
    doors = sum(text.startswith(f'door {name} ') for text, *_ in PLAN.after)
    if doors != cars * len(CARS[kind][2]): raise SystemExit(f'{name} kept {doors} doors for {cars} cars on a {ln:.1f} m platform')
    if both: PLAN.tuck[zone] = PLAN.sheet[stop]
    if name in SHARE: PLAN.after.append((f'share {name} {SHARE[name]}', stop, 0., 0.))
    PLAN.after.append((f'goal {name.replace("/", "_")} {busy} train {name}', stop, 0., 0.)); NEXT.append((stop, zone)); PIECE_OF[zone] = PIECE_OF[stop]

# ---- signs over stair feet and tops, plus the few hall choices a transfer needs
WHAT = {'irt_down': ('(123)', 'Downtown'), 'irt_up': ('(123)', 'Uptown'), 'bmt_down': ('(NQRW)', 'Downtown'),
    'bmt_up': ('(NQRW)', 'Uptown'), 'seven': ('(7)', 'Flushing &\nHudson Yards'), 'shuttle': ('(S)', 'Grand Central')}
def hang(n, x, d, angle, board, w=2.8): sign(Place(room_of(n), x, d, HIGH[n](x, d), angle), 0, 0, board, None, CLEAR[n] - .08, min(2.05, CLEAR[n] - .62), n, w)
def above(st, board):   # an escalator's sign hangs over a lane, and an enclosed flight's stands clear of its tiled mouth and tablet
    q = st.p.put(-.75 if st.name.startswith('seven_esc') else 0, st.ln + (1.15 if st.name in ENCLOSED else .3)); hang(st.upper, q[0], q[1], math.atan2(st.u[0], -st.u[1]), board)
def below(st, board):
    q = st.p.put(.75 if st.name.startswith('seven_esc') else 0, -.45); hang(st.lower, q[0], q[1], math.atan2(-st.u[0], st.u[1]), board)
for n, st in STAIR.items():
    if 'shuttle' not in (st.lower, st.upper): continue   # times_sq_signs.py signs the rest with their real words
    if n in EXIT:
        n == 'ex_42_north' or below(st, long_board(2.8, '^', 'Exit', EXIT[n][0])); continue
    if st.lower in WHAT: above(st, long_board(2.8, 'v', *WHAT[st.lower], to=[('v', (st.lower,))]))
    if st.upper in WHAT and st.lower not in WHAT: below(st, long_board(2.8, '^', *WHAT[st.upper], to=[('^', (st.upper,))]))
    if st.upper in UPPER_ROOMS and st.lower in WHAT:
        words, to = (('(123S)', ('irt_down', 'irt_up', 'shuttle')) if st.lower == 'seven' else
            ('(SNQRW)', ('shuttle', 'bmt_down', 'bmt_up')) if st.lower.startswith('irt') else ('(123S)', ('irt_down', 'irt_up', 'shuttle')))
        below(st, long_board(3.1, '^', 'Exit', words, to=[('^', to)]))
    if st.upper == 'lower': below(st, long_board(2.8, '^', '(123)', '7 Avenue', to=[('^', ('irt_down', 'irt_up'))]))
    if st.lower == 'lower': above(st, long_board(2.8, 'v', '(7)', 'Flushing &\nHudson Yards', to=[('v', ('seven',))]))
    if st.lower == 'hall42': above(st, long_board(3.2, 'v', 'Exit', '(1237NQRW)', to=[('v', ('irt_down', 'irt_up', 'bmt_down', 'bmt_up', 'seven'))]))
    if st.upper in ('irt_40', 'bmt_40'): below(st, long_board(2.8, '^', 'Exit', '40 St'))
    if st.upper == 'pa_passage': below(st, long_board(2.8, '^', 'Port Authority'))
# The fixed stairs, with boards already on the sheet and no new words. They say less than the walks
# and still tell the truth: the west stair comes up by the 41 St and 7 Avenue way out, and the east
# stair is the way to the shuttle and the N Q R W. The ramp foot's full board is in times_sq_signs.py,
# over the contained ramp, so no short copy hangs beside it. Neither fixed top gets a board of its
# own: the walks show the escalator mouths signed, not a separate fixed-stair board in the hall.
below(STAIR['lower_41_w'], long_board(2.8, '^', 'Exit', '41 St & 7 Av'))
below(STAIR['lower_41_e'], long_board(3.1, '^', 'Exit', '(SNQRW)', to=[('^', ('shuttle', 'bmt_down', 'bmt_up'))]))
def hall_sign(n, a, b, board):
    a, b = at(a), at(b); f = (b[0] - a[0], b[1] - a[1]); hang(n, *a, math.atan2(-f[0], f[1]), board, 3.1)

exec(open(HERE + '/times_sq_signs.py').read())
import sign_faces; FACE_W, FACE_H, FACE_RECTS = sign_faces.atlas([('face', q) for q in FACES])
for r in ROOMS.values():
    for i, (P, U, W, m, uv, den) in enumerate(r.q):
        if m.rstrip('*') == 'ts_sign_faces':
            k = round(uv[0][0] * 2) + round((uv[0][1] - 1 / 512) * 512) * 2; x_, y_, w_, h_ = FACE_RECTS[k]
            r.q[i] = (P, U, W, m, [V(x_ / FACE_W, (y_ + h_) / FACE_H), V(w_ / FACE_W, 0), V(0, -h_ / FACE_H)], den)

# Track plates on the shuttle columns, Track 4 on the north row and Track 1 on the south, facing both
# ways down the platform the way the name plates do. They are asked for last, so every board already on
# the sign sheet keeps the place it had. Nothing here points anywhere, so no sign promises a route.
p, ln, w = FRAME['shuttle']
for sgn, d in SHUTTLE_PLATES:
    i = board(long_board(.38, 'Track\n4' if sgn < 0 else 'Track\n1')); u, v = i % 2 * .5, i // 2 / 64; x = sgn * SHUTTLE_ROW
    for s in (-1, 1):
        p.box(x - .20, x + .20, *sorted((d + s * .14, d + s * .176)), 1.58, 2.11, 'dark', .6, '', 12)
        p.quad((x + s * .19, d + s * .183, 1.62), (-s * .38, 0, 0), (0, 0, .45), 'sign_board', ((u, v + 1 / 64), (.5, 0), (0, -1 / 64)), 50)

# The 43 St board itself is in times_sq_signs.py, with its real words; the map says 43 St too.

# The kit hardcodes a few names (hanging signs, column plates, wall tablets, stair aprons, cream beams). This station
# owns all of them, so they take ts_ names here rather than the kit changing under Union Sq. The sign sheet holds
# thirty-two rows where the kit's v expects sixty-four, so v doubles.
OWN = {'sign_board': 'ts_signs', 'plates': 'ts_plates', 'tablets': 'ts_tablets', 'notice': 'ts_notice', 'floor_tile': 'ts_floor', 'wall_plain': 'ts_hall_wall', 'ceiling_us': 'ts_ceiling', 'ceiling_mezz': 'ts_ceiling', 'cream': 'ts_cream'}
for r in ROOMS.values():
    for i, (P, U, W, m, uv, den) in enumerate(r.q):
        star = m.endswith('*'); base = m.rstrip('*')
        if base in OWN:
            if base == 'sign_board': uv = [V(q[0], q[1] * 2) for q in uv]
            r.q[i] = (P, U, W, OWN[base] + ('*' if star else ''), uv, den)

# ---- write it down
zones = PLAN.names; link = {z: {z} for z in zones}
for a, b in NEXT: link[a].add(b); link[b].add(a)
OPEN = [[z for z in zones if z.startswith(('irt_', 'tr_irt')) and not z.startswith('irt_40')], [z for z in zones if z.startswith(('bmt_', 'tr_bmt')) and not z.startswith('bmt_40')]]
for z in zones:
    seen = set().union(*(link[y] for y in link[z]), *(o for o in OPEN if z in o)) - {z}
    # Every exit carries its own street and sky. Drawing a neighbouring exit put its
    # ground and sky across this stair, which is the blue hole at 41 St and Broadway.
    mine = PIECE_OF.get(z)
    seen = {y for y in seen if not (PIECE_OF.get(y, '').startswith('ts_up_') and PIECE_OF.get(y) != mine)}
    PLAN.sees.append([z, *sorted(seen)])
PIECES = {n: (r, [z for z in zones if PIECE_OF[z] == n]) for n, r in ROOMS.items()}
if len(BOARDS) > 64 or len(zones) > 128: raise SystemExit(f'{len(BOARDS)} boards and {len(zones)} zones; the sign sheet holds 64 and the plan 128')
os.makedirs(OUT, exist_ok=True); PLAN.pack()
SHINE = [f'shine {n} {h} 2.8 6 6 3 3 1.0 .07' for n, h in (('ts_shuttle', S.SHUTTLE), ('ts_irt', S.IRT), ('ts_bmt', S.BMT), ('ts_seven', 0.), ('ts_upper', S.UPPER), ('ts_lower', S.LOWER), ('ts_40', 7.))]
PLAN.write(OUT + '/times_sq.plan', SHINE + [f'piece {n} {" ".join(z)}' for n, (_, z) in PIECES.items()] +
    [f'car {n} {c[0]} {c[1]} ' + ' '.join(map(str, c[2])) for n, c in CARS.items()] +
    [f'chair {n} {x:.3f} {q:.3f} {a} {b}' for n in CARS for x, q, a, b in chairs(n)] +
    [f'place {z} {n.replace(" ", "_")}' for n, zs in S.PLACES.items() for z in zs])
json.dump(BOARDS, open(OUT + '/times_sq_boards.json', 'w')); json.dump(FACES, open(OUT + '/times_sq_faces.json', 'w'))
print(len(BOARDS), 'boards,', len(BERTHS), 'trains,', {n: len(r.q) for n, (r, _) in PIECES.items()}, flush=True)
if SPP > 0: exec(open(HERE + '/times_sq_light.py').read())
if SPP < 0:
    # Flat light and a flat people grid, for a quick look. Real samples go through times_sq_light.py.
    grid_axes = ((1., 2., math.ceil(PLAN.size[0] / 2)), (1., 2., math.ceil(PLAN.size[1] / 2)), (.25, .75, 3))
    grid = (np.full((grid_axes[0][2] * 6 * grid_axes[1][2] * 3, 3), .52, 'f4'), *grid_axes)
    for i, (n, (r, _)) in enumerate(PIECES.items()):
        r.pack(1024); write(f'{OUT}/{n}.room', r, np.full((r.size[1], r.size[0], 3), .52, 'f4'), grid if i == 0 else None)
