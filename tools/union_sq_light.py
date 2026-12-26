# Lights every piece of Union Sq, then measures the light people stand in, everywhere there is floor.  Run by union_sq.py.
GLOW = {'lamp': ((1, .955, .92), 30), 'train': (None, 0), 'go': (None, 2.), 'sky': ((.56, .66, .84), 1.5), 'street_front': (None, .8)}
sc = start(SPP); cars.pack(1024); C, _ = add_room(sc, 'cars', cars, TEX, GLOW, {}, False); objs = {}
for n, (r, _) in PIECES.items(): r.pack(4096); objs[n] = add_room(sc, n, r, TEX, GLOW, {'tactile': (.62, .74, 3.4), 'rivets': (.8, .9, 2.4), 'ochre': (.8, .9, 2.4)}, True)   # less color off the yellow, or the steel above it looks like brass

STEP = 1.0; PX, PY, PZ = (STEP / 2, STEP, int(PLAN.size[0] / STEP)), (STEP / 2, STEP, int(PLAN.size[1] / STEP)), (.25, .75, 3)
gx, gy = np.meshgrid(PX[0] + STEP * np.arange(PX[2]), PY[0] + STEP * np.arange(PY[2]), indexing='ij'); mask = np.zeros(gx.shape, bool)
def mark(m, a, z, dx=0., dy=0., grow=0.):
    s = PLAN.by(z); i = range(max(0, math.ceil((a[0] + s[0] - grow - dx - PX[0]) / STEP)), min(PX[2], math.ceil((a[2] + s[0] + grow - dx - PX[0]) / STEP))); j = range(max(0, math.ceil((a[1] + s[1] - grow - dy - PY[0]) / STEP)), min(PY[2], math.ceil((a[3] + s[1] + grow - dy - PY[0]) / STEP)))
    if len(i) and len(j): m[i.start:i.stop, j.start:j.stop] = True
# A grid point counts when it and the four points .28 away are all over floor of the
# same sheet. Shrinking each rectangle instead loses turned floors, which are .25 rows.
for sheet in {PLAN.sheet[z] for z, *_ in PLAN.floors}:
    good = np.ones(gx.shape, bool)
    for dx, dy in ((0, 0), (.28, 0), (-.28, 0), (0, .28), (0, -.28)):
        m = np.zeros(gx.shape, bool)
        for z, *f in PLAN.floors:
            if PLAN.sheet[z] == sheet: mark(m, f[:4], z, dx, dy)
        good &= m
    mask |= good
for kind, z, a, rest in PLAN.rows:
    if kind == 'block': m = np.zeros(gx.shape, bool); mark(m, a, z, grow=.18); mask &= ~m
spots = []
for i, j in np.argwhere(mask): s, x, d = PLAN.world(gx[i, j], gy[i, j]); s and spots.append((i, j, x, d, PLAN.height(s, x, d)[0], s))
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
lit = im.mean((1, 2, 3)); by_zone = {}
for (i, j, x, d, h, sheet), v in zip(spots, lit):
    z = next((z for z, a, b, c, e, *_ in PLAN.floors if PLAN.sheet[z] == sheet and a <= x <= c and b <= d <= e), sheet)
    by_zone.setdefault(z, []).append(v)
dark = {z: float(np.mean(v)) for z, v in by_zone.items() if len(v) >= 4 and np.mean(v) < .1 * lit.mean()}
patches = [(round(float(v), 3), z, round(float(x), 1), round(float(d), 1)) for (i, j, x, d, h, sheet), v in zip(spots, lit) if v < .05 * lit.mean() for z in [next((z for z, a, b, c, e, *_ in PLAN.floors if PLAN.sheet[z] == sheet and a <= x <= c and b <= d <= e), sheet)] if not z.startswith('up_')]
if patches: dark['patches'] = patches[:20]
# and every floor cell needs a measured probe near it, or people there take light from nowhere
far = []
for sheet in {PLAN.sheet[z] for z, *_ in PLAN.floors}:
    rects = [f[:4] for z, *f in PLAN.floors if PLAN.sheet[z] == sheet]; x0, d0 = min(a[0] for a in rects), min(a[1] for a in rects)
    cells = np.zeros((int((max(a[2] for a in rects) - x0) / .25) + 2, int((max(a[3] for a in rects) - d0) / .25) + 2), bool)
    def span(a, b, o): return slice(max(0, math.ceil((a - o) / .25 - .5)), max(0, math.ceil((b - o) / .25 - .5)))
    for a in rects: cells[span(a[0], a[2], x0), span(a[1], a[3], d0)] = True
    for kind, z, a, _ in PLAN.rows:
        if kind == 'block' and PLAN.sheet[z] == sheet: cells[span(a[0] - .12, a[2] + .12, x0), span(a[1] - .12, a[3] + .12, d0)] = False
    near = np.zeros(cells.shape, bool)
    for i, j, x, d, h, q in spots:
        if q != sheet: continue
        a, b = round((x - x0) / .25), round((d - d0) / .25); near[max(0, a - 7):a + 8, max(0, b - 7):b + 8] = True
    cells[1:-1, 1:-1] &= cells[:-2, 1:-1] & cells[2:, 1:-1] & cells[1:-1, :-2] & cells[1:-1, 2:]   # where a person's middle can actually be
    # slivers behind walls and furniture are floor on paper, but nobody can stand there
    seen = np.zeros(cells.shape, bool)
    for a, b in np.argwhere(cells):
        if seen[a, b]: continue
        stack, part = [(a, b)], []; seen[a, b] = True
        while stack:
            q = stack.pop(); part.append(q)
            for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                if 0 <= r[0] < cells.shape[0] and 0 <= r[1] < cells.shape[1] and cells[r] and not seen[r]: seen[r] = True; stack.append(r)
        if len(part) < 24:
            for q in part: cells[q] = False
    bad = np.argwhere(cells & ~near)
    if len(bad): far.append((sheet, len(bad), [(round(float(x0 + a * .25), 1), round(float(d0 + b * .25), 1)) for a, b in bad[::max(1, len(bad) // 5)][:5]]))
if far: dark['no_probe'] = far
print('floor light', {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if len(v) >= 4}, 'station', round(float(lit.mean()), 3), flush=True)
if dark: raise SystemExit(f'walkable floors came out black: {dark}')

# The walls behind the tracks are lit as if no train were in.  When one is, you cannot see them.
C.hide_render = True
for i, (n, (r, _)) in enumerate(PIECES.items()): bake(sc, objs[n][0], SPP); write(f'{OUT}/{n}.room', r, finish(r, objs[n][1]), grid if n == 'up_sw' else None)   # the grid rides a small piece, so no room file gets huge
