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

# A piece for each group of platforms and one for each hall. Hall names may still move by a room or two,
# so nothing here knows the list of them, and a hall of its own keeps every room file well under the limit.
PIECE_OF = {'ac': 'fs_ac', 'william': 'fs_william', 'lex_down': 'fs_lex', 'lex_up': 'fs_lex', 'jz_south': 'fs_jz_south', 'jz_north': 'fs_jz_north'}
for n in RING: PIECE_OF.setdefault(n, 'fs_' + n)
for n, st in STAIR.items(): PIECE_OF[n] = 'fs_' + st.upper if n in EXIT else PIECE_OF[st.lower]
for n in EXIT: PIECE_OF[STAIR[n].upper] = 'fs_' + STAIR[n].upper
ROOMS = {n: Room(.32) for n in sorted(set(PIECE_OF.values()))}
room_of = lambda n: ROOMS[PIECE_OF[n]]
def clear_of(n):
    if n in getattr(S, 'CLEAR', {}): return S.CLEAR[n]
    if n in S.PLATFORMS: return {'ac': 3., 'william': 3.1, 'lex_down': 3.2, 'lex_up': 3.2}.get(n, 2.9)
    return 4. if 'center' in n else 3.2 if 'dey' in n else 2.6 if 'underpass' in n else 2.7 if 'passage' in n else 2.8
CLEAR = {n: clear_of(n) for n in RING}
# A stair only needs a hole where somebody on it would hit the slab. That is the mouth open_stairs works
# out in the kit, so the floor over the bottom of a flight stays floor, and the hole is exactly as wide
# as the shaft walls.
def mouth(st): return min(st.ln - 1., max(.2, (CLEAR[st.lower] - 1.98) / st.k))
OPENING = {n: (mouth(st), st.ln) for n, st in STAIR.items()}
stair_ring = lambda n, grow=0.: STAIR[n].p.area(STAIR[n].x0 - grow, STAIR[n].x1 + grow, OPENING[n][0], OPENING[n][1])
MAP_HOLES = {n: [[tuple(p[:2]) for p in h] for h in getattr(S, 'HOLES', {}).get(n, [])] for n in RING}
FLOOR_HOLES = {n: MAP_HOLES[n] + [stair_ring(k) for k, st in STAIR.items() if st.upper == n] for n in RING}
LID_HOLES = {n: [stair_ring(k) for k, st in STAIR.items() if st.lower == n] for n in RING}
near_stair = lambda n, x, d, room=0.: any(st.x0 - room < q[0] < st.x1 + room and -room < q[1] < st.ln + room for st in {**STAIR, **LINK}.values() if n in (st.lower, st.upper) for q in [st.p.back(x, d)])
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
HALL_WALLS, COLUMNS = {}, []

# What each part is made of: floor, wall, ceiling, columns. The old parts keep their white tile, blue
# columns at Broadway and William St and red on the J. Only the A C mezzanine gets its ceiling
# of triangular tubes, because the platforms have ordinary ceilings with pipes under them. The new parts get
# gray granite and glass. Hall names only choose among those, so a renamed hall still builds.
def look_of(n):
    known = {'ac': ('fs_floor', 'fs_ac_wall', 'fs_ceiling', 'fs_blue'), 'william': ('fs_floor', 'fs_william_wall', 'fs_ceiling', 'fs_blue'),
        'lex_down': ('fs_floor', 'fs_lex_wall', 'fs_ceiling', 'fs_blue'), 'lex_up': ('fs_floor', 'fs_lex_wall', 'fs_ceiling', 'fs_blue'),
        'jz_south': ('fs_floor', 'fs_jz_wall', 'fs_ceiling', 'fs_red'), 'jz_north': ('fs_floor', 'fs_jz_wall', 'fs_ceiling', 'fs_red')}
    if n in known: return known[n]
    if 'center' in n: return 'fs_granite', 'fs_center_wall', 'fs_center_ceiling', 'fs_charcoal'
    if 'dey' in n: return 'fs_granite', 'fs_dey_wall', 'fs_ceiling_new', 'fs_charcoal'
    if 'william' in n: return 'fs_hall_floor', 'fs_william_hall_wall', 'fs_ceiling_old', 'fs_blue'
    if 'lex' in n: return 'fs_hall_floor', 'fs_lex_hall_wall', 'fs_ceiling_old', 'fs_blue'
    if 'nassau' in n or 'jz' in n: return 'fs_hall_floor', 'fs_jz_hall_wall', 'fs_ceiling_old', 'fs_red'
    if n in ('mezz_west', 'mezz_east'): return 'fs_hall_floor', 'fs_mezz_wall', 'fs_dark_ceiling', 'fs_blue'
    if 'underpass' in n or 'passage' in n: return 'fs_hall_floor', 'fs_mezz_wall', 'fs_ceiling_old', 'fs_blue'
    return 'fs_hall_floor', 'fs_hall_wall', 'fs_ceiling_old', 'fs_cream'
LOOK = {n: look_of(n) for n in RING}
TABLET = {'ac': 0, 'william': 1, 'lex_down': 2, 'lex_up': 2, 'jz_south': 3, 'jz_north': 3}
# Which steel a hall has, how wide its columns are, how deep the beams hang and the bay they repeat on.
# The frame is the station's own, x east along Fulton St and d north, so the grid needs no turn of its own.
FACE = {n: (('round', .17, .30, 5.6, 'fs_charcoal') if 'center' in n or 'dey' in n else
    (None, .15, .28, 4.57, LOOK[n][3]) if 'passage' in n or 'underpass' in n else ('steel', .16, .36, 4.57, LOOK[n][3])) for n in RING if n not in S.PLATFORMS}
HALLS = [n for n in RING if n not in S.PLATFORMS]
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
        LOOK[n][1] if lo < 3.02 else 'fs_cream', 28, HIGH[n])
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
    _, _, deep, grid, mat = FACE[n]; f = Place(room, 0, 0, 0, 0.); first = len(room.q)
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
                f.box(a, b, d + .84, d + 1.10, h - drop - .07, h - drop - .03, 'fs_charcoal', 1.2, 'h+', 8)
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
    slab(room, [ring, *earlier, *FLOOR_HOLES[n]], lambda i: i[0] and not any(i[1:]), HIGH[n], LOOK[n][0], 0.)
    slab(room, [ring, *earlier, *LID_HOLES[n]], lambda i: i[0] and not any(i[1:]), lambda x, d, n=n: HIGH[n](x, d) + CLEAR[n], LOOK[n][2], 0., True, 26)
    overhead(n, room, ring, clear, earlier + LID_HOLES[n])
    PLAN.floor(n, ring, HIGH[n], holes=FLOOR_HOLES[n])
    for a, b, s, t in WALLS[n]:
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); wall_piece(n, room, a, u, s, t, 0, clear)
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
    if kind:
        for lx in np.arange(math.ceil(min(xs) / grid) * grid, max(xs), grid):
            for ld in np.arange(math.ceil(min(ds) / grid) * grid, max(ds), grid):
                x, d = float(lx), float(ld)
                if inside((x, d), ring) and not any(inside((x, d), r) for r in earlier) and all(beside(n, x + a, d + b) for a, b in ((2., 0), (-2., 0), (0, 2.), (0, -2.))) and not any(inside((x, d), h) for h in FLOOR_HOLES[n] + LID_HOLES[n]) and not near_stair(n, x, d, 2.6):
                    draw_column(Place(room, x, d, HIGH[n](x, d), 0.), clear, n, kind, wide, mat, int(abs(lx + ld)) % 2 if kind != 'round' else None,
                        int(abs(lx * 3 + ld)) % 4 if int(abs(lx + ld * 2)) % 6 == 2 else None); COLUMNS.append((n, x, d))
    lamps = 0
    for lx in np.arange((math.floor(min(xs) / grid) + .5) * grid, max(xs), grid):
        for ld in np.arange((math.floor(min(ds) / grid) + .5) * grid, max(ds), grid):
            for o in (-grid / 4, grid / 4):
                q = (float(lx + o), float(ld))
                if all(inside((lx + o + k, ld), ring) and not any(inside((lx + o + k, ld), r) for r in earlier + LID_HOLES[n]) for k in (-1.0, 0, 1.0)) and not near_stair(n, *q, .1):
                    lamp(Place(room, *q, HIGH[n](*q), 0.), 0, 0, clear - .28, clear, True, grid / 2 - .25); lamps += 1
    if not lamps:   # a narrow passage can slip between the bays, and it still needs light in it
        for x in np.arange(min(xs) + 2., max(xs), 4.):
            for d in np.arange(min(ds) + 1., max(ds), 1.5):
                if inside((x, d), ring) and not any(inside((x, d), r) for r in earlier + LID_HOLES[n]) and not near_stair(n, x, d, .1):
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

# ---- platforms. The trains are named before the platforms are drawn, because a column or a bench has to
# know where the doors land. A shut door takes .4 m of platform for its sill, and on the 2 3 island
# there is not much to spare, so furniture stays on the centre line or against a wall and never near one.
CARS_OF = {'ac': (10, 'r160'), 'william': (10, 'r142'), 'lex_down': (10, 'r142'), 'lex_up': (10, 'r142'), 'jz_south': (8, 'r160'), 'jz_north': (8, 'r160')}
FRAME = {}
for n, (a, b, w, h, _, track) in S.PLATFORMS.items():
    p, ln = toward(room_of(n), tuple(a[:2]), tuple(b[:2]), lambda x, d, h=h: h); FRAME[n] = p, ln, w, track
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
    for d in np.arange(.75, ln, 1.5):   # wall posts and name tablets, kept off the openings
        if any(a - .3 < d < b + .3 for a, b in open_): continue
        face = back + (.12 if back < 0 else -.12); p.box(min(back, face), max(back, face), d - .07, d + .07, 0, min(3.05, clear), LOOK[n][3], 1, 'h+h-', 14)
    for i in range(1, int(ln / BAY), 3):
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
TIGHT = {}
for n, (p, ln, w, track) in FRAME.items():
    clear, x = CLEAR[n], w / 2; floor_holes = [local_box(p, r) for r in FLOOR_HOLES[n]]; lid_holes = [local_box(p, r) for r in LID_HOLES[n]]
    edges = (-1, 1) if track == 0 else (track,); doors = door_spots(n)
    lo = -x + (.62 if -1 in edges else 0.); hi = x - (.62 if 1 in edges else 0.)
    plate(p, lo, hi, 0, ln, 0, LOOK[n][0], holes=floor_holes); walk(p, -x, x, 0, ln, n)
    for a, b in ((-15., 0.), (ln, ln + 15.)):
        plate(p, -x, x, a, b, -.02, 'dark', den=6)   # the same strip past the ends, where nobody goes
        h = float(p.put(0, 0)[2]) + clear + .16
        slab(p.room, [p.area(-x, x, a, b), *(st.p.area(st.x0, st.x1, 0, st.ln) for st in {**STAIR, **LINK}.values() if n in (st.lower, st.upper))], lambda i: i[0] and not any(i[1:]), lambda x, d: h, 'iron', tile_angle(p), True, 8)
        d_ = a if a < 0 else b; wall(p, *(((x, d_), (-x, d_)) if d_ < 0 else ((-x, d_), (x, d_))), clear + .16, 'dark', low=-1.15, den=6)
    for a, b in cuts(0, ln, 3.72):
        for sgn in edges:
            e = -x if sgn < 0 else x - .62; p.quad((e, a, .004), (.62, 0, 0), (0, b - a, 0), 'tactile', ((0, a / 1.24), (1, 0), (0, (b - a) / 1.24)))
    for k, st in STAIR.items():
        if st.upper == n: PLAN.block(n, st.p.area(st.x0, st.x1, OPENING[k][0], max(OPENING[k][0], st.ln - .55)), 0.)
    hung = len(p.room.q); roof(p, w, 0, ln, clear, LOOK[n][2], holes=lid_holes, lamps=(('edge', 3.9), ('middle', 2.4)))
    if n in ('ac', 'jz_north'):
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
    OVERHEAD.append((p.room, hung, len(p.room.q)))
    for sgn in edges:
        far_ = across(n, p, sgn); far = sgn * (far_ if far_ else x + 4.0); a, b = sorted((sgn * x, far))
        kind = CARS_OF[n][1]; bed(p, a, b, sgn * (x + CARS[kind][1] + GAP), -15, ln + 15, sgn)
        over_track(p, a, b, -15, ln + 15, clear + .16); lip(p, sgn * x, sgn, -15, ln + 15, clear)
        far_ or track_wall(p, far, sgn, -15, ln + 15, clear + .16, LOOK[n][1], tab=TABLET[n], post=LOOK[n][3])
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
    if not track:   # slim columns on the centre line, off the door centres and clear of the whole flight
        for i, q in enumerate(np.arange(5.7, ln - 3, 4.57)):
            if not near_stair(n, *p.put(0, q)[:2], 1.2) and all(abs(q - d) > .55 for d in doors) and all(abs(q - t) > 1.1 for t in [*np.arange(28, ln, 48.), *np.arange(18, ln, 44.)]):
                draw_column(Place(p.room, *p.put(0, q)[:2], float(p.put(0, q)[2]), math.radians(p.heading(q))), clear, n, 'steel', .14, LOOK[n][3], i % 2, i % 4 if i % 6 == 2 else None)
    for q in np.arange(16., ln - 8, 27.4):
        at = next((float(q + o) for o in (0., 5., -5., 10.) if 8 < q + o < ln - 8 and not near_stair(n, *p.put(0, q + o)[:2], 3.)), None)
        if at is None: continue
        # A bench in the middle of an island and against the wall of a side platform, with its bin on the
        # same line further along rather than beside it. Beside it is what pinched the strip at Times Sq.
        bx = 0. if not track else -track * (x - .38)
        prop(p, 'bench', bx, at, n, foot=(.65, 2.4)); prop(p, 'bin', bx, at + 2.2, n, foot=(.6, .6))
        for k in (-.9, -.3, .3, .9):
            for s_ in (-1, 1) if not track else (track,): PLAN.spot(f'stool {n} @ ' + ' '.join(f'{c:.3f}' for c in (p.put(s_, at)[:2] - p.put(0, at)[:2])), n, *p.put(bx + s_ * .16, at + k)[:2])
    for q in np.arange(28, ln - 8, 48.):
        at = next((float(q + o) for o in (0., 6., -6., 12.) if 6 < q + o < ln - 6 and not near_stair(n, *p.put(0, q + o)[:2], 2.)), None)
        at is None or prop(p, 'clock', 0, at, n)
    name = long_board(3.2, '|', 'Fulton St', '|')
    for q in np.arange(18, ln - 8, 44.):
        at = next((float(q + o) for o in (0., 6., -6., 12.) if 6 < q + o < ln - 6 and not near_stair(n, *p.put(0, q + o)[:2], 2.)), None)
        at is None or sign(p, 0, at, name, name, clear, 2.18, None, 3.2)
print('tightest strip beside a stair', TIGHT, flush=True)

def aprons(st, room):
    """A little drawn floor where a flight lands, under the slab if the surveyed ring already has it."""
    p = st.stand(room)
    for a, b, h, m in ((-.6, 0., 0., LOOK[st.lower][0]), (st.ln, st.ln + .8, st.up, LOOK[st.upper][0] if st.upper in LOOK else LOOK[st.lower][0])):
        p.quad((st.x0, a, h - .006), (st.x1 - st.x0, 0, 0), (0, b - a, 0), m, ((0, 0), ((st.x1 - st.x0) / 4.5, 0), (0, (b - a) / 4.5)), 24)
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
    for d in np.arange(OPENING[name][0] + 1.6, st.ln, 4.5): lamp(p, 0, float(d), top - .28, top, True, min(1.9, st.x1 - st.x0 - .4))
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
        for d, z in ((-.85, 0.), (ln, up)): p.quad((a, d, z + .006), (b - a, 0, 0), (0, .85, 0), 'brushed', ((0, 0), (2, 0), (0, 1)), 24)
        p.quad((a, -.2, -.38), (b - a, 0, 0), (0, ln + .4, up), 'dark', ((0, 0), (1, 0), (0, (ln + .4) / 3)), 10)
        p.quad((a, ln + .2, up - .86), (b - a, 0, 0), (0, -ln - .4, -up), 'iron', ((0, 0), (1, 0), (0, -(ln + .4) / 3)), 10)
        for k in range(1, 8):
            d, z = ln * k / 8, up * k / 8; p.box(a, b, d - .05, d + .05, z - .86, z - .38, 'iron', .8, 'd+d-', 8)
    prof = [(-.85, 0.), (0., 0.), (ln, up), (ln + .85, up)]
    for lo, hi in rails:
        for (d, z), (e, w) in zip(prof, prof[1:]):
            for x, way in ((lo, -1), (hi, 1)):
                P, U = ((x, d, z - .25), (0, e - d, w - z)) if way > 0 else ((x, e, w - .25), (0, d - e, z - w))
                p.quad(P, U, (0, 0, 1.12), 'brushed', ((0, 1), ((e - d) / 1.2, 0), (0, -1)), 24)
            p.quad((lo, d, z + .87), (hi - lo, 0, 0), (0, e - d, w - z), 'brushed', ((0, 0), (.3, 0), (0, (e - d) / 1.2)), 18)
            for x in (lo + .05, hi - .05) if hi - lo < .3 else ((lo + hi) / 2,): p.rod((x, d, z + .94), (x, e, w + .94), .042, 'prop_rubber', 8, 12)
        for d, z in (prof[0], prof[-1]): p.tube(((lo + hi) / 2, d, z - .1), 'h', .10, 1.0, 'brushed', 10, 16)
    ceil, above = st.h0 + CLEAR[st.lower], st.h1; d1 = min(ln - .02, max(m, (CLEAR[st.lower] - .12) / st.k)); a, b = x0 - .12, x1 + .12; at_ = lambda x, d: tuple(p.put(x, d)[:2])
    for x, way in ((x0, 1), (x1, -1)):
        run = lambda s, t: [at_(x, d) for d in (s, t)[::way]]
        upright(room, *run(m, d1), ceil, above, 'fs_cream', 20); upright(room, *run(d1, ln), lambda x, d: st.step(x, d) - .3, above, LOOK[st.lower][1], 32, st.step)
    for x, way in ((a, -1), (b, 1)):
        run = lambda s, t: [at_(x, d) for d in (s, t)[::way]]
        upright(room, *run(0, d1), st.h0, lambda x, d: st.step(x, d) + .12, LOOK[st.lower][1], 32); upright(room, *run(d1, ln + .12), st.h0, ceil, LOOK[st.lower][1], 32)
    upright(room, at_(b, ln + .12), at_(a, ln + .12), st.h0, ceil, LOOK[st.lower][1], 32); upright(room, at_(x1, m), at_(x0, m), ceil, above, 'fs_cream', 30)
    for x, out in ((x0 - .06, -1), (x1 + .06, 1)):
        for s, t in cuts(m, ln, 2.):
            if beside(st.upper, *p.put(x + out * .35, (s + t) / 2)[:2]): railing(room_of(st.upper), at_(x, s), at_(x, t), lambda x, d: st.h1)
    if beside(st.upper, *p.put(0, m - .35)[:2]): railing(room_of(st.upper), at_(x0 - .06, m - .06), at_(x1 + .06, m - .06), lambda x, d: st.h1)
    aprons(st, room); well_top(name, st, room); shaft_lamps(name, st, room)
def open_flight(name, st):
    """The kit's open stair: tiled cheeks you can see over, a brow where the ceiling stops, shaft walls
    through the void and rails round the hole in the floor above. A walled flight with a sloped roof
    showed the hall its inside-out roof and nothing else, because the game draws one side of a sheet."""
    room = room_of(st.lower); first = len(room.q)
    open_stairs(room, room_of(st.upper), st, lambda x, d: st.h0, lambda x, d: st.h0 + CLEAR[st.lower], lambda x, d: st.h1, LOOK[st.lower][1], beside=lambda x, d: beside(st.upper, x, d))
    # A shallow flight never reaches the ceiling, and the kit then asks for a handrail of no length.
    room.q[first:] = [q for q in room.q[first:] if np.isfinite(np.concatenate([q[0], q[1], q[2]])).all()]
    aprons(st, room); well_top(name, st, room); shaft_lamps(name, st, room)
def exit_flight(name, st):
    """To the street the way Union Sq does it: a roof 2.4 m over the steps until it meets the sidewalk,
    shaft walls inside it, and a tiled box round the whole thing in the hall, so the ceiling hole is a
    mouth with a brow and not a slot into the sky. Returns where the roof stops and the open top begins."""
    room = room_of(name); p = st.stand(room); x0, x1, ln, up, head, m = st.x0, st.x1, st.ln, st.up, 2.4, OPENING[name][0]; mouth_ = max(0., (up - head) / st.k); beneath(st, st.lower)
    treads(p, x0, x1, 0, st.n, up / st.n, run=ln / st.n); handrails(p, st); top = lambda x, d: min(S.STREET, st.step(x, d) + head)
    for x, way in ((x0, 1), (x1, -1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way]); upright(room, a, b, lambda x, d: st.step(x, d) - .3, lambda x, d: top(x, d) if p.back(x, d)[1] < mouth_ + .01 else S.STREET + .02, LOOK[st.lower][1], 30, st.step, (.3, .3 + m, .3 + mouth_))
    for x, way in ((x0 - .12, -1), (x1 + .12, 1)):
        a, b = (tuple(p.put(x, d)[:2]) for d in (-.3, ln)[::way]); upright(room, a, b, st.h0, st.h0 + CLEAR[st.lower], LOOK[st.lower][1], 28)
    if mouth_ > .05:
        p.quad((x0, mouth_, up), (x1 - x0, 0, 0), (0, -mouth_ - .3, head - up), LOOK[st.lower][2], ((0, 0), ((x1 - x0) / 3, 0), (0, mouth_ / 3)), 28)
        p.box(x0, x1, mouth_ - .12, mouth_, up - .36, up + .02, 'stair', 1, 'x+x-', 20)   # the concrete lintel the roof ends on
        for d in np.arange(1.6, mouth_, 3.6): lamp(p, 0, float(d), st.k * d + head - .22, st.k * d + head, True, min(1.6, x1 - x0 - .4))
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
    p.quad((x0, -.1, -.004), (x1 - x0, 0, 0), (0, ln + .2, st.up), LOOK[st.lower][0], ((0, 0), ((x1 - x0) / 4.5, 0), (0, ln / 4.5)), 26)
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
    if n in EXIT: EXIT_MOUTH[n] = exit_flight(n, st)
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
    plate(q, -X, X, -5.5, FRONT + .3, -.17, 'dark', holes=[(st.x0, st.x1, mouth_, ln)], den=5)
    slab(room, [base, hole, *asphalt], lambda i: i[0] and not any(i[1:]), lambda x, d: S.STREET, 'sidewalk', math.atan2(q.s, q.c), den=9)
    slab(room, [base, hole, *asphalt], lambda i: i[0] and not i[1] and any(i[2:]), lambda x, d: S.STREET - .14, 'road', den=5)
    def mark(c, u, v, long, wide, m='fs_cream', z=-.115):
        """A painted mark, long along u, kept inside the box and out of the stair mouth."""
        if not (-X + .5 < c[0] < X - .5 and -5 < c[1] < FRONT) or (st.x0 - 1 < c[0] < st.x1 + 1 and mouth_ - 1 < c[1] < ln + 1): return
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
    for sgn in (-1, 1):   # green iron round the mouth, and a globe on each top corner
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
    street_lamp(st.x1 + 1.05, ln - .55)
    for x in (-6., 6.): street_lamp(x, ln + 2.6)
    cars = 0
    for c, u, v, w in roads:
        for t, o, name in ((-12, -w / 4, 'car_taxi'), (-18, w / 4, 'car_dark2'), (13, w / 4, 'car_white'), (19, -w / 4, 'car_dark2')):
            x, d = c[0] + u[0] * t + v[0] * o, c[1] + u[1] * t + v[1] * o
            if -X < x < X and -3 < d < FRONT and not (ln - 1 < d < ln + 5.2 and abs(x) < 9) and cars < 4:
                prop(q, name, x, d, out, math.degrees(math.atan2(u[0], u[1])) + (0 if o > 0 else 180)); cars += 1
    for name, x, d, turn in (('hydrant', -4.2, ln + 2.6, 0), ('bin', 4.4, ln + 1.2, 0), ('bike_rack', 7.8, ln + 1.1, 90), ('bike', 7.8, ln + 1.1, 90), ('newspaper_box', -6.0, ln + 1.0, 0), ('traffic_light', 8.5, ln + 5.0, 180)): prop(q, name, x, d, out, turn)
    PLAN.floor(out, q.area(-11, 11, ln, ln + 4.2), lambda x, d: S.STREET)
for n, (label, busy) in EXIT.items():
    st, out = STAIR[n], STAIR[n].upper; street(n, st, out)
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
        fare_line(room_of(zone), HIGH[zone], (zone,), [a, b], [(tuple(g[:2]), tuple(h[:2])) for g, h in banks], [tuple(t[:2]) for t in tall], shape)
for n, a, b, words in getattr(S, 'CLOSED', ()):
    a, b = tuple(a[:2]), tuple(b[:2]); bars(room_of(n), a, b, HIGH[n], (n,)); m = mid(a, b)
    ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); r = (u[1], -u[0])
    out = r if inside((m[0] - r[0] * 1.2, m[1] - r[1] * 1.2), RING[n]) else (-r[0], -r[1])   # the reader walks this way at the bars
    sign(Place(room_of(n), *m, HIGH[n](*m), math.atan2(-out[0], out[1])), 0, -.3, long_board(2.2, words), None, CLEAR[n], min(2.05, CLEAR[n] - .62), None, 2.2)

# ---- what stands in the halls. Wall things go only on wall the builder really drew, in whole stretches
# of it, clear of stair mouths, doorways and fare lines. Nobody scanned these spots, so the kinds and the
# spacing are the usual ones, and the plan says whether there is floor in front of a spot.
WIDE = {'machine': (.95, .28), 'map_case': (1.25, .07), 'notice_case': (1.65, .07), 'cabinet': (.9, 0), 'ad_0': (1.15, 0), 'ad_1': (1.15, 0), 'ad_2': (1.15, 0), 'ad_wide_0': (2.8, 0), 'ad_wide_1': (2.8, 0), 'emergency': (.45, 0), 'plain_door': (1.1, .03), 'glass_case': (1.03, .07), 'red_recess': (.42, 0), 'newspaper_rack': (1.25, .26)}
KINDS = ('ad_wide_0', 'map_case', 'machine', 'ad_0', 'notice_case', 'ad_1', 'plain_door', 'ad_wide_1', 'cabinet', 'machine', 'ad_2', 'glass_case', 'map_case', 'ad_0', 'emergency', 'notice_case', 'red_recess')
QUIET = ('ad_0', 'notice_case', 'plain_door', 'ad_1', 'emergency', 'map_case', 'cabinet')
on_floor = lambda n, q: (math.floor(q[0] / .25), math.floor(q[1] / .25)) in PLAN.on[PLAN.sheet[n]]
mouths = lambda n: [tuple(v) for st in {**STAIR, **LINK}.values() for v in ((st.f,) if st.lower == n else (st.t,) if st.upper == n else ())]
def near_line(n, q, room=2.2):
    for zone, line, _, _ in getattr(S, 'FARE', {}).values():
        if zone != n: continue
        for a, b in zip(line, line[1:]):
            u = (b[0] - a[0], b[1] - a[1]); t = min(1, max(0, ((q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1]) / max(u[0] ** 2 + u[1] ** 2, 1e-6)))
            if math.dist(q, (a[0] + u[0] * t, a[1] + u[1] * t)) < room: return True
    return False
placed = []
for n in HALLS:
    if sloped(n): continue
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
# words come from the station's own labels there. There is no evening Z to Broad St in that timetable, so
# the Z only runs toward Jamaica, and that train still drives north up Nassau St first.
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
    'jz_south/broad': [T('J', BROWN, 'Broad St', 'Downtown', 'r160')],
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
PLAN.write(OUT + '/fulton_st.plan', head + [f'shine {n} {h:.2f} 2.8 6 6 3 3 1.0 .07' for n, h in sorted(LEVEL.items())] +
    [f'piece {n} {" ".join(z)}' for n, (_, z) in PIECES.items()] +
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
