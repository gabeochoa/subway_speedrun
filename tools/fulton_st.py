# Fulton St. fulton_st_map.py has the surveyed platforms, halls, stairs and signs, and this builds every
# platform, track, well, doorway, exit, train and honest board in that map. It keeps the shape Times Sq
# proved, because the kit functions already know how a stair well or a fare line has to go on the plan,
# and it adds what this station needs on top: level doorways through the backs of side platforms, narrow
# streets, and furniture that keeps out of the door strips. Everything is metres. There is no pixel here.
#   blender -b --python tools/fulton_st.py -- TEXTURE_DIR OUT_DIR [0 for the plan alone, -1 for flat rooms, samples for light]
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from station_kit import *
import fulton_st_map as S
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 0
mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
RING = {n: clockwise([tuple(p[:2]) for p in o]) for n, (o, _, _) in S.ROOMS.items()}
HIGH = {n: (lambda x, d, h=h: float(h(x, d))) for n, (_, h, _) in S.ROOMS.items()}
for _, ((a, b, c, e, lo, hi), _, _) in S.EXITS.items(): HIGH[hi] = lambda x, d: S.STREET
for n, (_, _, s) in S.ROOMS.items(): PLAN.zone(n, s)
WANT = ('ac', 'william', 'lex_down', 'lex_up', 'jz_south', 'jz_north')
if set(S.PLATFORMS) != set(WANT): raise SystemExit(f'platforms are {sorted(S.PLATFORMS)}, and the trains know {list(WANT)}')

STAIR, EXIT, LINK = {}, {}, {}
for n, (a, b, c, e, lo, hi) in S.STAIRS.items():
    STAIR[n] = Stair(n, a, b, c, e, HIGH[lo](*mid(a, b)), HIGH[hi](*mid(c, e)), lo, hi); PLAN.zone(n)
    if STAIR[n].up <= .2: raise SystemExit(f'{n} rises {STAIR[n].up:.2f} m. A level doorway belongs in LINKS, where it gets no treads')
for n, ((a, b, c, e, lo, hi), label, busy) in S.EXITS.items():
    STAIR[n] = Stair(n, a, b, c, e, HIGH[lo](*mid(a, b)), S.STREET, lo, hi); EXIT[n] = label, busy; PLAN.zone(n); PLAN.zone(hi)
for n, (a, b, c, e, lo, hi) in getattr(S, 'LINKS', {}).items(): LINK[n] = Stair(n, a, b, c, e, HIGH[lo](*mid(a, b)), HIGH[hi](*mid(c, e)), lo, hi)
NEXT = [(n, st.lower) for n, st in STAIR.items()] + [(n, st.upper) for n, st in STAIR.items()] + [(st.lower, st.upper) for st in LINK.values()]
# A fixed stair is about 32 degrees, 17 cm up and 27 cm deep, with a landing in a long flight.
# Stretching treads over whatever length the map first gave made shallow stairs, and shallow
# stairs change trip time as well as looks. The map now gives honest lengths, and this profile
# carries each flight, landing and level approach into the plan and the geometry together.
# A half metre level change in a passage keeps its approaches; its three steps still rise at 32.
STAIR_INFO = {}
def profile_of(name, st):
    if name in S.MOVING or st.up <= .2: st.segments = [(0., st.ln, 0., st.up, 0)]; return
    n = max(1, round(st.up / .17)); st.n = n; rise = st.up / n; run = rise / math.tan(math.radians(32))
    if n * run > st.ln: run = st.ln / n
    rest = st.ln - n * run; count = 2 if st.up > 8 else 1 if st.up > 2.8 and rest > .55 else 0
    landing = min(rest, count * 1.7) if count else 0.; approach = (rest - landing) / 2
    groups = [n // (count + 1) + (1 if i < n % (count + 1) else 0) for i in range(count + 1)]
    segs, d, h = [], 0., 0.
    if approach > .02: segs.append((0., approach, 0., 0., 0)); d = approach
    for i, g in enumerate(groups):
        segs.append((d, d + g * run, h, h + g * rise, g)); d += g * run; h += g * rise
        if i < count: w = landing / count; segs.append((d, d + w, h, h, 0)); d += w
    if st.ln - d > .02: segs.append((d, st.ln, st.up, st.up, 0))
    st.segments = segs; base = st.step
    def step(x, d, st=st):
        q = min(st.ln, max(0., st.p.back(x, d)[1]))
        for a, b, h0, h1, _ in st.segments:
            if q <= b: return st.h0 + h0 + (h1 - h0) * (q - a) / max(b - a, 1e-6)
        return st.h1
    st.step = step
    STAIR_INFO[name] = (round(st.up, 2), round(st.ln, 2), n, round(rise * 100, 1), round(run * 100, 1),
        round(math.degrees(math.atan2(rise, run)), 1), [(round(b - a, 2), g) for a, b, _, _, g in segs])
for n, st in STAIR.items(): profile_of(n, st)
print('stair profiles', STAIR_INFO, flush=True)
def height_at(st, d):
    d = min(st.ln, max(0., d))
    for a, b, h0, h1, _ in st.segments:
        if d <= b: return h0 + (h1 - h0) * (d - a) / max(b - a, 1e-6)
    return st.up
def at_height(st, h):
    if h <= 0: return 0.
    for a, b, h0, h1, _ in st.segments:
        if h1 >= h and h1 > h0: return a + (b - a) * (h - h0) / (h1 - h0)
    return st.ln
def spans(st, a, b):
    pts = sorted({a, b, *(q for s in st.segments for q in s[:2] if a < q < b)}); return [(s, t) for s, t in zip(pts, pts[1:]) if t - s > .02]
def draw_profile(p, st, mesh=False):
    for a, b, h0, h1, n in st.segments:
        if n and st.name == 'mezz_jz_south':
            # The wide bank is nearly black steel with a pale nosing on every step.
            # The kit's brown stained concrete is the one stair in the station it is not.
            run, rise, w = (b - a) / n, (h1 - h0) / n, st.x1 - st.x0
            for i in range(n):
                d, z = a + i * run, h0 + i * rise
                p.quad((st.x0, d, z), (w, 0, 0), (0, 0, rise), 'dark', ((0, 0), (w / 1.6, 0), (0, .12)), 30)
                nose = .14 if i in (0, n - 1) else .032
                p.quad((st.x0, d + nose, z + rise), (w, 0, 0), (0, run - nose, 0), 'fs_charcoal', ((0, .3), (w / 1.6, 0), (0, .2)), 30)
                p.box(st.x0, st.x1, d - .012, d + (.14 if i in (0, n - 1) else .032), z + rise - .012, z + rise + .004, 'step_paint' if i in (0, n - 1) else 'stair', 1, 'h-x+x-d+', 12)
        elif n:
            treads(p, st.x0, st.x1, a, n, (h1 - h0) / n, h0=h0, run=(b - a) / n)
            if mesh:
                for i in range(n): p.quad((st.x0 + .06, a + i * (b - a) / n - .006, h0 + i * (h1 - h0) / n + .015), (st.x1 - st.x0 - .12, 0, 0), (0, 0, (h1 - h0) / n - .03), 'frame_mesh', ((0, 0), ((st.x1 - st.x0) / .8, 0), (0, .2)), 18)
        elif b - a > .02:
            p.quad((st.x0, a + (.10 if 0 < a and b < st.ln else 0), h0 + .004), (st.x1 - st.x0, 0, 0), (0, b - a - (.10 if 0 < a and b < st.ln else 0), 0), 'fs_charcoal' if st.name == 'mezz_jz_south' else 'tread', ((0, .3), ((st.x1 - st.x0) / 1.6, 0), (0, (b - a) / 1.6)), 26)
            if 0 < a and b < st.ln: p.box(st.x0, st.x1, a - .015, a + .10, h0 - .01, h0 + .012, 'step_paint', 1, 'h-x+x-d+', 10)
def rails_profile(p, st, a=0., b=None):
    b = st.ln if b is None else b
    xs = [(st.x0 + .09, -1), (st.x1 - .09, 1)] + ([(-1., 0), (1., 0)] if st.x1 - st.x0 > 4 else [(0., 0)] if st.x1 > 1.25 else [])
    for x, s in xs:
        for q, w in spans(st, a, b): rail(p, x, q, w, height_at(st, q), height_at(st, w), s)

# A piece for each group of platforms and one for each hall. Hall names may still move by a room or two,
# so nothing here knows the list of them, and a hall of its own keeps every room file well under the limit.
PIECE_OF = {'ac': 'fs_ac', 'william': 'fs_william', 'lex_down': 'fs_lex', 'lex_up': 'fs_lex', 'jz_south': 'fs_jz_south', 'jz_north': 'fs_jz_north'}
for n in RING: PIECE_OF.setdefault(n, 'fs_' + n)
for n, st in STAIR.items(): PIECE_OF[n] = 'fs_' + st.upper if n in EXIT else PIECE_OF[st.lower]
for n in EXIT: PIECE_OF[STAIR[n].upper] = 'fs_' + STAIR[n].upper
ROOMS = {n: Room(.20) for n in sorted(set(PIECE_OF.values()))}
room_of = lambda n: ROOMS[PIECE_OF[n]]
def clear_of(n):
    if n in getattr(S, 'CLEAR', {}): return S.CLEAR[n]
    if n in S.PLATFORMS: return {'ac': 3., 'william': 3.1, 'lex_down': 3.2, 'lex_up': 3.2}.get(n, 2.9)
    return 4. if 'center' in n else 3.2 if 'dey' in n else 2.6 if 'underpass' in n else 2.7 if 'passage' in n else 2.8
CLEAR = {n: clear_of(n) for n in RING}
CENTER_HALLS = {'center_hall', 'center_street', 'center_balcony', 'center_gallery'}  # their ceilings and furniture are the building itself, drawn below
# The atrium sits in the middle of the concourse the map gives us, clear of the escalator holes east of it,
# the fare lines north and south, and the 4 5 doors west. Its well really opens to the lower concourse.
ATRIUM = (-131., -11.)
# The concourses are dim rooms lit by lines, not pale rooms lit by saucers. These are the
# real lamp strips in the geometry, segment by segment clear of the well, banks and shafts.
# resources/shaders/room.fs carries the same segments, because a floor streak may only
# come from a lamp that really hangs there. Change both together.
CONCOURSE_STRIPS = {
    'hall': [(-146., -134., 12.), (-128., -114., 12.), (-140., -122., 6.), (-140., -122., 0.),
        (-150., -140., -10.), (-122., -112., -10.), (-146., -126., -22.), (-144., -130., -30.), (-124., -115., -30.)],
    'low': [(-116., -96., -6.), (-108., -93., -14.), (-141., -126., -24.), (-108., -96., -24.),
        (-141., -126., -30.), (-120., -100., -30.), (-141., -128., -36.), (-122., -104., -36.),
        (-140., -124., -40.5), (-118., -109., -40.5)],
    'downtown': [(-162., -142., -16., 7.58), (-162., -142., -21., 7.58), (-180., -170., -28., 7.42), (-180., -172., -8., 7.42)]}
def lamp_strip(room, a, b, d, zz):
    p = Place(room, 0, 0, zz, 0.); p.box(a, b, d - .10, d + .10, 0, .07, 'fs_charcoal', .8, 'h+', 10); p.box(a + .1, b - .1, d - .07, d + .07, -.05, 0, 'lamp', 1, 'h+', 8)
circle = lambda c, r, n=36: [(c[0] + r * math.cos(i * 2 * math.pi / n), c[1] + r * math.sin(i * 2 * math.pi / n)) for i in range(n)]
# Places the furniture below owns, so columns, benches and wall props keep off them
RESERVED = [('ac', -45., 0., 3.2), ('ac', 7., 0., 3.2), ('center_hall', -131., -11., 12.),
    ('mezz_west', -131., -11., 10.), ('mezz_west', -124., -40., 4.), ('mezz_west', -134., -40., 4.), ('dey', -188., -44., 4.), ('lex_dey', -176., -29., 5.), ('center_downtown_low', -165., -18., 4.), ('lex_down', -171., -32., 3.)]
# A stair only needs a hole where somebody on it would hit the slab. That is the mouth open_stairs works
# out in the kit, so the floor over the bottom of a flight stays floor, and the hole is exactly as wide
# as the shaft walls.
def mouth(st): return 0. if st.up <= .2 else min(st.ln - .5, max(.2, at_height(st, CLEAR[st.lower] - 1.98)))
OPENING = {n: (mouth(st), st.ln) for n, st in STAIR.items()}
LID_OPENING = dict(OPENING)
# The last western A C stair passes under Nassau St, and it is not an open well like its
# neighbours. The mezzanine floor carries over its lower flight, with a flat cream
# soffit and two square lamps under it. Only the top of the flight opens upstairs; the
# platform ceiling keeps the wider hole, or its plate would cut across people's heads.
OPENING['ac_west4'] = (at_height(STAIR['ac_west4'], 2.65), STAIR['ac_west4'].ln)
stair_ring = lambda n, grow=0., opening=None: STAIR[n].p.area(STAIR[n].x0 - grow, STAIR[n].x1 + grow, (opening or OPENING)[n][0], (opening or OPENING)[n][1])
MAP_HOLES = {n: [[tuple(p[:2]) for p in h] for h in getattr(S, 'HOLES', {}).get(n, [])] for n in RING}
FLOOR_HOLES = {n: MAP_HOLES[n] + [stair_ring(k) for k, st in STAIR.items() if st.upper == n] for n in RING}
# A street flight carries its own sloped roof from just before its foot, so the hall ceiling must
# leave the whole shaft alone. Cutting it only at the headroom mouth left the flat hall slab below
# that roof for the first metre or so, and its triangulation showed as shards over the steps.
LID_HOLES = {n: [st.p.area(st.x0, st.x1, -.3, st.ln) if k in EXIT and st.up > .2 else stair_ring(k, opening=LID_OPENING) for k, st in STAIR.items() if st.lower == n] for n in RING}
SHAFTS = {n: [st.p.area(st.x0 - .65, st.x1 + .65, -.95, st.ln + .65) for k, st in STAIR.items() if k in EXIT and st.up > .2 and st.lower == n] for n in RING}   # grown: a tray hangs .58 m past the line overhead() tests, and a lamp trough past its own test points
def in_shaft(x, d, grow=.3):
    """Is a spot in a street shaft? The hand-dressed ceilings ask this too, not only the grids."""
    return any(st.x0 - grow < q[0] < st.x1 + grow and -.3 - grow < q[1] < st.ln + grow for k, st in STAIR.items() if k in EXIT and st.up > .2 for q in [st.p.back(x, d)])
# One well, open all the way through. It grows a little at each balcony, the way the plates
# step back from it, and no slab or drum crosses it.
for n, rad in (('center_hall', 7.), ('center_street', 7.), ('center_balcony', 9.8), ('center_gallery', 11.2)): FLOOR_HOLES[n].append(circle(ATRIUM, rad, 44))
LID_HOLES['mezz_west'].append(circle(ATRIUM, 10.6, 44))   # the lower concourse is double height round the well; LID_HOLES['center_hall'].append(circle(ATRIUM, 7., 44))
# The wide stair and its escalators rise through one opening, so the lower concourse stays in
# view from the flight and the flight never feels like a service slot.
CENTER_BANK = [(-123.8, -26.), (-111.2, -26.), (-111.2, -13.9), (-123.8, -13.9)]
FLOOR_HOLES['center_hall'].append(CENTER_BANK); LID_HOLES['mezz_west'].append(CENTER_BANK)
# One open well over the whole William St bank, stepped where the fixed stairs land short of the
# escalators. Three separate slots in the slab are what hid the lunettes and the room above, and
# they left strips of ceiling hanging between flights that stand a metre apart.
WELL = [(76., -5.05), (84.3, -5.05), (84.3, -1.9), (88.5, -1.9), (88.5, 1.9), (84.3, 1.9), (84.3, 5.05), (76., 5.05)]
FLOOR_HOLES['william_well'].append(WELL); LID_HOLES['mezz_east'].append(WELL)
near_stair = lambda n, x, d, room=0.: any(math.dist((x, d), (a, b)) < r + room for z, a, b, r in RESERVED if z == n) or any(st.x0 - room < q[0] < st.x1 + room and -room < q[1] < st.ln + room for st in {**STAIR, **LINK}.values() if n in (st.lower, st.upper) for q in [st.p.back(x, d)])
def beside(zone, x, d):
    """Is there floor of this level at a spot? Halls on a sheet meet, but a platform is only itself."""
    if zone in S.PLATFORMS: return inside((x, d), RING[zone])
    return any(inside((x, d), RING[o]) for o in RING if PLAN.sheet[o] == PLAN.sheet[zone] and o not in S.PLATFORMS)
def plugs(n, a, b):
    """Would this piece of wall stand across somebody on the stairs, or across a doorway? The surveyed
    rings run down the side of a stair slot and over the bottom of a flight as well as across its mouth,
    and only the last kind may go. A link cuts the wall for its whole strip."""
    for k, st in STAIR.items():
        if n not in (st.lower, st.upper): continue
        lo, hi = (0., st.ln) if n == st.lower else (OPENING[k][0], st.ln)
        for t in (0., .25, .5, .75, 1.):
            q = st.p.back(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if st.x0 + .18 < q[0] < st.x1 - .18 and lo < q[1] < hi: return True
    for st in LINK.values():
        if n not in (st.lower, st.upper): continue
        for t in (0., .25, .5, .75, 1.):
            q = st.p.back(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if st.x0 + .1 < q[0] < st.x1 - .1 and -.2 < q[1] < st.ln + .2: return True
    return False
HALL_WALLS, COLUMNS, AC_COLUMNS = {}, [], []

# What each part is made of: floor, wall, ceiling, columns. The old parts keep their white tile, blue
# columns at Broadway and William St and red on the J. Only the A C mezzanine gets its ceiling
# of triangular tubes, because the platforms have ordinary ceilings with pipes under them. The new parts get
# gray granite and glass. Hall names only choose among those, so a renamed hall still builds.
def look_of(n):
    known = {'ac': ('fs_ac_floor', 'fs_ac_wall', 'fs_ceiling', 'fs_blue'), 'william': ('fs_william_floor', 'fs_william_wall', 'fs_william_ceiling', 'fs_blue'),
        'lex_down': ('fs_floor', 'fs_lex_wall', 'fs_ceiling', 'fs_blue'), 'lex_up': ('fs_floor', 'fs_lex_wall', 'fs_ceiling', 'fs_blue'),
        'jz_south': ('fs_soft_jz', 'fs_jz_wall', 'fs_jz_ceiling', 'fs_red'), 'jz_north': ('fs_soft_jz', 'fs_jz_wall', 'fs_jz_ceiling', 'fs_red')}
    if n in known: return known[n]
    if n in ('center_hall', 'center_downtown_low'): return 'wet_fs_slate', 'fs_center_wall', 'fs_concourse_ceiling', 'brushed'
    if 'center' in n: return 'wet_fs_slate', 'fs_center_wall', 'fs_ceiling_new', 'brushed'
    if n == 'dey': return 'fs_soft_dey', 'fs_dey_wall', 'fs_concourse_ceiling', 'fs_charcoal'   # lex_dey is the old 4 5 fare area, so it keeps the Broadway hall finish below
    if n == 'william_well': return 'fs_william_floor', 'fs_william_well_wall', 'fs_william_ceiling', 'fs_blue'
    if 'william' in n: return 'fs_william_floor', 'fs_william_hall_wall', 'fs_william_ceiling', 'fs_blue'
    if 'lex' in n: return 'fs_hall_floor', 'fs_lex_hall_wall', 'fs_ceiling_old', 'fs_blue'
    if n == 'jz_south_passage': return 'fs_soft_jz', 'fs_jz_passage_wall', 'fs_jz_ceiling', 'fs_red'
    if n == 'nassau_south': return 'fs_soft_jz', 'fs_jz_brick_wall', 'fs_jz_ceiling', 'fs_red'
    if 'nassau' in n or 'jz' in n: return 'fs_soft_jz', 'fs_jz_hall_wall', 'fs_jz_ceiling', 'fs_red'
    if n in ('mezz_west', 'mezz_east'): return 'fs_mezz_floor', 'fs_mezz_wall', 'fs_dark_ceiling', 'fs_blue'
    if 'underpass' in n: return 'fs_underpass_floor', 'fs_underpass_wall', 'fs_underpass_ceiling', 'fs_blue'
    if 'passage' in n: return 'fs_hall_floor', 'fs_mezz_wall', 'fs_ceiling_old', 'fs_blue'
    return 'fs_hall_floor', 'fs_hall_wall', 'fs_ceiling_old', 'fs_cream'
LOOK = {n: look_of(n) for n in RING}
TABLET = {'ac': 0, 'william': 1, 'lex_down': 2, 'lex_up': 2, 'jz_south': 3, 'jz_north': 3}
# Which steel a hall has, how wide its columns are, how deep the beams hang and the bay they repeat on.
# The frame is the station's own, x east along Fulton St and d north, so the grid needs no turn of its own.
FACE = {n: (('round', .24, .30, 5.6, 'fs_column_steel') if 'center' in n else ('round', .24, .30, 5.6, 'brushed') if 'dey' in n else
    (None, .15, .28, 4.57, LOOK[n][3]) if 'passage' in n or 'underpass' in n else ('steel', .16, .36, 4.57, LOOK[n][3])) for n in RING if n not in S.PLATFORMS}
HALLS = [n for n in RING if n not in S.PLATFORMS]
WILLIAM_HALLS = {'william_well', 'william_passage', 'william_mezz', 'william_fulton_lobby', 'william_john_lobby'}
HAND_HALLS = WILLIAM_HALLS | {'underpass', 'underpass_landing', 'mezz_west', 'mezz_east', 'jz_south_hall', 'jz_south_passage', 'nassau_south', 'nassau_west', 'dey'}  # dressed by hand below, not by the hall grid. The grid put girders, straight lamps, machines and posters in the mezzanine strips, where the walks show triangles, a lit band and screens
def near_line(n, q, room=2.2):
    # A fare line on your sheet counts, whichever room owns it. Columns stood in gate lanes at William
    # St, Nassau south and the Broad St hall, and one person at a time deadlocked against them for minutes.
    for zone, line, _, _ in getattr(S, 'FARE', {}).values():
        if PLAN.sheet[zone] != PLAN.sheet[n]: continue
        for a, b in zip(line, line[1:]):
            u = (b[0] - a[0], b[1] - a[1]); t = min(1, max(0, ((q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1]) / max(u[0] ** 2 + u[1] ** 2, 1e-6)))
            if math.dist(q, (a[0] + u[0] * t, a[1] + u[1] * t)) < room: return True
    return False
sloped = lambda n: max(HIGH[n](*q) for q in RING[n]) - min(HIGH[n](*q) for q in RING[n]) > .4

# Every drawn piece of hall wall, worked out before anything is drawn, because the props below have to
# know where the real wall is. A segment is its ring edge and how far along it runs, which is also what
# keeps the tile running along a wall instead of starting again every 1.2 m.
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

def wall_piece(n, room, a, u, s, t, lo, hi):
    """Hall wall from lo to hi, with the tile's own height and its place along the wall both kept. Over
    3.02 m the tile would start again, so a tall hall gets a plain course up there instead."""
    if t - s < .03 or hi - lo < .02: return
    if lo < 3.02 < hi: wall_piece(n, room, a, u, s, t, lo, 3.02); wall_piece(n, room, a, u, s, t, 3.02, hi); return
    p, q = along_wall(a, u, s), along_wall(a, u, t); first = len(room.q)
    upright(room, p, q, lambda x, d, n=n, lo=lo: HIGH[n](x, d) + lo, lambda x, d, n=n, hi=hi: HIGH[n](x, d) + hi,
        LOOK[n][1] if lo < 3.02 or n == 'dey' else 'fs_cream', 28, HIGH[n])   # Dey panels run to the ceiling, with no pale course over them
    for i in range(first, len(room.q)): room.q[i][4][0][0] += s / BAY

def runs(ok, lo, hi):
    """The stretches of a line, sampled every .25 m, where ok(t) holds for at least a metre."""
    out, start = [], None
    for t in np.arange(lo, hi + .25, .25):
        if ok(t) and start is None: start = t
        if not ok(t) and start is not None: out.append((start, t - .25)); start = None
    if start is not None: out.append((start, hi))
    return [(a + .06, b - .06) for a, b in out if b - a > 1.0]
def overhead(n, room, ring, clear, skip):
    """Low steel over a hall: girders through the column rows, joists across them, and pipes beside them.
    A sloped hall only gets joists, each at the height the slope has reached there."""
    _, _, deep, grid, mat = FACE[n]; mat = 'fs_cream' if mat == 'fs_blue' else mat; f = Place(room, 0, 0, 0, 0.); first = len(room.q)   # blue columns, cream steel over them
    free = lambda x, d: inside((x, d), ring) and not any(inside((x, d), r) for r in skip)
    xs, ds = [q[0] for q in ring], [q[1] for q in ring]
    beam_x = lambda a, b, d, h, k: (f.box(a, b, d - .012, d + .012, h - k, h + .02, mat, 1.2, 'h+x+x-', 14),
        f.box(a, b, d - .13, d + .13, h - k - .025, h - k, mat, 1.2, 'h+x+x-', 14))
    beam_d = lambda x, a, b, h, k: (f.box(x - .012, x + .012, a, b, h - k, h + .02, mat, 1.2, 'h+d+d-', 14),
        f.box(x - .11, x + .11, a, b, h - k - .025, h - k, mat, 1.2, 'h+d+d-', 14))
    if not sloped(n):
        for d in np.arange(math.ceil(min(ds) / grid) * grid, max(ds), grid):
            for a, b in runs(lambda x, d=d: free(x, d), min(xs), max(xs)):
                h = HIGH[n]((a + b) / 2, d) + clear; beam_x(a, b, d, h, deep)
                for x in np.arange(math.ceil(a / 2.4) * 2.4, b, 2.4): f.box(x - .012, x + .012, d - .11, d + .11, h - deep, h, mat, .8, 'h+h-', 10)
            for a, b in runs(lambda x, d=d: free(x, d + .52), min(xs), max(xs)):
                h = HIGH[n]((a + b) / 2, d) + clear; drop = .25 if 'mezz' in n else .16
                for o, r, m in ((.42, .058, mat), (.56, .034, mat), (.65, .026, 'steel'), (.72, .020, mat)): f.tube((a, d + o, h - drop - r), 'x', r, b - a, m, 7, 8)
                f.box(a, b, d + .858, d + 1.082, h - drop - .07, h - drop - .03, 'fs_charcoal', 1.2, 'h+', 8)  # inside its sides, not in their plane
                for o in (.84, 1.085): f.box(a, b, d + o, d + o + .015, h - drop - .07, h - drop + .02, 'steel', 1.2, 'h+h-', 8)
                for x in np.arange(a + 2, b - 1, 3.6):
                    f.tube((x, d + .56, h - drop - .10), 'h', .009, drop + .10, 'steel', 4, 8); f.tube((x, d + .97, h - drop - .07), 'h', .009, drop + .07, 'steel', 4, 8)
                    f.tube((x + 1.8, d + .42, h - drop - .34), 'h', .012, .24, 'steel', 5, 8); f.box(x + 1.76, x + 1.84, d + .38, d + .46, h - drop - .37, h - drop - .34, 'dark', .4, '', 8)
    for x in np.arange(math.ceil(min(xs) / grid) * grid, max(xs), grid):
        for a, b in runs(lambda d, x=x: free(x, d), min(ds), max(ds)):
            h = HIGH[n](x, (a + b) / 2) + clear; beam_d(x, a, b, h, deep * .72 if not sloped(n) else deep)
    OVERHEAD.append((room, first, len(room.q)))   # the bake lifts these with the ceiling, or they come out black under it
def draw_column(p, clear, zone, kind, wide, mat, name=None, notice=None):
    """A hall's own column: round where the station is new, riveted steel everywhere else."""
    if zone == 'lex_west':
        # The downtown fare area has round columns, blue below and white above, about
        # half and half. Riveted blue I-beams were the hall grid talking, not the room.
        h, rad = clear, .19
        p.tube((0, 0, 0), 'h', rad, 1.35, 'fs_blue', 16, 24); p.tube((0, 0, 1.35), 'h', rad, h - 1.35, 'fs_cream', 16, 24)
        for z, r, t, m in ((0, rad + .07, .06, 'fs_charcoal'), (.06, rad + .035, .10, 'fs_blue'), (1.30, rad + .02, .10, 'fs_blue'), (h - .14, rad + .05, .14, 'fs_cream')): p.tube((0, 0, z), 'h', r, t, m, 16, 14)
        if name is not None:
            for sg in (-1, 1): p.quad((.15 * sg, sg * (rad + .012), 1.72), (-.30 * sg, 0, 0), (0, 0, .42), 'plates', ((0, name / 4 + .25), (1, 0), (0, -.25)), 50)
        zone and block(p, -rad - .02, rad + .02, -rad - .02, rad + .02, zone); return
    if kind == 'round':
        p.tube((0, 0, 0), 'h', wide, clear - .38, mat, 16, 24); p.tube((0, 0, clear - .38), 'h', wide * .94, .38, 'fs_cream', 16, 20)
        for z, r, t in ((0, wide + .07, .05), (.05, wide + .035, .10), (clear - .42, wide + .035, .05), (clear - .10, wide + .06, .10)): p.tube((0, 0, z), 'h', r, t, 'steel', 16, 14)
        zone and block(p, -wide - .02, wide + .02, -wide - .02, wide + .02, zone); return
    column(p, 0, 0, clear, zone, m=mat, name=name, wide=wide, notice=notice)

# ---- halls and passages. Surveyed rings on a level meet at zone cuts; drawn slabs keep only the new
# part, and a wall segment goes missing wherever another hall on that sheet is already outside it, or
# it plugs a stair or a doorway.
built = []
for n in HALLS:
    room, ring, clear = room_of(n), RING[n], CLEAR[n]; earlier = [RING[m] for m in built if PLAN.sheet[m] == PLAN.sheet[n]]
    if n == 'mezz_west':
        # One floor, in two materials. A slate plate laid 8 mm over the whole lower
        # concourse baked the floor under it at zero light, which is how black rectangles
        # get into a picture wherever the two plates fight for the same pixels. The Dey
        # ring is left out altogether, because this slab used to win their overlap and
        # put a brown rectangle with a straight cut beside the Dey turnstiles.
        south = [(-143., -45.), (-86., -45.), (-86., -3.4), (-143., -3.4)]
        slab(room, [ring, south, RING['dey'], *earlier, *FLOOR_HOLES[n]], lambda i: i[0] and not i[1] and not any(i[2:]), HIGH[n], LOOK[n][0], 0.)
        slab(room, [ring, south, RING['dey'], *earlier, *FLOOR_HOLES[n]], lambda i: i[0] and i[1] and not any(i[2:]), HIGH[n], 'wet_fs_slate', 0., False, 24)
    else:
        # Dey draws its whole ring in its own floor, both sides of the gates, for the
        # reason above. Its ceiling still respects the earlier rooms.
        floor_earlier = [r for m, r in zip([m for m in built if PLAN.sheet[m] == PLAN.sheet[n]], earlier) if not (n == 'dey' and m == 'mezz_west')]
        slab(room, [ring, *floor_earlier, *FLOOR_HOLES[n]], lambda i: i[0] and not any(i[1:]), HIGH[n], LOOK[n][0], 0.)
    # The concourse ceiling is the underside of street level, so the Center detail draws
    # it as a soffit below that floor. A generic ceiling at exactly street height lay in
    # the same plane as the street floor and baked whole bays of it black.
    n in CENTER_HALLS or slab(room, [ring, *earlier, *LID_HOLES[n]], lambda i: i[0] and not any(i[1:]), lambda x, d, n=n: HIGH[n](x, d) + CLEAR[n], LOOK[n][2], 0., True, 26)
    n in CENTER_HALLS or n in HAND_HALLS or overhead(n, room, ring, clear, earlier + LID_HOLES[n] + SHAFTS[n] + ([[(-143., -45.), (-86., -45.), (-86., -3.4), (-143., -3.4)]] if n == 'mezz_west' else []))   # the glass hall has its own structure, not a grid of pipes
    PLAN.floor(n, ring, HIGH[n], holes=FLOOR_HOLES[n])
    slab(room, [ring, *FLOOR_HOLES[n]], lambda i: i[0] and not any(i[1:]), lambda x, d, n=n: HIGH[n](x, d) - .012, LOOK[n][0], 0.)  # a floor under the floor, 12 mm down: slab seams and stair cuts left strips with nothing drawn, and the level below showed through them
    for a, b, s, t in WALLS[n]:
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); q = (a[0] + u[0] * (s + t) / 2, a[1] + u[1] * (s + t) / 2)
        if n == 'center_street' and (q[1] > 17.5 or q[0] < -148.5): continue   # the glass front
        if n in ('center_balcony', 'center_gallery') and q[1] > 4.5: continue   # a rail over the doors, not a wall
        wall_piece(n, room, a, u, s, t, 0, clear)
    for h in MAP_HOLES[n]:
        # A real well over the level below: rails round it, then shaft walls down to that level's ceiling.
        # A stretch that would cross a stair coming up through it is left to that stair's own shaft.
        for a, b in pairs(h): railing(room, a, b, HIGH[n], (n,))
        c = (sum(q[0] for q in h) / len(h), sum(q[1] for q in h) / len(h))
        under = [HIGH[o](*c) + CLEAR[o] for o in RING if o != n and inside(c, RING[o]) and HIGH[o](*c) < HIGH[n](*c)]
        low = max(under) if under else HIGH[n](*c) - 3.
        for a, b in pairs(clockwise(h)):
            ln = math.dist(a, b)
            for s, t in cuts(0, ln, 1.):
                p = (a[0] + (b[0] - a[0]) * s / ln, a[1] + (b[1] - a[1]) * s / ln); q = (a[0] + (b[0] - a[0]) * t / ln, a[1] + (b[1] - a[1]) * t / ln)
                plugs(n, p, q) or upright(room, p, q, low, HIGH[n], LOOK[n][1], 24)
    # Columns where the girders cross the joists, and lamps in the middle of each bay. Columns keep out
    # of corridors and stair mouths, where a crowd needs the whole width.
    kind, wide, _, grid, mat = FACE[n]; xs, ds = [q[0] for q in ring], [q[1] for q in ring]
    if kind and n not in CENTER_HALLS | {'mezz_west', 'mezz_east', 'center_downtown_low', 'lex_dey'} and n not in HAND_HALLS:   # the mezzanine runs are open, the way the rebuilt ones are
        for lx in np.arange(math.ceil(min(xs) / grid) * grid, max(xs), grid):
            for ld in np.arange(math.ceil(min(ds) / grid) * grid, max(ds), grid):
                x, d = float(lx), float(ld)
                if inside((x, d), ring) and not any(inside((x, d), r) for r in earlier) and all(beside(n, x + a, d + b) for a, b in ((2., 0), (-2., 0), (0, 2.), (0, -2.))) and not any(inside((x, d), h) for h in FLOOR_HOLES[n] + LID_HOLES[n]) and not near_stair(n, x, d, 2.6) and not near_line(n, (x, d), 2.6):
                    draw_column(Place(room, x, d, HIGH[n](x, d), 0.), clear, n, kind, wide, mat, int(abs(lx + ld)) % 2 if kind != 'round' else None,
                        int(abs(lx * 3 + ld)) % 4 if int(abs(lx + ld * 2)) % 6 == 2 else None); COLUMNS.append((n, x, d))
    lamps = 1 if n in CENTER_HALLS or n in HAND_HALLS else 0
    for lx in np.arange((math.floor(min(xs) / grid) + .5) * grid, max(xs), grid):
        for ld in np.arange((math.floor(min(ds) / grid) + .5) * grid, max(ds), grid):
            for o in (-grid / 4, grid / 4):
                q = (float(lx + o), float(ld))
                if n not in CENTER_HALLS and n not in HAND_HALLS and not (n == 'mezz_west' and ld < -3.4) and all(inside((lx + o + k, ld), ring) and not any(inside((lx + o + k, ld), r) for r in earlier + LID_HOLES[n] + SHAFTS[n]) for k in (-1.0, 0, 1.0)) and not near_stair(n, *q, .1):
                    lamp(Place(room, *q, HIGH[n](*q), 0.), 0, 0, clear - .28, clear, True, grid / 2 - .25); lamps += 1
    if not lamps:   # a narrow passage can slip between the bays, and it still needs light in it
        for x in np.arange(min(xs) + 2., max(xs), 4.):
            for d in np.arange(min(ds) + 1., max(ds), 1.5):
                if inside((x, d), ring) and not any(inside((x + k, d), r) for k in (-1.08, 0., 1.08) for r in earlier + LID_HOLES[n] + SHAFTS[n]) and not near_stair(n, x, d, .1):
                    lamp(Place(room, float(x), float(d), HIGH[n](x, d), 0.), 0, 0, clear - .28, clear, True, 1.9); break
    built.append(n)

# Where two halls of different heights meet, the taller one looks at a bulkhead, not into the void over
# the lower ceiling. The owner of a spot is the first ring that covers it, because that is whose ceiling
# got drawn there, so walking every ring edge and asking who owns each side finds the real seams.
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
                p, q = (q, p) if h1 > h2 else (p, q); room = room_of(tall)   # upright is seen from its right
                upright(room, p, q, lo + .07, hi, FACE[tall][4], 16); upright(room, p, q, lo, lo + .07, 'fs_charcoal', 12)
bulkheads()
for n in HALLS:   # rooms that share an edge meet, even where that falls between two cells
    for m in HALLS:
        if n < m and PLAN.sheet[n] == PLAN.sheet[m]:
            for a, b in pairs(RING[n]):
                for s in [on_line(a, b, p, q) for p, q in pairs(RING[m])]:
                    if s: q, ln = toward(BLANK, a, b); PLAN.floor(n, q.area(-.2, .2, *s), HIGH[n], fill=True); NEXT.append((n, m))
# Overlapping halls on one sheet are one place, whether or not they share an edge the survey drew twice.
# This was the William St hole: the passage was drawn first, so the mezzanine slab kept only what the
# passage had not covered, and then the passage piece was not in the mezzanine's sees list at all. The
# same quiet gap sat between the west mezzanine, the underpass and Dey St. Any same-sheet halls whose
# rings overlap or come within half a metre now count as neighbours, so every piece that shares floor
# with the room you stand in gets drawn.
def seg_dist(a, b, c, e):
    def pt(q, a, b):
        u = (b[0] - a[0], b[1] - a[1]); t = min(1, max(0, ((q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1]) / max(u[0] ** 2 + u[1] ** 2, 1e-9)))
        return math.dist(q, (a[0] + u[0] * t, a[1] + u[1] * t))
    u, v = (b[0] - a[0], b[1] - a[1]), (e[0] - c[0], e[1] - c[1]); den = u[0] * v[1] - u[1] * v[0]
    if abs(den) > 1e-9:
        t = ((c[0] - a[0]) * v[1] - (c[1] - a[1]) * v[0]) / den; r = ((c[0] - a[0]) * u[1] - (c[1] - a[1]) * u[0]) / den
        if 0 <= t <= 1 and 0 <= r <= 1: return 0.
    return min(pt(a, c, e), pt(b, c, e), pt(c, a, b), pt(e, a, b))
for n in HALLS:
    for m in HALLS:
        if n < m and PLAN.sheet[n] == PLAN.sheet[m] and (any(inside(q, RING[m]) for q in RING[n]) or any(inside(q, RING[n]) for q in RING[m]) or
                min(seg_dist(a, b, c, e) for a, b in pairs(RING[n]) for c, e in pairs(RING[m])) < .5): NEXT.append((n, m))

# ---- platforms. The trains are named before the platforms are drawn, because a column or a bench has to
# know where the doors land. A shut door takes .4 m of platform for its sill, and on the 2 3 island
# there is not much to spare, so furniture stays on the centre line or against a wall and never near one.
CARS_OF = {'ac': (10, 'r160'), 'william': (10, 'r142'), 'lex_down': (10, 'r142'), 'lex_up': (10, 'r142'), 'jz_south': (8, 'r160'), 'jz_north': (8, 'r160')}
def curved(room, pts, h):
    # Built straight in local metres, then carried onto Nassau St. The kit's Bent frame
    # does the carrying, so floors, doors, tracks and the train itself all take the curve.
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
for n, (a, b, w, h, _, track) in S.PLATFORMS.items():
    p, ln = curved(room_of(n), S.CURVES[n], h) if n in S.CURVES else toward(room_of(n), tuple(a[:2]), tuple(b[:2]), lambda x, d, h=h: h)
    FRAME[n] = p, ln, w, track
def door_spots(n):
    _, ln, _, _ = FRAME[n]; count, kind = CARS_OF[n]; long, _, doors, _ = CARS[kind]; start = (ln - (count * long - BETWEEN)) / 2
    return [start + i * long + k for i in range(count) for k in doors]
def local_box(p, ring):
    q = [p.back(*c[:2]) for c in ring]; return min(c[0] for c in q), max(c[0] for c in q), min(c[1] for c in q), max(c[1] for c in q)
def tile_angle(p, a=0., b=10.):
    u = p.put(0, b)[:2] - p.put(0, a)[:2]; return math.atan2(-u[0], u[1])
def cut_spans(spans, a, b): return [q for s, t in spans for q in ((s, min(t, a)), (max(s, b), t)) if q[1] - q[0] > .05]
def end_wall(n, p, x, d, clear):
    """A platform end, with a gap only where a stair or a doorway really runs through it."""
    spans = [(-x, x)]
    for st in {**STAIR, **LINK}.values():
        if n not in (st.lower, st.upper): continue
        a, b, c, e = local_box(p, st.p.area(st.x0, st.x1, 0, st.ln))
        if c - .1 < d < e + .1: spans = cut_spans(spans, a, b)
    for a, b in spans: wall(p, *(((a, d), (b, d)) if d else ((b, d), (a, d))), clear + .16, LOOK[n][1])
def back_openings(n, p, back, ln):
    """Where the back of a side platform is not wall. This station connects through those backs, so a
    solid wall along one would seal the station shut."""
    out = []
    for st in {**STAIR, **LINK}.values():
        if n not in (st.lower, st.upper): continue
        a, b, c, e = local_box(p, st.p.area(st.x0, st.x1, -.2, st.ln + .2))
        if a - .05 < back < b + .05 and e > 0 and c < ln: out.append((max(0., c), min(ln, e)))
    return out
def back_wall(n, p, back, ln, clear):
    spans, open_ = [(0., ln)], back_openings(n, p, back, ln)
    for a, b in open_: spans = cut_spans(spans, a, b)
    order = (lambda a, b: ((back, a), (back, b))) if back < 0 else (lambda a, b: ((back, b), (back, a)))
    for a, b in spans:
        wall(p, *order(a, b), min(3.05, clear + .16), LOOK[n][1], den=30)
        if clear + .16 > 3.06: wall(p, *order(a, b), clear + .16, 'iron', low=3.05, den=10)
    for d in np.arange(.75, ln, 1.5) if n not in ('lex_down', 'jz_south', 'jz_north') else ():   # wall posts and name tablets, kept off the openings; the downtown wall has marble pilasters of its own
        if any(a - .3 < d < b + .3 for a, b in open_): continue
        face = back + (.12 if back < 0 else -.12); p.box(min(back, face), max(back, face), d - .07, d + .07, 0, min(3.05, clear), LOOK[n][3], 1, 'h+h-', 14)
    for i in range(1, int(ln / BAY), 3) if not n.startswith('jz') else ():
        d = (i + .5) * BAY
        if not any(a - 1.2 < d < b + 1.2 for a, b in open_): tablet(p, (back + (.13 if back < 0 else -.13), d), (0, 1) if back < 0 else (0, -1), TABLET[n])
def across(n, p, sgn):
    """How far the track goes when another platform faces it, which is the 4 5 pair. Each side builds to
    the middle of the gap, so the two beds never lie over each other."""
    _, ln, w, _ = FRAME[n]
    for o, (a, b, ow, _, _, _) in S.PLATFORMS.items():
        if o == n or PLAN.sheet[o] != PLAN.sheet[n]: continue
        q = [p.back(*tuple(v[:2])) for v in (a, b)]; mx = (q[0][0] + q[1][0]) / 2
        if mx * sgn <= 0 or min(v[1] for v in q) > ln or max(v[1] for v in q) < 0: continue
        gap = abs(mx) - ow / 2 - w / 2
        if 2. < gap < 11.: return w / 2 + gap / 2
    return None
def ac_track_wall(p, far, sgn, ln, clear):
    """The A C track wall as it is: dark wall below, white tile and a two tile purple
    band over it, then a curved cove into the ceiling. Blue ribs every 1.5 m came from
    the generic side platform wall, and no such ribs stand here."""
    along = lambda s, t: ((far, s), (far, t)) if sgn < 0 else ((far, t), (far, s))
    wall(p, *along(-15, ln + 15), 2.64, 'fs_ac_wall', low=0, den=26)
    wall(p, *along(-15, ln + 15), 0, 'dark', low=-1.15, den=12)
    pts = [(0., 2.64), (.35, 2.92), (.85, 3.18), (1.45, clear + .16)]
    for a, b in cuts(-15, ln + 15, 4.5):
        for (o0, z0), (o1, z1) in zip(pts, pts[1:]):
            s, e = (a, b) if sgn < 0 else (b, a)
            p.quad((far - sgn * o0, s, z0), (0, e - s, 0), (-sgn * (o1 - o0), 0, z1 - z0), 'fs_ceiling', ((a / 4.5, 1), ((b - a) / 4.5, 0), (0, -.18)), 20)
    for q in np.arange(14., ln, 18.3):   # small black tablets, far apart the way they are
        x = far - sgn * .035; s, e = (q - .62, q + .62) if sgn < 0 else (q + .62, q - .62)
        p.quad((x, s, 1.86), (0, e - s, 0), (0, 0, .26), 'fs_ac_signs', ((0, 9 / 16), (1, 0), (0, -1 / 16)), 36)
    for q in np.arange(5., ln, 9.14):   # handrail brackets and a conduit drop here and there
        p.rod((far - sgn * .16, float(q), 1.02), (far, float(q), .94), .009, 'steel', 5, 8)
        if int(q) % 27 < 9: p.tube((far - sgn * .07, float(q) + 2.2, .9), 'h', .016, 1.7, 'steel', 5, 8)
def jz_track_wall(p, far, sgn, ln, clear):
    """White tile in black steel bays across the track, with the Greek key high up, small
    F plaques and name tablets in some bays, and dark niches low down. Red ribs here
    invented a second column forest; the only red steel is along the platform edge.
    Past the platform ends the tile gives out and the tunnel goes dark."""
    along = lambda s, t: ((far, s), (far, t)) if sgn < 0 else ((far, t), (far, s))
    wall(p, *along(-3, ln + 3), clear + .16, 'fs_jz_track_wall', low=0, den=26)
    wall(p, *along(-3, ln + 3), 0, 'fs_stair_tile', low=-1.15, den=10)
    for a, b in ((-15, -3), (ln + 3, ln + 15)): wall(p, *along(a, b), clear + .16, 'dark', low=-1.15, den=8)
    for d in np.arange(-3., ln + 3.1, 1.52):
        w = far - sgn * .13; p.box(min(far, w), max(far, w), float(d) - .045, float(d) + .045, -1.15, clear + .16, 'iron', 1, 'h+h-', 14)
        p.box(*sorted((far - sgn * .13, far - sgn * .20)), float(d) - .10, float(d) + .10, clear - .18, clear + .02, 'iron', .8, 'h+h-', 10)
    for d in np.arange(6., ln, 12.2):
        x = far - sgn * .035; s, e = (d - .24, d + .24) if sgn < 0 else (d + .24, d - .24)
        p.quad((x, float(s), 2.02), (0, float(e - s), 0), (0, 0, .38), 'fs_jz_signs', ((0, 15 / 16), (1, 0), (0, -1 / 16)), 36)
    for d in np.arange(10., ln, 18.3):
        x = far - sgn * .035; s, e = (d - 1.35, d + 1.35) if sgn < 0 else (d + .85, d - .85)
        p.quad((x, float(s), 1.92), (0, float(e - s), 0), (0, 0, .52), 'fs_jz_signs', ((0, 10 / 16), (1, 0), (0, -1 / 16)), 36)
JZ_COLUMNS = {}
TIGHT = {}
for n, (p, ln, w, track) in FRAME.items():
    clear, x = CLEAR[n], w / 2; floor_holes = [local_box(p, r) for r in FLOOR_HOLES[n]]; lid_holes = [local_box(p, r) for r in LID_HOLES[n]]
    edges = (-1, 1) if track == 0 else (track,); doors = door_spots(n)
    lo = -x + (.62 if -1 in edges else 0.); hi = x - (.62 if 1 in edges else 0.)
    plate(p, lo, hi, 0, ln, 0, LOOK[n][0], holes=floor_holes); walk(p, -x, x, 0, ln, n)
    for a, b in ((-15., 0.), (ln, ln + 15.)):
        if n == 'jz_south' and a < 0: continue   # the long passage lives here; a tunnel cap would wall it off in the dark
        plate(p, -x, x, a, b, -.02, 'dark', den=6)   # the same strip past the ends, where nobody goes
        h = float(p.put(0, 0)[2]) + clear + .16
        slab(p.room, [p.area(-x, x, a, b), *(st.p.area(st.x0, st.x1, 0, st.ln) for st in {**STAIR, **LINK}.values() if n in (st.lower, st.upper))], lambda i: i[0] and not any(i[1:]), lambda x, d: h, 'iron', tile_angle(p), True, 8)
        d_ = a if a < 0 else b; wall(p, *(((x, d_), (-x, d_)) if d_ < 0 else ((-x, d_), (x, d_))), clear + .16, 'dark', low=-1.15, den=6)
    for a, b in cuts(0, ln, 3.72):
        for sgn in edges:
            e = -x if sgn < 0 else x - .62; p.quad((e, a, .004), (.62, 0, 0), (0, b - a, 0), 'tactile', ((0, a / 1.24), (1, 0), (0, (b - a) / 1.24)))
    for k, st in STAIR.items():
        if st.upper == n: PLAN.block(n, st.p.area(st.x0, st.x1, OPENING[k][0], max(OPENING[k][0], st.ln - .55)), 0.)
    hung = len(p.room.q); roof(p, w, 0, ln, clear, LOOK[n][2], holes=lid_holes, lamps=() if n == 'ac' or n.startswith('jz') else (('edge', 3.9), ('middle', 2.4)))
    if n in ('ac', 'william', 'lex_down'):
        # The deep ones carry their plant in the ceiling: a bundle each side of the lamps, a tray, drops
        # and boxes, all stopping where a stair comes through.
        wide = min(2.5, x - .7)
        for sx in (-1, 1):
            for o, r, m in ((1.45, .062, 'fs_cream'), (1.60, .036, 'steel'), (1.70, .027, 'fs_cream'), (2.35, .045, 'steel'), (2.47, .026, 'fs_cream')):
                if o > wide + .4: continue
                for a, b in cuts(0, ln, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                    over(sx * o - .1, sx * o + .1, a, b, lid_holes) or p.tube((sx * o, a, clear - .24 - r), 'd', r, b - a, m, 7, 8)
            for a, b in cuts(0, ln, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                if over(sx * 1.95 - .16, sx * 1.95 + .16, a, b, lid_holes): continue
                p.box(*sorted((sx * 1.82, sx * 2.08)), a, b, clear - .32, clear - .28, 'fs_charcoal', 1.2, 'h+', 8)
            for d in np.arange(2.2, ln - 1, 3.6):
                if not over(sx * 1.45 - .2, sx * 1.45 + .2, d - .2, d + .2, lid_holes): p.tube((sx * 1.58, d, clear - .36), 'h', .009, .36, 'steel', 4, 8)
    if n == 'ac':
        # Long fluorescents along both edges and the plant between them. Cross lamps in
        # every bay made a checked ceiling; the walks show tubes running with you, pipe
        # bundles over the column line, conduit, trays, drops and junction boxes.
        for sx in (-2.25, 2.25):
            q = 1.0
            while q < ln - 2:
                e = min(ln - 1., q + 3.6)
                if not over(sx - .16, sx + .16, q, e, lid_holes):
                    p.box(sx - .15, sx + .15, q, e, clear - .16, clear - .08, 'steel', 1, 'h+', 10)
                    p.box(sx - .09, sx + .09, q + .08, e - .08, clear - .205, clear - .16, 'lamp', 1, 'h+', 8)
                    for d in (q + .5, e - .5): p.tube((sx, d, clear - .08), 'h', .009, .08, 'steel', 4, 8)
                q = e + .55
        for sx in (-1, 1):
            for o, r, m in ((.48, .075, 'fs_cream'), (.66, .052, 'steel'), (.80, .034, 'fs_cream'), (.92, .024, 'fs_charcoal'), (1.05, .020, 'steel')):
                for a, b in cuts(0, ln, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                    over(sx * o - .1, sx * o + .1, a, b, lid_holes) or p.tube((sx * o, a, clear - .30 - r), 'd', r, b - a, m, 7, 8)
            for a, b in cuts(0, ln, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                if not over(sx * 1.22 - .14, sx * 1.22 + .14, a, b, lid_holes):
                    p.box(*sorted((sx * 1.10, sx * 1.34)), a, b, clear - .40, clear - .36, 'fs_charcoal', 1.2, 'h+', 8)
            for d in np.arange(3.4, ln - 1, 6.8):
                if over(sx * .7 - .25, sx * .7 + .25, d - .3, d + .3, lid_holes): continue
                p.tube((sx * .66, float(d), clear - .46), 'h', .010, .22, 'steel', 4, 8)
                p.box(sx * .66 - .11, sx * .66 + .11, float(d) - .08, float(d) + .08, clear - .58, clear - .44, 'fs_charcoal', .5, '', 10)
    if n.startswith('jz'):
        # Beams and long fluorescents across the platform, not a black lid. The tubes run
        # across in pairs, dark I-beams carry them at the column bays, and pipes gather
        # over the platform edge where the darkness over the track begins.
        for d in np.arange(1., ln, 1.52):
            if over(-x, x, d - .2, d + .2, lid_holes): continue
            p.box(-x, x, float(d) - .14, float(d) + .14, clear - .40, clear, 'fs_jz_ceiling', 1.2, 'h+x+x-', 12)
        for d in np.arange(1.9, ln - 1, 3.81):
            if over(-x + .3, x - .3, d - .25, d + .25, lid_holes): continue
            for o in (-.14, .14):
                p.box(-x + .35, x - .35, float(d) + o - .06, float(d) + o + .06, clear - .28, clear - .23, 'fs_charcoal', 1, 'h+', 10)
                p.tube((-x + .45, float(d) + o, clear - .30), 'x', .018, 2*x - .9, 'lamp', 7, 8)
            for q in (-x + .8, x - .8): p.tube((q, float(d), clear - .13), 'h', .009, .13, 'steel', 4, 8)
        edge = track * (x - .25)
        for o, r, m in ((0., .055, 'iron'), (-track * .18, .038, 'fs_charcoal'), (-track * .32, .026, 'steel'), (-track * .62, .030, 'fs_cream')):
            for a, b in cuts(-8, ln + 8, 4.5, at=[v for q in lid_holes for v in q[2:]]):
                over(edge + o - .1, edge + o + .1, a, b, lid_holes) or p.tube((edge + o, a, clear - .18 - r), 'd', r, b - a, m, 7, 8)
        for d in np.arange(4., ln, 7.62):
            if not over(edge - .3, edge + .3, d - .2, d + .2, lid_holes): p.tube((edge - track * .18, float(d), clear - .38), 'h', .010, .24, 'steel', 4, 8)
    OVERHEAD.append((p.room, hung, len(p.room.q)))
    for sgn in edges:
        far_ = across(n, p, sgn); far = sgn * (far_ if far_ else x + 4.0); a, b = sorted((sgn * x, far))
        kind = CARS_OF[n][1]; bed(p, a, b, sgn * (x + CARS[kind][1] + GAP), -15, ln + 15, sgn)
        if n == 'ac':
            plate(p, a, b, -15, ln + 15, clear + .16, 'fs_ceiling', True, den=12)
            for d in np.arange(-13., ln + 15, 4.57): p.box(a, b, float(d) - .09, float(d) + .09, clear + .02, clear + .16, 'fs_cream', 1, 'h+x+x-', 10)
        else: over_track(p, a, b, -15, ln + 15, clear + .16)
        lip(p, sgn * x, sgn, -15, ln + 15, clear)
        (ac_track_wall(p, far, sgn, ln, clear) if n == 'ac' else jz_track_wall(p, far, sgn, ln, clear) if n.startswith('jz') else far_ or track_wall(p, far, sgn, -15, ln + 15, clear + .16, LOOK[n][1], tab=TABLET[n], post='iron' if n == 'william' else LOOK[n][3]))
        [cap(p, a, b, q, way, clear + .16) for q, way in ((ln + 15, 1), (-15, -1))]
    if track: back_wall(n, p, -track * x, ln, clear)
    end_wall(n, p, x, ln, clear); end_wall(n, p, x, 0., clear)
    # How much strip a stair leaves beside a shut door. This prints rather than refusing, because a real
    # stair on a real narrow island should not stop the build, but somebody should look at the number.
    tight = []
    for st in STAIR.values():
        if n not in (st.lower, st.upper): continue
        a, b, c, e = local_box(p, st.p.area(st.x0 - .12, st.x1 + .12, 0, st.ln))
        if e < 0 or c > ln: continue
        for sgn in edges:
            strip = (a + x if sgn < 0 else x - b) - (.4 if any(c - .6 < d < e + .6 for d in doors) else 0.)
            if strip < x: tight.append((round(strip, 2), st.name))
    TIGHT[n] = min(tight) if tight else None
    # Columns are how you know which station you are in before you read anything. Islands keep theirs on
    # the centre line. Side platforms had none at all in gray, which is why the J and the 4 5 looked like
    # the same room: red riveted steel down the J, blue and cream round cast iron in the old 4 5, and
    # plain blue steel where the 4 5 was lengthened. Each bay picks the spot furthest from a door.
    cx = 0. if not track else track * (x - .58)
    JZ_COLUMNS[n] = []
    for i, bay in enumerate(np.arange(7., ln - 4, 7.62 if n.startswith('jz') else 4.57)):
        cands = [float(bay + o) for o in np.arange(-1.6, 1.7, .4)]
        cands = [q for q in cands if 3 < q < ln - 3 and not near_stair(n, *p.put(cx, q)[:2], 1.5 if n == 'ac' else 1.1)]
        if not cands: continue
        q = max(cands, key=lambda q: min(abs(q - d) for d in doors))
        if min(abs(q - d) for d in doors) < (.45 if n == 'ac' else .8) or (not track and i % 2 and n != 'ac'): continue   # the A C keeps its whole column line; the narrower island keeps every other bay
        at_ = Place(p.room, *p.put(cx, q)[:2], float(p.put(cx, q)[2]), math.radians(p.heading(q)))
        if n == 'lex_down' or (n == 'lex_up' and q > 66):   # round blue and cream cast iron; the downtown side keeps it the whole run in the walks
            at_.tube((0, 0, 0), 'h', .155, 1.15, 'fs_blue', 14, 24); at_.tube((0, 0, 1.15), 'h', .145, clear - 1.15, 'fs_cream', 14, 20)
            for z, r, t in ((0, .23, .06), (.06, .19, .12), (1.09, .19, .10), (clear - .16, .20, .16)): at_.tube((0, 0, z), 'h', r, t, 'fs_blue' if z < 1.2 else 'fs_cream', 14, 14)
            at_.tube((0, 0, 1.58), 'h', .165, .42, 'dark', 14, 12)
            for sg in (-1, 1): at_.quad((.15 * sg, sg * .168, 1.60), (-.30 * sg, 0, 0), (0, 0, .38), 'plates', ((0, .25 + i % 2 / 4), (1, 0), (0, -.25)), 40)
            block(at_, -.18, .18, -.18, .18, n)
        elif n == 'ac':
            draw_column(at_, clear, n, 'steel', .21, 'fs_blue', None, i % 4 if i % 9 == 4 else None); AC_COLUMNS.append(float(q))
        elif n.startswith('jz'):
            draw_column(at_, clear, n, 'steel', .19, 'fs_red', i % 2, i % 4 if i % 6 == 2 else None); JZ_COLUMNS[n].append(float(q))
        else: draw_column(at_, clear, n, 'steel', .17, LOOK[n][3], i % 2, i % 4 if i % 6 == 2 else None)
    if False and n in ('jz_south', 'jz_north'):   # barriers jammed boarding in the trip test, even at the quiet ends, so they are not built
        # Fixed barriers along the yellow line, in the gaps where doors never land. Every door keeps a
        # two metre opening and the strips near stairs and passages stay open, so the crowd walks behind
        # the rails and crosses where it always did.
        bx = track * (x - .70)
        for a, b in zip(doors, doors[1:]):
            a, b = a + 1.05, b - 1.05
            if b - a < 1.1 or 34 < (a + b) / 2 < 132 or any(near_stair(n, *p.put(bx, q)[:2], .4) for q in (a, (a + b) / 2, b)): continue
            for z, r in ((.95, .026), (.55, .018)): p.rod((bx, a, z), (bx, b, z), r, 'brushed', 7, 10)
            for q in np.arange(a, b + .01, max(.8, (b - a) / round((b - a) / 1.1))): p.tube((bx, float(q), 0), 'h', .028, .98, 'steel', 7, 10); p.tube((bx, float(q), 0), 'h', .09, .025, 'steel', 10, 8)
            PLAN.block(n, p.area(bx - .05, bx + .05, a, b), 0.)
    if n == 'lex_down':
        # The forest between the 4 5 tracks: a column every five feet, a girder along them, and beams
        # across to both platforms. You see this from either side and from no other station here.
        for q in np.arange(-12., ln + 12, 1.52):
            p.box(5.38, 5.62, float(q) - .13, float(q) + .13, -1.15, clear + .16, 'iron', 1, 'h+h-', 10)
            p.box(2.2, 8.8, float(q) - .07, float(q) + .07, clear - .10, clear + .14, 'iron', 1.2, 'h+x+x-', 8)
        p.box(5.28, 5.72, -14, ln + 14, clear - .42, clear - .34, 'iron', 1.2, 'h+d+d-', 10)
        p.box(5.47, 5.53, -14, ln + 14, clear - .34, clear + .10, 'iron', 1.2, 'h+h-d+d-', 10)
    for sgn in edges if not across(n, p, edges[0]) else ():
        far = sgn * (x + 4.0); inn = far - sgn * .16
        for z, r, m in (((2.08, .022, 'steel'), (1.98, .016, 'fs_charcoal'), (1.02, .018, 'step_paint')) if n == 'ac' else ((2.72, .030, 'steel'), (2.60, .020, 'fs_charcoal')) if n.startswith('jz') else ((2.72, .030, 'steel'), (2.60, .020, 'fs_charcoal'), (1.02, .018, 'steel'))): p.tube((inn, -12, z), 'd', r, ln + 24, m, 6, 8)
        if n == 'william':   # dark niches and signal boxes in the track wall
            for q in np.arange(9., ln, 13.7):
                p.box(*sorted((far - sgn * .02, far - sgn * .14)), float(q) - .42, float(q) + .42, -.7, .85, 'dark', .7, 'h+h-', 10)
    # The A C elevator, benches, bins, clocks and name boards are placed by hand in the
    # gaps between its stairs, so nothing stands in front of a stair foot or its sign.
    for q in np.arange(16., ln - 8, 27.4) if n != 'ac' and not n.startswith('jz') else ():
        at = next((float(q + o) for o in (0., 5., -5., 10.) if 14 < q + o < ln - 14 and not near_stair(n, *p.put(0, q + o)[:2], 3.)), None)
        if at is None: continue
        # A bench in the middle of an island and against the wall of a side platform, with its bin on the
        # same line further along rather than beside it. Beside it is what pinched the strip at Times Sq.
        bx = 0. if not track else -track * (x - .38)
        prop(p, 'bench_lex' if n.startswith('lex') else 'bench', bx, at, n, foot=(.65, 2.4)); n == 'william' or prop(p, 'bin', bx, at + 2.2, n, foot=(.6, .6))  # a five metre island keeps its benches and loses the clutter beside them
        if track:   # nothing may leave a walkable slit behind it. A bench five centimetres off the 4 5 back wall made one trapped cell there, and the kind matters more than the cell
            PLAN.block(n, p.area(*sorted((bx, -track * x)), at - 1.45, at + 2.75))
        for k in (-.9, -.3, .3, .9):
            for s_ in (-1, 1) if not track else (track,): PLAN.spot(f'stool {n} @ ' + ' '.join(f'{c:.3f}' for c in (p.put(s_, at)[:2] - p.put(0, at)[:2])), n, *p.put(bx + s_ * .16, at + k)[:2])
    for q in np.arange(28, ln - 8, 48.) if n != 'ac' and not n.startswith('jz') else ():
        at = next((float(q + o) for o in (0., 6., -6., 12.) if 6 < q + o < ln - 6 and not near_stair(n, *p.put(0, q + o)[:2], 2.)), None)
        at is None or prop(p, 'clock', 0, at, n)
    name = long_board(3.6, '|', 'Fulton Street', '|')
    for q in np.arange(18, ln - 8, 44.) if n != 'ac' and not n.startswith('jz') else ():
        at = next((float(q + o) for o in (0., 6., -6., 12.) if 6 < q + o < ln - 6 and not near_stair(n, *p.put(0, q + o)[:2], 2.)), None)
        at is None or sign(p, 0, at, name, name, clear, 2.18, None, 3.6)
    # Transfer signs along the platform, not only at the mouth. Getting off away from the middle of a
    # 160 metre platform, you should not have to guess which way the change is.
    mouths_at = {'lex_down': (-168., 7.), 'lex_up': (-152., -5.), 'jz_south': (7., -1.), 'jz_north': (-7.5, 0.), 'william': (113., 16.)}
    if n in mouths_at:
        target = p.back(*mouths_at[n])[1]; what = {'william': ('(AC)', '(JZ)', '(45)')}.get(n, ('(AC)', '(23)', '(45)') if n.startswith('jz') else ('(AC)', '(JZ)', '(23)'))
        board_ = long_board(3.4, '^', 'Transfer', *what, to=[('^', ('ac',))])
        for q in np.arange(20., ln - 10, 30.):
            q = float(q); sx = 1.3 if n == 'william' else 0.
            if abs(q - target) < 13 or near_stair(n, *p.put(sx, q)[:2], 1.2): continue
            sign(p, sx, q, board_ if q < target else name, name if q < target else board_, clear, 2.18, n, 3.4)
print('tightest strip beside a stair', TIGHT, flush=True)

def aprons(st, room):
    """A little drawn floor where a flight lands, under the slab if the surveyed ring already has it."""
    p = st.stand(room)
    # No apron past a street stair. The room below has no street finish to lend, so its
    # platform tile showed as a little rectangle in front of the mouth, over the road.
    for a, b, h, m in ((-.6, 0., 0., LOOK[st.lower][0]),) + ((st.ln, st.ln + .8, st.up, LOOK[st.upper][0]),) if st.upper in LOOK else ((-.6, 0., 0., LOOK[st.lower][0]),):
        p.quad((st.x0, a, h - .025), (st.x1 - st.x0, 0, 0), (0, b - a, 0), m, ((0, 0), ((st.x1 - st.x0) / 4.5, 0), (0, (b - a) / 4.5)), 24)
def well_top(name, st, room):
    """Where a well or its landing comes up beside the surveyed floor instead of in it: a ceiling over that
    part, and walls from the floor to it round the stretches where the plan has no floor to rail off. The
    plan is the test, because a landing that only the climb put there still has people on it."""
    m, top, end = OPENING[name][0], st.h1 + CLEAR[st.upper], st.ln + .8
    rings = [RING[st.upper]] if st.upper in S.PLATFORMS else [RING[o] for o in RING if PLAN.sheet[o] == PLAN.sheet[st.upper] and o not in S.PLATFORMS]
    slab(room, [st.p.area(st.x0 - .12, st.x1 + .12, m, end), *rings], lambda i: i[0] and not any(i[1:]), lambda x, d: top, LOOK[st.upper][2], tile_angle(st.p, 0, st.ln), True, 26)
    floor_at = lambda q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[st.upper]]
    for x, way, out in ((st.x0, 1, -1), (st.x1, -1, 1)):
        for a, b in cuts(max(0., m - 1.5), end, .8):
            if floor_at(st.p.put(x + out * .4, (a + b) / 2)[:2]): continue
            upright(room, *(st.p.put(x, d)[:2] for d in (a, b)[::way]), st.h1, top, LOOK[st.upper][1], 28)
    for a, b in cuts(st.x0, st.x1, .6):
        if not floor_at(st.p.put((a + b) / 2, end + .4)[:2]): upright(room, tuple(st.p.put(a, end)[:2]), tuple(st.p.put(b, end)[:2]), st.h1, top, LOOK[st.upper][1], 28)
    if not floor_at(st.p.put(0, m - .4)[:2]): upright(room, tuple(st.p.put(st.x1, m)[:2]), tuple(st.p.put(st.x0, m)[:2]), st.h1, top, LOOK[st.upper][1], 28)
def shaft_lamps(name, st, room):
    p, top = st.stand(room), st.h1 + CLEAR[st.upper] - st.h0
    for d in np.arange(OPENING[name][0] + 1.6, st.ln, 4.5): lamp(p, 0, float(d), min(top - .28, st.up + 2.9), top, True, min(1.9, st.x1 - st.x0 - .4))
    if st.ln - OPENING[name][0] < 2.2: lamp(p, 0, st.ln / 2, min(top - .28, st.up + 2.6), top, True, min(1.6, st.x1 - st.x0 - .4))   # short flights measured black without one
ESC_LANES = {}
def escalator(name, st):
    """An escalator bank in an open well, as many lanes as the map's width holds. The game runs the steps
    themselves, so this draws only the combs, the balustrades and the dark truss under them, and the plan
    carries one steps line and one belt mark per lane. The right lane goes up, the left one comes down,
    and a third lane in the middle goes up with the evening crowd."""
    room = room_of(st.lower); p = st.stand(room); x0, x1, ln, up, m = st.x0, st.x1, st.ln, st.up, OPENING[name][0]
    guard(st, st.upper, m, ln); beneath(st, st.lower)
    wide = x1 - x0; count = max(1, min(3, round((wide - .9) / 1.22))); lane = (wide - .9 - .22 * (count - 1)) / count
    lanes, rails, at = [], [(x0, x0 + .45)], x0 + .45
    for i in range(count):
        lanes.append((at, at + lane, 'up' if i == count - 1 or (count == 3 and i == 1) else 'down')); at += lane
        if i < count - 1: rails.append((at, at + .22)); at += .22
    rails.append((x1 - .45, x1)); ESC_LANES[name] = lanes
    for a, b in rails: PLAN.block(st.name, st.p.area(a, b, 0., ln), 0.)
    for a, b, way in lanes:
        q = p.put((a + b) / 2, 0)
        PLAN.spot(f'steps {up:.2f} {ln:.2f} {way} @ {p.heading(0) % 360:.1f} {st.h0:.2f} {name}', name, q[0], q[1])
        v = p.spin((0, (1 if way == 'up' else -1) * .5 * ln / math.hypot(ln, up), 0))
        PLAN.mark('belt', name, st.p.area(a, b, .2, ln - .2), f'{v[0]:.2f} {v[1]:.2f}')
        for d, z in ((-.85, 0.), (ln, up)): p.box(a, b, d, d + .85, z - .02, z + .012, 'brushed', .7, 'h-', 24)
        if name == 'downtown_esc':
            for d, z in ((-.10, 0.), (ln + .02, up)):
                p.quad((a + .04, d, z + .012), (b - a - .08, 0, 0), (0, .12, 0), 'step_paint', ((0, 0), (3, 0), (0, .3)), 24)
                for q in np.arange(a + .08, b - .04, .07): p.box(float(q), float(q) + .022, d - .02, d + .16, z + .008, z + .020, 'steel', .4, 'h-', 6)
        p.quad((a, -.2, -.38), (b - a, 0, 0), (0, ln + .4, up), 'dark', ((0, 0), (1, 0), (0, (ln + .4) / 3)), 10)
        p.quad((a, ln + .2, up - .86), (b - a, 0, 0), (0, -ln - .4, -up), 'iron', ((0, 0), (1, 0), (0, -(ln + .4) / 3)), 10)
        for k in range(1, 8):
            d, z = ln * k / 8, up * k / 8; p.box(a, b, d - .05, d + .05, z - .86, z - .38, 'iron', .8, 'd+d-', 8)
    prof = [(0., 0.), (ln, up)]   # balustrades stop where their plan blocks stop. Returns past the flight stood in the approach, and shortest and crowd routes went through them at every bank
    for lo, hi in rails:
        for (d, z), (e, w) in zip(prof, prof[1:]):
            for x, way in ((lo, -1), (hi, 1)):
                P, U = ((x, d, z - .25), (0, e - d, w - z)) if way > 0 else ((x, e, w - .25), (0, d - e, z - w))
                p.quad(P, U, (0, 0, 1.12), 'glass' if name == 'downtown_esc' else 'brushed', ((0, 1), ((e - d) / 1.2, 0), (0, -1)), 24)
            p.quad((lo, d, z + .87), (hi - lo, 0, 0), (0, e - d, w - z), 'brushed', ((0, 0), (.3, 0), (0, (e - d) / 1.2)), 18)
            for x in (lo + .05, hi - .05) if hi - lo < .3 else ((lo + hi) / 2,): p.rod((x, d, z + .94), (x, e, w + .94), .042, 'prop_rubber', 8, 12)
        for d, z in (prof[0], prof[-1]): p.tube(((lo + hi) / 2, d, z - .1), 'h', .10, 1.0, 'brushed', 10, 16)
    ceil, above = st.h0 + CLEAR[st.lower], st.h1; d1 = min(ln - .02, max(m, at_height(st, CLEAR[st.lower] - .12))); a, b = x0 - .12, x1 + .12; at_ = lambda x, d: tuple(p.put(x, d)[:2])
    if not name.startswith('center_'):   # Center escalators stand in the open hall with glass round their holes
        for x, way in ((x0, 1), (x1, -1)):
            run = lambda s, t: [at_(x, d) for d in (s, t)[::way]]
            upright(room, *run(m, d1), ceil, above, 'fs_cream', 20); upright(room, *run(d1, ln), lambda x, d: st.step(x, d) - .3, above, 'fs_stair_tile', 32, st.step)
        for x, way in ((a, -1), (b, 1)):
            run = lambda s, t: [at_(x, d) for d in (s, t)[::way]]
            upright(room, *run(0, d1), st.h0, lambda x, d: st.step(x, d) + .12, 'frame_mesh', 22); upright(room, *run(d1, ln + .12), st.h0, ceil, 'fs_stair_tile', 32)
        upright(room, at_(b, ln + .12), at_(a, ln + .12), st.h0, ceil, 'fs_stair_tile', 32); upright(room, at_(x1, m), at_(x0, m), ceil, above, 'fs_cream', 30)
        for x, out in ((x0 - .06, -1), (x1 + .06, 1)):
            for s, t in cuts(m, ln, 2.):
                if beside(st.upper, *p.put(x + out * .35, (s + t) / 2)[:2]): railing(room_of(st.upper), at_(x, s), at_(x, t), lambda x, d: st.h1)
        if beside(st.upper, *p.put(0, m - .35)[:2]): railing(room_of(st.upper), at_(x0 - .06, m - .06), at_(x1 + .06, m - .06), lambda x, d: st.h1)
    aprons(st, room); st.upper == 'william_well' or name.startswith('center_') or well_top(name, st, room)
    name.startswith('center_') or shaft_lamps(name, st, room)  # open wells have their own walls and light; a shaft top here hid the ships
def open_flight(name, st):
    """An open steel stair, the way the A C ones really are. Gray gave these the kit's tiled cheeks in the
    platform wall's own texture, so every stair back read as a white block saying FULTON over warning
    stripes. Here the treads sit on steel stringers, mesh panels close the space under the flight, and
    the shaft and the back wall are plain stair tile with a service door in it."""
    room, high = room_of(st.lower), room_of(st.upper); p = st.stand(room)
    x0, x1, ln, k = st.x0, st.x1, st.ln, st.k; a, b = x0 - .12, x1 + .12; at = lambda x, d: tuple(p.put(x, d)[:2])
    ceil, above, floor = st.h0 + CLEAR[st.lower], st.h1, st.h0
    mouth = OPENING[name][0]; d1 = min(ln - .02, max(mouth, at_height(st, CLEAR[st.lower] - .12))) if k > 0 else ln
    steel = 'brushed' if name.startswith('ac_') else 'fs_charcoal' if name.startswith('underpass') else 'iron' if name.startswith(('east_stair', 'william')) else LOOK[st.lower][3] if LOOK[st.lower][3] != 'brushed' else 'fs_blue'
    closed = name == 'ac_west4'
    cheek = 'fs_underpass_wall' if name.startswith('underpass') else 'fs_stair_tile' if name == 'mezz_jz_south' or closed else 'frame_mesh'   # the Broad St bank and the stair under Nassau rise in white tile; the other platform stairs stay open mesh
    draw_profile(p, st, (name.startswith(('east_stair', 'william', 'center_', 'ac_')) or name == 'mezz_jz_north') and not closed)
    p.box(x0, x1, -.035, .015, 0, .10, 'step_paint', 1, 'h-x+x-', 12)   # the yellow bottom step
    if name == 'mezz_jz_south':
        for a, b, h0, h1, g in st.segments:
            if not g and 0 < a < ln:   # yellow tile on the landing riser, the colour in every walk up this bank
                p.box(x0, x1, a - .04, a + .02, h0 - .34, h0, 'step_paint', 1, 'h+h-x+x-', 12)
                for q in np.arange(x0 + .5, x1, .5): p.box(float(q) - .012, float(q) + .012, a - .045, a - .035, h0 - .34, h0, 'dark', .4, 'h+h-', 6)
    side = lambda x, d: st.step(x, d) + .12; under = lambda x, d: st.step(x, d) - .3
    open_center = name == 'center_stair'
    for x, way in ((x0, 1), (x1, -1)):   # seen from the stairs: a steel stringer, then the shaft to the floor above
        run = lambda s, t: [at(x, d) for d in (s, t)[::way]]
        if closed:
            for s, w in spans(st, 0, mouth): upright(room, *run(s, w), under, above - .18, 'fs_stair_tile', 32, st.step)
            for s, w in spans(st, mouth, d1): upright(room, *run(s, w), under, side, steel, 26)
        else:
            for s, w in spans(st, 0, ln if open_center else d1): upright(room, *run(s, w), under, side, 'brushed' if open_center else steel, 26)
        if not open_center:
            if ceil < above: upright(room, *run(mouth, d1), ceil, above, 'fs_cream', 20)
            for s, w in spans(st, d1, ln): upright(room, *run(s, w), under, above, 'fs_stair_tile', 32, st.step)
    for x, way in ((a, -1), (b, 1)):   # and from the platform: mesh under the flight, plain tile where it meets the ceiling
        run = lambda s, t: [at(x, d) for d in (s, t)[::way]]
        for s, w in spans(st, 0, ln if open_center else d1):
            upright(room, *run(s, w), floor, lambda x, d: max(st.h0 + .02, st.step(x, d) - .18), cheek if not open_center else 'brushed', 22) if height_at(st, w) > .45 else None
            upright(room, *run(s, w), lambda x, d: max(st.h0 + .02, st.step(x, d) - .18), side, steel if not open_center else 'fs_charcoal', 22)
        open_center or upright(room, *run(d1, ln + .12), floor, min(ceil, above), 'fs_stair_tile', 32)
        for q in np.arange(.6, d1, 1.5):   # mesh posts
            h = height_at(st, float(q)) - .14
            if h > .25: p.box(x - .02, x + .02, float(q) - .02, float(q) + .02, 0, h, 'iron', .6, 'h+h-', 10)
        p.box(x - .06, x + .06, 0, d1, 0, .09, 'iron', 1, 'h-', 10)
    # A short flight's ceiling can sit over the floor it reaches. Its back wall stops at
    # that floor, or the underpass steps come up through a blank tiled wall.
    open_center or upright(room, at(b, ln + .12), at(a, ln + .12), floor, min(ceil, above), 'fs_stair_tile', 32)
    if not open_center and ceil - floor > 2.3 and ln > 5:   # a service door and a vent in the back wall, which is what stands there
        p.box(-.48, .48, ln + .10, ln + .16, 0, 2.08, steel, .7, 'h+h-', 14)
        p.box(-.40, .40, ln + .15, ln + .18, .06, 2.0, 'fs_cream', .7, 'h+h-', 12)
        p.box(-.30, .30, ln + .17, ln + .19, 1.55, 1.92, 'frame_mesh', .5, 'h+h-', 10)
        p.rod((.20, ln - .02, 1.02), (.36, ln - .02, 1.02), .014, 'brushed', 6, 10); p.box(.32, .38, ln - .02, ln + .10, .94, 1.10, 'brushed', .3, '', 10)
    if closed:
        # A flat cream soffit under the mezzanine floor, with the two square lamps the
        # walk passes under on the lower flight. No brow crosses it: the soffit is the lid.
        p.quad((x0, mouth, st.up - .18), (x1 - x0, 0, 0), (0, -mouth, 0), 'fs_ceiling', ((0, 0), ((x1 - x0) / 3, 0), (0, mouth / 3)), 28)
        p.box(x0, x1, mouth - .03, mouth + .03, st.up - .19, st.up + .01, 'fs_cream', .8, 'h+h-', 12)
        for x in (-.72, .72):
            p.box(x - .34, x + .34, mouth - 2.15, mouth - 1.47, st.up - .24, st.up - .17, 'fs_charcoal', .6, 'h+', 10)
            p.box(x - .28, x + .28, mouth - 2.09, mouth - 1.53, st.up - .255, st.up - .235, 'lamp', 1, 'h+', 8)
    elif not open_center and ceil < above: upright(room, at(x1, mouth), at(x0, mouth), ceil, above, 'fs_cream', 30)
    if name.startswith('ac_'):
        # Mesh balustrade panels up both sides of the flight, under the stainless rails.
        # Open tubes alone read as a ladder, and the walks show mesh the whole way up.
        for x in (x0 + .03, x1 - .03) if not closed else ():
            for s, w in spans(st, 0, ln):
                for q, r in (((x, s), (x, w)), ((x, w), (x, s))):
                    upright(room, at(*q), at(*r), lambda x, d: st.step(x, d) + .14, lambda x, d: st.step(x, d) + .90, 'frame_mesh', 22, st.step)
        for q in np.arange(.4, ln, 1.45):
            for x in (x0 + .03, x1 - .03): p.tube((x, float(q), height_at(st, float(q))), 'h', .024, .98, 'brushed', 7, 10)
    t = ln if open_center else max(.3, min(ln, at_height(st, CLEAR[st.lower] - 1.1)))
    for x, sg in ((x0, 1), (x1, -1)):
        for s, w in spans(st, 0, t): stair_rails(p, x - sg * .06, s, w, height_at(st, s), height_at(st, w))
    if open_center:
        for x in (-1., 1.):
            for s, w in spans(st, 0, ln): rail(p, x, s, w, height_at(st, s), height_at(st, w))
    elif name == 'mezz_jz_south': rails_profile(p, st, 0, ln)   # two centre rail lines the whole way, making three lanes
    elif ln - t > .3: rails_profile(p, st, t, ln)
    for q, r in (() if open_center else (((x0 - .06, ln), (x0 - .06, mouth - .06)), ((x1 + .06, mouth - .06), (x1 + .06, ln)), ((x0 - .06, mouth - .06), (x1 + .06, mouth - .06)))):
        e = (V(*at(*q)), V(*at(*r))); mid = (e[0] + e[1]) / 2; nn = V(e[1][1] - e[0][1], e[0][0] - e[1][0])
        if np.linalg.norm(nn) < 1e-6: continue
        nn = nn / np.linalg.norm(nn); c = V(*at(0, (mouth + ln) / 2)); out = mid + nn * .35 if np.linalg.norm(mid + nn * .35 - c) > np.linalg.norm(mid - c) else mid - nn * .35
        if beside(st.upper, *out):
            railing(high, *e, lambda x, d: above)
            if name.startswith(('william', 'ac_', 'mezz_')):   # mesh in the rails, not five bare tubes over a hole
                upright(high, *e, above + .10, above + .98, 'frame_mesh', 22); upright(high, e[1], e[0], above + .10, above + .98, 'frame_mesh', 22)
    guard(st, st.upper, mouth, ln); beneath(st, st.lower)
    aprons(st, room); st.upper == 'william_well' or open_center or name == 'underpass_east' or well_top(name, st, room); open_center or shaft_lamps(name, st, room)   # the five steps get their own soffit; a well top would wall off their mouth
def exit_flight(name, st):
    """To the street the way Union Sq does it: a roof 2.4 m over the steps until it meets the sidewalk,
    shaft walls inside it, and a tiled box round the whole thing in the hall, so the ceiling hole is a
    mouth with a brow and not a slot into the sky. Returns where the roof stops and the open top begins."""
    room = room_of(name); p = st.stand(room); x0, x1, ln, up, head, m = st.x0, st.x1, st.ln, st.up, 2.4, OPENING[name][0]; mouth_ = at_height(st, up - head); beneath(st, st.lower)
    wall_m = {'ex_corbin': 'fs_corbin_wall', 'ex_maiden': 'fs_maiden_wall', 'ex_william_john': 'fs_marble_wall',
        'ex_william_fulton': 'fs_marble_wall', 'ex_william_fulton_south': 'fs_marble_wall', 'ex_dey': 'fs_dey_wall'}.get(name, 'fs_stair_tile')
    draw_profile(p, st); rails_profile(p, st); top = lambda x, d: min(S.STREET, st.step(x, d) + head)
    for x, way in ((x0, 1), (x1, -1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way]); upright(room, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: top(x, d) if p.back(x, d)[1] < mouth_ + .01 else S.STREET + .02, wall_m, 30, st.step, (.3, .3 + m, .3 + mouth_))
    for x, way in ((x0 - .12, -1), (x1 + .12, 1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way]); upright(room, a, b, st.h0, min(st.h0 + CLEAR[st.lower], S.STREET + .02), wall_m, 28)
    if mouth_ > .05:
        for s, w in spans(st, -.3 if False else 0, mouth_): p.quad((x0, w, height_at(st, w) + head), (x1 - x0, 0, 0), (0, s - w, height_at(st, s) - height_at(st, w)), LOOK[st.lower][2], ((0, 0), ((x1 - x0) / 3, 0), (0, (w - s) / 3)), 28)
        p.quad((x0, 0, head), (x1 - x0, 0, 0), (0, -.3, 0), LOOK[st.lower][2], ((0, 0), ((x1 - x0) / 3, 0), (0, .1)), 20)
        # The brow the hall ceiling used to hide: its slab stops at the shaft now, so the gap
        # between the roof's low edge and that ceiling needs a face of its own, jambs included.
        clear = CLEAR[st.lower]
        if clear > head + .02: p.quad((x0 - .12, -.3, head), (x1 - x0 + .24, 0, 0), (0, 0, clear - head), wall_m, ((0, 1 - head / TILE), ((x1 - x0 + .24) / BAY, 0), (0, -(clear - head) / TILE)), 28)
        p.box(x0, x1, mouth_ - .12, mouth_, up - .36, up + .02, 'stair', 1, 'x+x-', 20)   # the concrete lintel the roof ends on
        for d in np.arange(1.6, mouth_, 3.6): lamp(p, 0, float(d), height_at(st, float(d)) + head - .22, height_at(st, float(d)) + head, True, min(1.6, x1 - x0 - .4))
    for x, s, e in ((x0 + .006, mouth_, ln), (x1 - .006, ln, mouth_)): p.quad((x, s, up - .12), (0, e - s, 0), (0, 0, .12), 'stair', ((0, 0), (abs(e - s) / 2, 0), (0, .06)), 24)   # a concrete coping at the sidewalk, and no more: the tiled wall under it is the wall people see, so nothing may paint over it
    aprons(st, room); return mouth_
def doorway(name, st):
    """A level doorway between two rooms, on one sheet or two. It takes no zone of its own: floor goes in
    both rooms, the strips overlap in the middle so a hop always lands on floor, and people cross there
    where the wall was. The ceiling over the strip takes the lower of the two, with a bulkhead at each
    end where the rooms disagree about it."""
    room = room_of(st.lower); p = st.stand(room); x0, x1, ln = st.x0, st.x1, st.ln; m = ln / 2; at_ = lambda x, d: tuple(p.put(x, d)[:2])
    if PLAN.sheet[st.lower] == PLAN.sheet[st.upper]:
        PLAN.floor(st.lower, st.p.area(x0, x1, -.1, m), HIGH[st.lower]); PLAN.floor(st.upper, st.p.area(x0, x1, m - .25, ln + .1), HIGH[st.upper])
    else:
        PLAN.floor(st.lower, st.p.area(x0, x1, -.1, m + .5), HIGH[st.lower]); PLAN.floor(st.upper, st.p.area(x0, x1, m - .5, ln + .1), HIGH[st.upper])
        PLAN.hop(st.lower, st.upper, st.p.area(x0, x1, m, m + .5)); PLAN.twin(st.lower, st.upper, st.p.area(x0, x1, m - 2.5, m + .5))
        PLAN.hop(st.upper, st.lower, st.p.area(x0, x1, m - .5, m)); PLAN.twin(st.upper, st.lower, st.p.area(x0, x1, m - .5, m + 2.5))
    clear = min(CLEAR[st.lower], CLEAR[st.upper]); top = st.h0 + clear
    p.quad((x0, -.1, -.025), (x1 - x0, 0, 0), (0, ln + .2, st.up), LOOK[st.lower][0], ((0, 0), ((x1 - x0) / 4.5, 0), (0, ln / 4.5)), 26)
    p.quad((x0, ln + .1, clear + st.up), (x1 - x0, 0, 0), (0, -ln - .2, -st.up), LOOK[st.lower][2], ((0, 0), ((x1 - x0) / 3, 0), (0, ln / 3)), 22)
    for x, way in ((x0, 1), (x1, -1)):   # the jambs, seen from inside the strip
        upright(room, *(at_(x, d) for d in (-.1, ln + .1)[::way]), lambda x, d: st.step(x, d), lambda x, d: st.step(x, d) + clear, LOOK[st.lower][1], 30, st.step)
    for d, zone, far in ((-.1, st.lower, st.upper), (ln + .1, st.upper, st.lower)):
        if CLEAR[zone] > clear + .04:
            a, b = (at_(x1, d), at_(x0, d)) if d < m else (at_(x0, d), at_(x1, d))
            upright(room_of(zone), a, b, HIGH[zone](*at_(0, d)) + clear, HIGH[zone](*at_(0, d)) + CLEAR[zone], LOOK[zone][1], 20)
    for d in np.arange(1.2, ln, 3.6): lamp(p, 0, float(d), clear - .24, clear, True, min(1.9, x1 - x0 - .4))
    if ln <= 1.2: lamp(p, 0, m, clear - .24, clear, True, min(1.9, x1 - x0 - .4))

# ---- stairs, doorways and streets
EXIT_MOUTH = {}
for n, st in STAIR.items():
    climb(st, n, st.lower, st.upper, HIGH[st.lower], HIGH[st.upper])
    if n in EXIT: EXIT_MOUTH[n] = 0. if st.up <= .2 else exit_flight(n, st)   # the Fulton Center doors are level with the street
    elif n in getattr(S, 'MOVING', ()): escalator(n, st)
    else: open_flight(n, st)
for n, st in LINK.items(): doorway(n, st)

# Financial District streets, not Times Sq. The box is tighter, the roads are the width the map says, the
# towers stand right on the kerb and go up past where you can see, and there are no screens and no plaza.
# What lights the street is the sky, the street lamps, and office lobbies at the foot of the towers.
# The openings in the faces still come from where each road leaves the box, so a road never runs into a
# building, and the vistas still carry it away into the haze.
STREET_LAMPS, VISTAS = [], []
def street(n, st, out):
    room = ROOMS[PIECE_OF[out]]; q = Place(room, *st.f, S.STREET, math.atan2(-st.u[0], st.u[1])); mouth_, ln = EXIT_MOUTH[n], st.ln
    seed = sum(n.encode()); stair_dir = math.degrees(math.atan2(st.u[0], st.u[1])); X, FRONT = 13.5, ln + 11.5
    spec = getattr(S, 'STREETS', {}).get(n) or [(tuple(q.put(0, ln + 8.)[:2]), stair_dir + 90, 8.)]
    def road(point, bearing, w):
        a = math.radians(bearing - stair_dir); u = (math.sin(a), math.cos(a))
        return tuple(q.back(*tuple(point[:2]))), u, (u[1], -u[0]), w
    roads = [road(*r) for r in spec]
    def ring_of(r):
        c, u, v, w = r
        return [tuple(q.put(c[0] + u[0] * s + v[0] * t, c[1] + u[1] * s + v[1] * t)[:2]) for s, t in ((-48, -w / 2), (48, -w / 2), (48, w / 2), (-48, w / 2))]
    crossings = []
    for r in roads:
        c, u, v, w = r; lo, hi = -1e9, 1e9
        for at_, by, a, b in ((c[0], u[0], -X, X), (c[1], u[1], -5.5, FRONT)):
            if abs(by) > 1e-6: lo, hi = max(lo, min((a - at_) / by, (b - at_) / by)), min(hi, max((a - at_) / by, (b - at_) / by))
        crossings.append((r, lo, hi))
    base, hole = q.area(-X, X, -5.5, FRONT + .3), q.area(st.x0, st.x1, mouth_, ln); asphalt = [ring_of(r) for r in roads]
    # A stair stands on a sidewalk, never in the roadway. Most of these roads are the
    # street the exit serves, so their asphalt used to run right up to the rails and
    # across the mouth. The apron is concrete all round the opening and the building
    # rooms over it, and the road only starts beyond it. This is for every exit the
    # generic street draws, Nassau St and Maiden Lane included, not a local patch.
    walk = (st.x0 - 2.6, st.x1 + 2.6, mouth_ - 2.6, ln + 4.8); apron = q.area(*walk)
    plate(q, -X, X, -5.5, FRONT + .3, -.23, 'dark', holes=[(st.x0, st.x1, mouth_, ln)], den=5)
    slab(room, [base, hole, apron, *asphalt], lambda i: i[0] and not i[1] and (i[2] or not any(i[3:])), lambda x, d: S.STREET, 'sidewalk', math.atan2(q.s, q.c), den=9)
    slab(room, [base, hole, apron, *asphalt], lambda i: i[0] and not i[1] and not i[2] and any(i[3:]), lambda x, d: S.STREET - .14, 'road', den=5)
    # A curb only where the street really is beyond the concrete. Drawing the whole
    # rectangle would put a curb frame in the middle of an ordinary sidewalk.
    for a, b, out_ in (((walk[0], walk[3]), (walk[1], walk[3]), (0, 1)), ((walk[1], walk[3]), (walk[1], walk[2]), (1, 0)),
            ((walk[1], walk[2]), (walk[0], walk[2]), (0, -1)), ((walk[0], walk[2]), (walk[0], walk[3]), (-1, 0))):
        for s, t in cuts(0, math.dist(a, b), .6):
            u = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); m = (a[0] + u[0] * (s + t) / 2 + out_[0] * .22, a[1] + u[1] * (s + t) / 2 + out_[1] * .22)
            if not any(abs((m[0] - c[0]) * v[0] + (m[1] - c[1]) * v[1]) <= w / 2 for c, _, v, w in roads): continue
            p, r = (a[0] + u[0] * s, a[1] + u[1] * s), (a[0] + u[0] * t, a[1] + u[1] * t)
            q.box(min(p[0], r[0]) - abs(out_[0]) * .02, max(p[0], r[0]) + abs(out_[0]) * .16, min(p[1], r[1]) - abs(out_[1]) * .02, max(p[1], r[1]) + abs(out_[1]) * .16, -.14, .006, 'stair', 1, 'h-', 10)
    def mark(c, u, v, long, wide, m='fs_cream', z=-.115):
        """A painted mark, long along u, kept inside the box and out of the stair mouth."""
        if not (-X + .5 < c[0] < X - .5 and -5 < c[1] < FRONT) or (walk[0] - 1.6 < c[0] < walk[1] + 1.6 and walk[2] - 1.6 < c[1] < walk[3] + 1.6): return   # no stripe may reach the sidewalk, let alone the mouth
        p = (c[0] - u[0] * long / 2 + v[0] * wide / 2, c[1] - u[1] * long / 2 + v[1] * wide / 2)
        q.quad((*p, z), (u[0] * long, u[1] * long, 0), (-v[0] * wide, -v[1] * wide, 0), m, ((0, 0), (1, 0), (0, .2)), 6)
    for c, u, v, w in roads:
        for t in np.arange(-34, 35, 3.2):
            if abs(t) > 6.5: mark((c[0] + u[0] * t, c[1] + u[1] * t), u, v, 1.7, .14, 'step_paint')
        for other in roads:   # a crosswalk where two of these streets actually cross, and nowhere else
            if other is (c, u, v, w) or other == (c, u, v, w): continue
            oc, ou, ov, ow = other; den = u[0] * ou[1] - u[1] * ou[0]
            if abs(den) < .2: continue
            t = ((oc[0] - c[0]) * ou[1] - (oc[1] - c[1]) * ou[0]) / den
            for away in (-1, 1):
                for o in np.arange(-w / 2 + .8, w / 2 - .4, 1.05): mark((c[0] + u[0] * (t + away * (ow / 2 + 1.8)) + v[0] * o, c[1] + u[1] * (t + away * (ow / 2 + 1.8)) + v[1] * o), u, v, 2.7, .55)
    laid = [0]
    def tower(p, u, w, h, k):
        room.quad((*p, S.STREET - .15), (u[0] * w, u[1] * w, 0), (0, 0, h + .15), 'fs_tower', ((k % 4 / 4, 1), (.25, 0), (0, -(h + .15) / 48)), 3)
        room.quad((p[0], p[1], S.STREET + h), (u[0] * w, u[1] * w, 0), (-u[1] * 2.2, u[0] * 2.2, 0), 'dark', ((0, 0), (4, 0), (0, .5)), 3)
        # An office lobby or a bank at the foot of it, with its sides and top returned to the tower.
        kind = (seed + 2 * laid[0]) % 5; laid[0] += 1; inn = (u[1], -u[0]); a = (p[0] + inn[0] * .09, p[1] + inn[1] * .09)
        room.quad((*a, S.STREET - .12), (u[0] * w, u[1] * w, 0), (0, 0, 5.2), 'fs_shopfront', ((0, (kind + 1) / 5), (1, 0), (0, -1 / 5)), 18)
        room.quad((*a, S.STREET + 5.08), (u[0] * w, u[1] * w, 0), (-inn[0] * .09, -inn[1] * .09, 0), 'dark', ((0, 0), (4, 0), (0, .1)), 6)
    def face(a, b, towers):
        """One side of the box, with a hole in it wherever a road goes through."""
        A, B = a, b; ln_ = math.dist(A, B); d = ((B[0] - A[0]) / ln_, (B[1] - A[1]) / ln_); parts = [(0., ln_)]
        for (c, u, v, w), lo, hi in crossings:
            for t in (lo, hi):
                p = (c[0] + u[0] * t, c[1] + u[1] * t); s = (p[0] - A[0]) * d[0] + (p[1] - A[1]) * d[1]
                if abs((p[0] - A[0]) * d[1] - (p[1] - A[1]) * d[0]) > .3 or not -.1 < s < ln_ + .1: continue
                half = (w / 2 + 2.2) / max(.32, abs(u[0] * d[1] - u[1] * d[0]))
                parts = [q_ for x, y in parts for q_ in ((x, min(y, s - half)), (max(x, s + half), y)) if q_[1] - q_[0] > 2.6]
        a, b = tuple(q.put(*a)[:2]), tuple(q.put(*b)[:2]); u = ((b[0] - a[0]) / ln_, (b[1] - a[1]) / ln_); i = 0
        for x, y in parts:
            count = max(1, round((y - x) / 9))
            for k in range(count):
                s, w = x + (y - x) * k / count, (y - x) / count; h = towers[i % len(towers)] + (i * 7 % 5 - 2)
                tower((a[0] + u[0] * s, a[1] + u[1] * s), u, w, h, seed + i * 2 + int(abs(a[0] + a[1])) % 3); i += 1
    def vista(r, t0, way):
        """A street past the towers, 42 m of it and narrow the whole way, so the buildings never open out."""
        c, u, v, w = r; VISTAS.append((n, 42))
        at_ = lambda t, o: (c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o)
        strip = lambda a, b, half, z, m, den: q.quad((*at_(a, half if way > 0 else -half), z), (u[0] * (b - a), u[1] * (b - a), 0), (-v[0] * 2 * half if way > 0 else v[0] * 2 * half, -v[1] * 2 * half if way > 0 else v[1] * 2 * half, 0), m, ((0, 0), (abs(b - a) / 4.5, 0), (0, 2 * half / 4.5)), den)
        for far0, far1, mats in ((0, 15, ('sidewalk', 'road')), (15, 42, ('fs_far_walk', 'fs_far_road'))):
            a, b = t0 + way * far0, t0 + way * far1
            strip(a, b, w / 2 + 2.2, -.01, mats[0], 7); strip(a, b, w / 2, -.15, mats[1], 5)
            for t in np.arange(far0 + 2, far1 - 1, 3.2):
                p = at_(t0 + way * t, 0); q.quad((p[0] - u[0] * .85 + v[0] * .07, p[1] - u[1] * .85 + v[1] * .07, -.125), (u[0] * 1.7, u[1] * 1.7, 0), (-v[0] * .14, -v[1] * .14, 0), 'step_paint', ((0, 0), (1, 0), (0, .2)), 5)
        for side_ in (-1, 1):
            o = side_ * (w / 2 + 2.2)
            for j, (far0, far1, m) in enumerate(((0, 9, 'fs_tower'), (9, 17, 'fs_tower'), (17, 30, 'fs_far_tower'), (30, 42, 'fs_far_tower'))):
                a, b = t0 + way * far0, t0 + way * far1; h = (58, 74, 52, 68)[(j + seed + side_) % 4]
                p, e = at_(a, o), at_(b, o)
                if (way > 0) == (side_ > 0): p, e = e, p
                q.quad((*p, -.15), (e[0] - p[0], e[1] - p[1], 0), (0, 0, h + .15), m, (((seed + j * 2 + side_) % 4 / 4, 1), (.25, 0), (0, -(h + .15) / 48)), 3)
                if j < 2:
                    inn = (-side_ * v[0], -side_ * v[1]); p2 = (p[0] + inn[0] * .09, p[1] + inn[1] * .09)
                    q.quad((*p2, -.12), (e[0] - p[0], e[1] - p[1], 0), (0, 0, 5.2), 'fs_shopfront', ((0, ((seed + j * 2 + side_) % 5 + 1) / 5), (1, 0), (0, -1 / 5)), 14)
            for t in (6, 15, 25, 35):
                p = at_(t0 + way * t, side_ * (w / 2 + .6)); q.tube((*p, 0), 'h', .055, 4.7, 'grass', 8, 8)
                e = at_(t0 + way * t, side_ * (w / 2 - 1.0)); q.rod((*p, 4.55), (*e, 4.95), .035, 'grass', 6, 8); q.box(e[0] - .16, e[0] + .16, e[1] - .16, e[1] + .16, 4.78, 4.94, 'lamp', .5, '', 8)
        for t, o, name in ((10, w / 4, 'car_taxi'), (22, -w / 4, 'car_dark2'), (33, w / 4, 'car_white')):
            p = at_(t0 + way * t, o * way); prop(q, name, p[0], p[1], out, math.degrees(math.atan2(u[0] * way, u[1] * way)) + (0 if o > 0 else 180))
        p, e = at_(t0 + way * 42, -(w / 2 + 11)), at_(t0 + way * 42, w / 2 + 11)
        if way < 0: p, e = e, p
        q.quad((*p, -.2), (e[0] - p[0], e[1] - p[1], 0), (0, 0, 78), 'fs_haze', ((0, 1), (1, 0), (0, -1)), 2)
    face((-X, FRONT), (X, FRONT), [64, 82, 56]); face((X, FRONT), (X, -5.5), [72, 58, 86])
    face((X, -5.5), (-X, -5.5), [60, 78, 66]); face((-X, -5.5), (-X, FRONT), [84, 62, 70])
    for r, lo, hi in crossings:
        if lo < hi: vista(r, lo, -1); vista(r, hi, 1)
    slab(room, [q.area(-80, 80, -80, ln + 80), base], lambda i: i[0] and not i[1], lambda x, d: S.STREET - .32, 'fs_far_road', math.atan2(q.s, q.c), den=3)
    q.quad((-80, ln + 80, 88), (160, 0, 0), (0, -ln - 160, 0), 'sky', ((0, 1), (1, 0), (0, -1)), 2)
    for a, b in (((-80, ln + 80), (80, ln + 80)), ((80, ln + 80), (80, -80)), ((80, -80), (-80, -80)), ((-80, -80), (-80, ln + 80))):
        A, B = tuple(q.put(*a)[:2]), tuple(q.put(*b)[:2]); room.quad((*A, S.STREET - 2), (B[0] - A[0], B[1] - A[1], 0), (0, 0, 90), 'fs_haze', ((0, 1), (4, 0), (0, -1)), 2)
    for sgn in (-1, 1) if n not in ('ex_corbin', 'ex_dey', 'ex_maiden', 'ex_william_john', 'ex_william_fulton', 'ex_william_fulton_south') else ():   # green iron round an ordinary mouth. The building entrances get their own rooms below
        x = sgn * (st.x1 + .16)
        q.box(x - .11, x + .11, mouth_ - .1, ln + .1, 0, .13, 'stair', 1, 'h-', 10)
        for z, t in ((.20, .025), (.86, .02), (1.05, .05)): q.box(x - t, x + t, mouth_, ln, z, z + .05, 'grass', 1, 'd+d-', 10)
        for d in np.arange(mouth_, ln + .1, .36): q.box(x - .012, x + .012, d - .012, d + .012, .16, 1.05, 'grass', 1, 'h+h-', 6)
        for d in (mouth_, (mouth_ + ln) / 2, ln): q.box(x - .065, x + .065, d - .065, d + .065, .13, 1.20, 'grass', 1, 'h-', 10)
        q.tube((x, ln + .1, 1.2), 'h', .04, 1.2, 'grass', 10, 10)
        for k in range(6):
            t, r = k / 5, .19 * math.sin(math.pi * (.12 + .76 * k / 5)); q.tube((x, ln + .1, 2.42 + k * .07), 'h', r, .07, 'lamp' if k < 3 else 'grass', 12, 8)
        PLAN.spot(f'away {out} @', out, *q.put(sgn * 8.5, ln + 2)[:2])
    def street_lamp(x, d):
        """A lamp the bake can see, or the ground round the stairs comes out black."""
        STREET_LAMPS.append((n, x, d)); q.tube((x, d, 0), 'h', .17, .16, 'dark', 12, 10); q.tube((x, d, .10), 'h', .095, .62, 'grass', 12, 10); q.tube((x, d, 0), 'h', .055, 4.58, 'grass', 10, 10)
        pts = [(x, d, 4.34), (x, d + .42, 4.68), (x, d + 1.02, 4.86), (x, d + 1.72, 4.92)]
        for a, b in zip(pts, pts[1:]): q.rod(a, b, .038, 'grass', 8, 10)
        q.box(x - .19, x + .19, d + 1.56, d + 2.52, 4.80, 4.97, 'dark', .5, '', 12); q.box(x - .155, x + .155, d + 1.65, d + 2.43, 4.71, 4.815, 'lamp', 1, 'h+', 10)
        if d >= ln: block(q, x - .10, x + .10, d - .10, d + .10, out)
    for sgn in (-1, 1):
        if n in ('ex_corbin', 'ex_dey', 'ex_maiden', 'ex_william_john', 'ex_william_fulton', 'ex_william_fulton_south'): PLAN.spot(f'away {out} @', out, *q.put(sgn * 8.5, ln + 2)[:2])
    distinct = n in ('ex_corbin', 'ex_dey', 'ex_maiden', 'ex_william_john', 'ex_william_fulton', 'ex_william_fulton_south')
    distinct or street_lamp(st.x1 + 1.05, ln - .55)
    for x in (-8.5, 8.5): street_lamp(x, ln + 2.6)   # well to the sides, never a post in front of the doors or the stair
    cars = 0
    for c, u, v, w in roads:
        for t, o, name in ((-12, -w / 4, 'car_taxi'), (-18, w / 4, 'car_dark2'), (13, w / 4, 'car_white'), (19, -w / 4, 'car_dark2')):
            x, d = c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o
            if -X < x < X and -3 < d < FRONT and not (walk[0] - 2.4 < x < walk[1] + 2.4 and walk[2] - 2.4 < d < walk[3] + 2.4) and cars < 4:
                prop(q, name, x, d, out, math.degrees(math.atan2(u[0], u[1])) + (0 if o > 0 else 180)); cars += 1
    # The same kit at different corners, and not every entrance gets all of it. Every mouth having a hydrant, rack, boxes and light in the same places was a big part of the streets looking copied.
    k = sum(n.encode())
    street_kit = [('bin', 9.5 if k % 2 else -9.8, ln + 1.2, 0), ('traffic_light', (11.5 if k % 3 else -11.5), ln + 5.0, 180)]
    if k % 2: street_kit.append(('hydrant', -9.5 if k % 4 else 10.2, ln + 2.6, 0))
    if k % 3: street_kit += [('bike_rack', 11.0 if k % 2 else -11.0, ln + 1.1, 90), ('bike', 11.0 if k % 2 else -11.0, ln + 1.1, 90)]
    if k % 4 in (1, 2): street_kit.append(('newspaper_box', -11.0 if k % 2 else 10.6, ln + 1.0, 0))
    if k % 5 == 2: street_kit.append(('coffee_cart', -8.8, ln + 3.1, 90))
    for name, x, d, turn in street_kit: prop(q, name, x, d, out, turn)
    PLAN.floor(out, q.area(-11, 11, ln, ln + 4.2), lambda x, d: S.STREET)
def fulton_center_street(out):
    """Broadway and Fulton St outside the glass front, in December evening light. The building
    itself belongs to the street floor piece, so the same front is seen from the doors either way."""
    room = ROOMS[PIECE_OF[out]]; z = S.STREET; p = Place(room, 0, 0, z, 0.)
    # sidewalks, then Fulton St north and Broadway west, with the crossing people really use
    for x0, x1, d0, d1, m, zz, den in ((-168, -98, 14, 42, 'dark', -.18, 5), (-156, -100, 18, 26.5, 'sidewalk', 0, 9),
            (-156, -149, -38, 18, 'sidewalk', 0, 9), (-168, -98, 26.5, 35, 'road', -.14, 5), (-165, -156, -38, 26.5, 'road', -.14, 5),
            (-100, -98, -38, 18, 'sidewalk', -.02, 7)):
        p.quad((x0, d0, zz), (x1 - x0, 0, 0), (0, d1 - d0, 0), m, ((x0 / 4.5, d0 / 4.5), ((x1 - x0) / 4.5, 0), (0, (d1 - d0) / 4.5)), den)
    for x in np.arange(-162., -102, 3.2): p.quad((float(x), 30.7, -.115), (1.7, 0, 0), (0, .14, 0), 'step_paint', ((0, 0), (1, 0), (0, .2)), 5)
    for d in np.arange(-34., 32, 3.2): p.quad((-160.6, float(d), -.115), (.14, 0, 0), (0, 1.7, 0), 'step_paint', ((0, 0), (1, 0), (0, .2)), 5)
    for x in np.arange(-154., -148.5, 1.05): p.quad((float(x), 27.2, -.11), (.55, 0, 0), (0, 2.7, 0), 'fs_cream', ((0, 0), (1, 0), (0, .2)), 5)
    for d in np.arange(19., 25.5, 1.05): p.quad((-155., float(d), -.11), (2.7, 0, 0), (0, .55, 0), 'fs_cream', ((0, 0), (1, 0), (0, .2)), 5)
    def towers(a, b, heights):
        a, b = V(*a), V(*b); ln = float(np.linalg.norm(b - a)); u = (b - a) / ln; i = 0; s = 0.
        while s < ln - 2:
            w = min(ln - s, 10 + (i * 5) % 7); h = heights[i % len(heights)]; q = a + u * s
            room.quad((q[0], q[1], z - .15), (u[0] * w, u[1] * w, 0), (0, 0, h + .15), 'fs_tower', ((i % 4 / 4, 1), (.25, 0), (0, -(h + .15) / 48)), 3)
            inn = V(u[1], -u[0]); q = q + inn * .09
            room.quad((q[0], q[1], z - .12), (u[0] * w, u[1] * w, 0), (0, 0, 5.2), 'fs_shopfront', ((0, (i % 5 + 1) / 5), (1, 0), (0, -1 / 5)), 16)
            s += w; i += 1
    towers((-168., 35.), (-98., 35.), [64, 82, 56, 74]); towers((-165., -38.), (-165., 35.), [72, 58, 86, 62])
    towers((-98., 35.), (-98., -38.), [60, 78, 66]); towers((-98., -38.), (-150., -38.), [70, 62])
    p.quad((-190, 70, 88), (130, 0, 0), (0, -150, 0), 'sky', ((0, 1), (1, 0), (0, -1)), 2)
    for a, b in (((-190, 70), (-60, 70)), ((-60, 70), (-60, -80)), ((-60, -80), (-190, -80)), ((-190, -80), (-190, 70))):
        room.quad((*a, z - 2), (b[0] - a[0], b[1] - a[1], 0), (0, 0, 90), 'fs_haze', ((0, 1), (4, 0), (0, -1)), 2)
    for x in np.arange(-148., -113, 2.5):   # bollards along the front, clear of the doors
        if -139 < x < -123: continue
        q = Place(room, float(x), 20.2, z, 0.); q.tube((0, 0, 0), 'h', .11, .92, 'brushed', 12, 12); q.tube((0, 0, .86), 'h', .12, .08, 'fs_charcoal', 12, 8)
        PLAN.block(out, [(x - .12, 20.08), (x + .12, 20.08), (x + .12, 20.32), (x - .12, 20.32)], 0.)
    for x, d in ((-150., 24.), (-132., 25.), (-112., 24.), (-154., -8.), (-154., 8.)):
        q = Place(room, x, d, z, 0.); q.tube((0, 0, 0), 'h', .055, 4.7, 'grass', 10, 10)
        q.rod((0, 0, 4.5), (0, 1.4, 4.92), .035, 'grass', 7, 8); q.box(-.18, .18, 1.25, 2.1, 4.78, 4.96, 'dark', .5, '', 10); q.box(-.14, .14, 1.34, 2.0, 4.70, 4.80, 'lamp', 1, 'h+', 8)
        STREET_LAMPS.append(('ex_fulton_center', x, d))
    # the black route totem at the corner and a globe beside the doors
    q = Place(room, -140.5, 22.5, z, 0.); q.tube((0, 0, 0), 'h', .05, 3.6, 'dark', 10, 10)
    for s in (-1, 1): q.quad((s * .34, s * .035, .55), (-s * .68, 0, 0), (0, 0, 2.9), 'fs_totem', ((0, 1), (1, 0), (0, -1)), 24)
    PLAN.block(out, q.area(-.12, .12, -.12, .12), 0.)
    for name, x, d, turn in (('car_taxi', -118., 32., 90), ('car_dark2', -146., 29., 270), ('car_white', -162., -12., 0), ('hydrant', -151., 22., 0), ('bin', -120., 21., 0), ('traffic_light', -151.5, 25.5, 180)):
        prop(Place(room, x, d, z, 0.), name, 0, 0, out, turn)
    PLAN.floor(out, [(-155.5, 18.), (-106., 18.), (-106., 26.), (-155.5, 26.)], lambda x, d: S.STREET)
    PLAN.floor(out, [(-155.5, -30.), (-149.5, -30.), (-149.5, 18.), (-155.5, 18.)], lambda x, d: S.STREET)
    for x, d in ((-150., 23.5), (-112., 23.5), (-152.5, -16.)): PLAN.spot(f'away {out} @', out, x, d)
for n, (label, busy) in EXIT.items():
    st, out = STAIR[n], STAIR[n].upper; fulton_center_street(out) if n == 'ex_fulton_center' else street(n, st, out)
    PLAN.after.append((f'goal {n} {busy} spot @ {label.replace(" ", "_")} {out}', n, *map(float, st.p.put(0, st.ln - 1.4)[:2])))

# ---- fare lines and closed ends. The street side is on the right of the line as the map gives it, and the
# builder hands the kit a shape covering only that side, because the kit's own test asks which room is
# over there and here the lobby has floor both ways. It then checks every exit landing in the zone, so a
# line given backwards stops the build instead of making people tap to leave.
def side_of(point, a, b):
    u = (b[0] - a[0], b[1] - a[1]); return ((point[0] - a[0]) * u[1] - (point[1] - a[1]) * u[0]) / max(math.dist(a, b), 1e-6)   # positive is the right
def seg_far(q, a, b):
    u = (b[0] - a[0], b[1] - a[1]); t = min(1, max(0, ((q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1]) / max(u[0] ** 2 + u[1] ** 2, 1e-6)))
    return math.dist(q, (a[0] + u[0] * t, a[1] + u[1] * t))
for n, (zone, line, banks, tall) in getattr(S, 'FARE', {}).items():
    line = [tuple(p[:2]) for p in line]
    for ex, st in STAIR.items():
        if ex not in EXIT or st.lower != zone: continue
        # A hall can hold a line at each end, and the foot at the far end is of course on the paid side of
        # this one. Only the exit a line actually serves, the nearest one, says whether it is backwards.
        foot = tuple(st.f); mine = min(seg_far(foot, a, b) for a, b in zip(line, line[1:]))
        if any(min(seg_far(foot, a, b) for a, b in zip(o[1], o[1][1:])) < mine for k, o in getattr(S, 'FARE', {}).items() if o[0] == zone and k != n): continue
        a, b = min(zip(line, line[1:]), key=lambda s: seg_far(foot, *s))
        if side_of(foot, a, b) < .3: raise SystemExit(f'fare line {n} has the foot of {ex} on its paid side. Reverse the line points, so the street is on your right')
    for a, b in zip(line, line[1:]):
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); r = (u[1], -u[0])
        shape = [(a[0] - u[0], a[1] - u[1]), (b[0] + u[0], b[1] + u[1]), (b[0] + u[0] + r[0] * 30, b[1] + u[1] + r[1] * 30), (a[0] - u[0] + r[0] * 30, a[1] - u[1] + r[1] * 30)]
        zones = tuple(dict.fromkeys([zone] + [o for o in HALLS if PLAN.sheet[o] == PLAN.sheet[zone] and
            min(seg_dist(a, b, c, e) for c, e in pairs(RING[o])) < .6 or PLAN.sheet[o] == PLAN.sheet[zone] and (inside(a, RING[o]) or inside(b, RING[o]))]))
        fare_line(room_of(zone), HIGH[zone], zones, [a, b], [(tuple(g[:2]), tuple(h[:2])) for g, h in banks], [tuple(t[:2]) for t in tall], shape)
for n, a, b, words in getattr(S, 'CLOSED', ()):
    a, b = tuple(a[:2]), tuple(b[:2]); bars(room_of(n), a, b, HIGH[n], (n,)); m = mid(a, b)
    ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); r = (u[1], -u[0])
    out = r if inside((m[0] - r[0] * 1.2, m[1] - r[1] * 1.2), RING[n]) else (-r[0], -r[1])   # the reader walks this way at the bars
    sign(Place(room_of(n), *m, HIGH[n](*m), math.atan2(-out[0], out[1])), 0, -.3, long_board(2.2, words), None, CLEAR[n], min(2.05, CLEAR[n] - .62), None, 2.2)

# The Dey passage is a corridor, not a lobe of the mezzanine. A wall along its north edge, blocked in
# both zones, is what makes the turnstiles the only way through; without it you could step north into
# the mezzanine and cross the fare line where no gate stands.
for a, b in (((-143., -38.), (-127.6, -38.)),):
    upright(room_of('dey'), b, a, HIGH['dey'](*a), HIGH['dey'](*a) + CLEAR['dey'], 'fs_dey_wall', 28)
    upright(room_of('mezz_west'), a, b, HIGH['mezz_west'](*a), HIGH['mezz_west'](*a) + CLEAR['mezz_west'], 'fs_mezz_wall', 28)
    for zone in ('dey', 'mezz_west'): PLAN.block(zone, [(-143., -38.14), (-127.6, -38.14), (-127.6, -37.86), (-143., -37.86)], 0.)

# ---- what stands in the halls. Wall things go only on wall the builder really drew, in whole stretches
# of it, clear of stair mouths, doorways and fare lines. Nobody scanned these spots, so the kinds and the
# spacing are the usual ones, and the plan says whether there is floor in front of a spot.
WIDE = {'machine': (.95, .28), 'map_case': (1.25, .07), 'notice_case': (1.65, .07), 'cabinet': (.9, 0), 'ad_0': (1.15, 0), 'ad_1': (1.15, 0), 'ad_2': (1.15, 0), 'ad_wide_0': (2.8, 0), 'ad_wide_1': (2.8, 0), 'emergency': (.45, 0), 'plain_door': (1.1, .03), 'glass_case': (1.03, .07), 'red_recess': (.42, 0), 'newspaper_rack': (1.25, .26)}
KINDS = ('ad_wide_0', 'map_case', 'machine', 'ad_0', 'notice_case', 'ad_1', 'plain_door', 'ad_wide_1', 'cabinet', 'machine', 'ad_2', 'glass_case', 'map_case', 'ad_0', 'emergency', 'notice_case', 'red_recess')
QUIET = ('ad_0', 'notice_case', 'plain_door', 'ad_1', 'emergency', 'map_case', 'cabinet')
on_floor = lambda n, q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[n]]
mouths = lambda n: [tuple(v) for st in {**STAIR, **LINK}.values() for v in ((st.f,) if st.lower == n else (st.t,) if st.upper == n else ())]
# ---- what makes this station itself. Scenery stands where the crowd does not need the floor: shops
# and art sit on walls, the kiosk, booth and elevators sit in the gaps the stairs leave, and anything
# with a plan block was placed with the routes round it in mind, then proved by the trip test.
def annulus(room, c, r1, r2, h, m, down=False, a0=0., a1=2 * math.pi, n=40, den=18):
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        q = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t), h) for r, t in ((r1, a), (r2, a), (r2, b), (r1, b))]
        room.face(*(q[::-1] if down else q), m, [(r1 * a / 3, 0), (r1 * a / 3, (r2 - r1) / 3), (r1 * b / 3, (r2 - r1) / 3), (r1 * b / 3, 0)], den)
def drum(room, c, r, h0, h1, m, inside=False, a0=0., a1=2 * math.pi, n=40, den=20, rep=None, v0=1., v1=0.):
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        A = (c[0] + r * math.cos(a), c[1] + r * math.sin(a)); B = (c[0] + r * math.cos(b), c[1] + r * math.sin(b))
        if inside: A, B, a, b = B, A, b, a
        u = rep if rep is not None else (r * a / 3, r * (b - a) / 3)
        room.quad((*A, h0), (B[0] - A[0], B[1] - A[1], 0), (0, 0, h1 - h0), m, ((u[0], v0), (u[1] if rep is None else u[1] - u[0], 0), (0, v1 - v0)), den)
def glass_wall(room, a, b, h0, h1):
    for q, r in ((a, b), (b, a)): room.quad((*q, h0), (r[0] - q[0], r[1] - q[1], 0), (0, 0, h1 - h0), 'glass', ((0, 1), (1, 0), (0, -1)), 6)
def shut_line(zones, a, b):
    # A thin pane or wall in a floor no route crosses, blocked the way the kit blocks a railing.
    # Anything a shortest or crowd route does cross gets drawn open instead, below.
    q, ln = toward(BLANK, a, b); [PLAN.block(z, q.area(-.05, .05, 0, ln), 0.) for z in zones]
def shopfront(p, w, kind, top=3.05, zones=()):
    """A lit shop in a stainless frame, on a wall at local d 0 with the room at positive d. The interior
    is drawn, the glass, mullions and fascia are geometry. Zones are the floors it stands in, for
    callers that do not block it themselves the way shops() does. The block covers the frontage
    itself, not a metre of floor behind it, because some of these stand free in a concourse."""
    X = w / 2; uv = ((kind % 2 / 2, (kind // 2 + 1) / 2), (.5, 0), (0, -.5))
    p.box(-X - .14, X + .14, -.02, .10, 0, top + .12, 'fs_charcoal', .8, 'd-', 14)
    p.quad((X, .11, .10), (-w, 0, 0), (0, 0, top - .62), 'fs_glow_shop', uv, 36)
    for x in (-X - .07, X + .07): p.box(x - .07, x + .07, 0, .486, 0, top + .12, 'brushed', .6, 'h+h-', 14)
    p.box(-X - .14, X + .14, 0, .48, top - .52, top + .12, 'fs_charcoal', .8, 'h+h-', 14)
    p.quad((X + .10, .49, top - .50), (-w - .20, 0, 0), (0, 0, .58), 'fs_glow_shop_sign', ((0, (kind + 1) / 4), (1, 0), (0, -.25)), 30)
    p.quad((-X, .42, .10), (w, 0, 0), (0, 0, top - .62), 'glass', ((0, 1), (1, 0), (0, -1)), 6)
    for x in np.arange(-X, X + .01, w / 4): p.box(float(x) - .035, float(x) + .035, .36, .474, .06, top - .50, 'brushed', .5, 'h+h-', 10)
    p.box(-X, X, .36, .47, 0, .10, 'brushed', .6, 'h-', 10); p.box(-X + .3, X - .3, .12, .20, top - .68, top - .60, 'lamp', 1, 'h+h-', 8)
    [PLAN.block(z, p.area(-X - .15, X + .15, -.2, .6), 0.) for z in zones]
def elevator_at(room, zone, x, d, angle):
    p = Place(room, x, d, HIGH[zone](x, d), angle); prop(p, 'elevator', 0, 0, zone, foot=(3.1, 2.5)); prop(p, 'folding_gate', .15, -1.78, zone, foot=(1.7, .3))

# The Fulton Center as levels a player crosses, in December evening light. No daylight comes
# through the cone at five past seven, so its diamond net is dark glass and steel, washed by the
# hall's own round lights, the digital bands and the shops. The well is open from the lower
# concourse to the skylight. Street level is a real floor with doors, the two balconies are
# walkable plates at their own heights, and a spiral stair wraps the glass elevator between them.
def center_hall_detail():
    c = ATRIUM; hall, street_r, bal_r, gal_r = (room_of(n) for n in ('center_hall', 'center_street', 'center_balcony', 'center_gallery'))
    low_r = room_of('mezz_west'); lz, z, sz, bz, gz = 5., 10.8, 16., 20.6, 24.8; top = 28.4
    def rail_arc(room, rad, zz, a0, a1):
        if a1 - a0 < .05: return
        n = max(2, round((a1 - a0) / .16))
        for inn in (False, True): drum(room, c, rad, zz + .10, zz + 1.02, 'glass', inside=inn, a0=a0, a1=a1, n=n, den=5)
        annulus(room, c, rad - .07, rad + .07, zz + 1.08, 'brushed', a0=a0, a1=a1, n=n, den=12)
        annulus(room, c, rad - .10, rad + .10, zz + .08, 'brushed', a0=a0, a1=a1, n=n, den=10)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; Place(room, c[0] + rad * math.cos(a), c[1] + rad * math.sin(a), zz, 0.).tube((0, 0, .05), 'h', .026, 1.05, 'brushed', 7, 10)
    def rail_circle(room, rad, zz, gaps=()):
        drum(room, c, rad - .03, zz - .30, zz + .02, 'brushed', inside=True, n=48, den=14)   # the slab edge
        arcs, at = [], 0.
        for a, b in sorted(gaps):
            if a > at: arcs.append((at, a))
            at = max(at, b)
        if at < 2 * math.pi: arcs.append((at, 2 * math.pi))
        for a, b in arcs: rail_arc(room, rad + .08, zz, a, b)
    def rail_line(room, a, b, zz, zones=()):   # zones only where the rail stands in a floor, not on its edge
        shut_line(zones, a, b)
        glass_wall(room, a, b, zz + .10, zz + 1.02); room.rod((*a, zz + 1.08), (*b, zz + 1.08), .035, 'brushed', 8, 12)
        room.rod((*a, zz + .08), (*b, zz + .08), .045, 'brushed', 8, 10)
        for i in range(max(2, round(math.dist(a, b) / 1.4)) + 1):
            q = (a[0] + (b[0] - a[0]) * i / max(2, round(math.dist(a, b) / 1.4)), a[1] + (b[1] - a[1]) * i / max(2, round(math.dist(a, b) / 1.4)))
            Place(room, *q, zz, 0.).tube((0, 0, .05), 'h', .026, 1.05, 'brushed', 7, 10)
    def round_lights(room, outline, zz, holes_rad=0., step=3.4, skip=(), rad=.27):
        xs, ds = [q[0] for q in outline], [q[1] for q in outline]; made = 0
        for x in np.arange(min(xs) + 1.7, max(xs) - 1, step):
            for d in np.arange(min(ds) + 1.7, max(ds) - 1, step):
                q = (float(x + (1.7 if round(d / step) % 2 else 0)), float(d))
                if not inside(q, outline) or in_shaft(*q) or math.dist(q, c) < holes_rad + .8 or any(x0 - .5 < q[0] < x1 + .5 and d0 - .5 < q[1] < d1 + .5 for x0, x1, d0, d1 in skip): continue
                p = Place(room, *q, zz, 0.); p.tube((0, 0, -.07), 'h', rad + .05, .07, 'fs_charcoal', 14, 10); disc(p, 0, 0, -.085, rad, 'lamp', 14, 8); made += 1
        return made
    def inlays(room, zz, rads=(7.25, 8.8, 11.2)):
        for rad in rads:
            annulus(room, c, rad, rad + .10, zz + .012, 'brushed', n=56, den=10)
            annulus(room, c, rad + .22, rad + .30, zz + .010, 'fs_charcoal', n=56, den=8)
    def column(room, zone, x, d, z0, z1, rad=.30, lean=(0., 0.)):
        if lean == (0., 0.):
            p = Place(room, x, d, z0, 0.); p.tube((0, 0, 0), 'h', rad, z1 - z0, 'fs_column_steel', 20, 22)
            for h, rr, tt in ((0, rad + .08, .08), (.08, rad + .04, .14), (z1 - z0 - .24, rad + .06, .24)): p.tube((0, 0, h), 'h', rr, tt, 'fs_charcoal', 20, 12)
        else: room.rod((x, d, z0), (x + lean[0], d + lean[1], z1), rad, 'fs_column_steel', 16, 16)
        zone and PLAN.block(zone, [(x - rad - .03, d - rad - .03), (x + rad + .03, d - rad - .03), (x + rad + .03, d + rad + .03), (x - rad - .03, d + rad + .03)], 0.)
    BANK = [(-124.2, -110.8, -26.4, -12.8)]; ES = [(-146.2, -141.8, -3.5, 9.), (-120.2, -115.8, -3.5, 9.)]
    # ---- ceilings and soffits. Each plate has a pale underside and round lights right under it.
    slab(street_r, [RING['center_balcony'], circle(c, 9.8, 44)], lambda i: i[0] and not i[1], lambda x, d: bz - .30, 'fs_ceiling_new', 0., True, 22)
    slab(bal_r, [RING['center_gallery'], circle(c, 11.2, 44)], lambda i: i[0] and not i[1], lambda x, d: gz - .30, 'fs_ceiling_new', 0., True, 22)
    slab(gal_r, [RING['center_street'], circle(c, 12.5, 48)], lambda i: i[0] and not i[1], lambda x, d: top, 'fs_ceiling_new', 0., True, 20)
    slab(low_r, [RING['mezz_west'], [(-143., -45.), (-86., -45.), (-86., -3.4), (-143., -3.4)], circle(c, 10.6, 44), CENTER_BANK],
        lambda i: i[0] and i[1] and not i[2] and not i[3], lambda x, d: lz + 2.86, 'fs_concourse_ceiling', 0., True, 22)
    drum(low_r, c, 10.62, lz + 2.86, z, 'fs_column_steel', inside=True, n=48, den=16)
    annulus(low_r, c, 7., 10.65, z - .06, 'fs_concourse_ceiling', down=True, n=48, den=18)   # the concourse plate over the double height lower floor
    for i in range(20):
        a = i * math.pi / 10; disc(Place(low_r, c[0] + 8.8 * math.cos(a), c[1] + 8.8 * math.sin(a), z - .10, 0.), 0, 0, 0, .27, 'lamp', 14, 8)
    for i in range(24):
        a, b = i * math.pi / 12, i * math.pi / 12 + .13
        low_r.quad((c[0] + 10.58 * math.cos(b), c[1] + 10.58 * math.sin(b), lz + 3.05), (10.58 * (math.cos(a) - math.cos(b)), 10.58 * (math.sin(a) - math.sin(b)), 0), (0, 0, .16), 'lamp', ((0, 0), (1, 0), (0, 1)), 6)
    slab(hall, [RING['center_hall'], *LID_HOLES['center_hall']], lambda i: i[0] and not any(i[1:]), lambda x, d: sz - .08, 'fs_concourse_ceiling', 0., True, 22)   # a soffit under street level, not a plate in its floor
    round_lights(low_r, [(-142., -44.), (-97., -44.), (-97., -4.), (-142., -4.)], lz + 2.86, 7., 3.2, BANK, rad=.12)
    round_lights(hall, RING['center_hall'], sz - .08, 7., 3.2, BANK + ES, rad=.12)
    round_lights(street_r, RING['center_balcony'], bz - .30, 9.8, 3.2, ES)
    round_lights(bal_r, RING['center_gallery'], gz - .30, 11.2, 3.4)
    round_lights(gal_r, RING['center_street'], top, 12.5, 3.6)
    # long light strips in the concourses, the way the walks show them
    for a, b, d in CONCOURSE_STRIPS['hall']: lamp_strip(hall, a, b, d, sz - .12)
    for a, b, d in CONCOURSE_STRIPS['low']: lamp_strip(low_r, a, b, d, lz + 2.74)
    # pendants over the open banks and the well edge, since a ceiling hole cannot carry a light
    for room, x, d, zz in [(hall, -115., dd, sz - .5) for dd in (-23., -19., -15.)] + [(hall, -121.5, dd, sz - .5) for dd in (-23., -17.)] + [(street_r, xx, dd, bz - .8) for xx in (-144., -118.) for dd in (6., 1., -2.)] + [(street_r, c[0] + 9.5 * math.cos(a), c[1] + 9.5 * math.sin(a), bz - .7) for a in np.arange(0, 6.28, .785)]:
        p = Place(room, x, d, zz, 0.); p.tube((0, 0, .1), 'h', .014, .8, 'steel', 6, 8); p.tube((0, 0, 0), 'h', .34, .10, 'fs_charcoal', 14, 10); disc(p, 0, 0, -.02, .29, 'lamp', 14, 8)
    # No painted rings on the slate. I could not find them in any walk, and they read as
    # road markings once the floor went dark.
    # glass rails round the well. Gaps are where the spiral landings meet each floor.
    rail_circle(hall, 7., z)
    rail_circle(street_r, 7., sz, gaps=((6.0, 6.283), (0., .30)))
    shut_line(('center_spiral',), (-124.60, -14.03), (-124.20, -12.98))   # its last segment clips the spiral bridge, and no route crosses it. Name that segment alone: the spiral sheet also carries the balcony bridge
    rail_circle(bal_r, 9.8, bz, gaps=((2.82, 3.46),))
    rail_circle(gal_r, 11.2, gz, gaps=((0., .42), (5.95, 6.283)))
    # glass round the escalator holes and the wide stair bank, with the walking ends left open
    for x in (-144., -118.):
        for s in (-1, 1): rail_line(street_r, (x + s * 1.82, -2.5), (x + s * 1.82, 5.5), sz, ('center_street',))
        rail_line(street_r, (x - 1.82, 5.5), (x + 1.82, 5.5), sz, ('center_street',))   # the hole ends well south of the cap, so the north part of this pen stands in street floor nobody routes through
    rail_line(hall, (-123.8, -14.), (-123.8, -24.), z); rail_line(hall, (-111.2, -14.), (-111.2, -20.), z)
    # ---- the glass front, north and west, full height
    def front(a, b, door=None):
        a, b = V(*a), V(*b); ln = float(np.linalg.norm(b - a)); u = (b - a) / ln
        spans = [(0., ln)] if not door else [(0., door[0]), (door[1], ln)]
        for s, tt in spans:
            glass_wall(street_r, tuple(a + u * s), tuple(a + u * tt), sz + .08, top)
        if door: glass_wall(street_r, tuple(a + u * door[0]), tuple(a + u * door[1]), sz + 3.35, top)
        for s in np.arange(0., ln + .1, 2.0):
            q = a + u * min(float(s), ln); p = Place(street_r, *q, sz, math.atan2(-u[0], u[1]))
            p.box(-.07, .07, -.09, .09, 0, top - sz, 'fs_charcoal', .7, 'h+h-', 12)
        for zz in (sz, sz + 3.35, bz, gz, top - .18):
            p = Place(street_r, *a, zz, math.atan2(-u[0], u[1])); p.box(-.10, .10, 0, ln, 0, .18, 'fs_charcoal', .8, 'h+h-', 12)
    front((-149., 18.), (-109., 18.), (12., 24.)); front((-149., -28.), (-149., 18.))
    # Doors: four open pairs in a dark frame, with the name over them. There are no leaves
    # standing in the openings, because crowd routes clipped the swung leaves at two pairs.
    p = Place(street_r, -131., 18., sz, 0.)
    p.box(-6.2, 6.2, -.16, .16, 3.20, 3.42, 'fs_charcoal', .8, 'h+h-', 12)
    for x in (-6., -3., 0., 3., 6.): p.box(x - .09, x + .09, -.14, .14, 0, 3.3, 'fs_charcoal', .7, 'h+h-', 12)
    for x0, x1 in ((-137.4, -136.2), (-134.0, -133.2), (-131.0, -130.2), (-128.0, -127.2), (-125.8, -124.6)):
        PLAN.block('ex_fulton_center', [(x0, 17.6), (x1, 17.6), (x1, 18.4), (x0, 18.4)], 0.)
    for s in (-1, 1):
        street_r.quad((-131 + s * 5.5, 18 + s * .20, sz + 3.65), (-s * 11., 0, 0), (0, 0, .85), 'fs_center_name', ((0, 1), (1, 0), (0, -1)), 30)
    # route circles on the balcony fascia, facing the doors, and the digital bands round the well
    p = Place(street_r, 0, 0, 0, 0.); p.box(-148., -110., 5.82, 6.05, bz - .92, bz - .02, 'fs_charcoal', .9, 'h+h-', 14)
    street_r.quad((-125., 6.07, bz - .80), (-12., 0, 0), (0, 0, .66), 'fs_circles', ((0, 1), (1, 0), (0, -1)), 36)
    for room, rad, zz in ((hall, 6.94, sz), (street_r, 9.74, bz), (bal_r, 11.14, gz)):
        # The ribbon goes once round each rim. The generic drum repeated its sheet every
        # three metres, which turned the screens into a dark band with tiny text.
        for i in range(64):
            a, b = i * 2 * math.pi / 64, (i + 1) * 2 * math.pi / 64
            A = (c[0] + rad * math.cos(b), c[1] + rad * math.sin(b)); B = (c[0] + rad * math.cos(a), c[1] + rad * math.sin(a))
            room.quad((*A, zz - 2.04), (B[0] - A[0], B[1] - A[1], 0), (0, 0, 1.74), 'fs_ads',   # over a metre of screen, the brightest thing in the hall
                ((i / 64, 1), (1 / 64, 0), (0, -1)), 30)
        annulus(room, c, rad - .08, rad + .04, zz - 2.06, 'fs_charcoal', down=True, n=48, den=10)
    rail_line(bal_r, (-148., 6.), (-110., 6.), bz); rail_line(gal_r, (-147., 5.), (-111., 5.), gz)
    # ---- shops and columns, level by level. Lit shops stand behind the rails, never in a route.
    def shops(room, zz, east, south, west=None, tall=3.3):
        zone = {id(street_r): 'center_street', id(bal_r): 'center_balcony', id(gal_r): 'center_gallery'}[id(room)]
        for d, kind in east:
            shopfront(Place(room, east_x, d, zz, math.pi / 2), 7.2, kind, tall); PLAN.block(zone, [(east_x - .6, d - 3.7), (east_x + 1.2, d - 3.7), (east_x + 1.2, d + 3.7), (east_x - .6, d + 3.7)], 0.)
        for x, kind in south:
            shopfront(Place(room, x, south_d, zz, 0.), 7.2, kind, tall); PLAN.block(zone, [(x - 3.7, south_d - 1.2), (x + 3.7, south_d - 1.2), (x + 3.7, south_d + .6), (x - 3.7, south_d + .6)], 0.)
        for d, kind in west or ():
            shopfront(Place(room, west_x, d, zz, -math.pi / 2), 6.5, kind, tall); PLAN.block(zone, [(west_x - 1.2, d - 3.4), (west_x + .6, d - 3.4), (west_x + .6, d + 3.4), (west_x - 1.2, d + 3.4)], 0.)
    east_x, south_d, west_x = -109.6, -33.2, -148.4
    shops(street_r, sz, ((9., 0), (1., 2), (-8., 1), (-17., 3)), ((-140., 1), (-131., 3), (-122., 0), (-115., 2)))
    east_x, south_d, west_x = -110.6, -27.4, -147.4
    shops(bal_r, bz, ((-1., 2), (-10., 0), (-19., 3)), ((-140., 0), (-131., 1), (-122., 2), (-115., 3)), ((-5., 1), (-16., 2)), 3.1)
    east_x, south_d, west_x = -111.6, -26.4, -146.4
    shops(gal_r, gz, ((-2., 1), (-11., 3), (-19., 0)), ((-139., 2), (-130., 0), (-121., 3)), ((-7., 3), (-17., 1)), 2.9)
    shopfront(Place(hall, -110.6, 11., z, math.pi / 2), 7., 0, 3.2, ('center_hall',)); shopfront(Place(hall, -110.6, -6., z, math.pi / 2), 6., 2, 3.2, ('center_hall',))
    shopfront(Place(low_r, -102.75, -33., lz, 0.), 4.5, 1, 2.5, ('mezz_west',))   # shortened at the west end, where left-hand crowd routes to Dey St crossed its glass
    # big round columns. They keep clear of gate faces, boards, stair mouths and the well.
    for x, d in ((-148., 10.), (-148., -24.), (-144., -21.), (-112., 12.), (-112., -8.)): column(hall, 'center_hall', x, d, z, sz, .34)
    for x, d in ((-146., 12.), (-112., 13.), (-146., -24.), (-112., -24.), (-131., -30.)): column(street_r, 'center_street', x, d, sz, bz - .3, .34)
    column(street_r, 'center_street', -143., -11., sz, bz - .3, .28, (1.2, 0.)); column(street_r, 'center_street', -119., -11., sz, bz - .3, .28, (-1.2, 0.))
    for x, d in ((-144., -24.), (-114., -24.), (-144., 2.), (-114., 2.)): column(bal_r, 'center_balcony', x, d, bz, gz - .3, .28)
    for x, d in ((-143., -23.), (-115., -23.)): column(gal_r, 'center_gallery', x, d, gz, top, .26)
    for x, d in ((-140., -34.), (-128., -36.), (-108., -36.), (-104., -12.)): column(low_r, 'mezz_west', x, d, lz, lz + 2.86, .36)
    # ---- the glass elevator in the middle, gated because elevators do not run here
    for x, d in ((-132.25, -12.25), (-129.75, -12.25), (-132.25, -9.75), (-129.75, -9.75)):
        Place(street_r, x, d, lz, 0.).tube((0, 0, 0), 'h', .07, top - lz - .4, 'brushed', 10, 14)
    for a, b in (((-132.25, -12.25), (-129.75, -12.25)), ((-132.25, -9.75), (-129.75, -9.75)), ((-132.25, -12.25), (-132.25, -9.75)), ((-129.75, -12.25), (-129.75, -9.75))):
        glass_wall(street_r, a, b, lz + .1, top - .5)
    for zz in (lz, z, sz, bz, gz, top - .5):
        p = Place(street_r, -131., -11., zz, 0.); p.box(-1.4, 1.4, -1.4, 1.4, -.08, .10, 'fs_charcoal', .7, '', 12)
    p = Place(street_r, -131., -11., sz + .12, 0.)   # the cab, stopped at street level
    p.box(-1.05, 1.05, -1.05, 1.05, 0, .12, 'fs_charcoal', .7, 'h-', 10); p.box(-1.05, 1.05, -1.05, 1.05, 2.45, 2.62, 'brushed', .7, 'h+', 10)
    for s in (-1, 1): p.box(s * 1.02 - .05, s * 1.02 + .05, -.75, .75, .1, 2.45, 'brushed', .7, 'h+h-', 12)
    p.box(-.72, .72, -1.08, -1.0, .1, 2.45, 'brushed', .7, 'h+h-', 14); p.box(-.03, .03, -1.12, -1.06, .1, 2.45, 'dark', .5, 'h+h-', 8)
    prop(Place(street_r, -131., -13.1, sz, 0.), 'folding_gate', 0, 0, 'center_street', foot=(1.7, .3))
    for zone, zz in (('mezz_west', lz), ('center_hall', z), ('center_street', sz)):
        PLAN.block(zone, [(-132.4, -12.4), (-129.6, -12.4), (-129.6, -9.6), (-132.4, -9.6)], 0.)
    sign(Place(street_r, -131., -14.2, sz, 0.), 0, 0, long_board(2.4, '@', 'Elevator'), long_board(2.4, '@', 'Elevator'), bz - .35, 2.35, None, 2.4)
    # ---- spiral stairs. Two flights and a landing to a level, about 32 degrees at the walking
    # line, with landing bridges to each floor. The zone owns its bridges, so each join is a
    # straight overlap strip rather than a curved guess.
    def spiral(zone, z0, z1, first, bridges):
        PLAN.zone(zone); PIECE_OF[zone] = 'fs_center_hall'
        a0 = 0. if first else math.pi; total = math.pi
        def prof(a):
            q = min(1., max(0., (a - a0) / total))
            if q < .433: return z0 + (z1 - z0) / 2 * q / .433
            if q < .567: return (z0 + z1) / 2
            return (z0 + z1) / 2 + (z1 - z0) / 2 * (q - .567) / .433
        def angle(x, d):
            a = math.atan2(d - c[1], x - c[0])
            return a if first else a + 2 * math.pi if a < 0 else a
        arc = lambda rad, a: (c[0] + rad * math.cos(a), c[1] + rad * math.sin(a))
        ring = [arc(3.65, a0 + total * i / 36) for i in range(37)] + [arc(1.75, a0 + total * i / 36) for i in range(36, -1, -1)]
        for x0, x1, d0, d1, h, other, outer in bridges:
            PLAN.floor(zone, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], lambda x, d, h=h: h)
            # one metre of overlap at the outer end: the outer half hops out, the inner half hops in
            s = outer
            a, b = ((s, s + .55), (s - .55, s)) if x0 < c[0] and s < c[0] else ((s - .55, s), (s, s + .55))
            # a is in the floor beyond the seam, b is on the bridge side of it
            for rect, frm, to in ((a, zone, other), (b, other, zone)):
                PLAN.floor(other, [(rect[0], d0 + .2), (rect[1], d0 + .2), (rect[1], d1 - .2), (rect[0], d1 - .2)], lambda x, d, h=h: h)
                PLAN.floor(zone, [(rect[0], d0 + .2), (rect[1], d0 + .2), (rect[1], d1 - .2), (rect[0], d1 - .2)], lambda x, d, h=h: h)
                PLAN.hop(frm, to, [(rect[0], d0 + .2), (rect[1], d0 + .2), (rect[1], d1 - .2), (rect[0], d1 - .2)])
                PLAN.twin(frm, to, [(min(a[0], b[0]) - 1, d0), (max(a[1], b[1]) + 1, d0), (max(a[1], b[1]) + 1, d1), (min(a[0], b[0]) - 1, d1)])
            NEXT.append((zone, other))
            p = Place(street_r, 0, 0, h, 0.); p.quad((x0, d0, .01), (x1 - x0, 0, 0), (0, d1 - d0, 0), 'wet_fs_slate', ((x0 / 4.5, d0 / 4.5), ((x1 - x0) / 4.5, 0), (0, (d1 - d0) / 4.5)), 20)
            p.quad((x0, d1, -.28), (x1 - x0, 0, 0), (0, d0 - d1, 0), 'fs_ceiling_new', ((0, 0), ((x1 - x0) / 3, 0), (0, (d1 - d0) / 3)), 14)
            for d in (d0 + .04, d1 - .04): p.box(x0, x1, d - .05, d + .05, -.30, .02, 'brushed', .8, 'h+h-', 12)
        PLAN.floor(zone, ring, lambda x, d: prof(angle(x, d)), 0, True)
        # steps, landing, white stringers and stainless rails
        n = max(1, round((z1 - z0) / .17)); edges = []
        for i in range(n + 1):
            q = i / n; edges.append(a0 + total * (.433 * q * 2 if q <= .5 else .567 + .433 * (q * 2 - 1)))
        for i in range(n):
            a, b = edges[i], edges[i + 1] if i != n // 2 - 1 else a0 + total * .433
            if i == n // 2: a = a0 + total * .567
            h = z0 + (z1 - z0) * (i + 1) / n
            annulus(street_r, c, 1.75, 3.65, h, 'tread', a0=a, a1=b, n=2, den=20)
            q = [(*arc(1.75, a), h - (z1 - z0) / n), (*arc(3.65, a), h - (z1 - z0) / n), (*arc(3.65, a), h), (*arc(1.75, a), h)]
            street_r.face(*q, 'frame_mesh', [(0, 0), (2, 0), (2, .2), (0, .2)], 14)
        annulus(street_r, c, 1.75, 3.65, (z0 + z1) / 2 + .004, 'tread', a0=a0 + total * .433, a1=a0 + total * .567, n=6, den=20)
        for i in range(36):
            a, b = a0 + total * i / 36, a0 + total * (i + 1) / 36
            for rad, inn in ((3.68, False), (1.72, True)):
                q = [(*arc(rad, a), prof(a) - .42), (*arc(rad, b), prof(b) - .42), (*arc(rad, b), prof(b) + .10), (*arc(rad, a), prof(a) + .10)]
                street_r.face(*(q[::-1] if inn else q), 'fs_cream', [(a * 2, 0), (b * 2, 0), (b * 2, .5), (a * 2, .5)], 16)
            q = [(*arc(1.75, a), prof(a) - .42), (*arc(3.65, a), prof(a) - .42), (*arc(3.65, b), prof(b) - .42), (*arc(1.75, b), prof(b) - .42)]
            street_r.face(*q[::-1], 'fs_cream', [(0, 0), (1, 0), (1, 1), (0, 1)], 12)
            for rad in (3.55, 1.85):
                street_r.rod((*arc(rad, a), prof(a) + 1.02), (*arc(rad, b), prof(b) + 1.02), .028, 'brushed', 7, 10)
                street_r.rod((*arc(rad, a), prof(a) + .58), (*arc(rad, b), prof(b) + .58), .014, 'brushed', 6, 8)
            if i % 3 == 0:
                for rad in (3.55, 1.85): Place(street_r, *arc(rad, a), prof(a), 0.).tube((0, 0, 0), 'h', .022, 1.05, 'brushed', 7, 10)
    spiral('center_spiral', sz, bz, True, [(-129.5, -122.6, -13.4, -11., sz, 'center_street', -123.6),
        (-143.2, -132.5, -11., -8.6, bz, 'center_balcony', -142.0)])
    spiral('center_spiral_top', bz, gz, False, [(-143.2, -132.5, -13.4, -11., bz, 'center_balcony', -142.0),
        (-129.5, -117.6, -11., -8.6, gz, 'center_gallery', -118.8)])
    # ---- the mirror cone and dark skylight. The grid is geometry over the diamond texture, so
    # it reads with no daylight in it, and a ring of lights washes it from underneath.
    for i in range(56):
        a, b = i * 2 * math.pi / 56, (i + 1) * 2 * math.pi / 56
        q = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t), h) for r, t, h in ((12.5, a, top), (8.0, a, top + 3.4), (8.0, b, top + 3.4), (12.5, b, top))]
        gal_r.face(*q, 'fs_shiny_mirror', [(a * 1.27, 1), (a * 1.27, 0), (b * 1.27, 0), (b * 1.27, 1)], 26)
        for r, h in ((12.5, top), (11.1, top + 1.06), (9.7, top + 2.12), (8.0, top + 3.4)):
            gal_r.rod((c[0] + r * math.cos(a), c[1] + r * math.sin(a), h - .04), (c[0] + r * math.cos(b), c[1] + r * math.sin(b), h - .04), .035, 'brushed', 6, 8)
    annulus(gal_r, c, 0., 8.05, top + 3.45, 'fs_skylight', down=True, n=48, den=14)
    for i in range(24):
        a = i * math.pi / 12
        gal_r.rod((c[0], c[1], top + 3.38), (c[0] + 8.0 * math.cos(a), c[1] + 8.0 * math.sin(a), top + 3.38), .045, 'fs_charcoal', 6, 8)
        q = (c[0] + 11.8 * math.cos(a), c[1] + 11.8 * math.sin(a))
        if i % 2 == 0: Place(gal_r, *q, top - .22, a).box(-.42, .42, -.09, .09, 0, .12, 'lamp', 1, 'h-', 8)
    for rad in (2.7, 5.4, 8.0):
        for i in range(40):
            a, b = i * math.pi / 20, (i + 1) * math.pi / 20
            gal_r.rod((c[0] + rad * math.cos(a), c[1] + rad * math.sin(a), top + 3.38), (c[0] + rad * math.cos(b), c[1] + rad * math.sin(b), top + 3.38), .04, 'fs_charcoal', 6, 8)
    # ---- what stands on the floors: directory, kiosk, booth, machines and bins, off the routes
    p = Place(street_r, -136., 12., sz, 0.); p.box(-1.15, 1.15, -.10, .10, 0, 2.35, 'fs_charcoal', .7, 'h-', 12)
    for s in (-1, 1): p.quad((s * 1.08, s * .12, .18), (-s * 2.16, 0, 0), (0, 0, 2.0), 'fs_directory', ((0, 1), (1, 0), (0, -1)), 30)
    PLAN.block('center_street', p.area(-1.2, 1.2, -.16, .16), 0.)
    prop(Place(street_r, -113., 12.5, sz, math.pi / 2), 'newsstand', 0, 0, 'center_street', foot=(2.9, 1.8))
    prop(Place(hall, -148., 7., z, -math.pi / 2), 'booth', 0, 0, 'center_hall', foot=(2.6, 1.7))
    prop(Place(low_r, -104., -38., lz, 0.), 'newsstand', 0, 0, 'mezz_west', foot=(2.9, 1.8))
    for room, zone, zz, pts in ((hall, 'center_hall', z, ((-139., 13.), (-137.8, 13.), (-124., 14.), (-122.8, 14.))),
            (street_r, 'center_street', sz, ((-113., -28.), (-114.2, -28.))), (low_r, 'mezz_west', lz, ((-138., -42.), (-136.8, -42.)))):
        for x, d in pts:
            q = Place(room, x, d, zz, 0.); prop(q, 'machine', 0, 0, zone); PLAN.block(zone, q.area(-.5, .5, -.35, .35), .03)
    for room, zone, zz, pts in ((hall, 'center_hall', z, ((-146., 0.), (-113., 6.), (-140., -30.))),
            (street_r, 'center_street', sz, ((-146., 8.), (-112., -14.), (-124., 15.))),
            (low_r, 'mezz_west', lz, ((-136., -30.), (-108., -28.))), (bal_r, 'center_balcony', bz, ((-144., -8.), (-114., -18.)))):
        for x, d in pts: prop(Place(room, x, d, zz, 0.), 'bin', 0, 0, zone, foot=(.6, .6))
    # benches on the balconies, where nobody needs the floor to change trains
    for room, zone, zz, pts in ((bal_r, 'center_balcony', bz, ((-131., -24.), (-143., -14.), (-114., -14.))),
            (gal_r, 'center_gallery', gz, ((-131., -23.), (-116., -16.)))):
        for x, d in pts: prop(Place(room, x, d, zz, 0.), 'bench', 0, 0, zone, foot=(.65, 2.4))
    NEXT.extend([('center_hall', 'center_street'), ('center_street', 'center_balcony'), ('center_balcony', 'center_gallery'), ('mezz_west', 'center_street')])
center_hall_detail()

def william_detail():
    """William St as the walks find it: a tiled well with the ships high over the bank, then a low
    bent mezzanine of brick piers, blue columns and pipes, with fare control off to the side.
    The generic hall furniture stays out of here, because ads and bins on a grid are what made
    the first version read as a warehouse even where its outline was close."""
    def hang_here(n, x, d, angle, front, back=None, w=3.2):
        sign(Place(room_of(n), x, d, HIGH[n](x, d), angle), 0, 0, front, back, CLEAR[n] - .05,
            min(2.02, CLEAR[n] - .58), None, w)
    def pipes(room, pts, clear, high, lamps=True):
        """Beams across, a pipe bundle and a cable tray along, and tubes that do not quite keep
        time with each other. The light in the old rooms is warm because the lamps are, and it is
        uneven because nobody spaced them for a render."""
        first = len(room.q); seen = 0.
        for a, b in zip(pts, pts[1:]):
          for a, b in [(tuple(a[k] + (b[k] - a[k]) * s / math.dist(a, b) for k in (0, 1)), tuple(a[k] + (b[k] - a[k]) * t / math.dist(a, b) for k in (0, 1)))
                       for s, t in runs(lambda v, a=a, b=b: not in_shaft(*(a[k] + (b[k] - a[k]) * v / math.dist(a, b) for k in (0, 1)), grow=2.3), 0., math.dist(a, b))]:
            q, ln = toward(room, a, b, high)
            for s in np.arange(1.2, ln, 4.57):
                if any(in_shaft(*q.put(x, float(s))[:2]) for x in (-3.8, -1.9, 0., 1.9, 3.8)): continue
                q.box(-3.8, 3.8, float(s) - .09, float(s) + .09, clear - .38, clear - .32, 'fs_cream', 1.2, 'h+d+d-', 12)
                q.box(-3.8, 3.8, float(s) - .014, float(s) + .014, clear - .32, clear + .02, 'fs_cream', 1.2, 'h+h-d+d-', 12)
            for o, r, m in ((-2.05, .062, 'fs_red'), (-1.86, .038, 'steel'), (-1.72, .027, 'fs_cream'), (1.55, .045, 'steel'), (1.70, .028, 'fs_cream')):
                q.tube((o, 0, clear - .24 - r), 'd', r, ln, m, 7, 8)
            q.box(1.92, 2.24, 0, ln, clear - .34, clear - .29, 'fs_charcoal', 1.2, 'h+', 8)
            for o in (1.92, 2.225): q.box(o, o + .015, 0, ln, clear - .34, clear - .20, 'steel', 1.2, 'h+h-', 8)
            for s in np.arange(2., ln - .5, 3.6):
                q.tube((-1.86, float(s), clear - .34), 'h', .009, .34, 'steel', 4, 8)
                q.tube((2.08, float(s), clear - .34), 'h', .009, .34, 'steel', 4, 8)
                q.tube((1.62, float(s) + 1.7, clear - .58), 'h', .012, .26, 'steel', 5, 8)
                q.box(1.56, 1.68, float(s) + 1.64, float(s) + 1.76, clear - .62, clear - .58, 'dark', .4, '', 8)
            if lamps:
                s = 1.6 - seen % 3.2
                while s < ln - .4:
                    if int((seen + s) / 3.2) % 9 != 4 and not any(in_shaft(*q.put(0, float(s) + k)[:2]) for k in (-1.3, 0., 1.3)):   # a dead pair here and there, so pools stay pools
                        lamp(q, 0, float(s), clear - .30, clear, False, 2.4)
                    x_ = -1.9 if int(seen + s) % 4 else 1.9
                    if int((seen + s) / 3.2) % 2 and not any(in_shaft(*q.put(x_, float(s) + 1.6 + k)[:2]) for k in (-1.05, 0., 1.05)): lamp(q, x_, float(s) + 1.6, clear - .30, clear, False, 1.9)
                    s += 3.2
            seen += ln
        OVERHEAD.append((room, first, len(room.q)))
    # ---- the well. A pale tiled lining runs from the mezzanine floor below to the well ceiling,
    # so the bank rises through one room rather than through a slot in a slab.
    room, z = room_of('william_well'), HIGH['william_well'](90, 0); low = HIGH['mezz_east'](80, 0)
    for d, a, b in ((5.27, 72., 97.), (-5.27, 97., 72.)):
        upright(room, (a, d), (b, d), low, z + CLEAR['william_well'], 'fs_william_well_wall', 30,
            lambda x, d: z)
    p = Place(room, 0, 0, 0, 0.)
    # the steel brow where the strip ceiling stops and the well opens
    p.box(75.7, 76.3, -5.3, 5.3, low + 2.48, low + 2.92, 'fs_cream', 1.2, 'd+d-', 14)
    p.box(75.7, 76.3, -5.3, 5.3, low + 2.40, low + 2.48, 'iron', 1.2, 'd+d-', 12)
    for x in (80., 85., 90., 95.):   # beams over the well, high enough to leave the ships their wall
        p.box(x - .09, x + .09, -5.3, 5.3, z + CLEAR['william_well'] - .42, z + CLEAR['william_well'] - .35, 'fs_cream', 1.2, 'h+d+d-', 12)
    for x in np.arange(78., 97., 3.2):
        for d in (-2.6, 0., 2.6): lamp(Place(room, float(x), d, z, 0.), 0, 0, CLEAR['william_well'] - .55, CLEAR['william_well'], True, 2.4)
    # Six original ship lunettes, three a side. The shape is geometry, not a rectangle with tile
    # painted in its corners, and a bronze rim stands off the wall round the arch.
    def lunette(cx, d, east, kind):
        wide, tall, base = 3.5, 2.62, z + .82; straight = tall - wide / 2
        for i in range(18):
            u0, u1 = i / 18, (i + 1) / 18; x0, x1 = (u0 - .5) * wide, (u1 - .5) * wide
            top = lambda x: straight + math.sqrt(max(0., (wide / 2) ** 2 - x ** 2))
            h0, h1 = top(x0), top(x1); a = cx + east * x0; b = cx + east * x1
            room.face((a, d, base), (b, d, base), (b, d, base + h1), (a, d, base + h0), 'fs_mural',
                [(kind / 2 + u0 / 2, 1), (kind / 2 + u1 / 2, 1), (kind / 2 + u1 / 2, 1 - h1 / tall), (kind / 2 + u0 / 2, 1 - h0 / tall)], 34)
        inn = -.07 if d > 0 else .07; pts = []
        for i in range(19):
            a = math.pi * i / 18; pts.append((cx + wide / 2 * math.cos(a), d + inn, base + straight + wide / 2 * math.sin(a)))
        for a, b in zip(pts, pts[1:]): room.rod(a, b, .055, 'fs_bronze', 7, 10)
        for s in (-1, 1): room.rod((cx + s * wide / 2, d + inn, base), (cx + s * wide / 2, d + inn, base + straight + .05), .055, 'fs_bronze', 7, 10)
        q = Place(room, cx, d + inn, base - .09, 0.); q.box(-wide / 2 - .12, wide / 2 + .12, -.09, .09, 0, .10, 'fs_bronze', .7, 'h-', 12)
    for i, cx in enumerate((80.2, 84.8, 89.4)):
        lunette(cx, 5.22, 1, i % 2); lunette(cx, -5.22, -1, (i + 1) % 2)
    # the blue column between the escalators at the top, and its pair on the landing
    draw_column(Place(room, 89.4, 0, z, 0.), CLEAR['william_well'], 'william_well', 'steel', .18, 'fs_blue', 1)
    for d in (-4.6, 4.6): draw_column(Place(room, 95.5, d, z, 0.), CLEAR['william_well'], 'william_well', 'steel', .17, 'fs_blue')
    # ---- the passage east: low, bent, a glass elevator box in the north alcove, then brick begins
    room = room_of('william_passage')
    pipes(room, [(95., 0.), (103., -.2), (110., .4), (113.5, 1.)], CLEAR['william_passage'], HIGH['william_passage'])
    z = HIGH['william_passage'](101, 3)
    q = Place(room, 100.7, 3.55, z, 0.)   # glass and steel, gated, because elevators do not run here
    q.box(-1.45, 1.45, .45, .62, 0, 2.5, 'fs_charcoal', .8, 'd+', 12)
    glass_wall(room, (99.3, 2.95), (102.1, 2.95), z + .08, z + 2.42)
    for x in (-1.45, -.48, .48, 1.45): q.box(x - .055, x + .055, -.68, .55, 0, 2.55, 'brushed', .6, 'h+h-', 10)
    q.box(-1.5, 1.5, -.68, .62, 2.48, 2.60, 'brushed', .8, 'h+h-', 10)
    q.box(-.75, .75, .05, .42, .1, 2.25, 'dark', .7, 'd+', 10)
    for x in np.arange(99.9, 101.6, .18):   # its yellow gate, flat across the doors
        Place(room, float(x), 2.82, z, 0.).tube((0, 0, .05), 'h', .014, 1.9, 'step_paint', 5, 8)
    for h in (.1, 1.0, 1.9): room.rod((99.8, 2.82, z + h), (101.6, 2.82, z + h), .016, 'step_paint', 5, 8)
    PLAN.block('william_passage', [(99.1, 2.5), (102.3, 2.5), (102.3, 4.3), (99.1, 4.3)], 0.)
    # ---- the 2 3 mezzanine and its fare rooms
    room, z = room_of('william_mezz'), HIGH['william_mezz'](115, 0)
    centre = [(114.5, 32.), (115., 16.), (116., 4.), (117.5, -10.), (119., -24.), (121., -40.),
        (122.5, -56.), (125., -72.), (126.5, -90.)]
    pipes(room, centre, CLEAR['william_mezz'], HIGH['william_mezz'])
    for n, pts in (('william_fulton_lobby', [(119., 14.5), (131., 14.5)]),
            ('william_john_lobby', [(129., -73.), (142., -73.)])):
        pipes(room_of(n), pts, CLEAR[n], HIGH[n])
    # blue columns close together, on the line between the walking strip and the wells
    for i, (x, d) in enumerate(((112.8, 29.), (113., 20.), (113.4, 12.), (118., -14.), (119., -22.),
            (120., -30.), (120.8, -38.), (122., -48.), (123., -58.), (124.3, -68.), (125.5, -78.), (126.5, -88.))):
        draw_column(Place(room, x, d, z, .12), CLEAR['william_mezz'], 'william_mezz', 'steel', .17, 'fs_blue', i % 2)
    def pier(x, d, room=room, zone='william_mezz', clear=2.55, wide=1.05, deep=.52):
        q = Place(room, x, d, HIGH[zone](x, d), .12)
        q.box(-deep / 2, deep / 2, -wide / 2, wide / 2, 0, clear, 'fs_william_brick', 1.8, 'h+h-', 16)
        q.box(-deep / 2 - .05, deep / 2 + .05, -wide / 2 - .05, wide / 2 + .05, 0, .18, 'fs_charcoal', .8, 'h-', 10)
        q.box(-deep / 2 - .04, deep / 2 + .04, -wide / 2 - .04, wide / 2 + .04, clear - .30, clear - .20, 'fs_william_brick', 1.8, 'h+h-', 12)
        PLAN.block(zone, q.area(-deep / 2, deep / 2, -wide / 2, wide / 2), 0.)
    for x, d in ((111.3, 29.), (111.2, 20.), (111.1, 10.), (111.6, 2.), (113.4, -8.), (115.2, -18.),
            (116.4, -30.), (118.1, -44.), (119.1, -56.), (119.5, -68.), (121., -82.), (123., -92.)):
        pier(x, d)
    for x, d in ((117.2, 29.), (117.8, 22.), (120.6, -12.), (121.6, -24.), (123., -36.),
            (125.8, -48.), (126.6, -60.), (130.2, -84.), (129.2, -91.)):
        pier(x, d)
    pier(112., -2.2, wide=.85); pier(112.6, -11.2, wide=.85)   # the gate bay's own piers, on the walking side
    def brick_run(a, b, lo, hi, room=room):
        """Brick over a bay, from a to b in plan. The face looks at the corridor either way."""
        for q, r in ((a, b), (b, a)): upright(room, q, r, z + lo, z + hi, 'fs_william_brick', 16, lambda x, d: z)
    def arch(a, b, spring=1.95, room=room):
        """A shallow brick arch over a bay, with stone at the crown."""
        a, b = np.array(a, 'f8'), np.array(b, 'f8'); n = 9
        for i in range(n):
            q, r = (a + (b - a) * t / n for t in (i, i + 1)); m = (i + .5) / n
            lo = spring + .38 * math.sin(math.pi * m)
            for s, t in ((tuple(q), tuple(r)), (tuple(r), tuple(q))):
                upright(room, s, t, z + lo, z + 2.55, 'fs_william_brick', 14, lambda x, d: z)
        m = (a + b) / 2; q = Place(room, m[0], m[1], z, math.atan2(a[0] - b[0], b[1] - a[1]))
        q.box(-.10, .10, -.16, .16, spring + .30, 2.55, 'fs_cream', .6, 'h+h-', 10)
    arch((111.0, 2.6), (110.9, 9.4))          # ticket machines in a brick bay, west side
    brick_run((111.0, 2.6), (110.9, 9.4), 0, 1.95)
    arch((112.1, -2.6), (112.7, -10.8), 1.88)  # and the gate's alcove, right beside the southbound route
    arch((110.9, 10.6), (111.1, 19.4), 2.05)
    arch((115.0, -18.6), (116.2, -29.4), 2.05)
    arch((118.4, -44.6), (118.9, -55.4), 2.05); brick_run((118.2, -44.6), (118.7, -55.4), 0, .9)
    arch((119.8, -68.6), (120.7, -81.4), 2.05)
    brick_run((111.0, 20.6), (111.2, 28.4), 0, .9); brick_run((121.4, -24.6), (122.8, -35.4), 0, .9)
    for d in (4.2, 6.0, 7.8):
        q = Place(room, 111.45, d, z, math.pi / 2); prop(q, 'machine', 0, 0, 'william_mezz')
        PLAN.block('william_mezz', [(111.0, d - .5), (111.85, d - .5), (111.85, d + .5), (111.0, d + .5)], 0.)
    # wall maps where the walks pass them, in steel cases on the west wall, and one by fare control
    def wall_map(a, b, room=room, zz=None):
        zz = z if zz is None else zz; a, b = np.array(a, 'f8'), np.array(b, 'f8'); u = b - a
        for s, t in ((tuple(a - u * .03), tuple(b + u * .03)),):
            upright(room, s, t, zz + .72, zz + 2.02, 'brushed', 12, lambda x, d: zz)
        nrm = np.array((u[1], -u[0])) / np.linalg.norm(u) * .035
        room.quad((*(a + nrm), zz + .80), (*u, 0), (0, 0, 1.14), 'fs_william_map', ((0, 1), (1, 0), (0, -1)), 34)
    wall_map((111.15, 12.2), (111.05, 14.7)); wall_map((111.05, 15.1), (111.1, 17.6))
    wall_map((116.7, -34.0), (116.0, -31.5))
    # the black iron gate, tall in its brick alcove beside the route. You walk right past it and
    # it blocks nothing but the alcove behind it.
    brick_run((110.6, -2.8), (110.9, -10.8), 0, 2.55)
    a, b = np.array((112.2, -2.9)), np.array((112.8, -10.5)); u = (b - a) / np.linalg.norm(b - a)
    for i in range(47):
        q = a + (b - a) * i / 46; Place(room, q[0], q[1], z, 0.).tube((0, 0, .05), 'h', .017, 2.18, 'iron', 6, 8)
        if i % 3 == 0: Place(room, q[0], q[1], z, 0.).tube((0, 0, 2.23), 'h', .008, .16, 'iron', 5, 8)
    for h in (.12, 1.05, 2.12): room.rod((*a, z + h), (*b, z + h), .030, 'iron', 6, 10)
    for t in (0., .5, 1.):
        q = a + (b - a) * t; s = Place(room, q[0], q[1], z, .12)
        s.box(-.06, .06, -.06, .06, 0, 2.42, 'iron', .6, 'h-', 10); s.tube((0, 0, 2.42), 'h', .035, .10, 'iron', 8, 8)
    for c in (.25, .75):   # scroll work in each leaf
        m = a + (b - a) * c
        for r in (.34, .19):
            pts = [(m[0] + u[0] * r * math.cos(t), m[1] + u[1] * r * math.cos(t), z + 1.72 + r * math.sin(t)) for t in np.arange(0, 2 * math.pi + .1, math.pi / 12)]
            for q, r_ in zip(pts, pts[1:]): room.rod(q, r_, .016, 'iron', 5, 8)
        for s in (-1, 1):
            pts = [(m[0] + u[0] * (s * .55 + .22 * math.cos(t)), m[1] + u[1] * (s * .55 + .22 * math.cos(t)), z + .58 + .22 * math.sin(t)) for t in np.arange(0, 2 * math.pi + .1, math.pi / 10)]
            for q, r_ in zip(pts, pts[1:]): room.rod(q, r_, .014, 'iron', 5, 8)
    PLAN.block('william_mezz', [(110.2, -2.4), (112.4, -2.4), (112.9, -11.2), (110.5, -11.2)], 0.)
    # a gated elevator box against the east wall, where the gap between wells leaves the room,
    # and benches against walls rather than in the walking strip
    q = Place(room, 126.1, -54., z, -math.pi / 2); prop(q, 'elevator', 0, 0, 'william_mezz', foot=(2.6, 1.6))
    prop(Place(room, 124.9, -54., z, -math.pi / 2), 'folding_gate', 0, 0, 'william_mezz', foot=(1.7, .3))
    for x, d, a in ((117.0, -40., math.pi / 2), (120.6, -76., math.pi / 2)):
        prop(Place(room, x, d, z, a), 'bench', 0, 0, 'william_mezz', foot=(.65, 2.4))
    # fare control gets its machines and maps too, so the side rooms explain themselves
    for n, x, d in (('william_fulton_lobby', 120.5, 18.8), ('william_john_lobby', 131.5, -68.)):
        for o in (0., 1.05): prop(Place(room_of(n), x + o, d, z, 0.), 'machine', 0, 0, n)
    # the mezzanine's own boards, word for word where the walks read them
    hang_here('william_mezz', 114.5, 16., math.pi,
        long_board(3.6, '^', 'Exit', 'John Street', '(23)'),
        long_board(3.6, 'Exit', 'William Street &\nFulton Street', '>'), 3.6)
    hang_here('william_mezz', 116.5, -2., math.pi,
        long_board(3.2, '@', 'Elevator to', '(23)', '^'),
        long_board(3.6, '^', 'Exit', 'William Street &\nFulton Street'), 3.6)
    hang_here('william_mezz', 122., -46., math.pi,
        long_board(3.2, '@', 'Elevator to', '(23)', '^'), long_board(3.2, '@', 'Elevator to', '(23)', '^'), 3.2)
    for n, xs, d in (('william_fulton_lobby', (122., 127., 131.), 16.), ('william_john_lobby', (132., 137., 142.), -73.)):
        for x in xs:
            for o in (-3.5, 3.5): lamp(Place(room_of(n), x, d + o, z, 0.), 0, 0, CLEAR[n] - .28, CLEAR[n], True, 2.2)
    q, ln, _, _ = FRAME['william']   # long tubes over the island, so the ceiling reads as beams and plant
    for s in np.arange(6., ln - 3, 7.5):
        if not near_stair('william', *q.put(0, float(s))[:2], .2): lamp(q, 0, float(s), CLEAR['william'] - .32, CLEAR['william'], False, 2.6)
    # the direction split halfway down each island stair, facing the person coming down it.
    # Uptown is the east track, which is your left when you walk south down these flights.
    for i in range(4):
        st = STAIR[f'william{i}']; q = st.p.put(0, st.ln * .50)
        p = Place(room_of('william'), q[0], q[1], st.h0 + st.up * .50, math.atan2(-st.u[0], st.u[1]) + math.pi)
        sign(p, 0, 0, long_board(2.7, '<', 'Uptown &\nThe Bronx', '(23)', '|', 'Downtown &\nBrooklyn', '>'),
            long_board(2.7, '^', 'Exit', 'William St'), st.h1 + 2.4 - (st.h0 + st.up * .50), 1.95, None, 2.7)

def downtown_detail():
    """The downtown 4 5 escalator, the lower concourse it serves, the glass doors into the
    western mezzanine, and the fare area where the escalator lands. One escalator runs up
    here, with a fixed stair beside it for the way back down."""
    at = lambda s, o: S.at(*S.BROADWAY, s, o)
    def tsign(p, x, d, h, row, w, back=None, hh=.48, up=None):
        # A flat or hanging board from the downtown sign sheet. The front faces people
        # walking toward local +d, the way the kit's own signs do.
        for r, P, U in ((row, (x - w / 2, d, h), (w, 0, 0)), (back, (x + w / 2, d + .06, h), (-w, 0, 0))):
            if r is None: continue
            p.quad(P, U, (0, 0, hh), 'fs_downtown_signs', ((0, (r + 1) / 16), (1, 0), (0, -1 / 16)), 42)
        p.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 14)
        if up and up > h + hh:
            for q in (-w / 2 + .3, w / 2 - .3): p.tube((x + q, d + .03, h + hh), 'h', .011, up - h - hh, 'steel', 5, 10)
    def glass_run(room, zones, a, b, z, openings, h=2.62):
        """Dark glass floor to ceiling in heavy stainless frames, with real openings.
        A light frame and one clear pane read as a railing in the pairs, so the posts,
        transom, kick plates and door leaves all carry their real weight, and two panes
        give the glass its dark reflection. Leaves stand flat against the fixed glass,
        which leaves every opening its full width and never queues the crowd."""
        p, ln = toward(room, a, b, lambda x, d: z)
        spans = [(0., ln)]
        for s, t in openings: spans = cut_spans(spans, s, t)
        def pane(x, s, t, lo, hi):
            for o in (-.045, -.015, .015, .045): glass_wall(room, tuple(p.put(x + o, s)[:2]), tuple(p.put(x + o, t)[:2]), z + lo, z + hi)
        for s, t in spans:
            pane(0, s, t, .16, h)
            p.box(-.09, .09, s, t, 0, .16, 'fs_column_steel', .7, 'h-', 12)
            for zz, tt in ((.92, .07), (2.24, .10)): p.box(-.075, .075, s, t, zz, zz + tt, 'fs_column_steel', .6, 'h+h-', 12)
            for q in np.arange(s, t + .01, max(.9, (t - s) / max(1, round((t - s) / 1.45)))):
                p.box(-.085, .085, float(q) - .085, float(q) + .085, 0, h + .06, 'fs_column_steel', .6, 'h+h-', 12)
            for zone in zones: PLAN.block(zone, p.area(-.09, .09, s, t), 0.)
        p.box(-.13, .13, 0, ln, h, h + .24, 'fs_charcoal', .8, 'h+h-', 12)
        p.box(-.09, .09, 0, ln, h + .24, h + .30, 'fs_column_steel', .7, 'h+h-', 10)
        for s, t in openings:
            pane(0, s, t, 2.34, h)   # glass over the doors too, so the wall runs to its header
            p.box(-.085, .085, s, t, 2.24, 2.34, 'fs_column_steel', .6, 'h+h-', 12)
            for q in np.arange(s, t + .01, 1.45): p.box(-.06, .06, float(q) - .06, float(q) + .06, 2.24, h + .06, 'fs_column_steel', .6, 'h+h-', 10)
            for e, sg in ((s, 1), (t, -1)):
                p.box(-.10, .10, e - .10, e + .10, 0, h + .06, 'fs_column_steel', .6, 'h+h-', 12)
                # two leaves a side, flat back against the fixed glass on the concourse
                # side, each with stiles, a kick plate, a mid rail and its pull handle
                for k in range(2):
                    c = e - sg * (.58 + k * 1.08); lo, hi = sorted((c - .52, c + .52)); x = .20 + k * .07
                    pane(x, lo, hi, .18, 2.20)
                    for q in (lo + .05, hi - .05): p.box(x - .045, x + .045, q - .05, q + .05, 0, 2.26, 'fs_column_steel', .6, 'h+h-', 12)
                    p.box(x - .045, x + .045, lo, hi, 0, .18, 'fs_column_steel', .7, 'h-', 12)
                    p.box(x - .045, x + .045, lo, hi, .90, .99, 'fs_column_steel', .6, 'h+h-', 12)
                    p.box(x - .045, x + .045, lo, hi, 2.16, 2.26, 'fs_column_steel', .6, 'h+h-', 12)
                    r = tuple(p.put(x + .10, c + sg * .38)[:2]); room.rod((*r, z + .72), (*r, z + 1.62), .021, 'fs_column_steel', 7, 10)
                    for zone in zones: PLAN.block(zone, p.area(x - .045, x + .045, lo, hi), 0.)   # flat against the fixed glass is still .20 m off it, which is a cell row of its own; no route crosses these leaves
                    p.box(x - .02, x + .10, c + sg * .38 - .025, c + sg * .38 + .025, 2.02, 2.20, 'fs_charcoal', .5, 'h+h-', 8)
        return p, ln
    def screens(p, x, d, h, w=3.4):
        p.box(x - w / 2 - .06, x + w / 2 + .06, d - .05, d + .03, h - .06, h + w / 2 + .06, 'fs_charcoal', .7, 'd+', 12)
        p.quad((x - w / 2, d - .06, h), (w, 0, 0), (0, 0, w / 2), 'fs_screens', ((0, 1), (1, 0), (0, -1)), 36)
    def shutter(room, zone, x, d, z, angle, w=6.4):
        p = Place(room, x, d, z, angle)
        p.box(-w / 2 - .14, w / 2 + .14, -.04, .16, 2.42, 2.72, 'fs_charcoal', .8, 'h+h-', 12)
        for q in (-w / 2 - .08, w / 2 + .08): p.box(q - .08, q + .08, -.04, .20, 0, 2.72, 'brushed', .6, 'h+h-', 10)
        p.quad((w / 2, .10, .04), (-w, 0, 0), (0, 0, 2.38), 'fs_shutter', ((0, 1), (w / 2.4, 0), (0, -1)), 24)
        p.box(-w / 2, w / 2, .08, .18, 0, .14, 'fs_charcoal', .7, 'h-', 10)
        PLAN.block(zone, p.area(-w / 2 - .1, w / 2 + .1, -.2, .35), 0.)
    def round_column(room, zone, x, d, z, h, rad=.34, mat='fs_column_steel'):
        p = Place(room, x, d, z, 0.)
        if zone == 'lex_dey':   # the same fare-area columns: blue below, white above
            p.tube((0, 0, 0), 'h', rad, 1.35, 'fs_blue', 20, 22); p.tube((0, 0, 1.35), 'h', rad, h - 1.35, 'fs_cream', 20, 22)
        else: p.tube((0, 0, 0), 'h', rad, h, mat, 20, 22)
        for q, rr, tt in ((0, rad + .08, .08), (.08, rad + .04, .14), (h - .22, rad + .06, .22)): p.tube((0, 0, q), 'h', rr, tt, 'fs_charcoal', 20, 12)
        PLAN.block(zone, [(x - rad - .03, d - rad - .03), (x + rad + .03, d - rad - .03), (x + rad + .03, d + rad + .03), (x - rad - .03, d + rad + .03)], 0.)
    def glass_elevator(room, zone, x, d, z, angle=0.):
        p = Place(room, x, d, z, angle)
        for a in (-1.35, 1.35):
            for b in (-1.1, 1.1): p.tube((a, b, 0), 'h', .065, 2.72, 'brushed', 10, 14)
        for a, b in (((-1.35, -1.1), (1.35, -1.1)), ((-1.35, 1.1), (1.35, 1.1)), ((-1.35, -1.1), (-1.35, 1.1)), ((1.35, -1.1), (1.35, 1.1))):
            glass_wall(room, tuple(p.put(*a)[:2]), tuple(p.put(*b)[:2]), z + .08, z + 2.58)
        p.box(-1.45, 1.45, -1.2, 1.2, 2.58, 2.74, 'fs_charcoal', .7, 'h-', 12)
        p.box(-.85, .85, -.9, .9, .08, 2.34, 'dark', .7, 'h+h-', 10)
        p.box(-.72, .72, -1.16, -1.06, .08, 2.34, 'brushed', .7, 'h+h-', 14)
        p.box(-.025, .025, -1.20, -1.14, .08, 2.34, 'dark', .5, 'h+h-', 8)
        prop(Place(room, *p.put(0, -1.55)[:2], z, angle), 'folding_gate', 0, 0, zone, foot=(1.7, .3))
        PLAN.block(zone, p.area(-1.5, 1.5, -1.35, 1.35), 0.)

    # ---- the glass wall and doors between the lower concourse and the western mezzanine.
    # The wall runs the length of the concourse's north side, the way the walks walk beside
    # it, and three wide door openings carry the route. A single doorway here would have
    # been a turnstile in all but name.
    room, z = room_of('mezz_west'), 5.
    glass_run(room, ('mezz_west',), (-141.5, -3.6), (-92.5, -3.6), z,
        [(3.4, 7.6), (17.4, 21.6), (31.4, 35.6)])
    # the real board over the middle doors, read from the concourse, and the exit board
    # the western doors carry on the mezzanine side
    tsign(Place(room, -122., -3.75, z, 0.), 0, 0, 2.02, 0, 6.4, back=13, hh=.50, up=2.86)
    tsign(Place(room, -136., -3.45, z, math.pi), 0, 0, 2.08, 1, 4.6, hh=.46, up=2.86)
    tsign(Place(room, -108., -3.75, z, 0.), 0, 0, 2.08, 13, 5.6, hh=.46, up=2.86)
    # The well itself is where the concourse gets its business. Big screens wrap the
    # stainless drum over the double height floor, round columns carry the plate in the
    # walking line, and warm shops and shutters close the south side behind them. A
    # player looking up from below should meet screens and steel, not a pale soffit.
    for i in range(12):
        a = (i + .18) * math.pi / 6; b = (i + .82) * math.pi / 6
        A = (-131. + 10.52 * math.cos(b), -11. + 10.52 * math.sin(b)); B = (-131. + 10.52 * math.cos(a), -11. + 10.52 * math.sin(a))
        room.quad((*A, z + 3.02), (B[0] - A[0], B[1] - A[1], 0), (0, 0, 1.55), 'fs_ads', ((0, 1), (1, 0), (0, -1)), 36)
    for a in (0., .8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6):
        x, d = -131. + 9.6 * math.cos(a), -11. + 9.6 * math.sin(a)
        if -124. < x < -110. and -27. < d < -12.: continue   # the wide stair bank keeps its mouth
        round_column(room, 'mezz_west', x, d, z, 2.86 if abs(d + 11.) > 8 or x < -138 else 5.7, .36)
    for x in (-140., -118., -114.):   # no screen at -136: it stood in the Dey St route, behind the shop that route crossed
        screens(Place(room, x, -43.7, z, math.pi), 0, 0, .95, 3.0)
    for x, kind in ((-110., 2), (-98., 1)):
        shopfront(Place(room, x, -43.9, z, 0.), 6.5, kind, 2.55, ('mezz_west',))
    shutter(room, 'dey', -140.5, -40.5, z, 0., 5.0)   # drawn with the concourse, standing on Dey St cells, so a mezz_west block deleted nothing
    for x, d in ((-136., -28.), (-112., -30.), (-142., -14.)):
        prop(Place(room, x, d, z, 0.), 'bin', 0, 0, 'mezz_west', foot=(.6, .6))
    # lower concourse proper: shops and shuttered frontages along the south side, screens,
    # a directory, and round stainless columns clear of the well, the stair foot and boards
    shutter(room, 'mezz_west', -99., -40.5, z, 0., 5.6)
    q = Place(room, -106., -8., z, 0.); q.box(-1.05, 1.05, -.09, .09, 0, 2.2, 'fs_charcoal', .7, 'h-', 12)
    for s in (-1, 1): q.quad((s * .98, s * .11, .16), (-s * 1.96, 0, 0), (0, 0, 1.88), 'fs_directory', ((0, 1), (1, 0), (0, -1)), 30)
    PLAN.block('mezz_west', q.area(-1.1, 1.1, -.15, .15), 0.)
    for x, d in ((-138., -34.), (-100., -20.)): round_column(room, 'mezz_west', x, d, z, 2.86, .34)

    # ---- the west arm and the escalator lobby. Stainless doors close the lobby off, a glass
    # elevator stands in the north alcove, and the single escalator's foot sits in plain sight
    # with the fixed stair west of it.
    room = room_of('center_downtown_low'); z = S.LEX - 6.15
    glass_run(room, ('center_downtown_low',), (-165., -28.5), (-165., -7.5), z,
        [(3.2, 6.6), (8.8, 12.2), (14.4, 17.8)], h=2.58)
    tsign(Place(room, -164.7, -18., z, math.pi / 2), 0, 0, 2.02, 2, 4.2, back=13, hh=.46, up=2.86)
    tsign(Place(room, -164.7, -11., z, math.pi / 2), 0, 0, 2.08, 3, 4.2, hh=.44, up=2.86)
    tsign(Place(room, -146., -12.5, HIGH['center_downtown_low'](-146, -12.5), 0.), 0, 0, 2.02, 10, 4.2, hh=.44, up=2.86)
    tsign(Place(room, -146., -23., HIGH['center_downtown_low'](-146, -23), math.pi), 0, 0, 2.02, 12, 5.0, hh=.44, up=2.86)
    for x, kind in ((-156., 2), (-147., 0)):
        shopfront(Place(room, x, -10.4, HIGH['center_downtown_low'](x, -10.4), math.pi), 7., kind, 2.5)
        PLAN.block('center_downtown_low', [(x - 3.7, -11.), (x + 3.7, -11.), (x + 3.7, -9.6), (x - 3.7, -9.6)], 0.)
    shutter(room, 'center_downtown_low', -152., -24.6, HIGH['center_downtown_low'](-152, -24.6), 0., 7.)
    shopfront(Place(room, -143., -24.8, HIGH['center_downtown_low'](-143, -24.8), 0.), 5., 3, 2.5)
    PLAN.block('center_downtown_low', [(-145.7, -25.4), (-140.3, -25.4), (-140.3, -24.), (-145.7, -24.)], 0.)
    shutter(room, 'center_downtown_low', -172., -32.5, z, 0., 6.)
    screens(Place(room, -159., -24.8, HIGH['center_downtown_low'](-159, -24.8), math.pi), 0, 0, 1.0, 3.0)
    for x, d in ((-150., -14.), (-150., -21.5), (-160., -17.5), (-169., -29.)):
        round_column(room, 'center_downtown_low', x, d, HIGH['center_downtown_low'](x, d), 2.86, .34)
    glass_elevator(room, 'center_downtown_low', -173.5, -6.8, z, 0.)
    for a, b, d, zz in CONCOURSE_STRIPS['downtown']: lamp_strip(room, a, b, d, zz)
    for x, d in ((-179., -28.), (-143., -18.)):
        prop(Place(room, x, d, HIGH['center_downtown_low'](x, d), 0.), 'bin', 0, 0, 'center_downtown_low', foot=(.6, .6))
    for x in (-143.5, -142.3):
        q = Place(room, x, -25.5, HIGH['center_downtown_low'](x, -25.5), 0.); prop(q, 'machine', 0, 0, 'center_downtown_low')
        PLAN.block('center_downtown_low', q.area(-.5, .5, -.35, .35), .03)

    # the escalator's own white tiled shaft, close on both sides with a pale sloped ceiling
    # and lamps right under it, rather than an open slot in the slab
    st = STAIR['downtown_esc']; p = st.stand(room)
    for x, way in ((st.x0 - .06, 1), (st.x1 + .06, -1)):
        run = [tuple(p.put(x, d)[:2]) for d in (1.2, st.ln + .3)[::way]]
        upright(room, *run, lambda x, d: st.step(x, d) - .45, lambda x, d: st.step(x, d) + 2.72, 'fs_stair_tile', 34, st.step)
    for s, w in spans(st, 1.2, st.ln + .3):
        p.quad((st.x0 - .06, w, height_at(st, w) + 2.72), (st.x1 - st.x0 + .12, 0, 0), (0, s - w, height_at(st, s) - height_at(st, w)),
            'fs_ceiling_new', ((0, 0), (.8, 0), (0, (w - s) / 3)), 24)
    for d in np.arange(2.4, st.ln, 2.4):
        lamp(p, 0, float(d), height_at(st, float(d)) + 2.48, height_at(st, float(d)) + 2.72, True, 1.5)
    # stainless cladding and a comb plate a rider can see at the foot
    for x in (st.x0 - .18, st.x1 + .18): p.box(x - .06, x + .06, 0, 1.2, 0, 1.02, 'brushed', .7, 'h+h-', 12)   # from the foot itself; the crowd crossed the part that reached into the lobby

    # ---- where the escalator lands: a widening of the platform with the elevator at its
    # north end, then fare control in sight to the south. The turnstiles and booth stand in
    # the room itself, and the street stair beyond them is the only thing they guard.
    room, z = room_of('lex_dey'), S.LEX
    ang = math.radians(-10.)   # Broadway's own angle, for things that sit along the room
    glass_elevator(room, 'lex_dey', *at(-9.5, -14.2), z, ang)
    tsign(Place(room, *at(-9.5, -11.2), z, ang), 0, 0, 2.10, 3, 4.2, hh=.44, up=2.94)
    # the board a rider meets at the top of the escalator, and its boarding board
    q = at(-27.5, -9.8); tsign(Place(room, *q, z, ang + math.pi), 0, 0, 2.12, 4, 7.4, back=8, hh=.50, up=2.94)
    q = at(-30., -8.2); tsign(Place(room, *q, z, ang + math.pi / 2), 0, 0, 2.14, 5, 2.6, hh=.42, up=2.94)
    q = at(-33.5, -12.); tsign(Place(room, *q, z, ang + math.pi), 0, 0, 2.12, 6, 6.2, hh=.48, up=2.94)
    q = at(-38.5, -12.); tsign(Place(room, *q, z, ang), 0, 0, 2.12, 14, 5.2, back=7, hh=.48, up=2.94)
    # booth beside the fare line, machines and screens on the west wall, a bench in its bay
    q = at(-33., -15.2); prop(Place(room, *q, z, ang), 'booth', 0, 0, 'lex_dey', foot=(2.6, 1.7))
    for s in (-30.5, -29.3, -28.1):
        q = at(s, -15.9); r = Place(room, *q, z, ang + math.pi / 2); prop(r, 'machine', 0, 0, 'lex_dey')
        PLAN.block('lex_dey', r.area(-.5, .5, -.35, .35), .03)
    screens(Place(room, *at(-31., -16.25), z, ang + math.pi / 2), 0, 0, 1.05, 3.4)
    q = at(-16., -15.8); prop(Place(room, *q, z, ang), 'bench_lex', 0, 0, 'lex_dey', foot=(.65, 2.4))
    for s, o in ((-12., -8.3), (-20., -16.)):
        x, d = at(s, o); round_column(room, 'lex_dey', x, d, z, 3.0, .26, mat='brushed')   # the old fare area is not the concourse
    for s in np.arange(-42., -8., 3.4):
        for o in (-9.5, -14.5):
            q = at(float(s), o); in_shaft(*q, grow=1.2) or lamp(Place(room, *q, z, ang), 0, 0, 2.72, 3.0, True, 2.2)
    st = STAIR['downtown_stair']; p = st.stand(room_of('center_downtown_low'))
    for d in np.arange(1.5, st.ln, 2.4):
        lamp(p, 0, float(d), height_at(st, float(d)) + 2.42, height_at(st, float(d)) + 2.72, True, 1.7)
    # a marble clad low wall and glass rail along the escalator well's south end, the
    # way the fare area keeps people out of the well without hiding it
    p, ln = toward(room, at(-26.5, -11.2), at(-26.5, -15.6), lambda x, d: z)
    p.box(-.14, .14, 0, ln, 0, .52, 'fs_lex_hall_wall', 1, 'h-', 16)
    glass_wall(room, tuple(p.put(0, 0)[:2]), tuple(p.put(0, ln)[:2]), z + .56, z + 1.04)
    room.rod((*p.put(0, 0)[:2], z + 1.10), (*p.put(0, ln)[:2], z + 1.10), .032, 'brushed', 8, 12)
    PLAN.block('lex_dey', p.area(-.16, .16, 0, ln), 0.)

    # ---- the downtown platform at the decision: service and exit boards the walks show,
    # screens in the widening, and transfer boards already along the run from the builder.
    n = 'lex_down'; p, ln, w, track = FRAME[n]; room = p.room
    for q_, row in ((58., 7), (122., 6)):
        # across the platform, clear of the column line at the edge
        tsign(p, -.4, q_, 2.18, row, 4.2, hh=.48, up=CLEAR[n] - .08)
    for q_ in (82., 112.):
        # the long service board hangs along the platform, not across it
        r = Place(room, *p.put(-1.5, q_)[:2], S.LEX, math.radians(p.heading(q_)) + math.pi / 2)
        tsign(r, 0, 0, 2.28, 9, 8.6, hh=.50, up=CLEAR[n] - .08)
    for q_ in (76., 108.):
        r = Place(room, *p.put(-w / 2 + .22, q_)[:2], S.LEX, math.radians(p.heading(q_)) + math.pi / 2)
        screens(r, 0, 0, 1.05, 2.8)
    q = at(-20., -5.5); tsign(Place(room, *q, S.LEX, ang + math.pi), 0, 0, 2.18, 5, 2.6, hh=.42, up=CLEAR[n] - .08)

def underpass_detail():
    """The passage under Broadway as a place of its own: a blank landing where the route
    turns, then plain long tile, a red pipe, cable trays and lamp coves over a floor that
    falls toward five steps back up. The mezzanine band and advertisements stay in the
    mezzanine, which is the next step's room."""
    room = room_of('underpass'); clear = CLEAR['underpass']; first = len(room.q)
    centre = [(-167., 0.), (-158., 0.), (-150., -.8), (-144.5, -.8)]
    for a, b in zip(centre, centre[1:]):
        q, ln = toward(room, a, b, HIGH['underpass'])
        # The red pipe runs the whole north wall, with conduit and a cable tray beside it.
        # Local negative x is north on this eastbound line.
        for o, r, m in ((-1.98, .075, 'fs_red'), (-1.78, .040, 'steel'), (-1.66, .028, 'fs_cream'),
                (1.88, .034, 'steel'), (2.02, .024, 'fs_cream')):
            q.tube((o, -.2, clear - .36 - r), 'd', r, ln + .4, m, 9, 10)
        q.box(-1.62, -1.34, -.2, ln + .2, clear - .30, clear - .25, 'fs_charcoal', 1.2, 'h+', 8)
        for o in (-1.62, -1.355): q.box(o, o + .015, -.2, ln + .2, clear - .30, clear - .16, 'steel', 1.2, 'h+h-', 8)
        for t in np.arange(1.2, ln, 3.2):
            q.tube((-1.98, float(t), clear - .50), 'h', .010, .50, 'steel', 5, 8)
            q.tube((-1.48, float(t), clear - .30), 'h', .009, .30, 'steel', 4, 8)
            q.box(-2.06, -1.90, float(t) - .05, float(t) + .05, clear - .52, clear - .20, 'fs_red', .5, 'h+h-', 8)   # flanges on the red run
        for t in np.arange(2.2, ln, 4.5):   # dark beams across the low ceiling
            q.box(-2.2, 2.2, float(t) - .10, float(t) + .10, clear - .20, clear - .14, 'fs_charcoal', 1.2, 'h+d+d-', 12)
            q.box(-2.2, 2.2, float(t) - .015, float(t) + .015, clear - .14, clear + .02, 'fs_charcoal', 1.2, 'h+h-d+d-', 12)
        # Long lamps in coves along both walls, with real gaps between the fittings
        for o in (-1.86, 1.86):
            q.box(o - .16, o + .16, -.2, ln + .2, clear - .13, clear - .04, 'fs_charcoal', 1.0, 'h+', 10)
            t = .25
            while t < ln - .3:
                e = min(ln + .1, t + 2.29); q.box(o - .04, o + .04, t, e, clear - .17, clear - .13, 'lamp', 1, 'h+', 8); t = e + .18   # narrow tubes in the cove; full width strips baked the floor brighter than any walk frame
        # A floor mounted double rail along the north wall and a wall rail south. The route
        # keeps about 3.8 m clear, which the seed run has to prove rather than this comment.
        for h, r in ((.92, .024), (.58, .017)): q.rod((-1.82, -.1, h), (-1.82, ln + .1, h), r, 'brushed', 8, 12)
        for t in np.arange(.2, ln + .1, 1.55): q.tube((-1.82, float(t), 0), 'h', .022, .92, 'brushed', 7, 10)
        q.rod((2.08, -.1, .92), (2.08, ln + .1, .92), .022, 'brushed', 8, 12)
        for t in np.arange(1., ln, 2.4): q.rod((2.08, float(t), .90), (2.20, float(t), .82), .010, 'steel', 5, 8)
        PLAN.block('underpass', q.area(-2.2, -1.76, -.1, ln + .1), 0.)
    OVERHEAD.append((room, first, len(room.q)))
    # The landing where the route turns. It is blank tile, a service door and plant overhead,
    # because that blankness is what the walks show between the two flights.
    room, z = room_of('underpass_landing'), HIGH['underpass_landing'](-175, 0); first = len(room.q)
    q = Place(room, 0, 0, z, 0.)
    for x in (-177.5, -174., -171.):
        q.box(x - .10, x + .10, -2.8, 3.0, CLEAR['underpass_landing'] - .24, CLEAR['underpass_landing'] - .17, 'fs_charcoal', 1.2, 'h+d+d-', 12)
    q.tube((-178.5, 2.55, CLEAR['underpass_landing'] - .45), 'x', .075, 8., 'fs_red', 9, 10)
    q.tube((-178.5, 2.30, CLEAR['underpass_landing'] - .40), 'x', .038, 8., 'steel', 7, 8)
    q.box(-178.5, -170.5, 1.92, 2.18, CLEAR['underpass_landing'] - .34, CLEAR['underpass_landing'] - .29, 'fs_charcoal', 1.2, 'h+', 8)
    for x in (-176.5, -172.5):
        for d in (-1.5, 1.2): lamp(Place(room, x, d, z, 0.), 0, 0, CLEAR['underpass_landing'] - .34, CLEAR['underpass_landing'], True, 2.2)
    OVERHEAD.append((room, first, len(room.q)))
    prop(Place(room, -178.2, -.8, z, math.pi / 2), 'plain_door', 0, 0, 'underpass_landing')
    prop(Place(room, -177.9, 2.2, z, math.pi / 2), 'cabinet', 0, 0, 'underpass_landing')
    # Where the five steps meet the mezzanine: a stainless soffit over the mouth, a service
    # door in the tiled return, the exact wall panel, and maps before the band begins. The
    # glass wall south of here stays as step 3 left it for the next step to rebuild.
    room, z = room_of('mezz_west'), 5.
    q = Place(room, 0, 0, z, 0.)
    for a, b, lo in (((-142., 1.2), (-142., 3.6), 0.), ((-142., -3.6), (-142., -2.8), 0.), ((-142., -2.8), (-142., 1.2), 2.02)):
        for u, v in ((a, b), (b, a)): upright(room, u, v, z + lo, z + 2.90, 'fs_mouth_wall', 28, lambda x, d: z)
    q.box(-143.4, -141.7, -3.0, 1.4, 2.02, 2.90, 'fs_dark_ceiling', .9, 'h-', 14)   # dark perforated metal over the mouth, not a black slab
    for d in (-2.2, -.8, .6):   # tubes in it, the way the walks light the turn
        q.box(-142.9, -141.9, d - .05, d + .05, 1.98, 2.02, 'lamp', 1, 'h+', 8)
    q.box(-141.7, -141.55, -3.0, 1.4, 1.96, 2.04, 'fs_charcoal', .8, 'h+h-', 10)
    prop(Place(room, -141.7, 2.45, z, -math.pi / 2), 'plain_door', 0, 0, 'mezz_west')
    room.quad((-139.6, 3.55, z + 1.02), (2.05, 0, 0), (0, 0, 1.54), 'fs_underpass_panel', ((0, 1), (1, 0), (0, -1)), 42)
    q.box(-139.68, -137.47, 3.55, 3.62, .96, 2.62, 'dark', .8, 'd-', 10)
    for x in (-136.6, -134.2):
        q.box(x - .08, x + 1.78, 3.50, 3.58, .72, 2.02, 'brushed', .7, 'd-', 10)
        room.quad((x, 3.49, z + .80), (1.7, 0, 0), (0, 0, 1.14), 'fs_william_map', ((0, 1), (1, 0), (0, -1)), 34)

def glass_box_at(room, zone, x, d, z, w=2.5, deep=2.35, h=2.62, gate=1):
    """A stopped glass elevator: stainless posts and header, dark glass all round, a
    cab inside, closed doors and a yellow folding gate in front of them."""
    q = Place(room, x, d, z, 0.); X, D = w / 2, deep / 2
    q.box(-X - .06, X + .06, -D - .06, D + .06, h, h + .18, 'fs_charcoal', .7, 'h-', 12)
    q.box(-X - .03, X + .03, -D - .03, D + .03, 0, .10, 'fs_column_steel', .7, 'h-', 12)
    for a in (-X, X):
        for b in (-D, D): q.box(a - .075, a + .075, b - .075, b + .075, 0, h + .04, 'fs_column_steel', .6, 'h+h-', 12)
    for a, b in (((-X, -D), (X, -D)), ((-X, D), (X, D)), ((-X, -D), (-X, D)), ((X, -D), (X, D))):
        for o in (-.025, .025):
            aa = (a[0] + (o if a[0] == b[0] else 0), a[1] + (o if a[1] == b[1] else 0))
            bb = (b[0] + (o if a[0] == b[0] else 0), b[1] + (o if a[1] == b[1] else 0))
            glass_wall(room, tuple(q.put(*aa)[:2]), tuple(q.put(*bb)[:2]), z + .10, z + h)
        if a[1] == b[1]: q.box(-X, X, a[1] - .05, a[1] + .05, .92, 1.0, 'fs_column_steel', .6, 'h+h-', 10)
        else: q.box(a[0] - .05, a[0] + .05, -D, D, .92, 1.0, 'fs_column_steel', .6, 'h+h-', 10)
    # the stopped cab, open to the glass: floor, lit ceiling, handrails and a back panel
    q.box(-X + .18, X - .18, -D + .16, D - .16, .12, .18, 'fs_charcoal', .7, 'h-', 10)
    q.box(-X + .18, X - .18, -D + .16, D - .16, h - .30, h - .20, 'fs_column_steel', .7, 'h+', 10)
    q.box(-.65, .65, -.45, .45, h - .32, h - .29, 'lamp', 1, 'h+', 8)
    for b in (-D + .24, D - .24):
        q.rod((-X + .3, b, .95), (X - .3, b, .95), .018, 'fs_column_steel', 7, 10)
        q.box(-X + .18, X - .18, b - .03, b + .03, .18, .55, 'fs_column_steel', .7, 'h+h-', 10)
    for s in (-1, 1):   # closed stainless doors with glass in them, both ends
        q.box(s * X - .05, s * X + .05, -.78, .78, .10, 2.24, 'fs_column_steel', .7, 'h+h-', 14)
        for b in (-.40, .40): q.box(s * (X + .035) - .025, s * (X + .035) + .025, b - .26, b + .26, .45, 1.95, 'dark', .5, 'h+h-', 10)
        q.box(s * (X + .05) - .02, s * (X + .05) + .02, -.025, .025, .10, 2.24, 'dark', .5, 'h+h-', 8)
    prop(Place(room, x + gate * (X + .42), d, z, math.pi / 2), 'folding_gate', 0, 0, zone, foot=(.3, 1.7))
    PLAN.block(zone, q.area(-X - .08, X + .08, -D - .08, D + .08), 0.)
    return q

def ac_detail():
    """Both A C mezzanine halves and the island below them, dressed by hand. Dark
    perforated metal with glowing triangular tubes runs the strips, the lit colour band
    takes the north wall only and digital screens take the south, and red steel with a
    lower ceiling closes in at Nassau St. Downstairs the island gets its column signs,
    glass elevator, clocks and furniture in the gaps between its stairs."""
    def tsign(pp, x, d, h, row, w, back=None, hh=.44, up=None):
        for r, P, U in ((row, (x - w / 2, d, h), (w, 0, 0)), (back, (x + w / 2, d + .06, h), (-w, 0, 0))):
            if r is None: continue
            pp.quad(P, U, (0, 0, hh), 'fs_ac_signs', ((0, (r + 1) / 16), (1, 0), (0, -1 / 16)), 42)
        pp.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 14)
        if up and up > h + hh:
            for q in (-w / 2 + .3, w / 2 - .3): pp.tube((x + q, d + .03, h + hh), 'h', .011, up - h - hh, 'steel', 5, 10)
    def tube(room, a, b, z):
        # Twin tubes in a wide trough, about twice the old single rod. Thin lines of light
        # were why the ceiling read as a drawing of triangles rather than the real ceiling.
        u = (b[0] - a[0], b[1] - a[1]); n = math.hypot(*u); o = (-u[1] / n, u[0] / n) if n else (0, 0)
        room.rod((*a, z + .075), (*b, z + .075), .085, 'fs_charcoal', 6, 8)
        for k in (-.045, .045): room.rod((a[0] + o[0] * k, a[1] + o[1] * k, z), (b[0] + o[0] * k, b[1] + o[1] * k, z), .026, 'lamp', 7, 8)
    def triangles(room, x0, x1, z):
        # Nodes down the middle and nodes near each wall, half a bay apart. Diagonals
        # join them and long tubes run near the walls, which is the pattern in every walk.
        centres = np.arange(x0 + 2.5, x1, 5.0); sides = np.arange(x0, x1 + .1, 5.0)
        for d in (-2.78, 2.78):
            for a, b in zip(sides, sides[1:]): tube(room, (float(a), d), (float(min(b, x1)), d), z)
        for c in centres:
            for d in (-2.78, 2.78):
                for s in (c - 2.5, c + 2.5):
                    if x0 - .1 <= s <= x1 + .1: tube(room, (float(c), 0.), (float(min(max(s, x0), x1)), d), z)
            Place(room, float(c), 0, z, 0.).tube((0, 0, -.02), 'h', .09, .16, 'fs_charcoal', 10, 8)
        for s in sides:
            for d in (-2.78, 2.78): Place(room, float(min(s, x1)), d, z, 0.).tube((0, 0, -.02), 'h', .08, .15, 'fs_charcoal', 10, 8)
    # ---- the strips
    for n, x0, x1, band_to, ads in (('mezz_west', -140.5, -24.5, -24.5, (-84., -72., -60., -40., -18.)),
            ('mezz_east', 28.5, 74.5, 67.5, (34., 46., 58., 65.))):
        room, z = room_of(n), 5.; first = len(room.q)
        triangles(room, x0, x1, z + 2.78)
        OVERHEAD.append((room, first, len(room.q)))
        # the lit band, only where the builder really drew the north wall
        for a, b, s, e in WALLS[n]:
            ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
            q0 = (a[0] + u[0] * s, a[1] + u[1] * s); q1 = (a[0] + u[0] * e, a[1] + u[1] * e)
            if abs(q0[1] - 3.6) > .05 or abs(q1[1] - 3.6) > .05: continue
            lo, hi = sorted((q0[0], q1[0])); hi = min(hi, band_to)
            if n == 'mezz_east': lo = max(lo, 20.)
            if hi - lo < .1 or (n == 'mezz_west' and lo < -42.2 and hi > -44.8): continue   # the wall panel interrupts the band
            q = Place(room, 0, 0, z, 0.)
            q.box(lo, hi, 3.50, 3.60, 1.14, 1.56, 'fs_charcoal', .8, 'd-', 10)
            room.quad((lo, 3.495, z + 1.18), (hi - lo, 0, 0), (0, 0, .34), 'fs_glow_band', ((lo / 28.8, 1), ((hi - lo) / 28.8, 0), (0, -1)), 36)
        for i, x in enumerate(ads):
            # a digital screen in a stainless surround on the south wall, clear of the
            # walking line and of every sign a player decides by
            q = Place(room, x, -3.6, z, 0.)
            q.box(-1.22, 1.22, 0, .20, .72, 2.32, 'brushed', .7, 'd-', 14)
            q.box(-1.13, 1.13, .16, .23, .80, 2.24, 'fs_charcoal', .7, 'd-', 12)
            room.quad((x + 1.05, -3.365, z + .88), (-2.10, 0, 0), (0, 0, 1.28), 'fs_glow_ads', (((i * 2 + (0 if n == 'mezz_west' else 3)) % 6 / 6, 1), (1 / 6, 0), (0, -1)), 36)
            q.box(-1.22, 1.22, 0, .26, .60, .72, 'brushed', .7, 'h-', 10)
    # Nassau St in the western half: the ceiling drops to dark panels with round lights,
    # red riveted columns stand beside the well in the walking line, and the band stops.
    room, z = room_of('mezz_west'), 5.; first = len(room.q); q = Place(room, 0, 0, z, 0.)
    slab(room, [[(-24.5, -3.6), (-9.8, -3.6), (-9.8, 3.6), (-24.5, 3.6)]], lambda i: i[0], lambda x, d: z + 2.60, 'fs_dark_ceiling', 0., True, 22)
    q.box(-24.6, -24.35, -3.6, 3.6, 2.42, 2.90, 'fs_charcoal', .9, 'h+h-', 12)
    for x in np.arange(-23., -10.5, 2.2):
        for d in (-2.2, 0., 2.2):
            pp = Place(room, float(x), d, z + 2.60, 0.); pp.tube((0, 0, -.06), 'h', .15, .06, 'fs_charcoal', 12, 8); disc(pp, 0, 0, -.075, .12, 'lamp', 12, 8)
    for x in (-21.5, -16.5, -12.8):
        for d in (-1.72, 1.72) if x < -14 else (-2.15, 2.15):
            if not near_stair('mezz_west', x, d, .25): draw_column(Place(room, x, d, z, 0.), 2.60, 'mezz_west', 'steel', .20, 'fs_red')
        q.box(x - .10, x + .10, -3.6, 3.6, 2.28, 2.37, 'fs_red', 1, 'h+d+d-', 12)
        q.box(x - .02, x + .02, -3.6, 3.6, 2.37, 2.60, 'fs_red', 1, 'h+h-d+d-', 12)
    OVERHEAD.append((room, first, len(room.q)))
    tsign(Place(room, -18., 3.52, z, 0.), 0, 0, 2.02, 3, 5.2, hh=.46)
    tsign(Place(room, -28., -3.52, z, math.pi), 0, 0, 2.02, 4, 5.2, hh=.46)
    # and at the Broad St bank, where the triangles stop and red steel frames the foot
    room = room_of('mezz_east'); first = len(room.q); q = Place(room, 0, 0, z, 0.)
    for x, ds in ((23.2, (-3.15, 3.15)), (27.5, (-3.15, 3.15))):
        for d in ds:
            if not near_stair('mezz_east', x, d, .2): draw_column(Place(room, x, d, z, 0.), CLEAR['mezz_east'], 'mezz_east', 'steel', .20, 'fs_red')
        q.box(x - .10, x + .10, -3.6, 3.6, 2.48, 2.57, 'fs_red', 1, 'h+d+d-', 12)
    for x in (71., 74., 77.):
        for d in (-2.4, 0., 2.4):
            pp = Place(room, x, d, z + 2.72, 0.); pp.tube((0, 0, -.06), 'h', .16, .06, 'fs_charcoal', 12, 8); disc(pp, 0, 0, -.075, .13, 'lamp', 12, 8)
    OVERHEAD.append((room, first, len(room.q)))
    # the wall panel, the glass elevator beside it, machines and bins in the western strip
    room = room_of('mezz_west')
    room.quad((-44.65, 3.545, z + .92), (2.30, 0, 0), (0, 0, 1.72), 'fs_ac_panel', ((0, 1), (1, 0), (0, -1)), 42)
    Place(room, 0, 0, z, 0.).box(-44.73, -42.27, 3.55, 3.62, .86, 2.70, 'dark', .8, 'd-', 10)
    glass_box_at(room, 'mezz_west', -47.5, 0., z, gate=1)
    tsign(Place(room, -47.5, 0, z, math.pi / 2), 0, 1.55, 2.18, 5, 3.0, back=5, hh=.42, up=2.86)
    for x in (-31.5, -30.3, -29.1):
        pp = Place(room, x, -3.25, z, 0.); prop(pp, 'machine', 0, 0, 'mezz_west'); PLAN.block('mezz_west', pp.area(-.5, .5, -.35, .35), .03)
    for x, d in ((-96., 2.9), (-66., -2.9), (-52., 2.9)):
        prop(Place(room, x, d, z, 0.), 'bin', 0, 0, 'mezz_west', foot=(.6, .6))
    for x, d in ((36., 2.9), (62., -2.9)):
        prop(Place(room_of('mezz_east'), x, d, z, 0.), 'bin', 0, 0, 'mezz_east', foot=(.6, .6))
    # ---- the island
    p, ln, w, _ = FRAME['ac']; room, clear = p.room, CLEAR['ac']
    for q_ in AC_COLUMNS:
        for sg in (-1, 1):   # a black Fulton St sign on each flange, read along the island
            p.quad((sg * .20, q_ + sg * .165, 1.58), (-sg * .40, 0, 0), (0, 0, .32), 'fs_ac_signs', ((0, 1 / 16), (1, 0), (0, -1 / 16)), 40)
    glass_box_at(room, 'ac', 7., 0., 0., w=2.7, deep=2.35, h=2.70, gate=-1)
    tsign(Place(room, 7., 0, 0., math.pi / 2), 0, 1.75, 2.22, 1, 4.6, back=1, hh=.46, up=clear - .05)
    tsign(Place(room, 7., 0, 0., -math.pi / 2), 0, 1.75, 2.22, 1, 4.6, back=1, hh=.46, up=clear - .05)
    tsign(Place(room, 11.5, 0, 0., math.pi / 2), 0, 0, 1.95, 9, 2.6, back=9, hh=.60, up=clear - .05)
    for q_ in (55., 94., 180.):
        prop(p, 'bench', 0, q_, 'ac', foot=(.65, 2.4))
        for k in (-.9, -.3, .3, .9):
            for s_ in (-1, 1): PLAN.spot(f'stool ac @ ' + ' '.join(f'{c:.3f}' for c in (p.put(s_, q_)[:2] - p.put(0, q_)[:2])), 'ac', *p.put(s_ * .16, q_ + k)[:2])
    for q_ in (50., 89., 100., 117., 176.): prop(p, 'bin', 0, q_, 'ac', foot=(.6, .6))
    for q_ in (62., 98., 172.): prop(p, 'clock', 0, q_, 'ac')
    name = long_board(3.6, '|', 'Fulton Street', '|')
    for q_ in (52., 96., 178.): sign(p, 0, q_, name, name, clear, 2.18, None, 3.6)
    # service boards over the tracks, read from the island
    for q_, row, sg in ((70., 6, 1), (112., 7, -1), (168., 6, -1)):
        pp = Place(room, *p.put(sg * 2.6, q_)[:2], 0., math.radians(p.heading(q_)) + (math.pi / 2 if sg > 0 else -math.pi / 2))
        tsign(pp, 0, 0, 2.30, row, 5.2, back=row, hh=.48, up=clear - .05)


def broad_detail():
    """Both J levels, the Broad St hall and the long passage south, dressed by hand.

    The platforms curve with Nassau St in the map, so everything here stands in local
    platform metres and takes the curve with it. Red I-beams run along the platform
    edge only. Across the track there is white tile in black steel bays, and behind
    the platform the teal and gold mosaic carries the name."""
    def jboard(pp, x, d, h, row, w, back=None, hh=.46, up=None):
        for r, P, U in ((row, (x - w / 2, d, h), (w, 0, 0)), (back, (x + w / 2, d + .06, h), (-w, 0, 0))):
            if r is None: continue
            pp.quad(P, U, (0, 0, hh), 'fs_jz_signs', ((0, (r + 1) / 16), (1, 0), (0, -1 / 16)), 42)
        pp.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 14)
        if up and up > h + hh:
            for q in (-w / 2 + .3, w / 2 - .3): pp.tube((x + q, d + .03, h + hh), 'h', .011, up - h - hh, 'steel', 5, 10)
    def wall_quad(p, x, d, z, w, h, m, uv):
        s, e = (d - w / 2, d + w / 2) if x < 0 else (d + w / 2, d - w / 2)
        p.quad((x, s, z), (0, e - s, 0), (0, 0, h), m, uv, 36)
    def tubes(room, xs, ds, z, clear, along_x=True):
        for x in xs:
            for d in ds:
                if any(in_shaft(x + (k if along_x else 0.), d + (0. if along_x else k)) for k in (-1.43, 0., 1.43)): continue
                q = Place(room, x, d, z, 0.)
                if along_x: lamp(q, 0, 0, clear - .26, clear, True, 2.6)
                else: lamp(q, 0, 0, clear - .26, clear, False, 2.6)
    # ---- the platforms
    for n in ('jz_south', 'jz_north'):
        p, ln, w, track = FRAME[n]; room, clear, x = p.room, CLEAR[n], w / 2
        back = -track * x; face = back + track * .035; cols = JZ_COLUMNS[n]
        open_ = back_openings(n, p, back, ln)
        clear_of = lambda q, r=1.4: not any(a - r < q < b + r for a, b in open_) and not near_stair(n, *p.put(0, q)[:2], 1.0)
        # Tan lies in fields with a gray frame: two gray tiles along the mosaic wall, one
        # at the platform edge, and the same gray across the whole platform at every red
        # column, so the columns stand in the gray. Plate UVs start at each strip, which
        # keeps 30 cm joints on the strip edges instead of wandering across them.
        holes = [local_box(p, r) for r in FLOOR_HOLES[n]]; lo, hi = min(back, track * (x - .62)), max(back, track * (x - .62))
        plate(p, *sorted((back, back + track * .60)), 0, ln, .006, 'fs_soft_jz_gray', holes=holes, den=26)
        plate(p, *sorted((track * (x - .62), track * (x - .92))), 0, ln, .006, 'fs_soft_jz_gray', holes=holes, den=26)
        for q in cols: plate(p, lo, hi, q - .30, q + .30, .008, 'fs_soft_jz_gray', holes=holes, den=26)
        for i, q in enumerate(np.arange(14., ln - 6, 27.4)):
            q = float(q)
            if clear_of(q, 2.2):
                wall_quad(p, face, q, 1.94, 3.1, .54, 'fs_tablets', ((0, 1), (1, 0), (0, -.25)))
                p.box(*sorted((back, face)), q - 1.62, q + 1.62, 1.88, 1.94, 'fs_cream', .8, 'h+h-', 8)
            r = q + 13.7
            if r < ln - 6 and clear_of(r, 1.6):
                wall_quad(p, face, r, .82, 2.2, 1.22, 'fs_glow_ads', (((i * 2 + (0 if n == 'jz_south' else 3)) % 6 / 6, 1), (1 / 6, 0), (0, -1)))
                p.box(*sorted((back, face + track * .02)), r - 1.16, r + 1.16, 2.04, 2.10, 'iron', .7, 'h+h-', 8)
                p.box(*sorted((back, face + track * .02)), r - 1.16, r + 1.16, .76, .82, 'iron', .7, 'h+h-', 8)
        # Benches and bins against the mosaic wall, in gaps the columns and doors leave.
        # The plan block runs to the wall, so no walkable slit can open behind either one.
        for q in np.arange(20., ln - 10, 30.5):
            q = next((float(q + o) for o in (0., 6., -6., 11.) if 8 < q + o < ln - 8 and clear_of(q + o, 2.6)), None)
            if q is None: continue
            bx = -track * (x - .38); prop(p, 'bench', bx, q, n, foot=(.65, 2.4)); prop(p, 'bin', bx, q + 2.3, n, foot=(.6, .6))
            PLAN.block(n, p.area(*sorted((bx, back)), q - 1.45, q + 2.85))
            for k in (-.9, -.3, .3, .9):
                PLAN.spot(f'stool {n} @ ' + ' '.join(f'{c:.3f}' for c in (p.put(track, q)[:2] - p.put(0, q)[:2])), n, *p.put(bx + track * .16, q + k)[:2])
        # Countdown clocks where people wait, clear of the red column faces
        mouth = 50. if n == 'jz_south' else 78.
        for q in (mouth - 24., mouth + 8., mouth + 42., ln - 28.):
            q = next((q + o for o in (0., 3., -3., 6.) if 8 < q + o < ln - 8 and all(abs(q + o - c) > 1.6 for c in cols)), None)
            if q is not None: prop(p, 'clock', 0, q, n)
        # Service and exit boards along the platform, not only at the mouth. Columns stand
        # at the edge and these hang over the middle, so no column cuts across the words.
        service = 0 if n == 'jz_south' else 1
        for q, row, w_ in ((mouth - 13., service, 4.6), (mouth + 18., service, 4.6),
                (mouth - 32., 4 if n == 'jz_south' else 13, 5.0), (mouth + 34., 5 if n == 'jz_south' else 13, 5.0),
                (ln - 42., service, 4.6)):
            if 7 < q < ln - 7 and all(abs(q - c) > 1.3 for c in cols):
                jboard(p, 0, q, 2.18, row, w_, back=row, up=clear - .04)
        jboard(p, 0, mouth + 2.5, 2.18, 7 if n == 'jz_south' else 8, 3.6, back=7 if n == 'jz_south' else 8, up=clear - .04)
        if n == 'jz_south':
            # The passage mouth says where the long walk south goes, before a player takes it
            jboard(p, 0, 7.5, 2.18, 3, 4.2, back=5, up=clear - .04)
        else:
            jboard(p, 0, 9., 2.18, 2, 4.2, back=13, up=clear - .04)
        jboard(p, 0, ln - 9., 2.18, 13 if n == 'jz_north' else 5, 4.6, back=2, up=clear - .04)
        # Dark tunnel ends: a steel frame over the track, signals, service doors in the
        # platform end wall, and no lit tile carrying on into the dark
        for d, way in ((0., 1), (ln, -1)):
            far = track * (x + 4.0)
            p.box(*sorted((track * x, far)), d + way * 1.8 - .12, d + way * 1.8 + .12, clear - .34, clear + .16, 'iron', 1, 'h+x+x-', 10)
            for q in (track * (x + .15), far - track * .18):
                p.box(q - .09, q + .09, d + way * 1.8 - .09, d + way * 1.8 + .09, -1.15, clear, 'iron', .8, 'h+h-', 10)
            sig = track * (x + 3.55)
            p.box(sig - .10, sig + .10, d + way * 4.5 - .08, d + way * 4.5 + .08, .65, 1.75, 'dark', .6, 'h+h-', 10)
            p.box(sig - .055, sig + .055, d + way * 4.5 - way * .12, d + way * 4.5 - way * .07, 1.42, 1.58, 'fs_blue', .4, '', 8)
            p.box(sig - .055, sig + .055, d + way * 4.5 - way * .12, d + way * 4.5 - way * .07, 1.05, 1.21, 'fs_red', .4, '', 8)
            if not (n == 'jz_south' and d == 0):
                for q in (-1.1, 1.0):
                    if abs(q) < x - .55:
                        p.box(q - .48, q + .48, d + way * .02, d + way * .10, 0, 2.08, 'fs_charcoal', .7, 'h+h-', 12)
                        p.tube((q + .34, d + way * .16, .92), 'h', .014, .30, 'brushed', 6, 8)
    # Light in the bank well itself. The shaft lamps alone left the wide flight dark,
    # and in the walks long tubes run across it from the mezzanine to the hall.
    room = room_of('mezz_east')
    for x_, zz in ((21., 7.6), (18., 9.2), (15., 10.8)):
        for o in (-.15, .15):
            q = Place(room, x_ + o, 0., zz, 0.); q.box(-.055, .055, -2.7, 2.7, 0, .07, 'steel', 1, 'h+', 10); q.box(-.038, .038, -2.6, 2.6, -.045, 0, 'lamp', 1, 'h+', 8)
    # ---- the Broad St hall at Fulton St
    room, z, clear = room_of('jz_south_hall'), 10.0, CLEAR['jz_south_hall']; first = len(room.q); q = Place(room, 0, 0, z, 0.)
    for x_ in (10.8, 17.5, 23.6):
        q.box(x_ - .11, x_ + .11, -8.5, 8.5, clear - .38, clear - .31, 'fs_red', 1.2, 'h+d+d-', 12)
        q.box(x_ - .025, x_ + .025, -8.5, 8.5, clear - .31, clear, 'fs_red', 1.2, 'h+h-d+d-', 12)
    for d in (-5.4, 5.4):
        q.box(7.5, 30. if d < 0 else 26.0, d - .10, d + .10, clear - .34, clear - .28, 'fs_red', 1.2, 'h+x+x-', 12)   # the north one stops at the Nassau St shaft
    for x_, d in ((10.8, -6.8), (10.8, 6.8), (17.5, -5.4), (17.5, 5.4), (23.6, -6.8), (23.6, 6.8)):
        if not near_line('jz_south_hall', (x_, d), 1.2): draw_column(Place(room, x_, d, z, 0.), clear, 'jz_south_hall', 'steel', .20, 'fs_red')
    tubes(room, (10., 14., 18., 21.5), (-6.8, 6.8), z, clear)
    tubes(room, (27.5,), (-6., -2., 6.), z, clear, False)
    lamp(Place(room, 9.5, 0., z, 0.), 0, 0, clear - .26, clear, False, 2.6)
    OVERHEAD.append((room, first, len(room.q)))
    # The glass elevator stands between the bank top and the platform doors, stopped with
    # its yellow gate across the doors and an honest sign over it. People pass either side.
    glass_box_at(room, 'jz_south_hall', 10.6, 0., z, w=2.6, deep=2.4, h=2.66, gate=1)
    jboard(Place(room, 10.6, 0., z, math.pi / 2), 0, 1.85, 2.20, 6, 4.8, back=6, up=clear - .04)
    # Booth and machines close the south side; maps and screens take the north wall
    for x_ in (15.5, 16.6, 17.7):
        pp = Place(room, x_, -8.12, z, 0.); prop(pp, 'machine', 0, 0, 'jz_south_hall'); PLAN.block('jz_south_hall', pp.area(-.5, .5, -.4, .35), .03)
    for i, x_ in enumerate((13., 19., 27.)):
        room.quad((x_ - 1.25, 8.44, z + .82), (2.5, 0, 0), (0, 0, 1.24), 'fs_glow_ads', (((i * 2 + 1) % 6 / 6, 1), (1 / 6, 0), (0, -1)), 34)
        Place(room, x_, 8.46, z, 0.).box(-1.32, 1.32, -.03, .04, .76, 2.12, 'iron', .8, 'd-', 8)
    for x_, d in ((12., -7.8), (28.5, -7.6)):
        prop(Place(room, x_, d, z, 0.), 'bin', 0, 0, 'jz_south_hall', foot=(.6, .6))
    prop(Place(room, 23., 8.35, z, 0.), 'map_case', 0, 0, 'jz_south_hall')   # on the north wall between screens; in the stair mouth it stood right in front of the Nassau St sign
    jboard(Place(room, 25., 0., z, math.pi / 2), 0, 0, 2.22, 10, 4.4, back=11, up=clear - .04)
    jboard(Place(room, 14.5, -5.5, z, 0.), 0, 0, 2.20, 7, 3.6, back=5, up=clear - .04)
    # ---- the long passage south and John St
    room = room_of('jz_south_passage')
    pp, pln = curved(room, [S.nassau(s, 5.8) for s in range(-96, -48, 8)] + [S.nassau(-49, 5.8)], z)
    first = len(room.q)
    for d in np.arange(1., pln, 1.52):
        pp.box(-2.2, 2.2, float(d) - .13, float(d) + .13, 2.65 - .38, 2.65, 'fs_cream', 1.2, 'h+x+x-', 12)
        for o in (-.13, .13):
            pp.box(-1.85, 1.85, float(d) + .76 + o - .05, float(d) + .76 + o + .05, 2.65 - .19, 2.65 - .12, 'fs_charcoal', 1, 'h+', 10)
            pp.tube((-1.75, float(d) + .76 + o, 2.65 - .22), 'x', .018, 3.5, 'lamp', 7, 8)
    for o, r, m in ((1.92, .045, 'iron'), (1.76, .028, 'fs_charcoal'), (-1.92, .038, 'fs_charcoal')):
        for a, b in cuts(0, pln, 4.5): pp.tube((o, a, 2.65 - .16 - r), 'd', r, b - a, m, 7, 8)
    OVERHEAD.append((room, first, len(room.q)))
    # Ten even tan tiles between gray borders about two tiles wide. The floor is drawn in the
    # passage's own curved frame, because a world-aligned slab cannot keep those counts.
    plate(pp, -1.5, 1.5, 0, pln, .005, 'fs_soft_jz', den=28)
    for a, b in ((-2.2, -1.5), (1.5, 2.2)): plate(pp, a, b, 0, pln, .006, 'fs_soft_jz_gray', den=26)
    for sg in (-1, 1):   # a narrow gray base in shallow segments, following the floor bay by bay
        for a, b in cuts(0, pln, 3.81): pp.box(*sorted((sg * 2.2, sg * 2.165)), a + .015, b - .015, 0, .085, 'stair', .8, 'h-', 12)
    for sg in (-1,1):
        pp.box(sg*2.2-.08,sg*2.2+.08,2.8,3.0,0,2.65,'iron',.8,'h+h-',12)
    pp.box(-2.2,2.2,2.8,3.0,2.35,2.65,'iron',.8,'h+h-',12)
    for i,d in enumerate(np.arange(7.,pln-6,9.)):
        sg=-1 if i%2 else 1; wall_quad(pp,sg*2.165,float(d),1.15,.8,.95,'fs_notice',((i%4/4,1),(.25,0),(0,-1)))
    # A black iron gate closed in the east wall near the platform, and the red warning
    # sign across from it where the track gives out
    for d in np.arange(pln - 7.5, pln - 2.5, .14): pp.tube((2.12, float(d), .08), 'h', .014, 2.05, 'iron', 5, 8)
    for h in (.14, 1.08, 2.08): pp.rod((2.12, pln - 7.6, h), (2.12, pln - 2.4, h), .028, 'iron', 6, 10)
    pp.box(-2.2, -2.12, pln - 3.4, pln - 2.7, 1.25, 1.85, 'fs_red', .6, 'h+h-', 10)
    jboard(pp, 0, pln - 5., 2.05, 5, 4.6, back=3, up=2.61)
    jboard(pp, 0, 5., 2.05, 3, 4.2, back=7, up=2.61)
    prop(pp, 'bin', 1.75, 12., 'jz_south_passage', foot=(.6, .6))
    PLAN.block('jz_south_passage', pp.area(1.4, 2.2, 11.65, 12.35), 0.)
    room = room_of('nassau_south'); first = len(room.q); q = Place(room, 0, 0, z, 0.)
    for x_ in (12., 18., 23.):
        q.box(x_ - .11, x_ + .11, -106., -88., clear - .36, clear - .30, 'fs_red', 1.2, 'h+d+d-', 12)
    tubes(room, (9., 14., 19., 23.), (-101., -93.), z, clear)
    draw_column(Place(room, 9.0, -90.5, z, 0.), clear, 'nassau_south', 'steel', .20, 'fs_red')
    draw_column(Place(room, 17.5, -90.5, z, 0.), clear, 'nassau_south', 'steel', .20, 'fs_red')
    OVERHEAD.append((room, first, len(room.q)))
    for d in (-91., -92.1, -102., -103.1):
        pp2 = Place(room, 25.55, d, z, -math.pi / 2); prop(pp2, 'machine', 0, 0, 'nassau_south')
        PLAN.block('nassau_south', [(25.1, d - .5), (26., d - .5), (26., d + .5), (25.1, d + .5)], 0.)
    prop(Place(room, 23.5, -105.2, z, 0.), 'bin', 0, 0, 'nassau_south', foot=(.6, .6))
    prop(Place(room, 14., -88.4, z, math.pi), 'map_case', 0, 0, 'nassau_south')
    jboard(Place(room, 10.5, -98.4, z, math.pi / 2), 0, 0, 2.22, 3, 4.2, back=11, up=clear - .04)
    # ---- Nassau St west, the Jamaica side's street hall
    room, zz = room_of('nassau_west'), 11.0; clear_w = CLEAR['nassau_west']; first = len(room.q); q = Place(room, 0, 0, zz, 0.)
    for x_ in (-24., -17., -11.):
        q.box(x_ - .11, x_ + .11, 4., 16., clear_w - .36, clear_w - .30, 'fs_red', 1.2, 'h+d+d-', 12)
        if x_ != -17.: draw_column(Place(room, x_, 10., zz, 0.), clear_w, 'nassau_west', 'steel', .20, 'fs_red')
    tubes(room, (-25., -20., -14., -10.), (7., 13.), zz, clear_w)
    OVERHEAD.append((room, first, len(room.q)))
    for x_ in (-13., -11.9):
        pp2 = Place(room, x_, 15.55, zz, math.pi); prop(pp2, 'machine', 0, 0, 'nassau_west')
        PLAN.block('nassau_west', pp2.area(-.5, .5, -.4, .35), .03)
    room.quad((-27.6, 4.06, zz + .15), (5.5, 0, 0), (0, 0, 2.25), 'fs_shutter', ((0, 1), (3, 0), (0, -1)), 22)
    jboard(Place(room, -20.5, 11., zz, math.pi / 2), 0, 0, 2.20, 10, 4.4, back=11, up=clear_w - .04)
    # One shuttered storefront where the western mezzanine meets the Jamaica platform.
    # The finish changes before the platform does, which is the landmark.
    room = room_of('mezz_west')
    room.quad((-18., -3.54, 5.12), (5.5, 0, 0), (0, 0, 2.25), 'fs_shutter', ((0, 1), (3, 0), (0, -1)), 22)


def dey_detail():
    """Dey St and the four distinct entrances, dressed by hand.

    The routes stay where the map put them. What changes is what a player crosses:
    an 8.8 m passage that arrives in a concourse, an arched Corbin room on John St,
    a low glass pavilion on Dey St, a sunken brick Maiden Lane entry, and marble
    building passages at William St. The other stairs stay sidewalk stairs."""
    def tsign(pp, x, d, h, row, w, back=None, hh=.48, up=None):
        for r, P, U in ((row, (x - w / 2, d, h), (w, 0, 0)), (back, (x + w / 2, d + .06, h), (-w, 0, 0))):
            if r is None: continue
            pp.quad(P, U, (0, 0, hh), 'fs_dey_signs', ((0, (r + 1) / 16), (1, 0), (0, -1 / 16)), 42)
        pp.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 14)
        if up and up > h + hh:
            for q in (-w / 2 + .3, w / 2 - .3): pp.tube((x + q, d + .03, h + hh), 'h', .011, up - h - hh, 'steel', 5, 10)
    # ---- Dey St passage and its concourse
    room, z = room_of('dey'), 5.; clear = CLEAR['dey']; first = len(room.q)
    # Single tubes at a slant, each on its own. The walks show short fittings with gaps
    # between their ends over the whole width, alternating which way they lean, and a
    # dark ceiling round them. Joining them point to point made long bright lines from
    # wall to wall, which is a different ceiling and lit the walls first.
    for i, x in enumerate(np.arange(-190.4, -129., 2.4)):
        x = float(x); centers = (-3., 0., 3.) if x < -150. else (-4.1, -1.35, 1.35, 4.1)
        for j, c in enumerate(centers):
            way = 1. if (i + j) % 2 else -1.; a = (x - .65, -44. + c - way * .85); b = (x + .65, -44. + c + way * .85)
            if in_shaft(*a) or in_shaft(*b) or in_shaft(x, -44. + c): continue
            room.rod((*a, z + clear - .095), (*b, z + clear - .095), .068, 'fs_charcoal', 7, 8)
            room.rod((*a, z + clear - .16), (*b, z + clear - .16), .034, 'lamp', 7, 8)
            for p in (a, b): room.tube((*p, z + clear - .14), 'h', .018, .12, 'steel', 5, 8)
    OVERHEAD.append((room, first, len(room.q)))
    # Shuttered retail boxes stand proud of both walls, with dark screens between them.
    # Nothing stands in the middle: the invented column row changed how the passage walks.
    for x, d, sg in ((-178., -39.6, 1), (-166., -39.6, 1), (-172., -48.4, -1), (-160., -48.4, -1)):
        q = Place(room, x, d, z, 0 if sg < 0 else math.pi)
        q.box(-2.7, 2.7, 0, .55, 0, 2.55, 'fs_charcoal', .8, 'd-', 14)
        q.quad((2.55, .57, .12), (-5.1, 0, 0), (0, 0, 2.18), 'fs_shutter', ((0, 1), (4, 0), (0, -1)), 24)
        q.box(-2.7, 2.7, .48, .62, 2.38, 2.62, 'brushed', .7, 'h+h-', 10)
        for o in (-2.7, 0., 2.7): q.box(o - .06, o + .06, .50, .62, 0, 2.62, 'brushed', .6, 'h+h-', 10)
        PLAN.block('dey', q.area(-2.75, 2.75, 0, .66), 0.)
    for i, x in enumerate((-184., -156.)):
        room.quad((x - 1.4, -39.55, z + .82), (2.8, 0, 0), (0, 0, 1.34), 'fs_glow_ads', (((i * 2) % 6 / 6, 1), (1 / 6, 0), (0, -1)), 34)
        room.quad((x + 7.4, -48.45, z + .82), (-2.8, 0, 0), (0, 0, 1.34), 'fs_glow_ads', (((i * 2 + 3) % 6 / 6, 1), (1 / 6, 0), (0, -1)), 34)
    # The stopped elevator beside the headhouse stair, gated like every elevator here
    glass_box_at(room, 'dey', -181.5, -47.1, z, w=2.6, deep=2.2, h=2.62, gate=-1)
    tsign(Place(room, -181.5, -45.6, z, 0.), 0, 0, 2.30, 8, 3.4, back=8, up=clear - .05)
    tsign(Place(room, -174., -44., z, -math.pi / 2), 0, 0, 2.42, 9, 4.4, back=1, up=clear - .05)
    # A concourse at the Fulton end: columns clear of the gate lanes, lit shops and
    # screens, a booth and machines beside fare control, and a change of light.
    for x, d in ((-149., -41.), (-149., -47.), (-134., -40.5)):
        q = Place(room, x, d, z, 0.); q.tube((0, 0, 0), 'h', .34, clear, 'fs_column_steel', 20, 22)
        q.tube((0, 0, 0), 'h', .42, .10, 'fs_charcoal', 20, 10); PLAN.block('dey', q.area(-.4, .4, -.4, .4), 0.)
    shopfront(Place(room, -146., -49.9, z, 0.), 7., 2, 2.7, ('dey',))
    shopfront(Place(room, -132., -49.9, z, 0.), 6., 0, 2.7, ('dey',))
    for i, x in enumerate((-147., -133.)):
        room.quad((x - 1.6, -38.05, z + .78), (3.2, 0, 0), (0, 0, 1.5), 'fs_glow_ads', (((i * 3 + 1) % 6 / 6, 1), (1 / 6, 0), (0, -1)), 36)
        Place(room, x, -38.0, z, 0.).box(-1.68, 1.68, -.04, .04, .70, 2.36, 'dark', .8, 'd-', 10)
    prop(Place(room, -143.5, -48.6, z, 0.), 'booth', 0, 0, 'dey', foot=(2.6, 1.7))
    for x in (-146.5, -145.4):
        q = Place(room, x, -38.7, z, math.pi); prop(q, 'machine', 0, 0, 'dey'); PLAN.block('dey', q.area(-.5, .5, -.35, .35), .03)
    for x, d in ((-152., -46.), (-136., -47.5), (-188., -41.)): prop(Place(room, x, d, z, 0.), 'bin', 0, 0, 'dey', foot=(.6, .6))
    # Entry faces the passage, Exit faces the paid concourse. The fence already runs
    # past both walls and the north wall is blocked, so the gates are the only way.
    tsign(Place(room, -141.2, -44., z, -math.pi / 2), 0, 0, 2.18, 0, 5.2, back=1, hh=.52, up=clear - .04)
    tsign(Place(room, -152., -44., z, -math.pi / 2), 0, 0, 2.42, 9, 4.4, back=13, up=clear - .05)
    # The closed Cortlandt end stays closed, with bars in front of a shutter
    p = Place(room, -191.6, -44., z, -math.pi / 2)
    p.quad((4.4, 0, .05), (-8.8, 0, 0), (0, 0, 2.9), 'fs_shutter', ((0, 1), (6, 0), (0, -1)), 22)
    p.box(-4.5, 4.5, -.10, .02, 2.95, 3.25, 'fs_charcoal', .8, 'h+h-', 12); PLAN.block('dey', p.area(-4.5, 4.5, -.5, .15), 0.)   # the ring runs .4 m past the shutter, and no route goes there

    # ---- entrances. Local street frame: x across the stair, d up it, street at zero.
    def local(n):
        st = STAIR[n]; room = room_of(n)
        return st, st.upper, room, Place(room, *st.f, S.STREET, math.atan2(-st.u[0], st.u[1]))
    def arch(q, d, half, base, mat='fs_corbin_wall', trim='fs_charcoal'):
        # Stone arch trim over an opening, with imposts where it springs
        pts = [(half * math.cos(t), base + half * math.sin(t)) for t in np.arange(0, math.pi + .01, math.pi / 14)]
        for (a, za), (b, zb) in zip(pts, pts[1:]): q.rod((a, d, za), (b, d, zb), .11, trim, 8, 10)
        for s in (-1, 1): q.box(s * half - .16, s * half + .16, d - .12, d + .12, base - .14, base + .08, trim, .6, 'h+h-', 10)
    def room_shell(q, out, ln, half, mat, h=3.6, ceil='fs_ceiling_new', back=3.5):
        # The street front stands open for its whole width. Away spots sit to both sides of
        # these entrances, so the crowd really does cross nearly all of the front; a narrow
        # doorway drawn in stone or glass would only put people through the parts beside it.
        for s in (-1, 1):
            q.box(s * half - .10, s * half + .10, ln - back, ln + 3.0, 0, h, mat, 1.2, 'h-', 18)
            PLAN.block(out, q.area(s * half - .14, s * half + .14, ln - .2, ln + 3.0), 0.)
        q.box(-half, half, ln + 2.9, ln + 3.1, 2.62, h, mat, 1.2, 'h+h-', 14)
        if ceil: q.quad((-half, ln + 3.0, h), (2 * half, 0, 0), (0, -back - 3.0, 0), ceil, ((0, 0), (2 * half / 3, 0), (0, (back + 3) / 3)), 18)
    def circles(q, d, h, w=5.0):
        q.box(-w / 2 - .08, w / 2 + .08, d - .05, d + .05, h - .06, h + .56, 'dark', .7, 'h+h-', 10)
        q.quad((w / 2, d - .07, h), (-w, 0, 0), (0, 0, .50), 'fs_totem', ((0, 1), (1, 0), (0, -1)), 30)
    def totem(q, out, x, d):
        q.tube((x, d, 0), 'h', .05, 3.4, 'dark', 10, 10)
        for s in (-1, 1): q.quad((x + s * .34, d + s * .035, .5), (-s * .68, 0, 0), (0, 0, 2.8), 'fs_totem', ((0, 1), (1, 0), (0, -1)), 24)

    # Corbin Building: an arched stone room at the top of the John St flight, open
    # to the street, a plaque, and route signs. The hall behind it stays new.
    st, out, room, q = local('ex_corbin'); ln = st.ln
    room_shell(q, out, ln, 3.4, 'fs_corbin_wall', 3.9)
    plate(q, -3.3, 3.3, ln - .2, ln + 3.0, .012, 'fs_soft_dey', den=22)
    for d in (ln - 2.6, ln + .6):
        for s in (-1, 1): q.box(s * 3.05 - .22, s * 3.05 + .22, d - .18, d + .18, 0, 3.1, 'fs_corbin_wall', 1.0, 'h-', 14)
        arch(q, d, 3.05, 1.05)
    q.box(-3.4, 3.4, ln - 3.6, ln - 3.4, 1.15, 3.9, 'fs_corbin_wall', 1.0, '', 16)   # stone brow over the flight, or the room opens onto generic towers
    for x, d in ((-1.6, ln + 1.2), (1.6, ln + 1.2), (0., ln - 1.4)):
        q.tube((x, d, 3.82), 'h', .30, .08, 'fs_charcoal', 14, 10); disc(Place(room, *q.put(x, d)[:2], S.STREET + 3.80, 0.), 0, 0, 0, .25, 'lamp', 14, 8)
    q.quad((-3.28, ln + 2.2, 1.15), (0, -1.5, 0), (0, 0, 1.12), 'fs_plaque', ((0, 1), (1, 0), (0, -1)), 30)
    q.quad((3.28, ln + .7, 1.15), (0, 1.5, 0), (0, 0, 1.12), 'fs_plaque', ((0, 1), (1, 0), (0, -1)), 30)
    for s in (-1, 1):   # old arched niches low in the side walls
        for d in (ln - 1.2, ln + 1.8):
            q.box(s * 3.28 - .05, s * 3.28 + .05, d - .55, d + .55, .18, 1.05, 'dark', .7, 'h+h-', 10)
    for d in (ln - 2.2, ln - .4, ln + 1.2, ln + 2.6): lamp(q, 0, d, 3.62, 3.9, True, 3.6)
    for s in (-1, 1):
        for d in (ln - 1.0, ln + 1.4): q.box(s * 3.22 - .07, s * 3.22 + .07, d - .38, d + .38, 2.30, 2.52, 'lamp', 1, '', 8)
    tsign(q, 0, ln + 2.75, 2.78, 3, 4.6, back=2, hh=.48)
    totem(q, out, 2.6, ln + 3.8)
    # a stopped glass elevator in the south concourse strip the route crosses
    glass_box_at(room_of('center_hall'), 'center_hall', -117.5, -31.5, 10.8, w=2.5, deep=2.2, h=2.62, gate=-1)

    # Dey St headhouse: a low glass pavilion with a slanted roof on dark steel. The
    # stair climbs into it and its far end stands open, not a green rail mouth.
    st, out, room, q = local('ex_dey'); ln = st.ln
    for s in (-1, 1):
        glass_wall(room, tuple(q.put(s * 3.0, ln - 4.5)[:2]), tuple(q.put(s * 3.0, ln + 3.0)[:2]), S.STREET + .10, S.STREET + 3.0)
        q.box(s * 3.0 - .12, s * 3.0 + .12, ln - 4.5, ln + 3.0, 0, .16, 'fs_charcoal', .8, 'h-', 12)
        PLAN.block(out, q.area(s * 3.0 - .14, s * 3.0 + .14, ln - .2, ln + 3.0), 0.)
        for d in np.arange(ln - 4.5, ln + 3.1, 1.5): q.box(s * 3.0 - .06, s * 3.0 + .06, float(d) - .06, float(d) + .06, 0, 3.25, 'fs_charcoal', .6, 'h+h-', 12)
        q.box(s * 3.0 - .07, s * 3.0 + .07, ln - 4.5, ln + 3.0, 1.55, 1.66, 'fs_charcoal', .7, 'h+h-', 10)
    # slanted glass roof, high at the street end, with steel mullions both ways
    q.quad((-3.15, ln - 4.7, 3.05), (6.3, 0, 0), (0, 7.9, .95), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
    q.quad((3.15, ln - 4.7, 3.05), (-6.3, 0, 0), (0, 7.9, .95), 'glass', ((0, 1), (1, 0), (0, -1)), 8)
    for x in np.arange(-3.15, 3.2, .9): q.rod((float(x), ln - 4.7, 3.08), (float(x), ln + 3.2, 4.03), .045, 'fs_charcoal', 7, 10)
    for d in np.arange(ln - 4.7, ln + 3.3, 1.32):
        h = 3.08 + (float(d) - ln + 4.7) / 7.9 * .95; q.rod((-3.15, float(d), h), (3.15, float(d), h), .045, 'fs_charcoal', 7, 10)
    q.box(-3.0, 3.0, ln + 2.9, ln + 3.1, 2.62, 3.05, 'fs_charcoal', .8, 'h+h-', 12)   # open front, for the same reason as room_shell
    q.box(-3.0, 3.0, ln - 4.6, ln - 4.4, 2.35, 3.15, 'glass', .5, '', 8)
    q.box(-3.0, 3.0, ln - 4.65, ln - 4.35, 3.05, 3.22, 'fs_charcoal', .8, '', 12)
    tsign(q, 0, ln - 4.25, 2.45, 1, 4.4, back=3, hh=.48)
    plate(q, -2.9, 2.9, ln - .2, ln + 3.0, .012, 'fs_soft_dey', den=22)
    for d in (ln - 1.5, ln + 1.2): q.box(-1.5, 1.5, d - .09, d + .09, 2.98, 3.06, 'lamp', 1, 'h+', 8)
    tsign(q, 0, ln + 2.72, 2.72, 3, 4.6, back=1, hh=.48)
    totem(q, out, 2.5, ln + 3.8)

    # Maiden Lane: sunken brick and cream tile, checked stone, wall lamps and piers.
    # The entry is open to the sky at the top, the way the walk finds it.
    st, out, room, q = local('ex_maiden'); ln = st.ln
    plate(q, -3.4, 3.4, ln - .2, ln + 4.0, .014, 'fs_checked', den=24, tile=2.25)
    for s in (-1, 1):
        q.box(s * 2.9 - .12, s * 2.9 + .12, ln - 4.0, ln + 3.2, 0, 2.2, 'fs_maiden_wall', 1.2, 'h-', 18)
        PLAN.block(out, q.area(s * 2.9 - .16, s * 2.9 + .16, ln - .2, ln + 3.2), 0.)
        for d in (ln - 3.2, ln - .4, ln + 2.8):
            q.box(s * 2.9 - .34, s * 2.9 + .34, d - .34, d + .34, 0, 3.3, 'fs_william_brick', 1.0, 'h-', 16)
            q.box(s * 2.9 - .42, s * 2.9 + .42, d - .42, d + .42, 3.3, 3.5, 'fs_maiden_wall', .8, 'h-', 12)
            if d > ln - 1:
                q.rod((s * 2.55, d, 2.45), (s * 2.25, d, 2.62), .018, 'dark', 6, 8)
                q.tube((s * 2.22, d, 2.42), 'h', .20, .34, 'lamp', 12, 10)   # the bright globes in the walk, big enough to light the sunken entry
    for s in (-1, 1):   # planters by the entry, off the walking line
        q.box(s * 2.35 - .42, s * 2.35 + .42, ln + 3.65, ln + 4.05, 0, .55, 'dark', .7, 'h-', 10)
        q.tube((s * 2.35, ln + 3.85, .5), 'h', .34, .75, 'grass', 12, 10)
    tsign(q, 0, ln + 3.0, 2.72, 4, 4.0, back=5, hh=.48)
    # checked floor and brick piers at the foot too, or the room only exists upstairs
    room, z = room_of('lex_south_east'), S.LEX; q = Place(room, 0, 0, z, 0.)
    plate(q, -165., -160.2, -124.5, -111.5, .012, 'fs_checked', den=24, tile=2.25)
    for d in (-123., -118., -113.):
        q.box(-160.4, -159.7, d - .35, d + .35, 0, 3.0, 'fs_william_brick', 1.0, 'h-', 16)
    glass_box_at(room, 'lex_south_east', -161.5, -112.5, z, w=2.4, deep=2.0, h=2.62, gate=1)
    tsign(Place(room, -162., -118., z, -math.pi / 2), 0, 0, 2.35, 4, 4.0, back=14, up=CLEAR['lex_south_east'] - .04)

    # William St building passages: pale marble, closed shop shutters, and a stone
    # front at the street. John St carries the full treatment; Fulton St shares it.
    room, z = room_of('william_john_lobby'), S.WILL_MEZZ; q = Place(room, 0, 0, z, 0.)
    plate(q, 134., 138.8, -80., -64., .012, 'fs_marble_wall', den=22)
    for d, sg in ((-64.1, 1), (-79.9, -1)):
        q.quad((134. if sg > 0 else 145.5, d, .05), (sg * 11.5, 0, 0), (0, 0, 2.55), 'fs_marble_wall', ((0, 1), (2.6, 0), (0, -1)), 24)
        for x in (137., 142.):
            q.quad((x - sg * 1.7, d + sg * .06, .18), (sg * 3.4, 0, 0), (0, 0, 2.05), 'fs_shutter', ((0, 1), (3, 0), (0, -1)), 22)
    shut_line(('william_john_lobby',), (134., -79.9), (145.5, -79.9))   # the south marble wall and its shutters stand 2 m inside the lobby floor, and no route crosses them; the north one is on the edge
    tsign(Place(room, 138., -72., z, -math.pi / 2), 0, 0, 2.25, 7, 4.4, back=6, up=CLEAR['william_john_lobby'] - .03)
    room = room_of('william_fulton_lobby'); q = Place(room, 0, 0, z, 0.)
    plate(q, 122., 126., 9., 23., .012, 'fs_marble_wall', den=22)
    for d, sg in ((22.9, -1), (9.1, 1)):
        q.quad((122. if sg > 0 else 134., d, .05), (sg * 12., 0, 0), (0, 0, 2.55), 'fs_marble_wall', ((0, 1), (2.7, 0), (0, -1)), 24)
    for n, row, back in (('ex_william_john', 6, 7), ('ex_william_fulton', 6, 6), ('ex_william_fulton_south', 6, 6)):
        st, out, room, q = local(n); ln = st.ln
        plate(q, -3.2, 3.2, ln - .2, ln + 3.4, .014, 'fs_marble_wall', den=22)
        for s in (-1, 1):
            q.box(s * 2.8 - .14, s * 2.8 + .14, ln - 3.6, ln + 3.0, 0, 1.15, 'fs_marble_wall', 1.0, 'h-', 16)
            PLAN.block(out, q.area(s * 2.8 - .18, s * 2.8 + .18, ln - .2, ln + 3.0), 0.)
            q.box(s * 2.8 - .20, s * 2.8 + .20, ln - 3.6, ln + 3.0, 1.15, 1.28, 'fs_charcoal', .8, 'h-', 12)
        q.box(-2.8, 2.8, ln + 2.9, ln + 3.15, 2.72, 3.55, 'fs_charcoal', .9, 'h+h-', 14)
        tsign(q, 0, ln + 2.78, 2.82, row, 4.2, back=back, hh=.48)
        totem(q, out, 2.4, ln + 3.8)

    # Nassau St stays a sidewalk stair, but its foot gets the shuttered building
    # passage the walk comes through rather than bare tile.
    room, z = room_of('jz_south_hall'), S.JZ_SOUTH; q = Place(room, 0, 0, z, 0.)
    for x in (26.5, 29.2):
        q.quad((x, 8.44, .15), (2.2, 0, 0), (0, 0, 2.2), 'fs_shutter', ((0, 1), (2, 0), (0, -1)), 22)
    tsign(Place(room, 27.8, 5.5, z, 0.), 0, 0, 2.30, 10, 4.2, back=11, up=CLEAR['jz_south_hall'] - .04)

def hall_detail():
    # lower concourse shops, which is where the retail really is
    room = room_of('mezz_west'); z = HIGH['mezz_west'](-128, -40)
    shopfront(Place(room, -121., -43.9, z, 0.), 8., 0, 2.55, ('mezz_west', 'dey'))   # no shop at -133: it stood across the Dey St route, and shortest and crowd routes crossed it from end to end
    william_detail(); downtown_detail(); underpass_detail(); ac_detail(); broad_detail(); dey_detail()
    # glass doors between the uptown 4 5 and the concourse, open in the middle where people walk
    room = room_of('center_hall'); z = HIGH['center_hall'](-150, -13)
    for x, c, w in ((-150.5, -13., 7.), (-149.5, -1., 4.)):
        keep = w - 3.0
        for sg in (-1, 1):
            a, b = c + sg * keep / 2, c + sg * w / 2; a, b = sorted((a, b))
            glass_wall(room, (x, a), (x, b), z + .08, z + 2.62)
            q = Place(room, x, (a + b) / 2, z, 0.); q.box(-.05, .05, -(b - a) / 2, (b - a) / 2, 0, .10, 'brushed', .6, 'h-', 10)
            for d in (a + .06, (a + b) / 2, b - .06): Place(room, x, d, z, 0.).box(-.055, .055, -.055, .055, 0, 2.72, 'brushed', .5, 'h+h-', 10)
            for zone in ('lex_up', 'center_hall'): PLAN.block(zone, [(x - .07, a), (x + .07, a), (x + .07, b), (x - .07, b)], 0.)
        q = Place(room, x, c, z, 0.); q.box(-.09, .09, -w / 2 - .2, w / 2 + .2, 2.62, 2.92, 'brushed', .8, 'h+h-', 12)
        for sg in (-1, 1):   # leaves flat against the fixed glass, the glass_run convention; swung diagonally, the north leaf stood in a crowd route
            glass_wall(room, (x + .12, c + sg * keep / 2), (x + .12, c + sg * (keep / 2 + math.hypot(1.15, .55))), z + .08, z + 2.55)
    # bronze and granite at the old downtown 4 5, in the spans the passages do not use
    n = 'lex_down'; p, ln, w, track = FRAME[n]; back = -track * w / 2; spans = [(138., ln - 2.)]
    for a, b in back_openings(n, p, back, ln): spans = cut_spans(spans, a - 1., b + 1.)
    for a, b in spans:
        if b - a < 4: continue
        face = back + (.16 if back < 0 else -.16)
        p.quad((face, a if back < 0 else b, .04), (0, (b - a) * (1 if back < 0 else -1), 0), (0, 0, 2.42), 'fs_bronze', ((0, 1), ((b - a) / 3, 0), (0, -1)), 26)
        for q in np.arange(a + 1.5, b, 3.): p.box(*sorted((back, face + (.06 if back < 0 else -.06))), float(q) - .07, float(q) + .07, 0, 2.55, 'fs_bronze', .7, 'h+h-', 10)
hall_detail()

placed = []
for n in HALLS:
    if sloped(n) or n in HAND_HALLS or n in CENTER_HALLS: continue
    kinds, k = (QUIET if 'passage' in n or 'underpass' in n or 'dey' in n else KINDS), len(n)
    for a, u, s, t in STRETCHES[n]:
        inn = (u[1], -u[0])
        for at_ in np.arange(s + 1.6, t - 1.2, 5.2 if kinds is KINDS else 8.5):
            name = kinds[k % len(kinds)]; k += 1; w, off = WIDE[name]
            if at_ - w / 2 < s + .25 or at_ + w / 2 > t - .25:
                if t - s < w + .5 or at_ > s + 2: continue
                at_ = (s + t) / 2
            q = (a[0] + u[0] * at_, a[1] + u[1] * at_); front = (q[0] + inn[0] * (off + .8), q[1] + inn[1] * (off + .8))
            if not on_floor(n, front) or near_stair(n, *q, .7) or near_line(n, q) or any(math.dist(q, m) < 3.4 for m in mouths(n)) or any(math.dist(q, o) < 4.2 for o in placed): continue
            for o in (0., 1.05, -1.05) if name == 'machine' and s + .8 < at_ - 1.05 and at_ + 1.05 < t - .8 else (0.,):
                c = (q[0] + u[0] * o, q[1] + u[1] * o); place = Place(room_of(n), c[0] + inn[0] * off, c[1] + inn[1] * off, HIGH[n](*c), math.atan2(inn[0], -inn[1])); prop(place, name, 0, 0, n)
                if name in ('machine', 'newspaper_rack'): PLAN.block(n, place.area(-w / 2, w / 2, -.35, .35), .05)
            placed.append(q)
for i, (n, x, d) in enumerate(COLUMNS):
    room, h = room_of(n), HIGH[n](x, d)
    if i % 5 == 2: prop(Place(room, x, d, h, 0.), 'dome_cam', .35, 0, n, h=CLEAR[n] - .06)
    name = 'bin' if i % 4 == 0 else 'help' if i % 17 == 8 else 'info_totem' if i % 23 == 11 else None
    if name and on_floor(n, (x + .62, d)) and not near_stair(n, x + .62, d, 2.5) and not near_line(n, (x + .62, d)): prop(Place(room, x, d, h, 0.), name, .62, 0, n, foot=(.6, .6) if name == 'bin' else (.4, .6))

# ---- trains. Eight berths, one per track, and the services take turns on a berth the way the Times Sq
# expresses do, because the cars of a berth share their measurements even when the kinds differ. Services
# and destinations come from map/nyc/subway.json at these four stops in the 5 to 6 pm hour, and the bound
# words come from the station's own labels there. The Z runs both ways here, which Gabe asked for: in the
# real timetable it is a rush hour skip-stop in the peak direction only, so an evening Z to Broad St is
# the one deliberate piece of rush hour service the game adds. Permanent signs already say J Z either
# way, so nothing on a wall has to change, and the Jamaica train still drives north up Nassau St first.
BLUE, RED, GREEN, BROWN, WHITE = '0039A6', 'EE352E', '009952', '8E5C33', '#FFFFFF'
ROW = [0]
def T(l, c, to, way, cars):
    ROW[0] += 1; return (l, '#' + c, 'circle', WHITE, to.replace(' ', '_'), way.replace(' ', '_'), ROW[0] - 1, cars)
SERV = {
    'ac/uptown': [T('A', BLUE, 'Inwood-207 St', 'Uptown', 'r160'), T('C', BLUE, '168 St', 'Uptown', 'r160')],
    'ac/brooklyn': [T('A', BLUE, 'Far Rockaway-Mott Av', 'Brooklyn', 'r160'), T('C', BLUE, 'Euclid Av', 'Brooklyn', 'r160')],
    'william/uptown': [T('2', RED, 'Wakefield-241 St', 'Uptown', 'r142'), T('3', RED, 'Harlem-148 St', 'Uptown', 'r62')],
    'william/brooklyn': [T('2', RED, 'Flatbush Av', 'Brooklyn', 'r142'), T('3', RED, 'New Lots Av', 'Brooklyn', 'r62')],
    'lex_down/downtown': [T('4', GREEN, 'Crown Hts-Utica Av', 'Downtown', 'r142'), T('5', GREEN, 'Flatbush Av', 'Downtown', 'r142')],
    'lex_up/uptown': [T('4', GREEN, 'Woodlawn', 'Uptown', 'r142'), T('5', GREEN, 'Eastchester-Dyre Av', 'Uptown', 'r142')],
    'jz_south/broad': [T('J', BROWN, 'Broad St', 'Downtown', 'r160'), T('Z', BROWN, 'Broad St', 'Downtown', 'r160')],
    'jz_north/jamaica': [T('J', BROWN, 'Jamaica Center', 'Brooklyn & Queens', 'r160'), T('Z', BROWN, 'Jamaica Center', 'Brooklyn & Queens', 'r160')],
}
# Islands keep right-hand running in their own frame, whichever way the centreline runs, so the edge and
# the driving direction share a sign. A side platform takes its edge from the map's track side instead.
BERTHS = [('ac/brooklyn', 1, 1, 14), ('ac/uptown', -1, -1, 11), ('william/uptown', 1, 1, 13), ('william/brooklyn', -1, -1, 12),
    ('lex_down/downtown', S.PLATFORMS['lex_down'][5], -1, 16), ('lex_up/uptown', S.PLATFORMS['lex_up'][5], 1, 15),
    ('jz_south/broad', S.PLATFORMS['jz_south'][5], -1, 8), ('jz_north/jamaica', S.PLATFORMS['jz_north'][5], 1, 9)]
cars_room = Room(.2)   # stand-ins, so the light knows a train is in
for name, edge, drives, busy in BERTHS:
    stop = name.split('/')[0]; p, ln, w, _ = FRAME[stop]; cars, kind = CARS_OF[stop]; zone = 'tr_' + name.replace('/', '_')
    if not edge: raise SystemExit(f'{stop} gives no track side for {name}')
    r = train(p, name, edge * w / 2, -edge, ln, kind, drives, zone, ('Fulton_St', stop), SERV[name], cars)
    lit_train(cars_room, r, kind, cars)
    doors = sum(text.startswith(f'door {name} ') for text, *_ in PLAN.after)
    if doors != cars * len(CARS[kind][2]): raise SystemExit(f'{name} kept {doors} doors for {cars} cars on a {ln:.1f} m platform')
    PLAN.after.append((f'goal {name.replace("/", "_")} {busy} train {name}', stop, 0., 0.)); NEXT.append((stop, zone)); PIECE_OF[zone] = PIECE_OF[stop]

# ---- signs. The map writes the boards, because the real wording is the game here, and the builder hangs
# them: over a stair foot or top, over the lane going your way on an escalator bank, or at a choice in a
# hall. Exit boards and platform names are the builder's own, above and here.
def hang(n, x, d, angle, front, back=None, w=2.8):
    make = lambda f: long_board(w, *f[0], to=[(a, tuple(q)) for a, q in f[1]]) if f else None
    sign(Place(room_of(n), x, d, HIGH[n](x, d), angle), 0, 0, make(front) if isinstance(front, tuple) and front and isinstance(front[0], (tuple, list)) else front,
        make(back), CLEAR[n] - .08, min(2.05, CLEAR[n] - .62), n, w)
for n, st in STAIR.items():
    if n in EXIT:
        label = EXIT[n][0]; q = st.p.put(0, -.45)
        hang(st.lower, q[0], q[1], math.atan2(-st.u[0], st.u[1]), long_board(3.1, '^', 'Exit', label), None, 3.1)
for entry in getattr(S, 'SIGNS', ()):
    if entry[0] == 'hall':
        _, n, at, toward_, w, front, back = entry; f = (toward_[0] - at[0], toward_[1] - at[1])
        hang(n, at[0], at[1], math.atan2(-f[0], f[1]), front, back, w)
    elif entry[0] in ('foot', 'top'):
        which, n, w, front, back = entry; st = STAIR[n]; lanes = ESC_LANES.get(n)
        if which == 'foot':
            x = sum(next(q for q in lanes if q[2] == 'up')[:2]) / 2 if lanes else 0; q = st.p.put(x, -.45)
            hang(st.lower, q[0], q[1], math.atan2(-st.u[0], st.u[1]), front, back, w)
        else:
            down = [q for q in lanes or () if q[2] == 'down']; x = sum(down[0][:2]) / 2 if down else sum(lanes[-1][:2]) / 2 if lanes else 0
            q = st.p.put(x, st.ln + .3); hang(st.upper, q[0], q[1], math.atan2(st.u[0], -st.u[1]), front, back, w)
    else: raise SystemExit(f'a sign starts with hall, foot or top, not {entry[0]!r}')

# Entry faces the unpaid side and Exit faces the paid side. The kit's front face looks south,
# so the north and south lines take the two boards in opposite orders.
for x, d, front, back in ((-131., 3., long_board(4.4, 'Exit', '|', 'Fulton Center'), long_board(4.4, 'Entry', '(ACJZ2345)')),
        (-132., -27., long_board(4.4, 'Entry', '(ACJZ2345)'), long_board(4.4, 'Exit', '|', 'John St'))):
    sign(Place(room_of('center_hall'), x, d, HIGH['center_hall'](x, d), 0.), 0, 0, front, back, 5.0, 2.55, None, 4.4)

# The kit hardcodes a few names (hanging signs, column plates, wall tablets, stair aprons, cream beams).
# This station owns all of them, so they take fs_ names here rather than the kit changing under the other
# two stations. The sign sheet holds thirty-two rows where the kit's v expects sixty-four, so v doubles.
OWN = {'sign_board': 'fs_signs', 'plates': 'fs_plates', 'tablets': 'fs_tablets', 'notice': 'fs_notice', 'floor_tile': 'fs_floor', 'wall_plain': 'fs_hall_wall', 'ceiling_us': 'fs_ceiling', 'ceiling_mezz': 'fs_ceiling', 'cream': 'fs_cream'}
for r in ROOMS.values():
    for i, (P, U, W, m, uv, den) in enumerate(r.q):
        star = m.endswith('*'); base = m.rstrip('*')
        if base in OWN:
            if base == 'sign_board': uv = [V(q[0], q[1] * 2) for q in uv]
            r.q[i] = (P, U, W, OWN[base] + ('*' if star else ''), uv, den)

# ---- write it down
zones = PLAN.names; link = {z: {z} for z in zones}
for a, b in NEXT: link[a].add(b); link[b].add(a)
OPEN = [[z for z in S.PLATFORMS if PLAN.sheet[z] == s] for s in {PLAN.sheet[z] for z in S.PLATFORMS}]
for z in zones: PLAN.sees.append([z, *sorted(set().union(*(link[y] for y in link[z]), *(o for o in OPEN if z in o)) - {z})])
# A street box is only for its own stair. Two hops otherwise drew a neighbouring exit's roads and
# towers across the Fulton Center well, which is where the building fronts inside came from.
PLAN.sees = [[z, *(y for y in rest if y in link[z] or (y not in EXIT and not y.startswith('up_')))] for z, *rest in PLAN.sees]
PIECES = {n: (r, [z for z in zones if PIECE_OF[z] == n]) for n, r in ROOMS.items()}
GOALS = {n.replace('/', '_') for n, *_ in BERTHS} | set(EXIT)
for trip in getattr(S, 'TRIPS', ()):
    if len(trip) != 2 or any(g not in GOALS for g in trip): raise SystemExit(f'trip {trip} names a goal the plan does not have. Goals are {sorted(GOALS)}')
print(len(zones), 'zones:', len(RING), 'rooms,', len(STAIR), 'stairs and exits,', len(EXIT), 'streets,', len(BERTHS), 'trains,', len(LINK), 'links for free,', len(BOARDS), 'boards', flush=True)
if len(BOARDS) > 64 or len(zones) > 128: raise SystemExit(f'{len(BOARDS)} boards and {len(zones)} zones; the sign sheet holds 64 and the plan 128')
os.makedirs(OUT, exist_ok=True); PLAN.pack()
LEVEL = {}
for n, (r, zs) in PIECES.items():
    own = [z for z in zs if z in RING]
    if own: LEVEL[n] = sum(HIGH[z](sum(q[0] for q in RING[z]) / len(RING[z]), sum(q[1] for q in RING[z]) / len(RING[z])) for z in own) / len(own)
hard = getattr(S, 'HARD', None)
head = ([f'hard {hard[0]} {hard[1]} {hard[2]}'] if hard else []) + [f'trip {a} {b}' for a, b in getattr(S, 'TRIPS', ())]
PLAN.write(OUT + '/fulton_st.plan', head + [f'shine {n} {h:.2f} 4.8 3.2 3.2 1.6 1.6 .16 .16' if 'center' in n or n == 'fs_mezz_west' else f'shine {n} {h:.2f} 2.8 6 6 3 3 1.0 .07' for n, h in sorted(LEVEL.items())]   # Center lamps are small round discs high over slate, not station tubes
    +     [f'piece {n} {" ".join(z)}' for n, (_, z) in PIECES.items()] +
    [f'car {n} {c[0]} {c[1]} ' + ' '.join(map(str, c[2])) for n, c in CARS.items()] +
    [f'chair {n} {x:.3f} {q:.3f} {a} {b}' for n in CARS for x, q, a, b in chairs(n)] +
    [f'place {z} {n.replace(" ", "_")}' for n, zs in getattr(S, 'PLACES', {}).items() for z in zs if z in zones])
# Distinct hop offsets and belt lines each ride in one byte in the engine, and either one wraps
# silently at 255. Count what the plan really says, the way the reader counts it.
_written = [l.split() for l in open(OUT + '/fulton_st.plan') if l.split()]
print(len({(l[5], l[6]) for l in _written if l[0] in ('hop', 'twin', 'onto')}), 'hop offsets and',
    sum(l[0] == 'belt' for l in _written), 'belt lines, of 255 each', flush=True)
json.dump(BOARDS, open(OUT + '/fulton_st_boards.json', 'w'))
print(len(BOARDS), 'boards,', len(BERTHS), 'trains,', {n: len(r.q) for n, (r, _) in PIECES.items()}, flush=True)
if SPP > 0: exec(open(HERE + '/fulton_st_light.py').read())
if SPP < 0:
    # Flat light and a flat people grid, for a quick look. Real samples go through fulton_st_light.py.
    grid_axes = ((1., 2., math.ceil(PLAN.size[0] / 2)), (1., 2., math.ceil(PLAN.size[1] / 2)), (.25, .75, 3))
    grid = (np.full((grid_axes[0][2] * 6 * grid_axes[1][2] * 3, 3), .52, 'f4'), *grid_axes)
    for i, (n, (r, _)) in enumerate(PIECES.items()):
        r.pack(1024); write(f'{OUT}/{n}.room', r, np.full((r.size[1], r.size[0], 3), .52, 'f4'), grid if i == 0 else None)
