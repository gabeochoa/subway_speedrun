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
