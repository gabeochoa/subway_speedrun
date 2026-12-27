# Lights every piece of Union Sq, then measures the light people stand in, everywhere there is floor.  Run by union_sq.py.
GLOW = {'lamp': ((1, .955, .92), 36), 'train': (None, 0), 'go': (None, 2.), 'sky': ((.56, .66, .84), 1.5), 'street_front': (None, .8)}
sc = start(SPP); cars.pack(1024); C, _ = add_room(sc, 'cars', cars, TEX, GLOW, {}, False); objs = {}
for n, (r, _) in PIECES.items(): r.pack(4096); objs[n] = add_room(sc, n, r, TEX, GLOW, {'tactile': (.62, .74, 3.4), 'rivets': (.8, .9, 2.4), 'ochre': (.8, .9, 2.4), 'floor_mezz': (1.6, 1.9, 2.2), 'floor_edge': (1.5, 1.55, 1.7)}, True)   # less color off the yellow, or the steel above it looks like brass

STEP = 1.0; PX, PY, PZ = (STEP / 2, STEP, int(PLAN.size[0] / STEP)), (STEP / 2, STEP, int(PLAN.size[1] / STEP)), (.25, .75, 3)
# A spot counts when it and the four spots .28 away are all floor of the same sheet.  On something as narrow as an escalator the light is
# measured at the nearest place where that is so.
NUDGE = sorted(((a * .25, b * .25) for a in range(-2, 3) for b in range(-2, 3)), key=lambda t: math.hypot(*t))
def roomy(x, y): c = on_cell(x, y); return c if c and all((e := on_cell(x + u, y + v)) and e[0] == c[0] for u, v in ((.28, 0), (-.28, 0), (0, .28), (0, -.28))) else None
spots = []; mask = np.zeros((PX[2], PY[2]), bool); on_cell = lambda x, y: PLAN.where.get((math.floor(x / .25), math.floor(y / .25)))
for i in range(PX[2]):
    for j in range(PY[2]):
        x, y = PX[0] + i * STEP, PY[0] + j * STEP; c = on_cell(x, y)
        got = c and next(((x + a, y + b, o) for a, b in NUDGE for o in [roomy(x + a, y + b)] if o and o[0] == c[0]), None)
        if got: x, y, c = got; mask[i, j] = True; s = PLAN.at[c[0]]; spots.append((i, j, x - s[0] * .25, y - s[1] * .25, PLAN.on[c[0]][c[1:]][1], c))
print('measuring light at', len(spots), 'spots', flush=True); across = 4096 // PB; n = len(spots) * PZ[2] * 6; size = (4096, (n // across + 1) * PB); pi = bpy.data.images.new('pi', *size, float_buffer=True, alpha=False); pq, puv, k, s = [], [], 0, .012
DIRS = [(V(*a), V(*b)) for a, b in (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (-1, 0, 0)))]
for i, j, x, d, h, _ in spots:
    for z in range(PZ[2]):
        c = V(x, d, h + PZ[0] + z * PZ[1])
        for a, u in DIRS: w = np.cross(a, u); pq.append((c + a * s - u * s - w * s, u * 2 * s, w * 2 * s)); X, Y = k % across * PB, k // across * PB; p, q, r, t = X / size[0], Y / size[1], (X + PB) / size[0], (Y + PB) / size[1]; puv.append(np.array([(p, q), (r, q), (r, t), (p, t)])); k += 1
probes = mesh(sc, 'probes', pq, puv, puv, [material('probe', pi, '', {}, {})], [0] * n)
for v in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow'): setattr(probes, 'visible_' + v, False)
bake(sc, probes, SPP * 2); im = pixels(pi); im = im[:size[1] // PB * PB, :across * PB].reshape(size[1] // PB, PB, across, PB, 3).mean((1, 3)).reshape(-1, 3)[:n].reshape(len(spots), PZ[2], 6, 3)
B = np.zeros((PX[2], 6, PY[2], PZ[2], 3), 'f4')
for (i, j, *_), v in zip(spots, im): B[i, :, j] = v.transpose(1, 0, 2)
grid = (fill_in(B.reshape(-1, 3), lambda x, d: mask[round((x - PX[0]) / STEP), round((d - PY[0]) / STEP)], PX, PY, PZ), PX, PY, PZ)

# A floor somebody can walk on must not come out black. That is always a plate between it and its lamps.
lit = im.mean((1, 2, 3)); by_zone = {}; bad = {}; zone_at = lambda c: PLAN.on[c[0]][c[1:]][0]
for (*_, c), v in zip(spots, lit): by_zone.setdefault(zone_at(c), []).append(v)
for z, v in by_zone.items():
    if len(v) >= 4 and np.mean(v) < .1 * lit.mean(): bad[z] = round(float(np.mean(v)), 3)
patches = [(round(float(v), 3), zone_at(c), round(float(x), 1), round(float(d), 1)) for (i, j, x, d, h, c), v in zip(spots, lit) if v < .05 * lit.mean() and not zone_at(c).startswith('up_')]
if patches: bad['patches'] = patches[:20]
# and every floor cell needs a measured spot near it, or people there take light from nowhere
near = {(i, j) for i, j, *_ in spots}; cells_ = PLAN.where; lone = []
for (i, j), c in cells_.items():
    if all(cells_.get((i + u, j + v), (None,))[0] == c[0] for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        a, e = i // 4, j // 4
        if not any((a + u, e + v) in near for u in (-1, 0, 1, 2) for v in (-1, 0, 1, 2)): lone.append((zone_at(c), round((c[1] + .5) * .25, 1), round((c[2] + .5) * .25, 1)))
if lone: bad['no spot near'] = (len(lone), lone[::max(1, len(lone) // 8)][:8])
print('floor light', {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if len(v) >= 4}, 'station', round(float(lit.mean()), 3), flush=True)
if bad: print('LOOK AT:', bad, flush=True)
if bad and SPP >= 100 and '--anyway' not in A: raise SystemExit('some of the floor is black')

# The walls behind the tracks are lit as if no train were in.  When one is, you cannot see them.
C.hide_render = True
LIT = {}
def lift(r, a, k):
    """A floor of pale tile throws a third of its light back up.  Ours are darker and get a longer exposure, so the ceilings miss most of that, and so does whatever hangs from them.
    White tile is never quite black either, however far it is from a lamp."""
    hangs = {i for q, s, t in OVERHEAD if q is r for i in range(s, t)}; dark = {i for q, s, t in SHADE if q is r for i in range(s, t)}
    if r is mezz:
        for i, q in enumerate(r.q):
            if q[3].startswith('wall_') and q[3] != 'wall_old': x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] = np.sqrt(a[y:y + h, x:x + w] ** 2 + .07 ** 2)
    for i, q in enumerate(r.q):
        if q[3].startswith('ceiling_') or i in hangs: x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] += np.array((1, .95, .89), 'f4') * k * (.42 if i in dark else 1)
    return a
for i, (n, (r, _)) in enumerate(PIECES.items()): bake(sc, objs[n][0], SPP); LIT[n] = lift(r, finish(r, objs[n][1]), {'us_mezz': .19, 'us_l': .17, 'us_lex': .17, 'us_bway': .18}.get(n, .07)); write(f'{OUT}/{n}.room', r, LIT[n], grid if n == 'up_sw' else None)   # the grid rides a small piece, so no room file gets huge
exec(open(HERE + '/union_sq_look.py').read()); look_about(LIT)
